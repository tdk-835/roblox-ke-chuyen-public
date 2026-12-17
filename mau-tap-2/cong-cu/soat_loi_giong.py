# Cho Whisper nghe giong, so tung cau voi loi binh, in cau lech.
# python -X utf8 soat_loi_giong.py <giong.wav> <moc.json> <ra.json>
import sys, json, re, time, difflib, wave
import numpy as np
from faster_whisper import WhisperModel
src, moc_p, out = sys.argv[1], sys.argv[2], sys.argv[3]
w = wave.open(src); sr = w.getframerate()
audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768; w.close()
if sr != 16000:
    import subprocess
    audio = np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",src,"-ac","1","-ar","16000","-f","f32le","-"],
                                         capture_output=True, check=True).stdout, np.float32)
t0 = time.time(); words = []
for dev, ct, name in (("cuda","float16","large-v3"), ("cpu","int8","large-v3"), ("cpu","int8","small")):
    try:
        m = WhisperModel(name, device=dev, compute_type=ct, local_files_only=True)
        segs, _ = m.transcribe(audio, language="vi", word_timestamps=True, vad_filter=False, beam_size=5,
                               condition_on_previous_text=False)
        for s in segs:
            for x in (s.words or []): words.append((x.start, x.end, x.word.strip()))
        print("dung", dev, name, round(time.time()-t0), "giay", flush=True); break
    except Exception as e:
        print("bo qua", dev, name, type(e).__name__, str(e)[:120], flush=True); words = []
moc = json.load(open(moc_p, encoding="utf-8"))["moc"]
norm = lambda s: re.findall(r"[0-9a-zà-ỹ]+", s.lower())
res, lech = [], 0
for k, mm in enumerate(moc):
    a = mm["bat_dau"] - 0.1; b = moc[k+1]["bat_dau"] - 0.1 if k+1 < len(moc) else 1e9
    nghe = " ".join(t for (s, e, t) in words if a <= (s+e)/2 < b)
    r = difflib.SequenceMatcher(None, norm(mm["loi"]), norm(nghe)).ratio()
    res.append({"cau": mm["cau"], "giong_khop": round(r, 3), "loi": mm["loi"], "whisper_nghe": nghe})
    if r < 0.9:
        lech += 1; print(f"\n[{mm['cau']}] khop {r:.2f}\n  loi:   {mm['loi']}\n  nghe:  {nghe}")
json.dump(res, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"\nxong: {len(moc)} cau, {lech} cau khop < 0,9; trung binh {np.mean([x['giong_khop'] for x in res]):.3f}")
