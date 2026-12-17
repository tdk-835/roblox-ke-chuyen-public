"""Soát cuối trước MỌI lần gửi anh xem và trước khi render 1080 (anh chốt 17/12/2026:
"a muốn bản e gửi a ko đc có lỗi").

Tập 5 qua hết các công cụ đo mà anh vẫn bắt lỗi: người, vật lơ lửng; chân lún như cụt chân; thân tách
khỏi chân; đầu nghiêng lộ khe cổ; người đứng trên mặt nước; gửi khi chuyển động mới 6/8 (chuẩn nay là 8/8). Công cụ đo chỉ bắt
được lỗi đã có công cụ, nên bước này buộc xem TỪNG GÓC ở cỡ điện thoại theo danh sách MỌI lỗi anh từng bắt
(SKILL.md mục "Soát cuối trước khi gửi anh"), ghi kết quả vào bảng, và chặn gửi khi bảng còn ô trống hay lỗi.

Ba bước:
  1) Ảnh soát cỡ điện thoại, 3 khung mỗi góc (15/50/85%), mỗi trang 6 góc:
       python soat_cuoi.py anh <video.mp4 | thư mục khung> --lich render/quay/lich.json --ra soat/
     - video: bản xem 360p/720p đã ghép (hoặc bản 1080);
     - thư mục khung: render/quay/khung360 (mỗi góc một thư mục <góc>/<khung>.png);
       thư mục ảnh mẫu --anh (<góc>.png) chỉ có khung giữa: được xem nháp, chưa đủ để gửi anh;
     - ra soat/trang-01.jpg ... (anh xem được trên điện thoại).
  2) Bảng soát (mỗi góc một dòng, mỗi lỗi một cột) + phần cả video:
       python soat_cuoi.py bang --lich render/quay/lich.json --ra soat/bang-soat.md
     Mở ảnh soát, điền từng ô: "ok" | "x <lỗi gì>" | "cn <lý do chấp nhận>" (chỉ cho cố ý: nhảy, chạm tay...).
     Dán kết quả công cụ đo (số) vào phần "Cả video". Chạy lại lệnh bang không xóa ô đã điền.
  3) Kiểm bảng, chỉ gửi anh khi ĐẠT:
       python soat_cuoi.py kiem soat/bang-soat.md
     CHƯA ĐẠT khi còn ô trống, ô "x", hoặc mục cả video chưa đánh dấu [x]. In tóm tắt để gửi anh kèm ảnh.
     Mục SO_NGUOI, SO_CHIACANH, SO_CHUYENDONG phải ghi điểm N/N đủ (vd "8/8"); ghi "7/8" hay không ghi số là CHƯA ĐẠT.

Thêm lỗi mới: anh bắt được lỗi nào mà bảng không có cột/mục cho nó thì thêm vào LOI_GOC hoặc LOI_VIDEO
dưới đây (kèm ngày, tập, lời anh) và vào SKILL.md, rồi soát lại cả tập theo cột mới.
"""
import os, sys, json, re, subprocess

