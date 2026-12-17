#!/usr/bin/env python3
r"""GenMax text-to-speech for Dau tron tay chan que: script.txt -> <P>/voice.mp3.

GenMax (https://genmax.io/docs) runs ElevenLabs, MiniMax and CapCut voices behind one API.
Every generation is async: POST a task, poll /v1/history/{id}, download result.audio_url.

The API key is NEVER stored in this skill. It is read, in order, from:
  1. --key-file PATH
  2. the GENMAX_API_KEY environment variable (one key for all projects)
  3. ~/.genmax_key.txt (Windows: %USERPROFILE%\.genmax_key.txt), shared by all projects
  4. a file named genmax_key.txt (one line, the key only) in: the project folder, its parents,
     the current folder, the home folder, ~/mnt/*/, /mnt/user-data/uploads/ and /mnt/project-files/
     (searched a few levels deep).
The key is never printed.

Commands (run from the skill folder: python3 scripts/genmax_tts.py <command> ...):
  check   [<P>]                       key found? credits left? network reachable?
  voices  <P> [--provider X] [--search S] [--gender male|female] [--n 12]
                                      list candidate voices for the market in <P>/lang.txt
  pick    <P> --voice ID [--provider X] [--model M] [--name NAME] [--speed 1.0]
                                      save the voice for this project (<P>/genmax_voice.json)
  sample  <P> [--text "..."]          short sample -> <P>/work/genmax_sample.mp3 (cheap: ~200 chars)
  speak   <P> [--yes]                 whole script.txt (without '# ' chapter lines) -> <P>/voice.mp3
                                      Chunks are cached in <P>/work/tts/, so a re-run after an error
                                      only pays for the chunks that are missing.
"""
import argparse, glob, hashlib, json, os, re, shutil, subprocess, sys, time, urllib.error, urllib.parse, urllib.request

API = "https://api.genmax.io"
CHUNK_CHARS = 2400          # eleven_v3 allows 5000 per request; smaller chunks fail less and retry cheaper
GAP_S = 0.45                # silence between chunks (they always end at a paragraph or sentence end)

# Market defaults. ElevenLabs language codes are ISO, MiniMax wants full names.
# Vietnamese defaults to MiniMax (more native Vietnamese voices); en/fr/de default to ElevenLabs eleven_v3.
MARKET = {
    "en": {"provider": "elevenlabs", "model": "eleven_v3", "code": "en", "mm": "English"},
    "fr": {"provider": "elevenlabs", "model": "eleven_v3", "code": "fr", "mm": "French"},
    "de": {"provider": "elevenlabs", "model": "eleven_v3", "code": "de", "mm": "German"},
    "vi": {"provider": "minimax", "model": "speech-2.8-hd", "code": "vi", "mm": "Vietnamese"},
}
DEFAULT_MODEL = {"elevenlabs": "eleven_v3", "minimax": "speech-2.8-hd", "capcut": "capcut"}


def die(msg, code=1):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(code)


# ---------- key ----------
def find_key(P=None, key_file=None):
    if key_file:
        return _read_key(key_file) or die(f"key file is empty: {key_file}")
    k = os.environ.get("GENMAX_API_KEY", "").strip()
    if k:
        return k
    # one key for every project: ~/.genmax_key.txt (Windows: %USERPROFILE%\.genmax_key.txt)
    for f in (os.path.expanduser("~/.genmax_key.txt"), os.path.expanduser("~/genmax_key.txt")):
        if os.path.isfile(f):
            k = _read_key(f)
            if k:
                return k
    dirs = []
    if P:
        p = os.path.abspath(P)
        for _ in range(4):
            dirs.append(p)
            p = os.path.dirname(p)
    dirs += [os.getcwd(), os.path.expanduser("~")]
    dirs += sorted(glob.glob(os.path.expanduser("~/mnt/*")))
    for d in dirs:
        f = os.path.join(d, "genmax_key.txt")
        if os.path.isfile(f):
            k = _read_key(f)
            if k:
                return k
    for root in ("/mnt/user-data/uploads", "/mnt/project-files", os.path.expanduser("~/mnt")):
        for pat in ("*genmax_key*", "*/*genmax_key*", "*/*/*genmax_key*"):
            for f in sorted(glob.glob(os.path.join(root, pat))):
                k = _read_key(f) if os.path.isfile(f) else None
                if k:
                    return k
    die("no GenMax API key found. Save the key (one line) as genmax_key.txt in the project's folder "
        "or upload genmax_key.txt to the chat, or set GENMAX_API_KEY. Never paste it into the skill.", 2)


