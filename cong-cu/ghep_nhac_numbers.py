"""Ghép nhạc nền kiểu kênh mẫu từ bài TEMPOREX - Numbers (bản có lời) dưới giọng kể.
- Chỉ dùng đoạn KHÔNG lời: intro 0-19.16s và phần sau giây 52.36 (lời hát 20.06-50.38s).
- Cắt đúng ô nhịp (94 BPM, ô 2.5537s, phách mạnh 1.287s), nối crossfade 25ms.
- Nhạc chạy liền, nhỏ hơn giọng ~12 dB như kênh mẫu (đo 17/12/2026, trước là 18 dB: anh chê "nhạc nền của kênh mẫu to hơn a"),
  đoạn kết (20% cuối) to hơn đoạn giữa khoảng 2 dB, nhạc tắt 0,2 s sau chữ cuối, video hết 0,55 s sau chữ cuối
  (đo 7 Short của kênh mẫu 17/12/2026: dâng -0,1…+3,3 dB, trung vị 1,9; còn tiếng 0,2–0,5 s sau chữ cuối; chữ cuối tới hết video
  0,4–0,9 s, trung vị 0,7. Tập 1 và 2 dâng +5,5 dB, hết video sau 1 s: chưa giống). Đo lại bản ghép: python do_tieng.py nhac <video>.
python ghep_nhac_numbers.py <giong.(wav|mp3)> <thu_muc_ra> <ten> [kieu]
kieu: "goc" (mặc định) | "toi" = vòng intro, chậm 0.90 (~84,6 nhịp/phút như đo trên video kênh mẫu), vang, tối (kiểu slowed+reverb)"""
import sys, os, re, json, subprocess
import numpy as np, soundfile as sf

SONG = os.environ.get("NHAC_NUMBERS", "TEMPOREX - Numbers [C87YnB58sKE].webm")   # biến NHAC_NUMBERS = đường dẫn file nhạc
VO, OUT, TEN = sys.argv[1], sys.argv[2], sys.argv[3]
KIEU = sys.argv[4] if len(sys.argv) > 4 else "goc"
RATE = 0.90 if KIEU == "toi" else 1.0
os.makedirs(OUT, exist_ok=True)
TMP = os.path.join(OUT, "_tmp"); os.makedirs(TMP, exist_ok=True)
SR = 48000
KET_HET = 0.55   # video hết 0,55 s sau chữ cuối tính theo ngưỡng -45 dBFS (do_tieng.py đo ra ~0,7 s như kênh mẫu)
TAT_NHAC = 0.2   # nhạc tắt hẳn 0,2 s sau chữ cuối (do_tieng.py đo ra ~0,3 s như kênh mẫu)
DANG_DB = 2.0    # đoạn kết to hơn đoạn giữa khoảng 2 dB (Kênh mẫu trung vị 1,9)
NHAC_LUFS = -26   # giọng -14 LUFS, nhạc -26 LUFS: dưới giọng 12 dB (Kênh mẫu). Bản cũ -32 cho ra 18 dB, nhỏ hơn kênh mẫu.
BAR, DB = 2.5537348372 / RATE, 1.2868674186 / RATE   # chậm lại thì ô nhịp dài ra
bar = lambda n: DB + n * BAR                       # thời điểm đầu ô nhịp thứ n
song_wav = os.path.join(TMP, f"song48k_{KIEU}.wav")
if not os.path.exists(song_wav):
    af = "anull" if KIEU != "toi" else (f"asetrate={int(SR*RATE)},aresample={SR},lowpass=f=2600,"
          "aecho=0.8:0.75:70|140|260:0.35|0.25|0.15,highpass=f=45")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", SONG, "-ar", str(SR), "-ac", "2", "-af", af, song_wav], check=True)