# (mã cột, tên ngắn, nhìn gì) — lỗi xem trên TỪNG GÓC
LOI_GOC = [
    ("SAN", "chạm sàn", "người/vật lơ lửng, chân lún (cụt chân), ngồi nổi trên ghế, nằm nổi trên giường, đứng trên mặt nước, "
                         "ngập nước không đều giữa hai người (tập 5; Mẹ Cây Cầu)"),
    ("XUYEN", "xuyên", "người xuyên người, tay xuyên cửa/tường/cột/đạo cụ, đồ cầm lún vào ngực (Cây Cầu)"),
    ("CHE", "che", "người đang nói/làm việc chính bị người khác, cột, mái che; tay che mặt (Cây Cầu, tập 4)"),
    ("MAT", "mặt", "mặt quá nhỏ hoặc bị che, mặt phẳng không đọc được cảm xúc, mặt không hợp lời (tập 4, 17/12)"),
    ("KHUNG", "khung", "đầu tràn mép, mép cắt ngang mắt/miệng, phụ đề đè lên mặt (Cây Cầu)"),
    ("THAN", "thân", "đầu rời thân, khe cổ lộ khi nghiêng/ngửa/cúi, thân tách khỏi chân, bộ phận rời, mất tay/chân "
                     "(tập 5: lọt cả bảng soát 17/12 -> đo thêm bằng soi_dau_than.py)"),
    ("TUTHE", "tư thế", "tư thế cứng/kỳ cục, đứng thẳng tay buông, chuyển động lố (nhảy, xoay vòng, vẫy), "
                        "đồ của tư thế ngồi đi theo người đang đi ('sao đi lại có ghế')"),
    ("MAY", "máy", "máy quay chui vào đá/tường/đồ/khói, vật sát ống kính nhòe thành cục (tập 4, tập 5)"),
    ("CHU", "chữ", "biển/chữ bị vật đâm xuyên hoặc che, chữ sai/không đọc được cỡ điện thoại, đồ của Kay không ghi tên Kay"),
    ("KHOP", "khớp lời", "lời đang nói tới gì thì khung phải thấy cái đó (người, đạo cụ, con số, biển); không thiếu đạo cụ"),
    ("LIENTUC", "liền mạch", "đạo cụ, áo, tóc, mũ, vị trí đổi vô lý so với góc trước; người/vật biến mất hay tự hiện"),
    ("SANG", "sáng", "góc tối, bệt màu, nhân vật chìm vào nền, da đỏ gay"),
]

# mục cả video: (mã, nội dung, công cụ) — đánh [x] khi đã chạy và đạt, ghi số đo sau "— kết quả:"
LOI_VIDEO = [
    ("SO_XUYEN", "soi_xuyen 0 lỗi (hoặc ghi chấp nhận)", "--soi / soi_xuyen.py"),
    ("SO_SAN", "soi_cham_san 0 lỗi LO_LUNG/CHIM (hoặc khai bay)", "--soi / soi_cham_san.py"),
    ("SO_DAU", "soi_dau_than 0 lỗi đầu rời thân (khe cổ ≤1,2 cm) ở 15/50/85% mọi góc, SAU lớp cử động (lọt ở tập 5, 17/12)",
     "--soi / soi_dau_than.py"),
    ("SO_KHUNGMAT", "soi_khung_mat 0 lỗi", "--khung-mat / soi_khung_mat.py"),
    ("SO_NGUOI", "do_nguoi_khung 4/4 ĐẠT", "do_nguoi_khung.py tong"),
    ("SO_CHIACANH", "soat_chia_canh 9/9 ĐẠT", "soat_chia_canh.py"),
    ("SO_CHUYENDONG", "do_chuyen_dong đủ 8/8 ĐẠT (chưa đủ thì KHÔNG gửi; tập 5 gửi khi 6/8)", "do_chuyen_dong.py"),
    ("SO_ANHMAU", "do_anh_mau --theo-giay: sáng, bão hòa, giây tối đạt", "do_anh_mau.py"),
    ("SO_BOICANH", "do_boi_canh: tương phản ≥0,20, chi tiết ≥0,21", "do_boi_canh.py"),
    ("SO_PHUDE", "phu_de_cum kiem đạt", "phu_de_cum.py kiem"),
    ("SO_NHAC", "do_tieng nhac đạt (nhạc liên tục, dưới giọng ~12 dB, -14 LUFS)", "do_tieng.py nhac"),
    ("SO_TIENG", "do_tieng soat: tiếng động nhường giọng ≥8 dB", "do_tieng.py soat"),
    ("NGHE", "nghe hết bằng tai nghe: câu mở nghe rõ chữ, không chỗ nhạc tắt, không tiếng động át lời", "tai"),
    ("NHANVAT", "checklist nhất quán nhân vật cuối HoSoNhanVat.md + contact sheet", "HoSoNhanVat.md"),
    ("FPS", "xuất đúng fps lúc render, 1080×1920 (bản xem 720p riêng)", "ffprobe"),
]

