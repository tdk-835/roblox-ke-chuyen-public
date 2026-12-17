# -*- coding: utf-8 -*-
"""Đo chuyển động của một video dọc 9:16: camera chạy thế nào, trong khung có gì nhúc nhích.

Cách chạy:
    python do_chuyen_dong.py video.mp4            # in bảng từng góc máy + tổng kết
    python do_chuyen_dong.py video.mp4 --json     # in số thô (JSON)

Chuẩn đạt: SKILL.md mục "Chuyển động camera và nhân vật" và hàng "Cắt và chuyển động" trong
bảng tiêu chí. Cần đủ 8/8 mục ĐẠT trước khi gửi anh (anh chốt 17/12/2026, trước là 7/8). Cần ffmpeg trong PATH và numpy.

Cách đo (giống hệt bản JS đã dùng để đo video của kênh mẫu trên trình duyệt):
- Lấy 10 khung/giây, thu về ảnh xám 72x128, làm mờ nhẹ.
- Bỏ dải phụ đề (56-80% chiều cao) và mép 4 px, vì chữ đốt sẵn không đi theo camera.
- Mỗi cặp khung liền nhau: ước lượng chuyển động camera theo mô hình
  dịch ngang/dọc + phóng to/thu nhỏ + xoay (Lucas-Kanade 3 tầng, trọng số Huber).
- Phần còn lệch sau khi bù camera = vật trong khung tự chuyển động (nhân vật đi, tay vung,
  đám đông, lửa) cộng thị sai khi camera bay. "Vùng động" = tỉ lệ điểm ảnh lệch > 15/255.
- Điểm cắt: đỉnh của độ lệch sau bù, vượt max(0,04; 3 x trung vị nền ±1 s), cách nhau ≥ 0,3 s.
"""
import argparse
import json
import subprocess
import sys

import numpy as np

W, H = 72, 128
FPS = 10
DAI_PHU_DE = (0.56, 0.80)
LE = 4
NGUONG_DONG = 15.0
HUBER = 8.0


def doc_khung(path, fps=FPS):
    cmd = ['ffmpeg', '-v', 'error', '-i', path, '-vf',
           f'fps={fps},scale={W}:{H}:flags=area,format=gray', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    n = len(raw) // (W * H)
    f = np.frombuffer(raw, np.uint8)[:n * W * H].reshape(n, H, W).astype(np.float32)
    return np.arange(n) / fps, f


def lam_mo(a):
    a = np.pad(a, 1, mode='edge')
    a = 0.25 * a[:-2] + 0.5 * a[1:-1] + 0.25 * a[2:]
    return 0.25 * a[:, :-2] + 0.5 * a[:, 1:-1] + 0.25 * a[:, 2:]


def thu_nho(a):
    return 0.25 * (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2])


def mat_na():
    m = np.ones((H, W), bool)
    m[:LE], m[-LE:], m[:, :LE], m[:, -LE:] = False, False, False, False
    m[int(DAI_PHU_DE[0] * H):int(DAI_PHU_DE[1] * H)] = False
    ms = [m]
    for _ in range(2):
        a = ms[-1]
        ms.append(a[0::2, 0::2] & a[1::2, 0::2] & a[0::2, 1::2] & a[1::2, 1::2])
    return ms


def lay_mau(img, x, y):
    h, w = img.shape
    x0 = np.floor(x).astype(np.int64)
    y0 = np.floor(y).astype(np.int64)
    fx, fy = x - x0, y - y0
    ok = (x0 >= 0) & (y0 >= 0) & (x0 < w - 1) & (y0 < h - 1)
    x0 = np.clip(x0, 0, w - 2)
    y0 = np.clip(y0, 0, h - 2)
    v = (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy)
         + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)
    return v, ok


