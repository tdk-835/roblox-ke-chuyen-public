"""Đo và sửa tiếng: nhạc nền so với giọng, tiếng động đè giọng (bài học tập 2, 17/12/2026).

Anh bắt 2 lỗi tiếng ở tập 2 "Nhà cao người thấp":
  - "Câu nói ý": không nghe rõ câu mở vì píu/vút/bụp to gần bằng giọng (chỉ nhỏ hơn giọng 1–4 dB).
  - "Nhạc nền của kênh mẫu to hơn a": nhạc mình nằm dưới giọng 18 dB, kênh mẫu khoảng 12 dB.

Lệnh:
  python do_tieng.py nhac <video|wav> [...]       mức nhạc so với giọng của bản trộn (so với kênh mẫu)
  python do_tieng.py soat <giong.wav> <tieng_dong.wav>   đếm khung 0,1 s tiếng động sát/đè giọng (<8 dB dưới giọng)
                                                 Đạt ≤3%. Tập 2 trước khi sửa 10%, câu mở chỉ cách giọng 1–4 dB; sau 2,2%.
  python do_tieng.py nhuong <giong.wav> <tieng_dong.wav> <ra.wav> [--db 13] [--ngoai-le 66.15-67.6:1]
                                                 tự hạ tiếng động dưới giọng (sidechain), ghi file mới

Thước "nhac": RMS từng 50 ms, lấy phân vị 10% trừ phân vị 90% (bỏ 1 s hai đầu). Lời đọc liền như kênh mẫu thì
phân vị 10% rơi vào khe giữa các chữ, tức là mức nhạc nền. Đo trên bản trộn cuối, không cần tách nhạc.
  kênh mẫu (đo 17/12/2026): -14,8 (file 183 s anh gửi) và -14,4 ("Bốn mùa đứng yên") -> nhạc dưới giọng ~12 dB.
  Đạt: -16,0 … -13,5. Mình tập 2: -18,6 (nhạc dưới giọng 18 dB) -> nâng nhạc 6 dB -> -14,8.
Đường chuẩn đo trên giọng tập 2 (giọng + nhạc, nhạc dưới giọng X dB -> p10):
  24 dB -> -21,5 | 18 -> -18,6 | 15 -> -16,7 | 12 -> -14,6 | 9 -> -12,7 | 6 -> -10,8

"nhac" còn soát CÚ HẠ NHẠC SÂU giữa truyện (anh chốt 17/12/2026 "Hạ nhẹ như kênh mẫu"):
  nền của từng cửa sổ 1 s (phân vị 10% của RMS 50 ms) so với nền cả bài; bỏ 0,5 s đầu và 5 s cuối (đuôi im sau chữ cuối).
  kênh mẫu hạ nhạc 6–8 dB trong ~0,5 s ở cú lật: sâu nhất -8,9 dB (file 183 s). Tập 1: -10,2.
  Tập 2 "Không tiếng bụp" tắt nhạc gần hẳn 1,5 s (-24 dB): đo ra -23,9 dB, 132,05–134,25 s -> SAI.
  Đạt khi không đoạn nào ≥0,5 s sâu hơn -12 dB.

"nhac" còn soát ĐOẠN KẾT (đo 7 Short của kênh mẫu trên YouTube 17/12/2026, cùng một cách đo):
  lấy RMS 2048 mẫu mỗi 50 ms; "chữ cuối" = điểm cuối to hơn (p90 của 9 s ở mốc 30%) - 8 dB; "hết tiếng" = điểm cuối
  to hơn (p10 của 9 s đó) - 8 dB; "dâng" = p10 của 13,5 s cuối (trước chữ cuối 0,3 s) trừ p10 của 9 s ở mốc 30%.
                         tiếng sau chữ cuối | chữ cuối tới hết video | dâng
  kênh mẫu (7 video)           0,2–0,5 s (tv 0,3) | 0,4–0,9 s (tv 0,7)     | -0,1…+3,3 dB (tv 1,9)
  Tập 1 / tập 2          0,7 / 0,5 s        | 1,0 / 1,0 s            | +5,6 / +5,5 dB  -> chưa giống
  Ghép lại tập 2 theo ghep_nhac_numbers.py mới: 0,2 s | 0,7 s | +2,4 dB -> ĐẠT.
  Bản kênh mẫu trên TikTok (file m4a anh tải) còn im thêm 3 s ở cuối: đó là bản TikTok, không lấy làm chuẩn.
  Đạt: tiếng sau chữ cuối ≤0,5 s; chữ cuối tới hết video 0,4–0,9 s; dâng -0,5…+3,5 dB.
"""
import sys, os, subprocess, re
import numpy as np