# mục phải ghi điểm dạng N/N ở "— kết quả:" và phải đủ điểm (anh chốt chuyển động 8/8 ngày 17/12/2026).
# Đánh [x] mà ghi "7/8" hay không ghi số thì kiem vẫn chặn.
CAN_DU = ("SO_NGUOI", "SO_CHIACANH", "SO_CHUYENDONG")


def _thieu_diem(m, kq):
    """Trả về lý do nếu mục m cần đủ điểm mà kết quả chưa đủ, None nếu ổn."""
    if m not in CAN_DU:
        return None
    ps = [(int(x), int(y)) for x, y in re.findall(r"(\d+)\s*/\s*(\d+)", kq)]
    if not ps:
        return f"chưa ghi điểm dạng N/N (đang ghi '{kq}')"
    thieu = [f"{x}/{y}" for x, y in ps if x != y]
    return f"mới {', '.join(thieu)}, cần đủ điểm" if thieu else None


TRANG = 6        # góc mỗi trang ảnh soát
W, H = 240, 427  # cỡ mỗi khung (điện thoại nhìn cả trang)


def _lich(p):
    L = json.load(open(p, encoding="utf-8"))
    return [(str(r[0]), float(r[2]), float(r[3])) + (tuple(r[4:6]) if len(r) >= 6 else ()) for r in L]


def _font(co, dam=False):
    from PIL import ImageFont
    for p in (("C:/Windows/Fonts/arialbd.ttf" if dam else "C:/Windows/Fonts/arial.ttf"),
              "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if dam else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, co)
    return ImageFont.load_default()


def _khung_video(video, t, ra):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                    "-vf", f"scale={W}:{H}", ra], check=True)


def lay_anh(nguon, lich, ra):
    from PIL import Image, ImageDraw
    os.makedirs(ra, exist_ok=True)
    tam = os.path.join(ra, "_khung"); os.makedirs(tam, exist_ok=True)
    L = _lich(lich)
    ds = []
    for g in L:
        gid, t0, t1 = g[0], g[1], g[2]
        anh = []
        for k in (0.15, 0.5, 0.85):
            p = os.path.join(tam, f"{gid}_{int(k * 100):02d}.jpg")
            if os.path.isdir(nguon):
                d = os.path.join(nguon, gid)
                fs = sorted(f for f in os.listdir(d) if f.lower().endswith((".png", ".jpg"))) if os.path.isdir(d) else []
                mot = os.path.join(nguon, gid + ".png")              # ảnh mẫu --anh: một khung giữa góc
                if not fs and k == 0.5 and os.path.exists(mot):
                    Image.open(mot).convert("RGB").resize((W, H)).save(p); anh.append(p); continue
                if not fs:
                    anh.append(None); continue
                Image.open(os.path.join(d, fs[min(len(fs) - 1, int(k * len(fs)))])).convert("RGB").resize((W, H)).save(p)
            else:
                _khung_video(nguon, t0 + k * (t1 - t0), p)
            anh.append(p)
        ds.append((gid, t0, t1, anh))
    f, fs_ = _font(20, True), _font(15)
    trang = []
    for i in range(0, len(ds), TRANG):
        nhom = ds[i:i + TRANG]
        out = Image.new("RGB", (3 * W + 8, len(nhom) * (H + 30)), "white")
        d = ImageDraw.Draw(out)
        for j, (gid, t0, t1, anh) in enumerate(nhom):
            y = j * (H + 30)
            d.text((6, y + 4), f"{gid}   {int(t0 // 60)}:{t0 % 60:04.1f}–{int(t1 // 60)}:{t1 % 60:04.1f}", fill="black", font=f)
            for c, p in enumerate(anh):
                if p and os.path.exists(p):
                    out.paste(Image.open(p), (c * (W + 4), y + 28))
                else:
                    d.text((c * (W + 4) + 10, y + 120), "THIẾU KHUNG", fill="red", font=fs_)
        p = os.path.join(ra, f"trang-{i // TRANG + 1:02d}.jpg")
        out.save(p, quality=82)
        trang.append(p)
    print(f"@@ANH {len(ds)} góc, {len(trang)} trang ở {ra}", flush=True)
    return trang


