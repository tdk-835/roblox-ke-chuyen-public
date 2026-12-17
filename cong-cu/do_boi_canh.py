# -*- coding: utf-8 -*-
"""Đo bối cảnh của video dọc 9:16 (hoặc ảnh): sáng, màu, chi tiết, mảng trống, trời, vùng tối.

Cách chạy:
    python do_boi_canh.py video.mp4 [video2.mp4 ...]     (lấy 1 khung mỗi giây)
    python do_boi_canh.py anh.png                        (ảnh mẫu)

Giống hệt cách đo 5 video kênh mẫu trên trình duyệt ngày 16/12/2026 (khung thu về 180x320, bỏ dải phụ đề 56-80%):
- sang: độ sáng TB Rec.709 (0-1)
- bao_hoa: bão hòa TB HSV (0-1)
- mau_ruc: colorfulness Hasler-Süsstrunk (0-255); kênh mẫu trung vị 46-92
- tuong_phan: độ lệch chuẩn độ sáng (0-1)
- chi_tiet: tỉ lệ điểm ảnh có cạnh (gradient > 20/255); kênh mẫu trung vị 0,21-0,28
- mang_trong: tỉ lệ ô 10x10 gần như trơn (lệch chuẩn < 2,5/255); kênh mẫu trung vị 0,14-0,28
- troi_xanh: tỉ lệ điểm ảnh xanh lam sáng (trời; tuyết/băng cũng bị tính)
- toi: tỉ lệ điểm ảnh tối (< 0,2), tính cả dải phụ đề
In p10 / trung vị / p90 và so với khoảng của kênh mẫu.
Chuẩn đạt của skill (mục "Bối cảnh kiểu game Roblox"): tương phản ≥0,20, chi tiết ≥0,21; sáng và bão hòa xem do_anh_mau.py.
"""
import subprocess
import sys

import numpy as np

W, H = 180, 320
B0, B1 = int(0.56 * H), int(0.80 * H)
TEN = ['sang', 'bao_hoa', 'mau_ruc', 'tuong_phan', 'chi_tiet', 'mang_trong', 'troi_xanh', 'toi']
# Khoảng trung vị của 5 video kênh mẫu (Bùn, Từ điển, Quả bóng, Lời nói, Mỗi bước), đo 16/12/2026 trên trình duyệt,
# đã quy về cách đo của script này: đo cùng một file (thu-10-goc-muot.mp4) thì trình duyệt ra bão hòa +0,02,
# màu rực +7, chi tiết +0,01 so với ffmpeg; các số khác lệch ≤0,01. Video kênh mẫu qua nén YouTube nên chi tiết thật còn cao hơn.
RO = {'sang': (0.35, 0.51), 'bao_hoa': (0.39, 0.48), 'mau_ruc': (46, 92), 'tuong_phan': (0.20, 0.24),
      'chi_tiet': (0.21, 0.28), 'mang_trong': (0.14, 0.28), 'troi_xanh': (0.02, 0.57), 'toi': (0.09, 0.30)}


def doc(path):
    anh = path.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))
    vf = ('' if anh else 'fps=1,') + f'scale={W}:{H}:flags=area'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3).astype(np.float64)


def do_khung(k):
    r, g, b = k[..., 0], k[..., 1], k[..., 2]
    L = 0.2126 * r + 0.7152 * g + 0.0722 * b
    toi = (L < 51).mean()
    troi = ((b > r + 15) & (b >= g) & (L > 115)).mean()
    m = np.ones((H, W), bool)
    m[B0:B1] = False
    mx, mn = k.max(-1), k.min(-1)
    S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    rg, yb = r - g, 0.5 * (r + g) - b
    C = np.hypot(rg[m].std(), yb[m].std()) + 0.3 * np.hypot(rg[m].mean(), yb[m].mean())
    gx = L[1:-1, 2:] - L[1:-1, :-2]
    gy = L[2:, 1:-1] - L[:-2, 1:-1]
    hang = np.arange(1, H - 1)
    giu = ~((hang >= B0 - 1) & (hang < B1 + 1))
    canh = ((gx * gx + gy * gy) > 400)[giu].mean()
    o = L[:H // 10 * 10, :W // 10 * 10].reshape(H // 10, 10, W // 10, 10).std(axis=(1, 3))
    y0 = np.arange(H // 10) * 10
    giu_o = ~((y0 + 10 > B0) & (y0 < B1))
    phang = (o[giu_o] < 2.5).mean()
    return [L[m].mean() / 255, S[m].mean(), C, L[m].std() / 255, canh, phang, troi, toi]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    for p in sys.argv[1:]:
        F = np.array([do_khung(k) for k in doc(p)])
        print(f'{p.replace(chr(92), "/").split("/")[-1]}: {len(F)} khung')
        for j, t in enumerate(TEN):
            a = F[:, j]
            lo, hi = RO[t]
            v = np.median(a)
            dg = 'trong khoảng kênh mẫu' if lo <= v <= hi else ('thấp hơn kênh mẫu' if v < lo else 'cao hơn kênh mẫu')
            print(f'  {t:11s} p10 {np.percentile(a, 10):7.3f}  trung vị {v:7.3f}  p90 {np.percentile(a, 90):7.3f}   (Kênh mẫu {lo}-{hi}: {dg})')


if __name__ == '__main__':
    main()