S, _ = sf.read(song_wav)
vo_wav = os.path.join(TMP, "vo.wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", VO, "-ar", str(SR), "-ac", "2", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", vo_wav], check=True)
V, _ = sf.read(vo_wav)
# chữ cuối: điểm cuối có tiếng (ngưỡng -45 dBFS)
env = np.sqrt(np.convolve((V.mean(1)) ** 2, np.ones(2400) / 2400, "same"))
last = np.nonzero(env > 10 ** (-45 / 20))[0][-1] / SR
L = last + KET_HET

# Khối nhạc không lời (đơn vị: số ô nhịp), xếp theo câu nhạc 8 ô
INTRO = [(0.0, bar(7)), (bar(23), bar(24))]           # intro + ô thay cho ô có tiếng "I" mở lời
HALF = {"P2a": (bar(32), bar(36)), "P2b": (bar(36), bar(40)), "P3a": (bar(40), bar(44)), "P3b": (bar(44), bar(48))}
FINAL = [(bar(20), bar(24)), (bar(24), bar(32)), (bar(32), bar(40))]   # đoạn đầy nhất sau lời hát -> dùng cho đoạn kết
if KIEU == "toi":   # vòng intro không lời suốt bài, như bản "intro loop"
    A4, B4 = (bar(0), bar(4)), [(bar(4), bar(7)), (bar(23), bar(24))]
    HALF = {"P2a": A4, "P2b": B4, "P3a": A4, "P3b": B4}
    FINAL = [(bar(20), bar(24)), (bar(24), bar(32)), (bar(32), bar(40))]
fin_len = sum(b - a for a, b in FINAL[:2])               # ~30.6s
intro_len = sum(b - a for a, b in INTRO)
k = max(0, int((L - intro_len - fin_len) // (4 * BAR)))
plan = list(INTRO)
cyc = ["P2a", "P2b", "P3a", "P3b"]
for i in range(k):
    h = HALF[cyc[i % 4]]; plan += h if isinstance(h, list) else [h]
plan += FINAL

xf = int(0.025 * SR); bed = np.zeros((0, 2))
for a, b in plan:
    seg = S[int(a * SR):int(b * SR) + xf].copy()
    if len(bed):
        r = np.linspace(0, 1, xf)[:, None]
        bed[-xf:] = bed[-xf:] * (1 - r) + seg[:xf] * r; seg = seg[xf:]
    bed = np.vstack([bed, seg])
bed = bed[:int(L * SR)]
if len(bed) < int(L * SR): bed = np.vstack([bed, np.zeros((int(L * SR) - len(bed), 2))])
t = np.arange(len(bed)) / SR
start_rise = (intro_len + k * 4 * BAR)                   # chỗ bắt đầu đoạn kết = 20% cuối
def med_db(a, b):                                        # mức trung vị (RMS 50 ms) của nền nhạc trong [a, b)
    x = bed[int(a * SR):int(b * SR)].mean(1); n = len(x) // 2400
    return 20 * np.log10(np.median(np.sqrt((x[:n * 2400].reshape(n, 2400) ** 2).mean(1))) + 1e-9) if n else 0.0
# khúc nhạc đoạn kết vốn đầy hơn vòng intro, nên tự tính gain cho cả đoạn kết chỉ to hơn đoạn giữa DANG_DB
lech = med_db(start_rise + 1.0, max(start_rise + 2.0, last - 0.5)) - med_db(min(5.0, start_rise / 2), start_rise)
dang = DANG_DB - lech
g = np.where(t < start_rise, 1.0, 10 ** (dang / 20 * np.clip((t - start_rise) / 4.0, 0, 1)))
g *= np.clip((last + TAT_NHAC - t) / 0.3, 0, 1) ** 1.5    # tắt trong 0,3 s, hết hẳn 0,2 s sau chữ cuối
g *= np.clip(t / 0.3, 0, 1)                              # vào nhạc mềm 0.3s
bed *= g[:, None]
bed_wav = os.path.join(TMP, "bed.wav"); sf.write(bed_wav, bed, SR)
# đo loudness nền, đặt nhạc ở NHAC_LUFS: ~12 dB dưới giọng như kênh mẫu
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", bed_wav, "-af", "ebur128=framelog=quiet", "-f", "null", "-"], capture_output=True, text=True).stderr
I = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1]); gain = NHAC_LUFS - I
mix = os.path.join(OUT, TEN + ".wav")
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vo_wav, "-i", bed_wav, "-filter_complex",
                f"[1:a]volume={gain:.2f}dB[m];[0:a]apad[v];[v][m]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.89[a]",
                "-map", "[a]", mix], check=True)
subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mix, "-b:a", "192k", os.path.join(OUT, TEN + ".mp3")], check=True)
sf.write(os.path.join(OUT, TEN + "_nen-nhac.wav"), bed * 10 ** (gain / 20), SR)
json.dump(dict(do_dai=round(L, 2), chu_cuoi=round(last, 2), bat_dau_dang=round(start_rise, 2), nhac_gain_db=round(gain, 2),
               khoi=[[round(a, 3), round(b, 3)] for a, b in plan]), open(os.path.join(OUT, TEN + "_ghep.json"), "w"), indent=1)
print("ok", round(L, 1), "s | dang tu", round(start_rise, 1), "| gain dang", round(dang, 1), "| gain", round(gain, 1))
