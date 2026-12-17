"""Ảnh TRƯỚC/SAU gửi anh duyệt khi sửa nhiều góc máy (bài học tập 2, 17/12/2026).

Mỗi cột một góc: hàng trên là ảnh cũ (bản đã đăng), hàng dưới là ảnh mới. Tập 2 sửa 36 góc theo luật
"Người trong khung" và gửi anh một tấm này trước khi render lại 1080.

  python anh_truoc_sau.py <thu_muc_anh_cu> <thu_muc_anh_moi> <ra.jpg> 01a,05b,07a,...  [--cot 9]

Ảnh mỗi góc là <thư mục>/<mã góc>.png (ví dụ ảnh mẫu 540×960 từ chế độ --anh). Trước khi render ảnh mới,
chép thư mục ảnh cũ ra chỗ khác (ví dụ render/quay/anh -> render/quay/anh_truoc) để còn bản so.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont


def _font(co, dam=False):
    for p in (("C:/Windows/Fonts/arialbd.ttf" if dam else "C:/Windows/Fonts/arial.ttf"),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if dam else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, co)
    return ImageFont.load_default()


def ghep(cu, moi, ra, ids, cot=9, W=150, H=267):
    NH = 26
    f, fs = _font(18, True), _font(15)
    cot = min(cot, len(ids))
    hang = (len(ids) + cot - 1) // cot
    out = Image.new("RGB", (W * cot + 46, (NH + 2 * H + 10) * hang), "white")
    d = ImageDraw.Draw(out)
    thieu = []
    for i, g in enumerate(ids):
        x = 46 + (i % cot) * W
        y = (i // cot) * (NH + 2 * H + 10)
        d.text((x + 5, y + 3), g, font=f, fill="black")
        for k, thu in enumerate((cu, moi)):
            p = os.path.join(thu, f"{g}.png")
            if not os.path.exists(p):
                thieu.append(p); continue
            im = Image.open(p).convert("RGB").resize((W - 4, H - 4), Image.LANCZOS)
            out.paste(im, (x + 2, y + NH + k * H + 2))
    for r in range(hang):
        y = r * (NH + 2 * H + 10) + NH
        d.text((4, y + H // 2 - 8), "cũ", font=fs, fill=(150, 0, 0))
        d.text((4, y + H + H // 2 - 8), "mới", font=fs, fill=(0, 110, 0))
    out.save(ra, quality=86)
    print(ra, out.size, f"{len(ids)} góc")
    for p in thieu:
        print("THIẾU ẢNH:", p)
    return not thieu


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 4:
        print(__doc__); sys.exit(1)
    c = int(a[a.index("--cot") + 1]) if "--cot" in a else 9
    sys.exit(0 if ghep(a[0], a[1], a[2], [s for s in a[3].split(",") if s], c) else 1)
