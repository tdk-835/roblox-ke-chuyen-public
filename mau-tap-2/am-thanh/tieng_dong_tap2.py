# -*- coding: utf-8 -*-
"""
Tiếng động tập 2 "Nhà cao người thấp": tự tổng hợp bằng numpy (không tải file ngoài, không vướng bản quyền),
đặt đúng mốc hình (moc_tang / vach tụt trong góc máy) và mốc chữ của giọng (moc-tu-ban6.json).

  python -X utf8 tieng_dong_tap2.py                 -> tap2-tieng-dong.wav (chỉ tiếng động)
                                                      tap2-giong-nhac-dong.wav (giọng + nhạc + tiếng động)
  python -X utf8 tieng_dong_tap2.py --mau           -> sfx-mau/*.wav (nghe thử từng tiếng)
"""
import os, sys, json, wave
import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
RNG = np.random.default_rng(7)


def _t(d): return np.arange(int(d * SR)) / SR


def _env(n, a=0.004, r=None, k=None):
    """bao âm: lên nhanh a giây, rồi tắt dần (r: giây tới -60 dB) hoặc giữ"""
    e = np.ones(n)
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na)
    if r:
        t = np.arange(n - na) / SR
        e[na:] = np.exp(-6.9 * t / r)
    return e


def _sweep(f0, f1, d, kieu="exp"):
    t = _t(d)
    f = f0 * (f1 / f0) ** (t / d) if kieu == "exp" else f0 + (f1 - f0) * t / d
    return np.sin(2 * np.pi * np.cumsum(f) / SR), f


def _loc(x, lo=None, hi=None, bac=4):
    if lo and hi: sos = butter(bac, [lo, hi], "bandpass", fs=SR, output="sos")
    elif lo: sos = butter(bac, lo, "highpass", fs=SR, output="sos")
    else: sos = butter(bac, hi, "lowpass", fs=SR, output="sos")
    return sosfilt(sos, x)


def _chuan(x, dinh=1.0):
    m = np.max(np.abs(x)) or 1.0
    return x / m * dinh


# ---------------------------------------------------------------- các tiếng
def bup(cao=1.0):
    """"bụp": tầng nhà mọc thêm — tiếng bong bóng tròn, tụt cao độ"""
    d = 0.16
    s, _ = _sweep(520 * cao, 110 * cao, d)
    s = s * _env(len(s), 0.002, 0.13)
    s += 0.5 * np.sin(2 * np.pi * 75 * _t(d)) * _env(len(s), 0.002, 0.09)
    n = _loc(RNG.standard_normal(len(s)), 800, 4000) * _env(len(s), 0.001, 0.012) * 0.35
    return _chuan(s + n)