def uoc_luong(A, B, mats, p0):
    """Trả về p = [tx, ty (px ở 72x128), s (phóng, 0 = đứng), r (rad)] sao cho B(warp(x)) ≈ A(x)."""
    pa, pb = [A], [B]
    for _ in range(2):
        pa.append(thu_nho(pa[-1]))
        pb.append(thu_nho(pb[-1]))
    p = np.array(p0, np.float64)
    for lv, n_lap in ((2, 10), (1, 7), (0, 5)):
        a_img, b_img, m = pa[lv], pb[lv], mats[lv]
        h, w = a_img.shape
        ys, xs = np.nonzero(m)
        xc = xs - (w - 1) / 2.0
        yc = ys - (h - 1) / 2.0
        a = a_img[ys, xs]
        gyB, gxB = np.gradient(b_img)
        sc = 2.0 ** lv
        for _ in range(n_lap):
            xw = xs + p[0] / sc + p[2] * xc - p[3] * yc
            yw = ys + p[1] / sc + p[2] * yc + p[3] * xc
            b, ok = lay_mau(b_img, xw, yw)
            gx, _ = lay_mau(gxB, xw, yw)
            gy, _ = lay_mau(gyB, xw, yw)
            e = b - a
            ae = np.abs(e)
            wg = np.where(ae < HUBER, 1.0, HUBER / np.maximum(ae, 1e-6)) * ok
            J = np.stack([gx, gy, gx * xc + gy * yc, -gx * yc + gy * xc], 1)
            Hm = (J * wg[:, None]).T @ J
            Hm += np.diag(np.diag(Hm) * 1e-3 + 1e-6)
            dp = -np.linalg.solve(Hm, J.T @ (wg * e))
            p += np.array([dp[0] * sc, dp[1] * sc, dp[2], dp[3]])
            if abs(dp[0]) < 0.01 and abs(dp[1]) < 0.01 and abs(dp[2]) < 1e-4 and abs(dp[3]) < 1e-4:
                break
    # độ lệch sau bù, ở tầng 0
    m = mats[0]
    ys, xs = np.nonzero(m)
    xc = xs - (W - 1) / 2.0
    yc = ys - (H - 1) / 2.0
    b, ok = lay_mau(B, xs + p[0] + p[2] * xc - p[3] * yc, ys + p[1] + p[2] * yc + p[3] * xc)
    e = np.abs(b - A[ys, xs])[ok]
    con_lech = float(e.mean()) if e.size else 255.0
    vung = float((e > NGUONG_DONG).mean()) if e.size else 1.0
    return p, con_lech, vung


def phan_tich_cap(t, frames):
    mats = mat_na()
    fr = [lam_mo(f) for f in frames]
    m0 = mats[0]
    out = []
    p_truoc = np.zeros(4)
    for i in range(len(fr) - 1):
        A, B = fr[i], fr[i + 1]
        D = float(np.abs(B - A)[m0].mean())
        p, R, vung = uoc_luong(A, B, mats, p_truoc)
        if R > 12:  # có thể là điểm cắt: thử lại từ 0
            p2, R2, v2 = uoc_luong(A, B, mats, np.zeros(4))
            if R2 < R:
                p, R, vung = p2, R2, v2
        p_truoc = p if R < 12 else np.zeros(4)
        out.append(dict(t=float(t[i]), dt=float(t[i + 1] - t[i]), D=D, R=R, vung=vung,
                        tx=float(p[0]), ty=float(p[1]), s=float(p[2]), r=float(p[3])))
    return out


def tim_cat(cap, k=3.0, nguong=0.04, cach=0.3):
    R = np.array([c['R'] for c in cap]) / 255.0
    t = np.array([c['t'] for c in cap])
    cat = []
    for i in range(len(R)):
        lo, hi = max(0, i - 1), min(len(R), i + 2)
        if R[i] < R[lo:hi].max():
            continue
        nen = np.concatenate([R[(t >= t[i] - 1) & (t < t[i] - 0.15)], R[(t > t[i] + 0.15) & (t <= t[i] + 1)]])
        med = np.median(nen) if nen.size else 0
        if R[i] > max(nguong, k * med) and (not cat or t[i] - t[cat[-1]] >= cach):
            cat.append(i)
    return cat