def _read_key(f):
    try:
        with open(f, encoding="utf-8-sig") as fh:
            for line in fh:
                line = line.strip().strip('"').strip("'")
                if line.lower().startswith("xi-api-key:"):
                    line = line.split(":", 1)[1].strip()
                if line and not line.startswith("#"):
                    return line
    except OSError:
        return None
    return None


# ---------- http ----------
def call(key, method, path, body=None, params=None, tries=3):
    url = API + path
    if params:
        url += "?" + urllib.parse.urlencode(params, doseq=True)
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, method=method)
        req.add_header("xi-api-key", key)
        req.add_header("Accept", "application/json")
        req.add_header("User-Agent", "dau-tron-tay-chan-que/1.0")
        if data is not None:
            req.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            txt = e.read().decode("utf-8", "replace")[:400]
            if e.code in (401, 403) and "api.genmax.io" in url:
                die(f"GenMax refused the key (HTTP {e.code}): {txt}. The key may be wrong or was regenerated: "
                    "copy the current key from genmax.io/docs into genmax_key.txt.", 3)
            if e.code == 402:
                die(f"not enough GenMax credits (HTTP 402): {txt}", 4)
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                time.sleep(3 * (attempt + 1)); continue
            die(f"GenMax HTTP {e.code} on {method} {path}: {txt}")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt < tries - 1:
                time.sleep(3 * (attempt + 1)); continue
            die(f"cannot reach api.genmax.io ({e}). If this runs in a sandbox, its network allowlist must "
                "include api.genmax.io (claude.ai: Settings > Capabilities > allowed domains).", 5)