SR = 48000
RO = (-14.8, -14.4)
DAT_NHAC = (-16.0, -13.5)
HA_SAU_DB = -12.0      # cú hạ nhạc sâu hơn mức này ...
HA_SAU_GIAY = 0.5
KET_SAU = 0.5          # còn tiếng tối đa sau chữ cuối (s)
KET_HET = (0.4, 0.9)   # chữ cuối tới hết video (s)
KET_DANG = (-0.5, 3.5) # nhạc đoạn kết so với đoạn giữa (dB)      # ... kéo dài từ chừng này trở lên là sai (Kênh mẫu -8,9; tập 2 "Không tiếng bụp" -23,9)


def doc(f, mono=True):
    """đọc wav/mp3/mp4 bất kỳ qua ffmpeg -> float32 48 kHz"""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vn", "-ac", "1" if mono else "2", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True, check=True)
    x = np.frombuffer(r.stdout, np.float32)
    return x if mono else x.reshape(-1, 2)


def rms_cua_so(x, giay=0.05):
    w = int(SR * giay); n = len(x) // w
    return np.sqrt(np.mean(x[:n * w].astype(np.float64).reshape(n, w) ** 2, 1))


def lufs(f):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", f, "-vn", "-af", "ebur128=peak=true", "-f", "null", "-"],
                       capture_output=True, text=True, encoding="utf-8", errors="ignore").stderr
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r); p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r)
    return (float(i[-1]) if i else None, float(p[-1]) if p else None)


def ha_sau(dd, g10):
    """cú hạ nhạc sâu giữa truyện: nền cửa sổ 1 s so với nền cả bài; bỏ 0,5 s đầu, 5 s cuối"""
    from scipy.ndimage import percentile_filter
    rel = percentile_filter(dd, 10, size=20) - g10
    a, b = 10, len(dd) - 100
    if b <= a: return 0.0, 0.0, []
    thap = rel < HA_SAU_DB
    thap[:a] = False; thap[b:] = False
    doan, i = [], a
    while i < b:
        if thap[i]:
            j = i
            while j < b and thap[j]: j += 1
            if (j - i) * 0.05 >= HA_SAU_GIAY: doan.append((i * 0.05, j * 0.05, float(rel[i:j].min())))
            i = j
        else:
            i += 1
    k = int(np.argmin(rel[a:b])) + a
    return float(rel[k]), k * 0.05, doan


def ket(x):
    """đoạn kết như cách đo trên trình duyệt: (tiếng sau chữ cuối, chữ cuối tới hết, dâng)"""
    d = len(x) / SR
    def chuoi(a, dur):
        out, t = [], a
        while t <= a + dur and int(t * SR) + 2048 <= len(x):
            s = x[int(t * SR):int(t * SR) + 2048].astype(np.float64); out.append((t, 10 * np.log10((s * s).mean() + 1e-12))); t += 0.05
        return out
    A = [v for _, v in chuoi(d * 0.30, 9)]
    p90A, p10A = np.percentile(A, 90), np.percentile(A, 10)
    B = chuoi(max(0.0, d - 13.5), 14); o = {}
    for t, v in B: k = round(t, 1); o[k] = max(o.get(k, -99), v)
    ks = sorted(o)
    lv = [k for k in ks if o[k] > p90A - 8][-1]; ls = [k for k in ks if o[k] > p10A - 8][-1]
    Bp = [v for t, v in B if t < lv - 0.3]
    return ls - lv, d - lv, float(np.percentile(Bp, 10) - p10A) if len(Bp) > 20 else 0.0