def chia_goc(cap, cat, t_het):
    ranh = [-1] + cat + [len(cap)]
    goc = []
    for a, b in zip(ranh[:-1], ranh[1:]):
        trong = cap[a + 1:b]  # các cặp nằm trọn trong góc
        t0 = cap[a + 1]['t'] if a + 1 < len(cap) else t_het
        t1 = cap[b]['t'] + cap[b]['dt'] if b < len(cap) else t_het
        if not trong or t1 - t0 < 0.25:
            continue
        T = sum(c['dt'] for c in trong)
        tx = sum(c['tx'] for c in trong) / W * 100 / T
        ty = sum(c['ty'] for c in trong) / W * 100 / T
        zoom = (np.prod([1 + c['s'] for c in trong]) - 1) * 100 / T
        xoay = np.degrees(sum(c['r'] for c in trong)) / T
        toc = np.median([np.hypot(c['tx'], c['ty']) / W * 100 / c['dt'] for c in trong])
        toc_zoom = np.median([abs(c['s']) * 100 / c['dt'] for c in trong])
        vung = np.median([c['vung'] for c in trong]) * 100
        goc.append(dict(t0=round(t0, 2), dai=round(t1 - t0, 2), ngang=round(tx, 1), doc=round(ty, 1),
                        phong=round(zoom, 1), xoay=round(xoay, 1), toc_dich=round(float(toc), 1),
                        toc_phong=round(float(toc_zoom), 1), vung_dong=round(float(vung), 1),
                        kieu=phan_loai(tx, ty, zoom, xoay, toc, toc_zoom)))
    return goc


def phan_loai(tx, ty, zoom, xoay, toc, toc_zoom):
    """Tên kiểu máy theo hướng HÌNH trôi (tx > 0: cảnh trôi sang phải = máy lia/trượt sang trái)."""
    canh = []
    if abs(zoom) >= 2:
        canh.append(('đẩy vào' if zoom > 0 else 'kéo ra', abs(zoom) / 2))
    if abs(tx) >= 2:
        canh.append(('lia/trượt ngang', abs(tx)))
    if abs(ty) >= 2:
        canh.append(('ngửa/cúi/nâng', abs(ty)))
    if abs(xoay) >= 3:
        canh.append(('xoay khung', abs(xoay) / 3))
    if not canh:
        return 'rung/trôi' if (toc >= 3 or toc_zoom >= 3) else 'đứng'
    canh.sort(key=lambda x: -x[1])
    return ' + '.join(c[0] for c in canh[:2])


def tong_ket(goc, cap):
    dai = np.array([g['dai'] for g in goc])
    T = dai.sum()
    def ti_le(dk):
        return round(float(dai[[dk(g) for g in goc]].sum() / T * 100), 0)
    dung = lambda g: g['kieu'] == 'đứng'
    kieu = {}
    for g in goc:
        k = g['kieu'].split(' + ')[0]
        kieu[k] = kieu.get(k, 0) + g['dai']
    D = np.array([c['D'] for c in cap])
    return dict(
        so_goc=len(goc), goc_trung_vi_s=round(float(np.median(dai)), 2),
        cat_moi_phut=round(len(goc) / T * 60, 1),
        ti_le_thoi_gian_may_chay_pct=100 - ti_le(dung),
        ti_le_thoi_gian_may_dung_pct=ti_le(dung),
        kieu_may_theo_thoi_gian_pct={k: round(v / T * 100) for k, v in sorted(kieu.items(), key=lambda x: -x[1])},
        toc_dich_trung_vi_pct_rong_moi_s=round(float(np.median([g['toc_dich'] for g in goc])), 1),
        toc_phong_trung_vi_pct_moi_s=round(float(np.median([g['toc_phong'] for g in goc])), 1),
        phong_tuyet_doi_trung_vi_pct_moi_s=round(float(np.median([abs(g['phong']) for g in goc])), 1),
        vung_dong_trung_vi_pct=round(float(np.median([g['vung_dong'] for g in goc])), 1),
        ti_le_thoi_gian_vung_dong_ge5_pct=ti_le(lambda g: g['vung_dong'] >= 5),
        ti_le_thoi_gian_vung_dong_ge15_pct=ti_le(lambda g: g['vung_dong'] >= 15),
        D_trung_vi=round(float(np.median(D)), 1),
    )


