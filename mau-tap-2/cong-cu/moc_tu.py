# -*- coding: utf-8 -*-
"""
Mốc từng chữ cho phụ đề tập 2: Whisper large-v3 nghe từng câu (cắt theo moc-giong-ban6.json), lấy mốc từng từ,
rồi gán mốc cho đúng chữ của kịch bản (chữ phụ đề luôn là chữ kịch bản, Whisper chỉ cho thời điểm).
Chạy: python -X utf8 cong-cu/moc_tu.py   ->  am-thanh/moc-tu-ban6.json
"""
import json, os, re, sys, wave
import numpy as np
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
AM = os.path.join(HERE, "..", "am-thanh")
moc = json.load(open(os.path.join(AM, "moc-giong-ban6.json"), encoding="utf-8"))
w = wave.open(os.path.join(AM, "giong-ban6.wav"), "rb")
sr, nch, sw = w.getframerate(), w.getnchannels(), w.getsampwidth()
raw = w.readframes(w.getnframes()); w.close()
a = np.frombuffer(raw, dtype=np.int16 if sw == 2 else np.int32).astype(np.float32)
a = a.reshape(-1, nch).mean(1) / (32768.0 if sw == 2 else 2147483648.0)
if sr != 16000:
    n = int(len(a) * 16000 / sr)
    a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a).astype(np.float32)
SR = 16000

m = WhisperModel("large-v3", device="cpu", compute_type="int8", local_files_only=True)


def tach(s):
    return [x for x in re.split(r"\s+", s.strip()) if x]


def chuan(x):
    return re.sub(r"[^\wà-ỹđ]", "", x.lower())


ra = []
for c in moc["moc"]:
    t0, t1 = c["bat_dau"], c["ket_thuc"]
    lo, hi = max(0, int((t0 - 0.15) * SR)), min(len(a), int((t1 + 0.15) * SR))
    segs, _ = m.transcribe(a[lo:hi], language="vi", beam_size=5, vad_filter=False, condition_on_previous_text=False,
                           word_timestamps=True)
    nghe = []
    for sg in segs:
        for wd in sg.words or []:
            for k, tu in enumerate(tach(wd.word)):                       # whisper có khi gộp 2 âm tiết vào 1 "từ"
                n_ = len(tach(wd.word))
                ts = wd.start + (wd.end - wd.start) * k / n_
                te = wd.start + (wd.end - wd.start) * (k + 1) / n_
                nghe.append((chuan(tu), lo / SR + ts, lo / SR + te))
    chu = tach(c["loi"])
    # gán: dò chuỗi khớp (giống) theo thứ tự; chữ không khớp thì nội suy theo vị trí âm tiết
    n, kq = len(chu), [None] * len(chu)
    j = 0
    for i, tu in enumerate(chu):
        cc = chuan(tu)
        for jj in range(j, min(len(nghe), j + 3)):
            if nghe[jj][0] == cc and cc:
                kq[i] = (nghe[jj][1], nghe[jj][2]); j = jj + 1; break
    # nội suy chỗ trống theo tỉ lệ vị trí
    for i in range(n):
        if kq[i] is None:
            if nghe:
                jj = min(len(nghe) - 1, int(round(i * len(nghe) / n)))
                kq[i] = (nghe[jj][1], nghe[jj][2])
            else:
                kq[i] = (t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n)
    # đơn điệu + kẹp trong câu
    prev = t0
    for i in range(n):
        s_, e_ = kq[i]
        s_ = max(prev, min(t1, s_)); e_ = max(s_ + 0.05, min(t1 + 0.1, e_))
        kq[i] = (s_, e_); prev = s_
    khop = sum(1 for i, tu in enumerate(chu) if any(x[0] == chuan(tu) for x in nghe))
    print(f"câu {c['cau']:2d}: {len(chu)} chữ, nghe {len(nghe)}, khớp {khop}", flush=True)
    for i, tu in enumerate(chu):
        ra.append(dict(cau=c["cau"], w=tu, t=round(kq[i][0], 3), e=round(kq[i][1], 3)))

json.dump(dict(nguon="giong-ban6.wav", tu=ra), open(os.path.join(AM, "moc-tu-ban6.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=0)
print("@@XONG", len(ra), "chữ")