def _doc_bang(p):
    """đọc bảng cũ: {góc: {mã: ô}}, {mã video: (đã đánh, ghi chú)}"""
    goc, vid = {}, {}
    if not os.path.exists(p):
        return goc, vid
    ma = None
    for l in open(p, encoding="utf-8"):
        l = l.rstrip("\n")
        if l.startswith("| Góc |"):
            ma = [c.strip().split(" ")[0] for c in l.strip("|").split("|")][1:]
        elif ma and l.startswith("| ") and not l.startswith("|---"):
            cs = [c.strip() for c in l.strip().strip("|").split("|")]
            goc[cs[0]] = dict(zip(ma, cs[1:]))
        m = re.match(r"- \[( |x|X)\] \*\*(\w+)\*\*", l)
        if m:
            vid[m.group(2)] = (m.group(1).lower() == "x", l.split("— kết quả:", 1)[1].strip() if "— kết quả:" in l else "")
    return goc, vid


def lap_bang(lich, ra):
    goc_cu, vid_cu = _doc_bang(ra)
    L = _lich(lich)
    dong = ["# Bảng soát cuối", "",
            "Điền mỗi ô: `ok` | `x <lỗi gì>` | `cn <lý do chấp nhận>`. Xem ảnh `soat/trang-*.jpg` cỡ điện thoại, "
            "3 khung mỗi góc. Kiểm: `python cong-cu/soat_cuoi.py kiem <file này>`.", "",
            "## Từng góc", "",
            "| Góc | " + " | ".join(f"{m} {t}" for m, t, _ in LOI_GOC) + " |",
            "|---|" + "---|" * len(LOI_GOC)]
    for g in L:
        cu = goc_cu.get(g[0], {})
        dong.append(f"| {g[0]} | " + " | ".join(cu.get(m, "") for m, _, _ in LOI_GOC) + " |")
    dong += ["", "Cột nhìn gì:", ""] + [f"- **{m}**: {x}" for m, _, x in LOI_GOC]
    dong += ["", "## Cả video", "", "Đánh `[x]` khi đã chạy và đạt; ghi số đo sau `— kết quả:`.", ""]
    for m, nd, cc in LOI_VIDEO:
        da, gc = vid_cu.get(m, (False, ""))
        dong.append(f"- [{'x' if da else ' '}] **{m}** {nd} ({cc}) — kết quả:{(' ' + gc) if gc else ''}")
    open(ra, "w", encoding="utf-8").write("\n".join(dong) + "\n")
    print(f"@@BANG {len(L)} góc × {len(LOI_GOC)} cột + {len(LOI_VIDEO)} mục cả video -> {ra}", flush=True)