# Chuẩn rút từ 6 video kênh mẫu (đo 16/12/2026, tổng 584 góc, 923 giây). Cột: tên, cách tính, ngưỡng, số của kênh mẫu.
def chuan_ro(goc):
    dai = np.array([g['dai'] for g in goc])
    T = dai.sum()
    def tl(dk):
        return float(dai[[dk(g) for g in goc]].sum() / T * 100)
    return [
        ('Nhịp cắt (lần/phút)', len(goc) / T * 60, lambda v: 28 <= v <= 45, '30-42 (gộp 38)'),
        ('Góc dài trung vị (s)', float(np.median(dai)), lambda v: 1.2 <= v <= 2.0, '1,4-1,8'),
        ('Thời gian máy chạy (%)', 100 - tl(lambda g: g['kieu'] == 'đứng'), lambda v: v >= 90, '95-99'),
        ('Phóng/đẩy trung vị mỗi góc (%/s)', float(np.median([abs(g['phong']) for g in goc])), lambda v: v >= 7, '9-13 (gộp 10,4)'),
        ('Dịch khung trung vị mỗi góc (% rộng/s)', float(np.median([np.hypot(g['ngang'], g['doc']) for g in goc])), lambda v: v >= 4, '4-10 (gộp 6,5)'),
        ('Góc có ≥2 kiểu máy cùng lúc (% thời gian)', tl(lambda g: ' + ' in g['kieu']), lambda v: v >= 60, '62-81 (gộp 74)'),
        ('Vùng tự chuyển động trung vị (%)', float(np.median([g['vung_dong'] for g in goc])), lambda v: v >= 3, '2-6,6 (gộp 4,4)'),
        ('Thời gian có vùng động ≥5% (%)', tl(lambda g: g['vung_dong'] >= 5), lambda v: v >= 30, '28-57 (gộp 43)'),
    ]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('video')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    t, f = doc_khung(a.video)
    cap = phan_tich_cap(t, f)
    cat = tim_cat(cap)
    goc = chia_goc(cap, cat, float(t[-1]) + 1 / FPS)
    tk = tong_ket(goc, cap)
    if a.json:
        print(json.dumps(dict(tong_ket=tk, goc=goc,
                              so_ro=[(n, round(v, 1), bool(ok(v)), ro) for n, v, ok, ro in chuan_ro(goc)]),
                         ensure_ascii=False, indent=1, default=float))
        return
    print(f'{"giây":>6} {"dài":>5} {"ngang":>6} {"dọc":>6} {"phóng":>6} {"xoay":>5} {"tốc":>5} {"động%":>6}  kiểu')
    for g in goc:
        print(f'{g["t0"]:6.1f} {g["dai"]:5.1f} {g["ngang"]:6.1f} {g["doc"]:6.1f} {g["phong"]:6.1f} '
              f'{g["xoay"]:5.1f} {g["toc_dich"]:5.1f} {g["vung_dong"]:6.1f}  {g["kieu"]}')
    print('\nĐơn vị: ngang/dọc/tốc = % bề rộng khung mỗi giây; phóng = % mỗi giây; xoay = độ/giây; động% = vùng tự chuyển động.')
    for k, v in tk.items():
        print(f'{k}: {v}')
    print('\nSo với kênh mẫu (6 video top/mới):')
    dat = 0
    ds = chuan_ro(goc)
    for n, v, ok, ro in ds:
        dat += bool(ok(v))
        print(f'  {"ĐẠT     " if ok(v) else "CHƯA ĐẠT"}  {n}: {v:.1f}   (Kênh mẫu: {ro})')
    print(f'  => {dat}/{len(ds)} mục đạt: ' + ('ĐẠT CHUẨN' if dat == len(ds) else f'CHƯA ĐẠT CHUẨN (cần {len(ds)}/{len(ds)}), không gửi anh'))
    return dat == len(ds)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.exit(0 if main() in (True, None) else 1)
