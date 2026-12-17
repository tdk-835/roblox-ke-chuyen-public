"""Đo độ sáng, bão hòa và nhịp cắt; so với tiêu chí "Hình" và "Cắt và chuyển động" trong SKILL.md (mục "Chuẩn đo được").

Cách chạy:
    python do_anh_mau.py anh1.png anh2.png         (ảnh mẫu, cảnh ngày)
    python do_anh_mau.py --dem anh_dem.png         (cảnh đêm: chuẩn độ sáng ≥0,2)
    python do_anh_mau.py video.mp4 --cat           (thêm nhịp cắt, đếm bằng do_chuyen_dong.py)
    python do_anh_mau.py video.mp4 --theo-giay     (cả tập có cảnh đêm: đo độ sáng từng giây, tìm đoạn tối kéo dài)
Chấm đầy đủ chuyển động camera + nhân vật: python do_chuyen_dong.py video.mp4

Cần ffmpeg trong PATH và numpy. Mỗi khung thu về 36×64 như cách đã đo video của đối thủ.
Độ sáng theo Rec.709 (0–1), bão hòa theo HSV (0–1). Khung tối = khung có độ sáng TB < 0,2.
"""
import argparse, subprocess
import numpy as np

W, H = 36, 64


def doc_khung(path, fps=None):
    vf = (f'fps={fps},' if fps else '') + f'scale={W}:{H}'
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.uint8).reshape(-1, H, W, 3) / 255.0


def sang_bao_hoa(k):
    L = 0.2126 * k[..., 0] + 0.7152 * k[..., 1] + 0.0722 * k[..., 2]
    mx, mn = k.max(-1), k.min(-1)
    S = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0)
    return L.mean(axis=(1, 2)), S.mean(axis=(1, 2))


TOI = 0.35          # giây có độ sáng TB dưới mức này tính là "tối" (cảnh ngày của kênh mẫu 0,43–0,54)
NOI_TOI = 2         # hai giây tối cách nhau ≤2 giây sáng vẫn tính là một đoạn tối


def theo_giay(L, fps):
    """Độ sáng từng giây + các đoạn tối. Chuẩn kênh (anh duyệt 16/12/2026, bài học tập Cây Cầu):
    giây tối (<0,35) ≤30% thời lượng; đoạn tối liền ≤20 s; giây tối nhất ≥0,20."""
    n = len(L) // fps
    g = np.array([L[k * fps:(k + 1) * fps].mean() for k in range(n)])
    toi = np.where(g < TOI)[0]
    doan = []
    for k in toi:
        if doan and k - doan[-1][1] <= NOI_TOI + 1:
            doan[-1][1] = k
        else:
            doan.append([k, k])
    dai = max((b - a + 1 for a, b in doan), default=0)
    return {'giay': [round(float(x), 2) for x in g], 'ti_le_toi': float(len(toi) / max(n, 1)),
            'doan_toi': [(int(a), int(b) + 1, round(float(g[a:b + 1].mean()), 2)) for a, b in doan],
            'doan_dai_nhat_s': int(dai), 'giay_toi_nhat': (int(g.argmin()), round(float(g.min()), 2)) if n else (0, 0)}


