"""Soi ĐỔI MẶT: biểu cảm phải chuyển TỰ NHIÊN trong góc, không thay một nhát, không xoay đầu, không đứng im.

Lịch sử anh chê (tập 5):
  17/12: "m chuyển mặt kiểu gì đấy như là m thay mặt vậy", "sao m chuyển mặt t thấy cả m cắt ra thay vào vậy".
  17/12 23:41: "biểu cảm khuôn mặt ko đc xoay xoay như thay mặt mà phải làm biểu cảm giống như thật ko xoay mặt".
  18/12 02:59: "biểu cảm bị sượng ... m ko cho thay đổi biểu cảm à lúc thay thì lại xoay mặt lúc bảo sửa thì để sẵn
               mặt chỉ để im" -> luật "mỗi góc một biểu cảm" (đổi ở điểm cắt) cũng SAI: mặt đứng im, sượng.
Đúng: biểu cảm đổi ngay trong góc theo lời và hành động, chuyển dần qua vài khung (lông mày, độ mở mắt, con ngươi
trôi dần; kiểu mắt khác thì khép mi ở bước giữa như chớp; miệng đổi giữa chừng), mặt luôn có chút sống (liếc mắt,
nhướng mày khi nói), không quay đầu để che.

Quy ước tên ảnh mặt (mau-tap-2 lib vẽ bằng tham số; bộ mặt PNG cũng phải đặt tên như vậy):
  mat_<người>_<biểu cảm>                 biểu cảm nền
  mat_<người>_<trước>~<sau>~<k>          bước chuyển thứ k (1..3) từ <trước> sang <sau>
  mat_<người>_<biểu cảm>@g<liếc>b<nhướng> mặt sống: liếc con ngươi, nhướng mày một nấc
  ...+<miệng>                            khẩu hình khi nói (noi_a, noi_o): tự do
  ..._chop / __chop                      khung chớp mắt

Đo theo TỪNG khung của góc:
  - LO:    biểu cảm nền đổi A -> B mà không có khung chuyển (~) ở giữa (sau 2 khung đầu góc) = thay một nhát.
  - QUAY:  trong lúc chuyển, mặt quay khỏi máy > 45° = xoay đầu để đổi mặt (anh đã chê).
  - DUNG:  mặt to trong khung (cao ≥ 6% khung) giữ y nguyên một trạng thái (không tính miệng, chớp) > 3 giây = sượng.
  - NHIEU: hai lần đổi biểu cảm cách nhau < 0,8 giây = mặt nhảy liên tục.

Dùng trong script quay (mau-tap-2 gọi sẵn trong --soi, dòng @@MAT):
  chuoi = [soi_doi_mat.doc_mat(roots, cam) for mỗi khung F sau dat_khung(F)]
  loi = soi_doi_mat.kiem(chuoi, fps=24)              # [(tên, khung thứ mấy trong góc, chi tiết, loại)]
Chạy độc lập: blender -b canh.blend --factory-startup -P soi_doi_mat.py -- --nhan-vat Kay,Me --tu 1 --den 48
Thử nhanh (không cần Blender): python soi_doi_mat.py --tu-thu

Cách sửa: mau-tap-2 dùng mat_doi(r, u, trước, mốc, sau) / mat_chuoi(r, u, [nền, (mốc, kiểu), ...]) đặt mốc đúng chữ
trong lời; MAT_SONG = True cho lớp mặt sống. Khi nói chỉ đổi miệng ("nền+noi_a").
"""
import re, sys, json

BO_DAU = 2          # khung đầu góc: đổi ngay sau điểm cắt là hợp lệ
QUAY = 25.0         # trong lúc chuyển, mặt quay khỏi máy THÊM quá chừng này (so với trước khi chuyển) = xoay đầu để đổi mặt
SAU_GAY = 100.0     # mặt quay khỏi máy > 100° (máy thấy gáy): đổi mặt không thấy, không xét
DUNG_GIAY = 3.0     # mặt to giữ y nguyên quá 3 giây = sượng
NHO = 0.06          # mặt cao < 6% khung: không xét đứng im
KHOANG = 0.8        # hai lần đổi biểu cảm cách nhau < 0,8 giây = nhảy
CHOP = ("chop", "blink")


def _sach(ten):
    t = re.sub(r"\.\d{3}$", "", ten or "")
    t = re.sub(r"\.(png|jpg|jpeg)$", "", t, flags=re.I)
    return t


def la_chop(ten):
    t = _sach(ten).lower()
    return any(c in t for c in CHOP)


def _bo_chop(t):
    return re.sub(r"_+(chop|blink)$", "", t, flags=re.I)


def trang_thai(ten):
    """trạng thái mặt (không tính miệng, chớp): nền + mặt sống, hoặc bước chuyển"""
    return _bo_chop(_sach(ten)).split("+", 1)[0]


