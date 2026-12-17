"""Đo nhịp một file giọng và so với tiêu chí "Giọng" trong SKILL.md (mục "Chuẩn đo được").

Cách chạy:
    python do_giong.py loi-binh.wav --chu 650
    python do_giong.py loi-binh.wav --loi loi-binh.txt   (tự đếm chữ trong file lời)

Cần ffmpeg trong PATH và numpy. Nên đo trên giọng sạch (chưa trộn nhạc).
Khoảng lặng = đoạn thấp hơn trung vị độ to 18 dB, dài từ 0,15 giây.
"""
import argparse, json, re, subprocess
import numpy as np

TIEU_CHI = {
    'chu_giay_ca_bai': (4.9, 5.1),
    'chu_giay_luc_noi': (5.4, 5.9),
    'ti_le_co_tieng_min': 0.85,
    'lang_p90_max': 0.25,
    'chu_dau_max': 0.1,
    'lang_kich_tinh': (0.8, 1.5),
    'so_lang_kich_tinh_max': 2,
}


def dem_chu(path):
    text = open(path, encoding='utf-8').read()
    return sum(1 for t in text.split() if re.search(r'\w', t))


def do(path, sr=16000):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).copy()
    dur = len(x) / sr
    hop, win = int(0.01 * sr), int(0.03 * sr)
    n = 1 + (len(x) - win) // hop
    fr = np.lib.stride_tricks.as_strided(x, shape=(n, win), strides=(x.strides[0] * hop, x.strides[0]))
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1) + 1e-12))
    med = np.median(db[db > -60])
    sil = db < med - 18
    # khoảng lặng giữa bài (bỏ đầu và cuối file)
    pauses, i = [], 0
    while i < n:
        if sil[i]:
            j = i
            while j < n and sil[j]:
                j += 1
            L = (j - i) * 0.01
            if L >= 0.15 and i > 0 and j < n:
                pauses.append((round(i * 0.01, 2), round(L, 2)))
            i = j
        else:
            i += 1
    co_tieng = np.flatnonzero(~sil)
    chu_dau = round(float(co_tieng[0]) * 0.01, 2) if len(co_tieng) else None
    # cao độ (tự tương quan) trên khung có tiếng
    f0, w2 = [], int(0.04 * sr)
    for k in range(0, n, 2):
        if db[k] < med - 6:
            continue
        seg = x[k * hop:k * hop + w2]
        if len(seg) < w2:
            break
        seg = (seg - seg.mean()) * np.hanning(len(seg))
        ac = np.correlate(seg, seg, 'full')[w2 - 1:]
        lo, hi = int(sr / 400), int(sr / 70)
        if ac[0] <= 0:
            continue
        lag = lo + np.argmax(ac[lo:hi])
        if ac[lag] / ac[0] > 0.45:
            f0.append(sr / lag)
    f0 = np.array(f0)
    pl = [p[1] for p in pauses]
    return {
        'file': path.replace('\\', '/').split('/')[-1],
        'thoi_luong_s': round(dur, 2),
        'ti_le_co_tieng': round(1 - float(sil.mean()), 3),
        'chu_dau_s': chu_dau,
        'so_lang': len(pauses),
        'lang_trung_vi_s': round(float(np.median(pl)), 2) if pl else None,
        'lang_p90_s': round(float(np.percentile(pl, 90)), 2) if pl else None,
        'lang_dai_nhat': sorted(pauses, key=lambda p: -p[1])[:5],
        'lang_tu_0_4': [p for p in pauses if p[1] >= 0.4],
        'f0_trung_vi_hz': round(float(np.median(f0)), 1) if len(f0) else None,
    }


def cham(r, so_chu):
    tc, ket = TIEU_CHI, []
    def dong(ten, gia_tri, dat, chuan):
        ket.append((ten, gia_tri, 'ĐẠT' if dat else 'CHƯA ĐẠT', chuan))
    if so_chu:
        ca_bai = so_chu / r['thoi_luong_s']
        luc_noi = so_chu / (r['thoi_luong_s'] * r['ti_le_co_tieng'])
        dong('chữ/giây cả bài', round(ca_bai, 2), tc['chu_giay_ca_bai'][0] <= ca_bai <= tc['chu_giay_ca_bai'][1], '4,9–5,1')
        dong('chữ/giây lúc nói', round(luc_noi, 2), tc['chu_giay_luc_noi'][0] <= luc_noi <= tc['chu_giay_luc_noi'][1], '5,4–5,9')
    dong('tỉ lệ có tiếng', r['ti_le_co_tieng'], r['ti_le_co_tieng'] >= tc['ti_le_co_tieng_min'], '≥0,85')
    p90 = r['lang_p90_s'] or 0
    dong('khoảng lặng p90 (s)', p90, p90 <= tc['lang_p90_max'], '≤0,25')
    lo, hi = tc['lang_kich_tinh']
    xau = [p for p in r['lang_tu_0_4'] if not (lo <= p[1] <= hi)]
    kich_tinh = [p for p in r['lang_tu_0_4'] if lo <= p[1] <= hi]
    dat = not xau and len(kich_tinh) <= tc['so_lang_kich_tinh_max']
    dong('lặng từ 0,4 s', f"{len(r['lang_tu_0_4'])} lần", dat, 'không có, trừ ≤2 chỗ 0,8–1,5 s')
    cd = r['chu_dau_s'] if r['chu_dau_s'] is not None else 99
    dong('chữ đầu bắt đầu (s)', cd, cd <= tc['chu_dau_max'], '≤0,1')
    return ket


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('file')
    ap.add_argument('--chu', type=int, help='số chữ của lời bình')
    ap.add_argument('--loi', help='file lời bình .txt để tự đếm chữ')
    ap.add_argument('--json', action='store_true', help='in số đo thô dạng json')
    a = ap.parse_args()
    so_chu = a.chu or (dem_chu(a.loi) if a.loi else None)
    r = do(a.file)
    if a.json:
        print(json.dumps(r, ensure_ascii=False))
    print(f"{r['file']}: {r['thoi_luong_s']} s" + (f", {so_chu} chữ" if so_chu else ', chưa cho số chữ (--chu hoặc --loi)'))
    ket = cham(r, so_chu)
    for ten, gt, kq, chuan in ket:
        print(f"  {kq:9} {ten}: {gt}  (chuẩn {chuan})")
    if r['lang_tu_0_4']:
        print('  Các chỗ lặng từ 0,4 s (giây bắt đầu, độ dài):', r['lang_tu_0_4'][:12])
    print('KẾT LUẬN:', 'ĐẠT hết' if all(k[2] == 'ĐẠT' for k in ket) else 'CHƯA ĐẠT, sửa các dòng trên')
