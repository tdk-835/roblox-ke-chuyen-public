# Bop khoang lang tren ca bai (cung cach do voi do_giong.py), giu toi da 2 cho lang kich tinh.
# python -X utf8 bop_lang.py <vao.wav> <moc.json> <ra_ten_khong_duoi> [lang_moi] [lang_kich_tinh]
import sys, json, wave, subprocess
import numpy as np
src, moc_p, out = sys.argv[1], sys.argv[2], sys.argv[3]
MOI = float(sys.argv[4]) if len(sys.argv) > 4 else 0.14
KT = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
DAU = 0.05
with wave.open(src) as w:
    SR = w.getframerate(); x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)/32768
hop, win = int(0.01*SR), int(0.03*SR)
n = 1 + (len(x) - win)//hop
fr = np.lib.stride_tricks.as_strided(x, shape=(n, win), strides=(x.strides[0]*hop, x.strides[0]))
db = 20*np.log10(np.sqrt((fr**2).mean(1) + 1e-12))
med = np.median(db[db > -60]); sil = db < med - 18
runs, i = [], 0
while i < n:
    if sil[i]:
        j = i
        while j < n and sil[j]: j += 1
        runs.append((i*hop + win//2 if i else 0, j*hop + win//2 if j < n else len(x)))
        i = j
    else: i += 1
# cat: (a, b) doan bi bo
cuts = []
for k, (a, b) in enumerate(runs):
    L = (b - a)/SR
    if a == 0:                      # dau file
        if L > DAU: cuts.append((0, b - int(DAU*SR)))
        continue
    if b == len(x): continue        # duoi file giu nguyen
    want = KT if L >= 0.7 else MOI
    if L > max(want, 0.2) or L >= 0.7:
        keep = int(want*SR)
        if b - a > keep:
            bo = (b - a) - keep; m = (a + b)//2
            cuts.append((m - bo//2, m - bo//2 + bo))   # bo phan giua, giu lai dung `keep` mau
parts, last = [], 0
for a, b in cuts: parts.append(x[last:a]); last = b
parts.append(x[last:]); y = np.concatenate(parts)
def map_t(t):
    s = int(t*SR); rm = sum(min(b, s) - a for a, b in cuts if a < s)
    return round((s - rm)/SR, 2)
d = json.load(open(moc_p, encoding="utf-8"))
for m in d["moc"]: m["bat_dau"], m["ket_thuc"] = map_t(m["bat_dau"]), map_t(m["ket_thuc"])
d["tong_giay"] = round(len(y)/SR, 2)
d["ghi_chu"] = f"Bop moi khoang lang >0,2 s ve {MOI} s; lang kich tinh {KT} s truoc cau 23 va giua cau 36."
with wave.open(out + ".wav", "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype(np.int16).tobytes())
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",out+".wav","-af","loudnorm=I=-14:TP=-1:LRA=7","-ar","44100","-b:a","192k",out+".mp3"], check=True)
json.dump(d, open(moc_p.replace(".json", "-bop.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"bop {len(cuts)} cho, {len(x)/SR:.1f} s -> {len(y)/SR:.1f} s")