def nen(ten):
    """biểu cảm nền; ảnh chuyển "x_a~b~k" -> None"""
    t = trang_thai(ten).split("@", 1)[0]
    return None if "~" in t else t


def _goc_quay(dau, cam):
    """độ lệch giữa hướng mặt (-Y của đầu) và hướng từ đầu tới máy"""
    import math
    from mathutils import Vector
    mw = dau.matrix_world
    mat_ = (mw.to_3x3() @ Vector((0, -1, 0))).normalized()
    toi = (cam.matrix_world.translation - mw.translation).normalized()
    return math.degrees(mat_.angle(toi))


def _cao(dau, cam):
    """chiều cao đầu trên khung (0..1)"""
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    vs = [world_to_camera_view(bpy.context.scene, cam, dau.matrix_world @ Vector(c)) for c in dau.bound_box]
    vs = [v for v in vs if v.z > 0]
    if not vs or max(v.x for v in vs) < 0 or min(v.x for v in vs) > 1 or max(v.y for v in vs) < 0 or min(v.y for v in vs) > 1:
        return 0.0
    return round(min(1, max(v.y for v in vs)) - max(0, min(v.y for v in vs)), 3)


def doc_mat(roots, cam=None):
    """{tên nhân vật: tên ảnh mặt} ở khung hiện tại (đầu = object con có hậu tố Dau/Head, đang hiện).
    Có cam thì trả {tên: (ảnh, độ quay mặt khỏi máy)}."""
    out = {}
    for r in roots:
        if r.hide_render:
            continue
        for o in [r] + list(r.children_recursive):
            hau = o.name[len(r.name):].lstrip("_.").split(".")[0] if o.name.startswith(r.name) else ""
            if hau not in ("Dau", "Head") or o.type != 'MESH' or o.hide_render:
                continue
            for m in o.data.materials:
                if m and m.node_tree:
                    n = next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image), None)
                    if n:
                        out[r.name] = n.image.name if cam is None else (n.image.name, round(_goc_quay(o, cam), 1), _cao(o, cam))
                        break
            break
    return out


def kiem(chuoi, fps=24, bo_dau=BO_DAU, quay=QUAY, dung_giay=DUNG_GIAY, nho=NHO, khoang=KHOANG):
    """chuoi: danh sách {tên: ảnh | (ảnh, độ quay mặt khỏi máy[, cao mặt trong khung])} theo từng khung của MỘT góc.
    Trả [(tên, khung, chi tiết, loại)]"""
    loi = []
    for t in sorted({t for d in chuoi for t in d}):
        truoc, co_chuyen, q_max, q_truoc, doi = None, False, 0.0, 0.0, []
        tt, tt_dau, da_bao = None, None, False
        for i, d in enumerate(chuoi):
            v = d.get(t)
            if v is None:
                truoc, co_chuyen, q_max, tt, tt_dau = None, False, 0.0, None, None
                continue
            im, q, cao = (v, 0.0, 1.0) if isinstance(v, str) else (v[0], float(v[1]), float(v[2]) if len(v) > 2 else 1.0)
            # sượng: giữ y nguyên một trạng thái quá lâu khi mặt to trong khung
            st = trang_thai(im)
            if la_chop(im) or cao < nho:
                pass
            elif st != tt:
                tt, tt_dau, da_bao = st, i, False
            elif not da_bao and (i - tt_dau) > dung_giay * fps:
                loi.append((t, tt_dau, f"giữ y nguyên {st} quá {dung_giay:.0f} giây", "DUNG"))
                da_bao = True
            if la_chop(im) and nen(im) == truoc:
                q_truoc = q
                continue
            k = nen(im)
            if k is None:                            # khung chuyển dần
                co_chuyen = True
                q_max = max(q_max, q)
                continue
            if truoc is not None and k != truoc:
                doi.append(i)
                khuat = min(q_truoc, q) > SAU_GAY            # máy chỉ thấy gáy suốt lúc đổi
                if i >= bo_dau and not co_chuyen and not khuat:
                    loi.append((t, i, f"{truoc} -> {k} thay một nhát, không có khung chuyển", "LO"))
                elif co_chuyen and not khuat and quay is not None and max(q_max, q) - q_truoc > quay:
                    loi.append((t, i, f"{truoc} -> {k} trong lúc mặt quay đi thêm {max(q_max, q) - q_truoc:.0f}° "
                                      f"(xoay đầu để đổi mặt)", "QUAY"))
                if len(doi) > 1 and doi[-1] - doi[-2] < khoang * fps:
                    loi.append((t, i, f"đổi biểu cảm hai lần cách {(doi[-1] - doi[-2]) / fps:.2f} giây", "NHIEU"))
            truoc, co_chuyen, q_max, q_truoc = k, False, 0.0, q
    return loi