def nhac(f):
    x = doc(f)
    dd = 20 * np.log10(rms_cua_so(x) + 1e-9)
    d = dd[20:-20]
    p = {k: float(np.percentile(d, k)) for k in (5, 10, 50, 90)}
    p10 = p[10] - p[90]
    i, pk = lufs(f)
    ok = DAT_NHAC[0] <= p10 <= DAT_NHAC[1]
    print(f"{os.path.basename(f)}: nhạc (p10-p90) {p10:.1f} {'ĐẠT' if ok else 'CHƯA ĐẠT'} (chuẩn {DAT_NHAC[0]}…{DAT_NHAC[1]}, kênh mẫu {RO[0]}/{RO[1]})"
          f" | p5 {p[5] - p[90]:.1f} p50 {p[50] - p[90]:.1f} | {i} LUFS, đỉnh {pk} dBFS")
    if p10 < DAT_NHAC[0]: print("  -> nhạc nhỏ hơn kênh mẫu: nâng nhạc khoảng", round(abs(p10 - np.mean(RO)) * 1.5, 1), "dB rồi đo lại")
    if p10 > DAT_NHAC[1]: print("  -> nhạc to quá, át giọng: hạ nhạc rồi đo lại")
    sau, t, doan = ha_sau(dd, p[10])
    ok2 = not doan
    print(f"  cú hạ nhạc sâu nhất giữa truyện: {sau:.1f} dB ở {t:.1f} s {'ĐẠT' if ok2 else 'CHƯA ĐẠT'}"
          f" (Kênh mẫu -8,9; sai khi sâu hơn {HA_SAU_DB:g} dB từ {HA_SAU_GIAY:g} s)")
    for a0, b0, z in doan:
        print(f"  -> {a0:.2f}–{b0:.2f} s nhạc tụt {z:.1f} dB: chỉ hạ khoảng 7 dB trong khoảng 0,5 s như kênh mẫu, đừng tắt gần hẳn")
    sau, het, dang = ket(x)
    ok3 = sau <= KET_SAU and KET_HET[0] <= het <= KET_HET[1] and KET_DANG[0] <= dang <= KET_DANG[1]
    print(f"  đoạn kết: còn tiếng {sau:.2f} s sau chữ cuối, chữ cuối tới hết video {het:.2f} s, nhạc dâng {dang:+.1f} dB"
          f" {'ĐẠT' if ok3 else 'CHƯA ĐẠT'} (Kênh mẫu: 0,3 s | 0,7 s | +1,9 dB)")
    if sau > KET_SAU: print("  -> nhạc kéo dài sau chữ cuối: tắt nhạc 0,2 s sau chữ cuối (ghep_nhac_numbers.py TAT_NHAC)")
    if not KET_HET[0] <= het <= KET_HET[1]: print("  -> cắt video khoảng 0,7 s sau chữ cuối (ghep_nhac_numbers.py KET_HET)")
    if not KET_DANG[0] <= dang <= KET_DANG[1]: print("  -> đoạn kết chỉ to hơn đoạn giữa khoảng 2 dB (ghep_nhac_numbers.py DANG_DB)")
    return ok and ok2 and ok3


def soat(giong, td, nguong=8.0):
    v, s = doc(giong), doc(td)
    n = min(len(v), len(s)); v, s = v[:n], s[:n]
    dv = 20 * np.log10(rms_cua_so(v, 0.1) + 1e-9); ds = 20 * np.log10(rms_cua_so(s, 0.1) + 1e-9)
    noi = dv > -35
    de = noi & (ds > dv - nguong)
    t = np.nonzero(de)[0] * 0.1
    tl = de.sum() / max(1, noi.sum())
    print(f"Khung 0,1 s có lời: {int(noi.sum())} | tiếng động nhỏ hơn giọng <{nguong:g} dB: {int(de.sum())} ({tl:.1%})"
          f" {'ĐẠT' if tl <= 0.03 else 'CHƯA ĐẠT'} (chuẩn ≤3%, phần lớn phải là tiếng cao trào: nổ, còi)")
    if len(t): print("  giây:", " ".join(f"{x:.1f}" for x in t[:60]))
    return tl <= 0.03


def nhuong(giong, td, ra, nhuong_db=13.0, ngoai_le=()):
    """hạ tiếng động khi giọng đang nói cho nhỏ hơn giọng nhuong_db (RMS 20 ms, giữ mức giọng qua khe 0,12 s)"""
    from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
    import soundfile as sf
    v = doc(giong).astype(np.float64); s = doc(td, mono=False).astype(np.float64)
    n = len(s); v = np.pad(v, (0, max(0, n - len(v))))[:n]
    w = int(0.02 * SR)
    ev = maximum_filter1d(np.sqrt(np.maximum(uniform_filter1d(v ** 2, w), 0)), int(0.12 * SR))
    es = np.sqrt(np.maximum(uniform_filter1d(s.mean(1) ** 2, w), 0))
    bien = np.full(n, nhuong_db)
    for a, b, m in ngoai_le: bien[int(a * SR):int(b * SR)] = m
    g = np.where(ev > 10 ** (-40 / 20), np.minimum(1.0, ev * 10 ** (-bien / 20) / np.maximum(es, 1e-9)), 1.0)
    g = uniform_filter1d(minimum_filter1d(g, int(0.03 * SR)), int(0.02 * SR))
    sf.write(ra, (s * g[:, None]).astype(np.float32), SR)
    print("ghi", ra)


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a: print(__doc__); sys.exit(0)
    if a[0] == "nhac":
        sys.exit(0 if all([nhac(f) for f in a[1:]]) else 1)
    if a[0] == "soat":
        sys.exit(0 if soat(a[1], a[2]) else 1)
    if a[0] == "nhuong":
        db = float(a[a.index("--db") + 1]) if "--db" in a else 13.0
        nl = []
        if "--ngoai-le" in a:
            for it in a[a.index("--ngoai-le") + 1].split(","):
                ab, m = it.split(":"); x, y = ab.split("-"); nl.append((float(x), float(y), float(m)))
        nhuong(a[1], a[2], a[3], db, nl)
        sys.exit(0)
    print(__doc__); sys.exit(2)