def download(url, key, dest):
    req = urllib.request.Request(url, headers={"xi-api-key": key, "User-Agent": "dau-tron-tay-chan-que/1.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(dest + ".part", "wb") as fh:
                shutil.copyfileobj(r, fh)
            os.replace(dest + ".part", dest)
            return dest
        except Exception as e:  # noqa
            if attempt == 2:
                die(f"download failed: {e}")
            time.sleep(3)


# ---------- project ----------
def lang_of(P):
    f = os.path.join(P, "lang.txt")
    if os.path.isfile(f):
        l = open(f, encoding="utf-8").read().strip().lower()[:2]
        if l in MARKET:
            return l
    die(f"{f} missing: write the market code (en, vi, fr or de) first")


def spoken_text(P):
    f = os.path.join(P, "script.txt")
    if not os.path.isfile(f):
        die(f"{f} missing")
    paras = []
    for line in open(f, encoding="utf-8-sig"):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        paras.append(line)
    if not paras:
        die("script.txt has no spoken lines")
    return paras


def chunks(paras, limit=CHUNK_CHARS):
    out, cur = [], ""
    pieces = []
    for p in paras:
        if len(p) <= limit:
            pieces.append(p)
        else:  # split an over-long paragraph at sentence ends
            sent = re.split(r"(?<=[.!?…])\s+", p)
            buf = ""
            for s in sent:
                if buf and len(buf) + 1 + len(s) > limit:
                    pieces.append(buf); buf = s
                else:
                    buf = (buf + " " + s).strip()
            if buf:
                pieces.append(buf)
    for p in pieces:
        if cur and len(cur) + 1 + len(p) > limit:
            out.append(cur); cur = p
        else:
            cur = (cur + "\n" + p).strip()
    if cur:
        out.append(cur)
    return out


def voice_cfg(P):
    f = os.path.join(P, "genmax_voice.json")
    if not os.path.isfile(f):
        die(f"no voice picked yet: run `voices {P}` then `pick {P} --voice <id>`")
    return json.load(open(f, encoding="utf-8"))


def tts_body(cfg, lang, text):
    prov = cfg["provider"]
    m = MARKET[lang]
    body = {"text": text, "provider": prov, "model_id": cfg.get("model") or DEFAULT_MODEL[prov],
            "language_code": m["mm"] if prov == "minimax" else m["code"]}
    vs = {"speed": float(cfg.get("speed", 1.0))}
    if prov == "elevenlabs":
        if body["model_id"] == "eleven_v3":
            vs["stability"] = 0.5          # v3 accepts only 0.0 / 0.5 / 1.0
        else:
            vs.update(stability=0.5, similarity_boost=0.75, style=0.05, use_speaker_boost=True)
    elif prov == "minimax":
        vs.update(pitch=0, vol=1.0)
    else:
        vs["pitch"] = 0
    body["voice_settings"] = vs
    return body


def run_task(key, cfg, lang, text, dest, label=""):
    body = tts_body(cfg, lang, text)
    vid = urllib.parse.quote(str(cfg["voice_id"]), safe="")
    for attempt in range(2):
        t = call(key, "POST", f"/v1/text-to-speech/{vid}", body)
        tid = t.get("id") or die(f"unexpected response: {str(t)[:200]}")
        t0 = time.time()
        while True:
            time.sleep(2)
            h = call(key, "GET", f"/v1/history/{tid}")
            st = h.get("status")
            if st == "completed":
                url = (h.get("result") or {}).get("audio_url") or h.get("audio_url")
                if not url:
                    die(f"task {tid} completed without audio_url")
                download(url, key, dest)
                print(f"  {label} ok ({h.get('credits_deducted', '?')} credits)", flush=True)
                return dest
            if st == "failed":
                print(f"  {label} failed: {h.get('error')}", flush=True)
                break
            if time.time() - t0 > 900:
                die(f"task {tid} still {st} after 15 min")
        if attempt == 0:
            print(f"  {label} retrying once", flush=True)
    die(f"{label} failed twice; nothing more was charged after that. Try another voice or provider.")


def credits(key):
    me = call(key, "GET", "/v1/auth/me")
    return me.get("credit_balance")


# ---------- commands ----------
def cmd_check(a):
    key = find_key(a.P, a.key_file)
    print(f"key found ({len(key)} chars, ends ...{key[-4:]})")
    print("credits:", credits(key))


def cmd_voices(a):
    key = find_key(a.P, a.key_file)
    lang = lang_of(a.P)
    prov = a.provider or MARKET[lang]["provider"]
    rows = []
    if prov == "elevenlabs":
        params = {"page_size": max(a.n, 10), "required_languages": lang, "sort": "cloned_by_count",
                  "use_cases[]": ["narrative_and_story", "informative_and_educational"]}
        if a.gender: params["gender"] = a.gender.lower()
        if a.search: params["search"] = a.search
        r = call(key, "GET", "/v1/shared-voices", params=params)
        for v in r.get("voices", []):
            if v.get("free_users_allowed") is False:
                continue
            prev = v.get("preview_url")
            for vl in v.get("verified_languages") or []:
                if vl.get("language_id") == lang and vl.get("preview_url"):
                    prev = vl["preview_url"]; break
            rows.append((v.get("voice_id"), v.get("name"), f"{v.get('gender')}/{v.get('age')}/{v.get('accent')}",
                         (v.get("description") or "")[:80], prev))
    elif prov == "minimax":
        params = {"page": 1, "page_size": max(a.n, 10), "language": MARKET[lang]["mm"]}
        if a.gender: params["gender"] = a.gender.capitalize()
        if a.search: params["search"] = a.search
        r = call(key, "GET", "/v1/minimax/system-voices", params=params)
        for v in r.get("voice_list", []):
            rows.append((v.get("uniq_id") or v.get("voice_id"), v.get("voice_name"), ",".join(v.get("tag_list") or []),
                         (v.get("description") or "")[:80], v.get("sample_audio")))
    else:
        params = {"page": 1, "page_size": max(a.n, 10), "language": lang}
        if a.gender: params["gender"] = a.gender.capitalize()
        if a.search: params["search"] = a.search
        r = call(key, "GET", "/v1/capcut/system-voices", params=params)
        for v in r.get("voice_list", []):
            rows.append((v.get("voice_id"), v.get("name"), ",".join(v.get("tags") or []), "", v.get("preview_url")))
    rows = rows[: a.n]
    if not rows:
        print(f"no {prov} voices found for {lang}; try --provider minimax/elevenlabs/capcut or drop --gender/--search")
    print(f"[{lang}] provider={prov}  ({len(rows)} voices)")
    for i, (vid, name, tags, desc, prev) in enumerate(rows, 1):
        print(f"{i:2d}. {name} | id={vid} | {tags} | {desc} | preview: {prev}")
    os.makedirs(os.path.join(a.P, "work"), exist_ok=True)
    json.dump({"provider": prov, "voices": rows}, open(os.path.join(a.P, "work", "genmax_voices.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)


def cmd_pick(a):
    lang = lang_of(a.P)
    prov = a.provider or MARKET[lang]["provider"]
    cfg = {"provider": prov, "voice_id": a.voice, "model": a.model or DEFAULT_MODEL[prov],
           "name": a.name or a.voice, "speed": a.speed, "lang": lang}
    json.dump(cfg, open(os.path.join(a.P, "genmax_voice.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", os.path.join(a.P, "genmax_voice.json"), cfg)


def cmd_sample(a):
    key = find_key(a.P, a.key_file)
    lang = lang_of(a.P)
    cfg = voice_cfg(a.P)
    text = a.text
    if not text:
        text = ""
        for p in spoken_text(a.P):
            text = (text + " " + p).strip()
            if len(text) > 180:
                break
        text = text[:260]
    os.makedirs(os.path.join(a.P, "work"), exist_ok=True)
    dest = os.path.join(a.P, "work", "genmax_sample.mp3")
    print(f"sample: {len(text)} chars, voice {cfg['name']} ({cfg['provider']}/{cfg['model']})")
    run_task(key, cfg, lang, text, dest, "sample")
    print("wrote", dest)


def cmd_speak(a):
    key = find_key(a.P, a.key_file)
    lang = lang_of(a.P)
    cfg = voice_cfg(a.P)
    parts = chunks(spoken_text(a.P))
    total = sum(len(p) for p in parts)
    d = os.path.join(a.P, "work", "tts")
    os.makedirs(d, exist_ok=True)
    sig = json.dumps(tts_body(cfg, lang, ""), sort_keys=True) + str(cfg["voice_id"])
    files, todo_chars = [], 0
    for i, p in enumerate(parts):
        h = hashlib.sha1((sig + p).encode()).hexdigest()[:10]
        f = os.path.join(d, f"chunk_{i:03d}_{h}.mp3")
        files.append(f)
        if not os.path.isfile(f):
            todo_chars += len(p)
    bal = credits(key)
    print(f"[{lang}] {len(parts)} chunks, {total} chars total, {todo_chars} still to generate; "
          f"voice {cfg['name']} ({cfg['provider']}/{cfg['model']}); credits {bal}")
    if isinstance(bal, (int, float)) and bal < todo_chars:
        die(f"credits ({bal}) are below the characters still needed ({todo_chars}); top up on genmax.io first", 4)
    if todo_chars and not a.yes:
        die("re-run with --yes to spend the credits (the user must have agreed to the cost)", 6)
    for i, (p, f) in enumerate(zip(parts, files)):
        if os.path.isfile(f):
            print(f"  chunk {i+1}/{len(parts)} cached"); continue
        run_task(key, cfg, lang, p, f, f"chunk {i+1}/{len(parts)} ({len(p)} chars)")
    # move older voice.* files aside so the engine picks the new one
    old = [x for x in os.listdir(a.P) if x.lower().startswith(("voice.", "voiceover.")) and x != "voice.mp3"]
    for x in old:
        os.makedirs(os.path.join(a.P, "work", "old_voice"), exist_ok=True)
        shutil.move(os.path.join(a.P, x), os.path.join(a.P, "work", "old_voice", x))
        print("moved old", x, "-> work/old_voice/")
    out = os.path.join(a.P, "voice.mp3")
    if len(files) == 1:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", files[0], "-ar", "44100", "-ac", "1", "-b:a", "192k", out], check=True)
    else:
        ins, flt = [], ""
        for i, f in enumerate(files):
            ins += ["-i", f]
        n = len(files)
        # pad each chunk except the last with a short pause, then concat
        for i in range(n):
            flt += f"[{i}:a]aresample=44100,aformat=channel_layouts=mono" + (f",apad=pad_dur={GAP_S}" if i < n - 1 else "") + f"[a{i}];"
        flt += "".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1[out]"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", flt, "-map", "[out]", "-b:a", "192k", out], check=True)
    dur = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", out],
                         capture_output=True, text=True).stdout.strip()
    print(f"wrote {out} ({float(dur or 0):.1f} s); credits left: {credits(key)}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    def add(name, fn):
        p = sub.add_parser(name); p.set_defaults(fn=fn)
        p.add_argument("P", nargs="?" if name == "check" else None, default=None)
        p.add_argument("--key-file"); return p
    add("check", cmd_check)
    p = add("voices", cmd_voices); p.add_argument("--provider", choices=["elevenlabs", "minimax", "capcut"])
    p.add_argument("--search"); p.add_argument("--gender"); p.add_argument("--n", type=int, default=12)
    p = add("pick", cmd_pick); p.add_argument("--voice", required=True)
    p.add_argument("--provider", choices=["elevenlabs", "minimax", "capcut"]); p.add_argument("--model")
    p.add_argument("--name"); p.add_argument("--speed", type=float, default=1.0)
    p = add("sample", cmd_sample); p.add_argument("--text")
    p = add("speak", cmd_speak); p.add_argument("--yes", action="store_true")
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