def piu_xuong(d=0.42, f0=1150, f1=360):
    """"píu" tụt xuống: người thấp đi một phân (kèn trượt hoạt hình)"""
    t = _t(d)
    f = f0 + (f1 - f0) * (t / d) ** 0.8
    f = f * (1 + 0.025 * np.sin(2 * np.pi * 7 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    e = np.minimum(1, t / 0.015) * np.minimum(1, (d - t) / 0.08)
    return _chuan(s * e)


def vut_len(d=0.8, f0=330, f1=1250):
    """"vút" lên: tầng nhà đang trồi"""
    s = piu_xuong(d, f0, f1)
    return s * np.linspace(0.55, 1.0, len(s))


def doang():
    """"Đoàng": kho pháo bén lửa"""
    d = 2.2
    n = RNG.standard_normal(int(d * SR))
    than = _loc(n, hi=500) * _env(len(n), 0.003, 0.9)
    tram = np.sin(2 * np.pi * 48 * _t(d) * (1 - 0.15 * _t(d) / d)) * _env(len(n), 0.002, 1.4)
    nut = _loc(n, 1500, 7000) * _env(len(n), 0.001, 0.12)
    # tàn lách tách sau nổ
    tach = np.zeros(len(n))
    for k in RNG.uniform(0.15, 1.8, 40):
        i = int(k * SR); m = int(0.006 * SR)
        tach[i:i + m] += RNG.uniform(0.2, 1) * _loc(RNG.standard_normal(m), 2000, 8000) * np.linspace(1, 0, m)
    return _chuan(0.9 * _chuan(than) + 0.8 * _chuan(tram) + 0.35 * _chuan(nut) + 0.25 * _chuan(tach) * _env(len(n), 0.2, 1.6))


def lua_chay(d):
    """lửa cháy âm ỉ (nền): rì rầm trầm + lách tách"""
    n = RNG.standard_normal(int(d * SR))
    ri = _loc(n, 60, 700) * (0.7 + 0.3 * np.sin(2 * np.pi * 0.37 * _t(d)) * np.sin(2 * np.pi * 0.11 * _t(d)))
    tach = np.zeros(len(n))
    for k in np.sort(RNG.uniform(0, d - 0.02, int(d * 14))):
        i = int(k * SR); m = int(RNG.uniform(0.002, 0.008) * SR)
        tach[i:i + m] += RNG.uniform(0.1, 1) ** 2 * RNG.standard_normal(m) * np.linspace(1, 0, m)
    tach = _loc(tach, 1500, 9000)
    return _chuan(0.8 * _chuan(ri) + 0.5 * _chuan(tach))


def coi_cuu_hoa(d=3.4):
    """còi xe cứu hoả hai tông, xa lại gần rồi nhỏ dần"""
    t = _t(d)
    f = np.where((t // 0.42) % 2 == 0, 760.0, 990.0)
    f = _loc(f, hi=12, bac=2)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.35 * np.sign(np.sin(ph)) * 0.3 + 0.15 * np.sin(3 * ph)
    s = _loc(s, hi=3500)
    e = np.minimum(1, t / 0.9) * np.minimum(1, (d - t) / 1.2)
    return _chuan(s * e)


def chuong_dt(d=0.9):
    """chuông điện thoại reng ngắn"""
    t = _t(d)
    s = np.sin(2 * np.pi * 1320 * t) + 0.7 * np.sin(2 * np.pi * 1760 * t)
    trem = (np.sin(2 * np.pi * 18 * t) > 0).astype(float)
    nhip = ((t % 0.45) < 0.32).astype(float)
    e = np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.05)
    return _chuan(_loc(s * (0.4 + 0.6 * trem) * nhip * e, hi=5000))


def tich():
    """tích: đếm số"""
    d = 0.05
    s = np.sin(2 * np.pi * 2400 * _t(d)) * _env(int(d * SR), 0.0005, 0.03)
    return _chuan(s)


def ting(f=1568.0, d=1.6):
    """ting: chuông nhỏ khi ra đáp số / chốt"""
    t = _t(d)
    s = np.zeros(len(t))
    for h, a, r in ((1, 1, 1.4), (2.76, 0.45, 0.6), (5.4, 0.22, 0.3), (8.93, 0.1, 0.15)):
        s += a * np.sin(2 * np.pi * f * h * t) * np.exp(-6.9 * t / r)
    return _chuan(s * np.minimum(1, t / 0.002))


def vu(d=0.5, lo=300, hi=3500):
    """vù: gió lướt (máy bay xuống, khói bốc)"""
    n = RNG.standard_normal(int(d * SR))
    k = 24
    out = np.zeros(len(n)); m = len(n) // k + 1
    for i in range(k):
        f = lo * (hi / lo) ** (i / (k - 1))
        seg = _loc(n, f * 0.7, min(f * 1.4, SR / 2 - 100), bac=2)
        w = np.zeros(len(n)); w[i * m:(i + 1) * m + m // 2] = 1
        out += seg * _loc(w, hi=40, bac=2)
    t = _t(d)
    e = np.sin(np.pi * np.minimum(1, t / d)) ** 1.5
    return _chuan(out * e)


def thich(d=0.4):
    """thịch kim loại: thang máy kẹt"""
    t = _t(d)
    s = np.sin(2 * np.pi * 70 * t) * np.exp(-6.9 * t / 0.3)
    s += 0.5 * _loc(RNG.standard_normal(len(t)), hi=350) * np.exp(-6.9 * t / 0.15)
    s += 0.25 * (np.sin(2 * np.pi * 610 * t) + np.sin(2 * np.pi * 947 * t)) * np.exp(-6.9 * t / 0.25)
    return _chuan(s)


def soat(d=0.55):
    """sột soạt bút dạ viết lên bìa"""
    t = _t(d)
    n = _loc(RNG.standard_normal(len(t)), 1800, 5500)
    am = 0.5 + 0.5 * np.sin(2 * np.pi * 11 * t + 3 * np.sin(2 * np.pi * 3 * t))
    e = np.minimum(1, t / 0.03) * np.minimum(1, (d - t) / 0.06)
    return _chuan(n * am * e)


def tuong(d=0.55):
    """tưng: kẹt bụng ở cửa sổ (dây chun hoạt hình)"""
    t = _t(d)
    f = 200 * (1 + 0.35 * np.exp(-t / 0.12) * np.sin(2 * np.pi * 14 * t))
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-6.9 * t / 0.5)
    return _chuan(s)


def rot_tra(d=1.0):
    """rót trà"""
    t = _t(d)
    n = _loc(RNG.standard_normal(len(t)), 1200, 5000)
    am = 0.6 + 0.4 * _loc(RNG.standard_normal(len(t)), hi=40, bac=2) * 6
    e = np.minimum(1, t / 0.08) * np.minimum(1, (d - t) / 0.25)
    return _chuan(n * np.clip(am, 0, 1.5) * e)


def xeo(d=0.9):
    """xèo: lửa tắt"""
    t = _t(d)
    n = _loc(RNG.standard_normal(len(t)), 3000, 11000)
    return _chuan(n * np.minimum(1, t / 0.02) * np.exp(-6.9 * t / 0.8))


# ---------------------------------------------------------------- lịch tiếng động
def chuoi_bup(t0, t1, n, tang_toc=True, cao0=0.9, cao1=1.25):
    """n tiếng bụp từ t0 tới t1 (dồn nhanh dần), cao độ lên dần như nhà mọc tầng"""
    out = []
    for i in range(n):
        x = i / max(1, n - 1)
        tt = t0 + (t1 - t0) * (x ** 0.6 if tang_toc else x)
        out.append((tt, "bup", -13 - 2 * (i % 2), dict(cao=cao0 + (cao1 - cao0) * x)))
    return out


def lich():
    L = [
        # câu 1: luật — người thấp đi (píu xuống, vạch đỏ tụt 2,0–2,5 s) / nhà cao thêm (vút lên + bụp, 2,7–3,65 s)
        (0.00, "vu", -14, dict(d=1.3, lo=250, hi=2200)),
        (1.88, "piu_xuong", -9, {}),                      # thước sập + người nhún (01b u 0,25–0,6)
        (2.72, "vut_len", -15, dict(d=0.55)),             # tầng trồi (01c k 0–0,6 = 2,71–3,28 s)
        (3.20, "bup", -8, {}),                            # biển 4 -> 5 TẦNG đổi ở 3,18 s
        # câu 3: tầng mới mọc dưới mái (03b 7,82–8,65)
        (7.82, "vut_len", -17, dict(d=0.45)),
        (8.25, "bup", -10, {}),                           # 03b: biển đổi 8,23 s
        # câu 4: nhà thị trưởng 299 tầng — tràng bụp; cả thị trấn lùn đi một phân
        *chuoi_bup(13.55, 14.75, 12),
        (15.95, "piu_xuong", -11, {}),
        # câu 5: anh nào tới tán cũng lùn một phân
        (19.12, "piu_xuong", -14, dict(d=0.3, f0=1000, f1=500)),
        # câu 7: quý ít thì gọi điện / quý nhiều mới tới nhà (07b khách vào, vạch tụt 26,6–27,1)
        (25.45, "chuong_dt", -20, dict(d=0.6)),
        (26.60, "piu_xuong", -15, dict(d=0.35)),
        # câu 11: mẹ thấp đi 99 phân (11b vạch tụt 40,6–40,8)
        (41.30, "piu_xuong", -12, dict(d=0.75, f0=1200, f1=230)),
        # câu 13: toàn quý qua điện thoại
        (48.95, "chuong_dt", -18, dict(d=0.7)),
        # câu 16: mẹ rót trà cho cả thị trấn
        (58.30, "rot_tra", -22, dict(d=0.9)),
        # câu 18: Đoàng
        (66.22, "doang", -3, {}),
        # câu 19: thang máy kẹt
        (69.45, "thich", -10, {}),
        # câu 20: xe cứu hoả tới
        (73.80, "coi_cuu_hoa", -17, dict(d=3.2)),
        # câu 21: mẹ gọi
        (77.30, "chuong_dt", -18, dict(d=0.5)),
        # câu 24: Kay đếm, viết bìa, ra 268
        (87.35, "tich", -16, {}), (88.45, "tich", -16, {}), (89.60, "tich", -16, {}),
        (88.05, "soat", -20, dict(d=0.6)),
        (90.70, "soat", -20, dict(d=0.5)),
        (91.35, "ting", -10, {}),
        # câu 25: hét vào điện thoại
        (92.25, "vu", -18, dict(d=0.4, lo=600, hi=3000)),
        # câu 27: ai vào cũng mất một phân
        (99.40, "piu_xuong", -16, dict(d=0.3, f0=1000, f1=520)),
        # câu 28: (28a vạch tụt 101,9–102,2)
        (101.85, "piu_xuong", -17, dict(d=0.3, f0=1000, f1=520)),
        # câu 29: tên trộm vào — Bụp (29b nhà lên 2 tầng 106,4–107,1); cô Ba vào — ba tầng (29d 109,6–110,2)
        (106.40, "bup", -7, {}),
        (106.80, "bup", -11, dict(cao=1.1)),              # 29b: tầng 2 bật lên 106,8 s
        (109.92, "bup", -10, dict(cao=1.2)),              # 29d: tầng 3 bật lên 109,9 s
        # câu 30: hai giây một người
        (111.10, "bup", -16, {}), (113.10, "bup", -16, dict(cao=1.05)),
        # câu 31: mỗi người khách đẩy tôi lên một tầng
        *chuoi_bup(115.0, 116.5, 4, tang_toc=False, cao0=1.0, cao1=1.1),
        # câu 32: năm mươi, một trăm, hai trăm — tràng bụp dồn + vút; khói bốc lên
        *chuoi_bup(116.85, 118.9, 16, cao0=0.95, cao1=1.45),
        (116.85, "vut_len", -18, dict(d=2.0, f0=300, f1=1400)),
        (118.95, "vu", -18, dict(d=0.7, lo=200, hi=1800)),
        # câu 33: mái dừng ở tầng 268
        (121.12, "thich", -14, {}),
        (122.70, "ting", -12, {}),
        # câu 34: thị trưởng kẹt bụng
        (125.72, "tuong", -12, {}),
        # câu 35: bụp, bụp, ba mươi mốt lần
        (129.64, "bup", -9, {}), (129.86, "bup", -10, dict(cao=1.05)),
        *chuoi_bup(130.15, 130.95, 6, tang_toc=False, cao0=1.05, cao1=1.2),
        # câu 36: "Không tiếng bụp" — cố ý im; "Mẹ về nhà": chuông nhỏ ấm
        (135.50, "ting", -20, dict(f=1046.5, d=1.8)),     # chữ "nhà." thật ở 135,45–135,75
        # câu 37: lửa tự tắt
        (137.15, "xeo", -18, {}),
        # câu 38: ấm trà cạn
        (139.10, "rot_tra", -20, dict(d=1.1)),
        # câu 39: cả thị trấn thấp đi một phân vì mẹ
        (141.60, "piu_xuong", -16, dict(d=0.35)),
        # câu 41: nhà thằng Tin lên 121 tầng (41b 149,3–150,2)
        (149.32, "vut_len", -17, dict(d=0.5)),
        (149.80, "bup", -9, {}),                          # 41b: biển 120 -> 121 đổi ở 149,8 s
        # câu 42: tôi thấp đi một phân (42a vạch tụt 152,6–153,1) — nhỏ, nhẹ
        (152.60, "piu_xuong", -17, dict(d=0.45, f0=900, f1=420)),   # 42a thước tụt 152,6–153,1 s
    ]
    return L


TIENG = dict(bup=bup, piu_xuong=piu_xuong, vut_len=vut_len, doang=doang, coi_cuu_hoa=coi_cuu_hoa, chuong_dt=chuong_dt,
             tich=tich, ting=ting, vu=vu, thich=thich, soat=soat, tuong=tuong, rot_tra=rot_tra, xeo=xeo)


def doc_wav(p):
    with wave.open(p) as w:
        sr, ch, n = w.getframerate(), w.getnchannels(), w.getnframes()
        x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float32) / 32768
    x = x.reshape(-1, ch)
    assert sr == SR, sr
    return x


def ghi_wav(p, x):
    x = np.clip(x, -1, 1)
    with wave.open(p, "wb") as w:
        w.setnchannels(x.shape[1] if x.ndim == 2 else 1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype(np.int16).tobytes())


# Nhịp lặng "Không tiếng bụp" (anh duyệt 17/12/2026): nhạc + lửa xuống gần im từ sau "Mẹ xuống sau cùng." (132,09 s)
# qua quãng nghỉ 0,9 s và "Không tiếng bụp." (133,01–133,67 s), rồi lên lại dần tới "Mẹ về nhà." (135,2 s)
LANG = (132.22, 132.42, 133.80, 135.10, -24.0)      # bắt đầu xuống, chạm đáy, bắt đầu lên, lên đủ, mức đáy (dB); giọng thật: "cùng." hết 132,25, im tới 133,2, "Không tiếng bụp" 133,25–133,7


# Mức nhạc (17/12/2026, anh: "nhạc nền của kênh mẫu to hơn a"): đo cùng thước (phân vị 10% của RMS 50 ms so với phân vị 90%),
# Kênh mẫu nằm dưới giọng khoảng 12–13 dB (2 video: p10 -14,8 và -14,4), bản mình 18 dB (p10 -18,6). Nâng nhạc thêm 5 dB.
NHAC_THEM_DB = 6.0


def bao_lang(n, t_dau=0.0):
    """hệ số nhân (0..1) cho mẫu n bắt đầu ở giây t_dau: 1 ngoài nhịp lặng"""
    a, b, c, d, db = LANG
    t = t_dau + np.arange(n) / SR
    day = 10 ** (db / 20)
    x = np.ones(n)
    k = (t >= a) & (t < b); x[k] = 1 + (day - 1) * ((t[k] - a) / (b - a))
    x[(t >= b) & (t < c)] = day
    k = (t >= c) & (t < d); x[k] = day + (1 - day) * (0.5 - 0.5 * np.cos(np.pi * (t[k] - c) / (d - c)))
    return x


def nen_giong_nhac():
    """dựng lại giọng + nhạc như ghep_nhac_numbers.py (loudnorm giọng + nền nhạc đã tính gain, amix, alimiter 0,89)
    nhưng nhạc đi qua bao_lang. Bản dựng lại không hạ nhạc khớp tap2-giong-nhac.wav tuyệt đối (tương quan 1,0)."""
    import subprocess
    tmp = os.path.join(HERE, "_tmp"); os.makedirs(tmp, exist_ok=True)
    vo = os.path.join(tmp, "vo-ban6.wav")
    if not os.path.exists(vo):
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(HERE, "giong-ban6.wav"), "-ar", str(SR), "-ac", "2",
                        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", vo], check=True)
    nen = doc_wav(os.path.join(HERE, "tap2-giong-nhac_nen-nhac.wav"))
    nl = os.path.join(tmp, "nen-nhac-lang.wav")
    ghi_wav(nl, nen * (10 ** (NHAC_THEM_DB / 20)) * bao_lang(len(nen))[:, None])
    ra = os.path.join(HERE, "tap2-giong-nhac-lang.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vo, "-i", nl, "-filter_complex",
                    "[0:a]apad[v];[v][1:a]amix=inputs=2:duration=shortest:normalize=0,alimiter=limit=0.89[a]",
                    "-map", "[a]", "-c:a", "pcm_s16le", ra], check=True)
    return ra


# Tiếng động nhường giọng (lỗi bản 17/12 sáng: píu/vút/bụp câu mở to ngang giọng, đè mất "mình thấp đi một phân"):
# khi giọng đang nói, tiếng động phải nhỏ hơn giọng ít nhất NHUONG dB (đo RMS từng 20 ms). Riêng tiếng "Đoàng" được to gần bằng giọng.
NHUONG = 13.0                                          # đo lại theo RMS 0,1 s: tiếng động nhỏ hơn giọng ≥8 dB ở gần hết chỗ có lời
NGOAI_LE = ((66.15, 67.6, 1.0),)                      # (từ giây, tới giây, số dB phải nhỏ hơn giọng)


def nhuong_giong(sfx):
    from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
    v = doc_wav(os.path.join(HERE, "_tmp", "vo-ban6.wav")).mean(1)
    n = len(sfx); v = np.pad(v, (0, max(0, n - len(v))))[:n]
    w = int(0.02 * SR)
    ev = np.sqrt(np.maximum(uniform_filter1d(v.astype(np.float64) ** 2, w), 0))
    ev = maximum_filter1d(ev, int(0.12 * SR))           # giữ mức giọng qua khe giữa các âm tiết
    es = np.sqrt(np.maximum(uniform_filter1d((sfx.mean(1).astype(np.float64)) ** 2, w), 0))
    bien = np.full(n, NHUONG)
    for a, b, m in NGOAI_LE:
        bien[int(a * SR):int(b * SR)] = m
    cho = ev * 10 ** (-bien / 20)
    g = np.where(ev > 10 ** (-40 / 20), np.minimum(1.0, cho / np.maximum(es, 1e-9)), 1.0)
    g = minimum_filter1d(g, int(0.03 * SR))             # hạ sớm một chút trước đỉnh
    g = uniform_filter1d(g, int(0.02 * SR))
    return (sfx * g[:, None]).astype(np.float32)


def main():
    if "--mau" in sys.argv:
        od = os.path.join(HERE, "sfx-mau"); os.makedirs(od, exist_ok=True)
        for k, fn in TIENG.items():
            x = fn(4.0) if k == "lua_chay" else fn()
            ghi_wav(os.path.join(od, k + ".wav"), x * 0.7)
        print("ok", od); return
    goc = doc_wav(nen_giong_nhac())
    n = len(goc)
    sfx = np.zeros((n, 2), np.float32)

    def dat(t, x, db, pan=0.0):
        i = int(t * SR); x = x[: max(0, n - i)]
        g = 10 ** (db / 20)
        sfx[i:i + len(x), 0] += x * g * (1 - max(0, pan))
        sfx[i:i + len(x), 1] += x * g * (1 + min(0, pan))

    # bù mức theo đo thật (RMS 0,25 s đầu mỗi tiếng so với giọng): bụp ngắn nên nghe nhỏ hơn số dB ghi
    BU = dict(bup=8, coi_cuu_hoa=8, chuong_dt=5, thich=5, tuong=3, vut_len=3, tich=3)
    for i, (t, ten, db, kw) in enumerate(lich()):
        pan = 0.0 if ten in ("doang", "ting", "chuong_dt") else (0.15 if i % 2 else -0.15)
        dat(t, TIENG[ten](**kw), db + BU.get(ten, 0), pan)
    # nền lửa cháy từ lúc bén lửa tới lúc tự tắt, rất nhỏ dưới giọng
    t0, t1 = 66.6, 137.6
    lc = lua_chay(t1 - t0)
    e = np.minimum(1, np.arange(len(lc)) / (2.5 * SR)) * np.minimum(1, (len(lc) - np.arange(len(lc))) / (0.6 * SR))
    dat(t0, lc * e * bao_lang(len(lc), t0), -33)
    sfx = nhuong_giong(sfx)
    ghi_wav(os.path.join(HERE, "tap2-tieng-dong.wav"), sfx)
    ra = goc + sfx
    # chặn đỉnh mềm từng chỗ (không hạ cả bài): đỉnh >0,95 thì nén riêng đoạn đó
    a_ = np.abs(ra).max(1)
    if (a_ > 0.95).any():
        from scipy.ndimage import minimum_filter1d, uniform_filter1d
        g_ = np.minimum(1.0, 0.95 / np.maximum(a_, 1e-6)).astype(np.float32)
        g_ = minimum_filter1d(g_, int(0.04 * SR))          # mở rộng vùng nén ra hai bên đỉnh 20 ms
        g_ = uniform_filter1d(g_, int(0.02 * SR))          # làm mượt (nửa cửa sổ 10 ms < 20 ms: đỉnh vẫn ≤0,95)
        ra = ra * g_[:, None]
    m = float(np.max(np.abs(ra)))
    ghi_wav(os.path.join(HERE, "tap2-giong-nhac-dong.wav"), ra)
    print(json.dumps({"tieng": len(lich()), "dinh_goc": round(float(np.max(np.abs(goc))), 3), "dinh_ra": round(float(m), 3)}))


if __name__ == "__main__":
    main()
