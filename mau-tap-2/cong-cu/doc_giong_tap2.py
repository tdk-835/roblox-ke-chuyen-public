# Doc giong tap 2 bang "Giong anh Cay ban day du" (GenMax MiniMax clone), tung cau -> moc giay.
# Theo GU-CUA-ANH: speed 1.15, nghi 0,15 s giua cau, bop moi khoang lang >0,2 s trong cau ve 0,15 s,
# toi da 2 cho lang kich tinh 0,8 s.
# python -X utf8 doc_giong_tap2.py <loi-binh.txt> <thu-muc-am-thanh> <ten> [speed]
import sys, os, json, subprocess, wave, re, concurrent.futures as cf
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # genmax_tts.py cùng thư mục
import genmax_tts as g
KEY = g.find_key("genmax", os.environ.get("GENMAX_KEY_FILE"))   # khóa: biến GENMAX_KEY_FILE (đường dẫn file khóa) hoặc GENMAX_API_KEY
VID = os.environ.get("GENMAX_VOICE_ID") or sys.exit("Thiếu biến GENMAX_VOICE_ID: id giọng kênh trên GenMax (HUONG-DAN-LAM-TAP.md mục 0)")   # id giọng kênh trên GenMax
MODEL = "speech-2.8-hd"
src, out_dir, TEN = sys.argv[1], sys.argv[2], sys.argv[3]
SPEED = float(sys.argv[4]) if len(sys.argv) > 4 else 1.15
SR, GAP, LANG_MAX, LANG_MOI = 24000, 0.15, 0.20, 0.15
# lang kich tinh: truoc cau bat dau bang ... (giua cac cau)
LANG_TRUOC = {"Mười hai năm chưa ai tới. Còn nguyên.": 0.8}
# tach cau thanh 2 khuc doc rieng, chen lang kich tinh o giua
TACH = {"Mẹ xuống sau cùng.": 0.8}
lines = [l.strip() for l in open(src, encoding="utf-8") if l.strip()]
jobs = []   # (dong, khuc, text, lang_truoc_khuc)
for i, l in enumerate(lines):
    k = next((k for k in TACH if l.startswith(k) and len(l) > len(k)), None)
    if k:
        jobs.append((i, 0, k, 0.0)); jobs.append((i, 1, l[len(k):].strip(), TACH[k]))
    else:
        jobs.append((i, 0, l, 0.0))
cache = os.path.join(out_dir, "tung-cau"); os.makedirs(cache, exist_ok=True)
cfg = {"provider": "minimax", "voice_id": VID, "model": MODEL, "name": "Giong anh Cay ban day du", "speed": SPEED}
def make(j):
    i, k, text, _ = j
    dest = os.path.join(cache, f"cau{i+1:02d}{'abc'[k]}_x{SPEED}.mp3")
    if not os.path.exists(dest) or os.path.getsize(dest) < 2000:
        g.run_task(KEY, cfg, "vi", text, dest, f"cau {i+1}{'abc'[k]}")
    return dest
with cf.ThreadPoolExecutor(5) as ex: files = list(ex.map(make, jobs))

def bop_lang(x):
    """Bop moi khoang lang trong khuc dai hon LANG_MAX ve LANG_MOI."""
    hop, win = int(0.01*SR), int(0.03*SR)
    n = 1 + (len(x) - win)//hop
    fr = np.lib.stride_tricks.as_strided(x, shape=(n, win), strides=(x.strides[0]*hop, x.strides[0]))
    db = 20*np.log10(np.sqrt((fr**2).mean(1) + 1e-12))
    med = np.median(db[db > -60]); sil = db < med - 18
    out, last, i, so = [], 0, 0, 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]: j += 1
            a, b = i*hop + win//2, j*hop + win//2
            if (b - a)/SR > LANG_MAX and i > 0 and j < n:
                keep = int(LANG_MOI*SR); m = (a + b)//2
                out.append(x[last:m - keep//2]); last = m + (keep - keep//2); so += 1
            i = j
        else: i += 1
    out.append(x[last:])
    return np.concatenate(out), so

def load(f):
    p = subprocess.run(["ffmpeg","-loglevel","error","-i",f,"-ac","1","-ar",str(SR),"-f","s16le","-"], capture_output=True, check=True).stdout
    x = np.frombuffer(p, np.int16).astype(np.float32)/32768
    idx = np.where(np.abs(x) > 0.01)[0]
    a = max(0, idx[0] - int(0.03*SR)); b = min(len(x), idx[-1] + int(0.06*SR))
    return bop_lang(x[a:b].copy())

pcm, moc, t, tong_bop = [np.zeros(int(0.1*SR), np.float32)], {}, 0.1, 0
for n, (j, f) in enumerate(zip(jobs, files)):
    i, k, text, pre_khuc = j
    pre = pre_khuc if k else (GAP + LANG_TRUOC.get(lines[i], 0.0) if n else 0.0)
    if pre: pcm.append(np.zeros(int(pre*SR), np.float32)); t += pre
    x, so = load(f); tong_bop += so; pcm.append(x)
    if k == 0: moc[i] = {"cau": i+1, "bat_dau": round(t, 2), "loi": lines[i]}
    t += len(x)/SR; moc[i]["ket_thuc"] = round(t, 2)
pcm.append(np.zeros(int(0.6*SR), np.float32))
y = np.concatenate(pcm); y = y/(np.abs(y).max() + 1e-9)*0.89
os.makedirs(out_dir, exist_ok=True)
wav = os.path.join(out_dir, TEN + ".wav")
with wave.open(wav, "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",wav,"-af","loudnorm=I=-14:TP=-1:LRA=7","-ar","44100","-b:a","192k",wav[:-4]+".mp3"], check=True)
tong = len(y)/SR
json.dump({"giong": "GenMax MiniMax clone 'Giọng anh Cầy bản đầy đủ' (" + VID + ")", "model": MODEL, "toc_do": SPEED,
           "tong_giay": round(tong, 2), "moc": [moc[i] for i in range(len(lines))]},
          open(os.path.join(out_dir, "moc-" + TEN + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
nw = sum(len([t for t in l.split() if re.search(r'\w', t)]) for l in lines)
print(f"tong: {tong:.1f} giay = {int(tong//60)}:{tong%60:04.1f} | cau: {len(moc)} | chu: {nw} | chu/giay: {nw/tong:.2f} | lang da bop: {tong_bop}")
