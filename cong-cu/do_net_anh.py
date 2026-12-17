# -*- coding: utf-8 -*-
"""Đo độ sáng, bão hòa, độ nét của ảnh tĩnh (ảnh kênh, ảnh mẫu, thumbnail); thu nhỏ + làm sắc ảnh render to.

Bài học ảnh kênh Kay Kẹt Kứng (16/12/2026): anh chê lần lượt "màu tối quá", "mờ quá", "nét hơn đi".
Chuẩn đã duyệt (ảnh đại diện 800×800 và ảnh bìa 2048×1152, ban ngày):
    độ sáng 0,55–0,62 · bão hòa 0,45–0,52 · độ nét ≥ 33 (bản anh duyệt: 39 ảnh đại diện, 35 ảnh bìa)
Bản bị chê đo được: "tối" sáng 0,52; "mờ" nét 12–16 (có sương + xóa phông f/1.8); "nét hơn đi" nét 18–21.
Ảnh kênh cũ bộ A (Kay da cam, áo rêu) đo ra nét 8.
Độ nét = độ lệch chuẩn của Laplacian trên ảnh xám ở đúng cỡ xuất (cỡ khác thì số khác, chỉ so cùng cỡ).

Cách chạy:
    python do_net_anh.py anh-dai-dien.png anh-bia.png            đo và chấm theo chuẩn
    python do_net_anh.py render_3600.png --thu-nho 800x800 --sac 110 --ra anh-dai-dien.png
        thu nhỏ LANCZOS rồi làm sắc UnsharpMask(radius 1.0, percent 110, threshold 2), sau đó đo bản ra.
        Vẽ chữ lên ảnh SAU bước này để chữ không bị viền sắc.
    python do_net_anh.py --tu-thu                                 tự kiểm tra công cụ
Cần Pillow và numpy.
"""
import argparse, sys
import numpy as np
from PIL import Image, ImageFilter

CHUAN = dict(sang=(0.55, 0.62), bao=(0.45, 0.52), net=33.0)


def do(im):
    im = im.convert("RGB")
    a = np.asarray(im.resize((400, max(1, round(400 * im.height / im.width))), Image.LANCZOS)).astype(float) / 255
    L = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
    mx, mn = a.max(-1), a.min(-1)
    bao = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0).mean()
    g = np.asarray(im.convert("L")).astype(float)
    lap = 4 * g[1:-1, 1:-1] - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return dict(sang=float(L.mean()), bao=float(bao), net=float(lap.std()), chay=float((L > 0.97).mean()))


def cham(d):
    loi = []
    if d["sang"] < CHUAN["sang"][0]: loi.append("TỐI (anh từng chê 'màu tối quá')")
    if d["sang"] > CHUAN["sang"][1]: loi.append("sáng quá, dễ bạc màu")
    if d["bao"] < CHUAN["bao"][0]: loi.append("nhạt/bạc như có sương")
    if d["bao"] > CHUAN["bao"][1] + 0.08: loi.append("màu gắt")
    if d["net"] < CHUAN["net"]: loi.append("MỜ (anh từng chê 'mờ quá', 'nét hơn đi')")
    if d["chay"] > 0.02: loi.append("cháy sáng >2%")
    return loi


def thu_nho_sac(im, cỡ, sac):
    out = im.convert("RGB").resize(cỡ, Image.LANCZOS)
    return out.filter(ImageFilter.UnsharpMask(radius=1.0, percent=int(sac), threshold=2)) if sac > 0 else out


def bao_cao(ten, d):
    loi = cham(d)
    print(f"{ten}: sáng {d['sang']:.2f}  bão hòa {d['bao']:.2f}  nét {d['net']:.0f}  cháy {d['chay']:.3f}  ->",
          "ĐẠT" if not loi else "CHƯA ĐẠT: " + "; ".join(loi))
    return not loi


def tu_thu():
    rng = np.random.default_rng(1)
    base = (rng.random((360, 360, 3)) * 0.5 + 0.35)
    base[::12] = 0.05; base[:, ::12] = 0.05                      # lưới cạnh sắc
    to = Image.fromarray((np.kron(base, np.ones((3, 3, 1))) * 255).astype(np.uint8))
    mo = to.filter(ImageFilter.GaussianBlur(6))
    d_net = do(thu_nho_sac(to, (360, 360), 110)); d_mo = do(thu_nho_sac(mo, (360, 360), 0))
    toi = do(Image.fromarray((base * 0.4 * 255).astype(np.uint8)))
    ok = d_net["net"] > 2 * d_mo["net"] and any("MỜ" in x for x in cham(d_mo)) and any("TỐI" in x for x in cham(toi))
    print("@@TU_THU", "OK" if ok else "LỖI", round(d_net["net"]), round(d_mo["net"]), round(toi["sang"], 2))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("anh", nargs="*")
    ap.add_argument("--thu-nho", help="RxC, ví dụ 800x800 hoặc 2048x1152")
    ap.add_argument("--sac", type=float, default=110)
    ap.add_argument("--ra", help="file ra khi thu nhỏ")
    ap.add_argument("--tu-thu", action="store_true")
    a = ap.parse_args()
    if a.tu_thu: sys.exit(0 if tu_thu() else 1)
    if a.thu_nho:
        w, h = (int(x) for x in a.thu_nho.lower().split("x"))
        out = thu_nho_sac(Image.open(a.anh[0]), (w, h), a.sac)
        out.save(a.ra); bao_cao(a.ra, do(out)); return
    tat_ca = [bao_cao(p, do(Image.open(p))) for p in a.anh]
    sys.exit(0 if all(tat_ca) else 1)


if __name__ == "__main__":
    main()
