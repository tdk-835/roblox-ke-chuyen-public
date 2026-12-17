"""Tạo thư mục tập mới từ bộ máy mẫu mau-tap-2 (bước đầu của HUONG-DAN-LAM-TAP.md).

  python cong-cu/tao_tap_moi.py <thư mục tập mới> --so 3                 chép code, đổi tên tap2 -> tap3, ban6 -> ban1
  python cong-cu/tao_tap_moi.py <thư mục tập mới> --so 3 --giu-du-lieu   chép thêm kịch bản, mốc giọng, phụ đề của tập 2
                                                                          (để chạy thử ngay; thay bằng dữ liệu tập mới sau)
  python cong-cu/tao_tap_moi.py --tu-thu                                 chạy thử

Không chép: ảnh, khung render, file .blend, âm thanh .wav/.mp3 (sinh lại được hoặc thuộc tập 2).
Sau khi tạo: viết lại nơi quay (canh_tapN.py), vai phụ (nhan_vat_tapN.py), góc máy (goc_tapN_*.py) theo truyện mới;
Kay, thị trấn chung, bộ mặt, bộ máy góc giữ nguyên. Đọc HUONG-DAN-BO-MAY.md trước khi sửa.
"""
import os, re, sys, shutil, tempfile

SKILL = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
MAU = os.path.join(SKILL, "mau-tap-2")
DU_LIEU = {"kich-ban.md", "loi-binh.txt", "nhan-vat.md", "y-tuong.md"}
BO = re.compile(r"(\.wav|\.mp3|\.png|\.jpg|\.blend1?|\.mp4)$|__pycache__|[\\/](khung\d+|anh[^\\/]*|_ghep\d+|_tmp|sfx-mau|tex)[\\/]")


def doi(s, so):
    return s.replace("tap2", f"tap{so}").replace("Tap2", f"Tap{so}").replace("ban6", "ban1")


def tao(dich, so, giu=False):
    dich = os.path.abspath(dich)
    if os.path.exists(dich) and os.listdir(dich):
        sys.exit(f"{dich} đã có file, chọn thư mục trống")
    n = 0
    for goc, _, fs in os.walk(MAU):
        for f in fs:
            src = os.path.join(goc, f)
            rel = os.path.relpath(src, MAU)
            if BO.search(os.sep + rel): continue
            la_du_lieu = rel in DU_LIEU or rel.endswith(".json")
            if la_du_lieu and not giu: continue
            dst = os.path.join(dich, doi(rel, so))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if f.endswith((".py", ".md", ".txt", ".json")):
                s = open(src, encoding="utf-8", newline="").read()
                if f.endswith(".py") or f.endswith(".json"): s = doi(s, so)
                open(dst, "w", encoding="utf-8", newline="").write(s)
            else:
                shutil.copy2(src, dst)
            n += 1
    if not giu:
        open(os.path.join(dich, "loi-binh.txt"), "w", encoding="utf-8").write("Ở [nơi của tập] này, [luật có con số].\n")
        for d in ("am-thanh", "render/quay"): os.makedirs(os.path.join(dich, d), exist_ok=True)
    print(f"tạo {dich}: {n} file, tập {so}{' (giữ dữ liệu tập 2 để chạy thử)' if giu else ''}")
    return dich


def _tu_thu():
    with tempfile.TemporaryDirectory() as t:
        d = tao(os.path.join(t, "tap-9"), 9, giu=True)
        fs = [os.path.relpath(os.path.join(g, f), d) for g, _, ff in os.walk(d) for f in ff]
        assert any(f.endswith("dong_co_tap9.py") for f in fs) and not any("tap2" in f for f in fs), fs
        s = open(os.path.join(d, "blender", "quay_tap9.py"), encoding="utf-8").read()
        assert "dong_co_tap9" in s and "tap2" not in s
        assert os.path.exists(os.path.join(d, "am-thanh", "moc-giong-ban1.json"))
        d2 = tao(os.path.join(t, "tap-8"), 8)
        assert not os.path.exists(os.path.join(d2, "am-thanh", "moc-giong-ban1.json"))
    print("TU_THU OK")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--tu-thu" in a: _tu_thu()
    elif a and "--so" in a: tao(a[0], int(a[a.index("--so") + 1]), "--giu-du-lieu" in a)
    else: print(__doc__)