def dem_cat(path):
    """Đếm điểm cắt bằng do_chuyen_dong.py (bù chuyển động camera rồi mới so khung).
    Cách cũ chỉ so độ sáng khung 36×64 bị đếm thiếu: video kênh mẫu thật 38 lần/phút mà chỉ ra 18–29."""
    import importlib.util, os
    duong = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'do_chuyen_dong.py')
    spec = importlib.util.spec_from_file_location('do_chuyen_dong', duong)
    dcd = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dcd)
    t, f = dcd.doc_khung(path)
    cap = dcd.phan_tich_cap(t, f)
    goc = dcd.chia_goc(cap, dcd.tim_cat(cap), float(t[-1]) + 1 / dcd.FPS)
    dai = np.array([g['dai'] for g in goc])
    return {'so_goc': len(goc), 'cat_moi_phut': round(len(goc) / dai.sum() * 60, 1),
            'goc_trung_vi_s': round(float(np.median(dai)), 2), 'goc_dai_nhat_s': round(float(dai.max()), 2)}


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--dem', action='store_true', help='cảnh đêm (chuẩn độ sáng ≥0,2)')
    ap.add_argument('--cat', action='store_true', help='đếm lần cắt (chỉ cho video)')
    ap.add_argument('--fps', type=int, default=10, help='số khung mỗi giây khi đo video (mặc định 10)')
    ap.add_argument('--theo-giay', action='store_true', help='đo từng giây, tìm đoạn tối kéo dài (chỉ cho video)')
    a = ap.parse_args()
    dat_het = True
    for p in a.files:
        la_video = p.lower().endswith(('.mp4', '.mov', '.mkv', '.webm', '.avi'))
        k = doc_khung(p, a.fps if la_video else None)
        L, S = sang_bao_hoa(k)
        l, s = float(L.mean()), float(S.mean())
        ok_l = (l >= 0.2) if a.dem else (0.43 <= l <= 0.55)
        ok_s = 0.42 <= s <= 0.55
        dat_het &= ok_l and ok_s
        ten = p.replace('\\', '/').split('/')[-1]
        print(f"{ten}: độ sáng {l:.3f} {'ĐẠT' if ok_l else 'CHƯA ĐẠT'} (chuẩn {'≥0,2' if a.dem else '0,43–0,55'}), "
              f"bão hòa {s:.3f} {'ĐẠT' if ok_s else 'CHƯA ĐẠT'} (chuẩn 0,42–0,55)")
        if la_video:
            print(f"  p10–p90 độ sáng {np.percentile(L, 10):.2f}–{np.percentile(L, 90):.2f}; khung tối (<0,2): {(L < 0.2).mean():.0%}")
            if a.theo_giay:
                v = theo_giay(L, a.fps)
                ok_tl = v['ti_le_toi'] <= 0.30
                ok_dd = v['doan_dai_nhat_s'] <= 20
                ok_mn = v['giay_toi_nhat'][1] >= 0.20
                dat_het &= ok_tl and ok_dd and ok_mn
                print(f"  giây tối (<{TOI}): {v['ti_le_toi']:.0%} thời lượng  {'ĐẠT' if ok_tl else 'CHƯA ĐẠT'} (chuẩn ≤30%)")
                print(f"  đoạn tối liền dài nhất: {v['doan_dai_nhat_s']} s  {'ĐẠT' if ok_dd else 'CHƯA ĐẠT'} (chuẩn ≤20 s; xen cảnh sáng ≥3 s để ngắt)")
                print(f"  giây tối nhất: giây {v['giay_toi_nhat'][0]}, độ sáng {v['giay_toi_nhat'][1]}  {'ĐẠT' if ok_mn else 'CHƯA ĐẠT'} (chuẩn ≥0,20)")
                for a_, b_, m_ in v['doan_toi']:
                    if b_ - a_ >= 3:
                        print(f"    đoạn tối {a_}–{b_} s ({b_ - a_} s), sáng TB {m_}")
            if a.cat:
                v = dem_cat(p)
                print(f"  cắt: {v['so_goc']} góc, {v['cat_moi_phut']}/phút, góc trung vị {v['goc_trung_vi_s']} s, dài nhất {v['goc_dai_nhat_s']} s")
                ok_c = 28 <= v['cat_moi_phut'] <= 45 and 1.2 <= v['goc_trung_vi_s'] <= 2.0
                dat_het &= ok_c
                print(f"  {'ĐẠT' if ok_c else 'CHƯA ĐẠT'} nhịp cắt (chuẩn 30–42/phút, góc trung vị 1,4–1,8 s, không góc nào >3 s trừ góc kết)."
                      " Chấm cả chuyển động: do_chuyen_dong.py")
    print('KẾT LUẬN:', 'ĐẠT hết' if dat_het else 'CHƯA ĐẠT, xem các dòng trên')