def _tu_thu():
    def g(*ds):
        return [{"Kay": x} for x in ds]
    # nói đúng: chỉ đổi miệng, có mặt sống (liếc) -> không lỗi
    assert kiem(g("mat_kay_lo", "mat_kay_lo+noi_a", "mat_kay_lo@g1b0", "mat_kay_lo+noi_o", "mat_kay_lo@g0b1+noi_a")) == []
    # nói kiểu cũ: cả mặt nhảy thuong / noi_a / cuoi_nhe
    l = kiem(g("mat_kay_thuong", "mat_kay_noi_a", "mat_kay_thuong", "mat_kay_noi_o", "mat_kay_cuoi_nhe", "mat_kay_thuong"))
    assert any(x[3] == "NHIEU" for x in l) and any(x[3] == "LO" for x in l), l
    # đổi giữa góc một nhát: LO
    l = kiem(g(*([("mat_kay_ngac_nhien", 5, 0.3)] * 10 + [("mat_kay_cuoi_lon", 5, 0.3)] * 10)))
    assert [x[3] for x in l] == ["LO"] and l[0][1] == 10, l
    # chớp mắt che một nhát: vẫn LO
    l = kiem(g(*([("mat_kay_lo", 5, 0.3)] * 9 + [("mat_kay_lo__chop", 5, 0.3), ("mat_kay_so__chop", 5, 0.3)] + [("mat_kay_so", 5, 0.3)] * 9)))
    assert [x[3] for x in l] == ["LO"], l
    # chuyển dần qua khung ~ (bước giữa khép mi): ĐÚNG
    ds = [("mat_kay_lo", 5, 0.3)] * 20 + [("mat_kay_lo~so~1", 5, 0.3), ("mat_kay_lo~so~1", 5, 0.3), ("mat_kay_lo~so~2", 5, 0.3),
                                         ("mat_kay_lo~so~2", 5, 0.3), ("mat_kay_lo~so~3", 5, 0.3)] + [("mat_kay_so", 5, 0.3)] * 20
    assert kiem(g(*ds)) == [], kiem(g(*ds))
    # máy thấy gáy suốt (mặt quay 130°): đổi thế nào cũng không thấy
    assert kiem(g(*([(a, 130, c) for a, _, c in ds]))) == []
    # chuyển dần nhưng xoay đầu 70° để che: QUAY
    ds2 = [(a, (70 if "~" in a else 5), c) for a, _, c in ds]
    assert [x[3] for x in kiem(g(*ds2))] == ["QUAY"], kiem(g(*ds2))
    # mặt to đứng im 4 giây (96 khung) không liếc, không đổi: DUNG; mặt nhỏ (người xa) thì thôi
    assert [x[3] for x in kiem(g(*([("mat_kay_lo", 5, 0.3)] * 96)))] == ["DUNG"]
    assert kiem(g(*([("mat_kay_lo", 5, 0.03)] * 96))) == []
    # có liếc mắt giữa chừng thì không sượng
    assert kiem(g(*([("mat_kay_lo", 5, 0.3)] * 50 + [("mat_kay_lo@g1b0", 5, 0.3)] * 14 + [("mat_kay_lo", 5, 0.3)] * 50))) == []
    # đổi ngay khung đầu góc (sát điểm cắt): đúng
    assert kiem(g("mat_kay_thuong", "mat_kay_cuoi", "mat_kay_cuoi", "mat_kay_cuoi")) == []
    # bộ mặt PNG trên máy anh: mat_<người>_<kiểu>_chop.png
    assert kiem(g("mat_kay_lo.png", "mat_kay_lo_chop.png", "mat_kay_lo.png")) == []
    print("@@TU_THU OK", flush=True)


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]

    def lay(k, mac=None):
        return av[av.index(k) + 1] if k in av else mac
    if "--tu-thu" in av:
        _tu_thu()
    else:
        import bpy
        sc = bpy.context.scene
        ten = [s for s in (lay("--nhan-vat", "") or "").split(",") if s]
        roots = []
        for t in ten:
            roots += [o for o in bpy.data.objects if (o.name == t or o.name.startswith(t)) and o.parent is None]
        f0, f1 = int(lay("--tu", sc.frame_start)), int(lay("--den", sc.frame_end))
        chuoi = []
        for F in range(f0, f1 + 1):
            sc.frame_set(F)
            chuoi.append(doc_mat(roots, sc.camera))
        loi = kiem(chuoi, fps=sc.render.fps)
        for t, i, mo, loai in loi:
            print(f"@@MAT {loai} khung {f0 + i}: {t} {mo}", flush=True)
        print(f"@@TONG {len(roots)} nhân vật, {len(chuoi)} khung, {len(loi)} lỗi đổi mặt", flush=True)
        if lay("--json"):
            json.dump(loi, open(lay("--json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