def kiem(p):
    goc, vid = _doc_bang(p)
    trong, loi, cn = [], [], []
    for g, o in goc.items():
        for m, _, _ in LOI_GOC:
            v = o.get(m, "").strip()
            if not v:
                trong.append(f"{g}/{m}")
            elif v.lower().startswith("x"):
                loi.append(f"{g}/{m}: {v[1:].strip()}")
            elif v.lower().startswith("cn"):
                cn.append(f"{g}/{m}: {v[2:].strip()}")
            elif v.lower() != "ok":
                loi.append(f"{g}/{m}: ô không hợp lệ '{v}'")
    chua = [m for m, _, _ in LOI_VIDEO if not vid.get(m, (False, ""))[0]]
    for m, _, _ in LOI_VIDEO:
        da, kq = vid.get(m, (False, ""))
        ly_do = _thieu_diem(m, kq) if da else None
        if ly_do:
            loi.append(f"{m}: {ly_do}")
    print(f"@@SOAT {len(goc)} góc × {len(LOI_GOC)} cột: {len(trong)} ô trống, {len(loi)} lỗi, {len(cn)} chấp nhận; "
          f"cả video {len(LOI_VIDEO) - len(chua)}/{len(LOI_VIDEO)} mục", flush=True)
    for x in loi[:40]:
        print(f"@@LOI {x}")
    for x in cn:
        print(f"@@CHAPNHAN {x}")
    if trong:
        print(f"@@TRONG {', '.join(trong[:30])}{' ...' if len(trong) > 30 else ''}")
    for m in chua:
        print(f"@@CHUA {m}")
    for m, _, _ in LOI_VIDEO:
        if vid.get(m, (False, ""))[0]:
            print(f"@@SO {m}: {vid[m][1]}")
    dat = not (trong or loi or chua or not goc)
    print("@@KET " + ("ĐẠT: được gửi anh (kèm ảnh soát + tóm tắt này)" if dat else "CHƯA ĐẠT: KHÔNG gửi anh, KHÔNG render 1080"), flush=True)
    return dat


def _tu_thu():
    import tempfile
    d = tempfile.mkdtemp()
    lich = os.path.join(d, "lich.json")
    json.dump([["01a", 1, 0.0, 1.5, 0, 36], ["01b", 1, 1.5, 3.0, 36, 72]], open(lich, "w"))
    b = os.path.join(d, "bang.md")
    lap_bang(lich, b)
    assert not kiem(b)                                       # trống -> chưa đạt
    s = open(b, encoding="utf-8").read()
    s = s.replace("| 01a | " + " | ".join([""] * len(LOI_GOC)) + " |", "| 01a | " + " | ".join(["ok"] * len(LOI_GOC)) + " |")
    s = s.replace("| 01b | " + " | ".join([""] * len(LOI_GOC)) + " |",
                  "| 01b | x Na lún 27 cm | " + " | ".join(["ok"] * (len(LOI_GOC) - 1)) + " |")
    s = s.replace("- [ ]", "- [x]").replace("— kết quả:\n", "— kết quả: 8/8\n")
    open(b, "w", encoding="utf-8").write(s)
    lap_bang(lich, b)                                        # chạy lại giữ ô đã điền
    assert "x Na lún 27 cm" in open(b, encoding="utf-8").read()
    assert not kiem(b)                                       # còn 1 lỗi
    s = open(b, encoding="utf-8").read().replace("x Na lún 27 cm", "ok")
    open(b, "w", encoding="utf-8").write(s)
    assert kiem(b)
    assert _doc_bang(b)[1]["SO_TIENG"][1] == "8/8"
    # đánh [x] mà chuyển động mới 7/8 (hoặc không ghi số) -> phải chặn
    for xau in ("7/8", "đạt", "6/8 rồi 8/8"):
        t = re.sub(r"(\*\*SO_CHUYENDONG\*\*.*— kết quả:).*", lambda k: k.group(1) + " " + xau, s)
        open(b, "w", encoding="utf-8").write(t)
        assert not kiem(b), xau
    open(b, "w", encoding="utf-8").write(s)
    assert kiem(b)
    print("@@TU_THU OK", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]

    def lay(k, mac=None):
        return a[a.index(k) + 1] if k in a else mac
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
    elif a[0] == "--tu-thu":
        _tu_thu()
    elif a[0] == "anh":
        lay_anh(a[1], lay("--lich", "render/quay/lich.json"), lay("--ra", "soat"))
    elif a[0] == "bang":
        lap_bang(lay("--lich", "render/quay/lich.json"), lay("--ra", "soat/bang-soat.md"))
    elif a[0] == "kiem":
        sys.exit(0 if kiem(a[1]) else 1)
    else:
        sys.exit("Lệnh: anh | bang | kiem | --tu-thu")
