"""Soi ĐẠO CỤ LỜI KỂ NHẮC và TAY CẦM KHÔNG KHÍ theo từng góc máy (bài học tập 5, 18/12/2026).

Anh xem bản 360p tập 5: lời kể "chạy qua đầu" mà "tay có cầm thước đâu"; lời "tấm bạt to" mà Kay giơ tay
không ("bạt đâu, kinh không khí à"). Bảng soát cũ có cột KHOP nhưng chỉ nhìn bằng mắt, nên lọt.

  DO_VANG:   lời của góc nhắc một đạo cụ (thước, bạt...) mà khung KHÔNG thấy nó (chưa dựng, đang ẩn, ngoài khung,
             quá nhỏ < 2% chiều cao khung) ở quá nửa số khung mẫu của góc.
  DO_ROI:    lời có động từ cầm nắm (cầm, giơ, mượn, đưa, căng, kéo, vác...) hoặc tập khai đạo cụ phải cầm,
             mà đạo cụ không nằm trong tay ai (đầu bàn tay cách đạo cụ > 10 cm) ở quá nửa số khung mẫu.
  TAY_KHONG: tay giơ lên hoặc đưa ra trước (cánh tay lệch khỏi phương buông > 60°) mà bàn tay không chạm vật gì
             (cách mọi vật > 12 cm) = cầm không khí. Cử chỉ thật (vẫy, chỉ, chào) thì góc khai `tay_khong`.
  THIEU_DO:  lời có chữ chỉ đồ vật thông dụng (TU_DO) mà tập chưa khai trong DO_VAT. Khai tên object của đồ đó,
             hoặc khai None nếu chữ đó không phải đồ cần thấy (vd "cân" là cân nặng).

Tập khai DO_VAT (mau-tap-2: biến DO_VAT trong dong_co_tap2.py, tập ghi đè):
  DO_VAT = {"thước": ("Thuoc", True),      # (tiền tố tên object, phải cầm trong tay khi lời nhắc)
            "tấm bạt": ("Bat", True),
            "võng": "Vong",                   # chỉ cần thấy trong khung
            "cân": None}                      # không phải đồ vật ở tập này
Bộ máy mau-tap-2 gọi sẵn trong --soi (dòng @@DO), lấy chữ của góc từ mốc từng chữ của giọng.

Dùng trong script quay:
  import soi_cam_do as SD
  can, thieu = SD.tu_trong_loi(chu_cua_goc, DO_VAT)
  mau = [SD.doc(roots, cam, can) for F in khung_mau]      # sau khi đặt khung F
  loi = SD.kiem(mau, can, thieu, tay_khong=g.get("tay_khong", ()))
Thử nhanh: blender -b --factory-startup -P soi_cam_do.py -- --tu-thu
"""
import sys
import math
import re

TU_DO = ("thước", "bạt", "võng", "gậy", "chổi", "xô", "dù", "sách", "vở", "bút", "điện thoại", "túi", "ba lô", "chìa khóa",
         "thùng", "hộp", "dây", "búa", "kéo cắt", "cuốc", "xẻng", "quả bóng", "đèn", "đuốc", "ghế", "bánh", "cốc", "chén",
         "bát", "đĩa", "nồi", "ấm", "giỏ", "thúng", "bao tải", "sổ", "tờ giấy", "lá thư", "bó hoa", "lá cờ", "tấm biển",
         "bảng", "vali", "xe đạp", "tấm ván", "phao", "lưới", "cần câu", "mũ", "nón", "kính", "khăn", "áo mưa", "gối",
         "chăn", "đồng hồ", "ví", "vé", "hộp quà", "món quà", "hũ", "chai", "lọ", "thang", "dao", "xẻng", "chậu")
DONG_TU_CAM = ("cầm", "giơ", "mượn", "đưa", "căng", "kéo", "vác", "ôm", "xách", "nắm", "khiêng", "vung", "ném", "quăng",
               "giữ", "cắp", "bưng", "đội", "mang", "giật lấy", "chìa ra", "rút ra", "lôi ra", "đo")
CAM = 0.10        # đầu bàn tay cách đạo cụ ≤ 10 cm = đang cầm
KHONG = 0.12      # tay giơ mà không vật nào trong 12 cm = cầm không khí
GIO = 60.0        # cánh tay lệch phương buông > 60° = đang giơ/đưa ra
NHO = 0.02        # đạo cụ cao < 2% khung = không thấy
TAY = ("CangTay", "ForeArm", "LowerArm", "Tay", "UpperArm", "Arm")


def _chuan(s):
    return " " + re.sub(r"[^\w\s]", " ", s.lower()).replace("_", " ") + " "


def _co(cau, tu):
    return re.search(r"(?<!\w)" + re.escape(tu) + r"(?!\w)", cau) is not None


def tu_trong_loi(chu, do_vat):
    """chu: các chữ (hoặc câu) của góc. Trả (can = [(chữ, tiền tố, phải cầm)], thieu = [chữ chưa khai])."""
    cau = _chuan(" ".join(chu) if not isinstance(chu, str) else chu)
    dong_tu = any(_co(cau, d) for d in DONG_TU_CAM)
    can, thieu, da = [], [], set()
    for tu in sorted(do_vat, key=len, reverse=True):
        if not _co(cau, tu.lower()):
            continue
        da.add(tu.lower())
        v = do_vat[tu]
        if v is None:
            continue
        ten, phai = (v, False) if isinstance(v, str) else (v[0], bool(v[1]))
        can.append((tu, ten, phai or dong_tu))
    for tu in TU_DO:
        if _co(cau, tu) and not any(tu in d or d in tu for d in da):
            thieu.append(tu)
    return can, thieu


# ---------------------------------------------------------------- phần cần Blender
def _hien(o):
    return (o.type == 'MESH' and not o.hide_render and o.visible_get()
            and not any(c.hide_render for c in o.users_collection))


def _con_chau(o):
    out = [o]
    for c in o.children:
        out += _con_chau(c)
    return out


def _vat(ten):
    import bpy
    out = []
    for o in bpy.data.objects:
        if o.name.startswith(ten):
            out += [x for x in _con_chau(o) if _hien(x)]
    return list({o.name: o for o in out}.values())


def _hop(os_):
    from mathutils import Vector
    pts = [o.matrix_world @ Vector(c) for o in os_ for c in o.bound_box]
    return pts


def _ban_tay(r):
    """[(tên tay, điểm đầu bàn tay, góc lệch khỏi phương buông)] của nhân vật r"""
    from mathutils import Vector
    con = [o for o in _con_chau(r) if _hien(o)]
    out = []
    for ben in ("_T", "_P", "_L", "_R"):
        doan = None
        for t in TAY:                                  # khúc dưới cùng của tay (cẳng tay nếu có)
            doan = next((o for o in con if o.name.endswith(t + ben)), None)
            if doan is not None:
                break
        tren = next((o for o in con if any(o.name.endswith(t + ben) for t in ("Tay", "UpperArm", "Arm"))), doan)
        if doan is None:
            continue
        bb = [Vector(c) for c in doan.bound_box]
        cx = sum(v.x for v in bb) / 8
        cy = sum(v.y for v in bb) / 8
        dau = doan.matrix_world @ Vector((cx, cy, min(v.z for v in bb)))
        bbt = [Vector(c) for c in tren.bound_box]
        vai = tren.matrix_world @ Vector((sum(v.x for v in bbt) / 8, sum(v.y for v in bbt) / 8, max(v.z for v in bbt)))
        d = dau - vai
        lech = math.degrees(d.angle(Vector((0, 0, -1)))) if d.length > 1e-6 else 0.0
        out.append((doan.name, dau, lech))
    return out


def _gan_nhat(p, os_, dg):
    """khoảng cách (m, toạ độ thế giới) từ điểm p tới vật gần nhất trong os_; p nằm trong hộp của vật = 0"""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    best = 1e9
    for o in os_:
        lo = [o.matrix_world @ Vector(c) for c in o.bound_box]
        mn = [min(v[j] for v in lo) for j in range(3)]
        mx = [max(v[j] for v in lo) for j in range(3)]
        d_hop = math.sqrt(sum(max(mn[j] - p[j], 0, p[j] - mx[j]) ** 2 for j in range(3)))
        if d_hop > min(best, 0.5):
            continue
        q_ = o.matrix_world.inverted() @ p
        bb = [Vector(c) for c in o.bound_box]
        if all(min(v[j] for v in bb) <= q_[j] <= max(v[j] for v in bb) for j in range(3)):
            return 0.0
        oe = o.evaluated_get(dg)
        me = oe.to_mesh()
        vs = [o.matrix_world @ v.co for v in me.vertices]
        ps = [tuple(pg.vertices) for pg in me.polygons]
        oe.to_mesh_clear()
        if not ps:
            continue
        q = BVHTree.FromPolygons(vs, ps).find_nearest(p)
        if q[0] is not None:
            best = min(best, q[3])
    return best


def doc(roots, cam, can, scene=None):
    """đọc khung hiện tại: {"do": {chữ: (thấy, trong tay)}, "tay": [(người, tay, lệch°, cách vật gần nhất m)]}"""
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    sc = scene or bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    tay = {r.name: _ban_tay(r) for r in roots}
    out = {"do": {}, "tay": []}
    for tu, ten, _ in can:
        os_ = _vat(ten)
        thay, trong = False, False
        if os_:
            vs = [world_to_camera_view(sc, cam, p) for p in _hop(os_)] if cam is not None else []
            vs = [v for v in vs if v.z > 0]
            if cam is None:
                thay = True
            elif vs:
                x0, x1 = max(0, min(v.x for v in vs)), min(1, max(v.x for v in vs))
                y0, y1 = max(0, min(v.y for v in vs)), min(1, max(v.y for v in vs))
                thay = x1 > x0 and y1 - y0 >= NHO
            trong = any(_gan_nhat(p, os_, dg) <= CAM for ds in tay.values() for _, p, _ in ds)
        out["do"][tu] = (thay, trong)
    nguoi = {o.name for r in roots for o in _con_chau(r)}
    for r in roots:
        rieng = {o.name for o in _con_chau(r)}
        quanh = None
        for ten, p, lech in tay[r.name]:
            if lech <= GIO:
                continue
            if quanh is None:
                quanh = [o for o in sc.objects if _hien(o) and o.name not in rieng]
            out["tay"].append((r.name, ten, round(lech), round(_gan_nhat(p, quanh, dg), 3)))
    return out


def kiem(mau, can, thieu=(), tay_khong=()):
    """mau: danh sách kết quả doc() của các khung mẫu. Trả [(loại, ai/chữ, chi tiết)]"""
    loi = [("THIEU_DO", tu, f"lời nhắc '{tu}' mà tập chưa khai DO_VAT (tên object, hoặc None nếu không phải đồ)")
           for tu in thieu]
    n = max(1, len(mau))
    for tu, ten, phai in can:
        thay = sum(1 for m in mau if m["do"].get(tu, (False, False))[0])
        if thay * 2 < n:
            loi.append(("DO_VANG", tu, f"lời nhắc '{tu}' mà khung chỉ thấy {ten} ở {thay}/{n} khung mẫu"))
        elif phai:
            cam_ = sum(1 for m in mau if m["do"].get(tu, (False, False))[1])
            if cam_ * 2 < n:
                loi.append(("DO_ROI", tu, f"'{tu}' phải đang cầm mà {ten} chỉ ở tay ai {cam_}/{n} khung mẫu"))
    dem = {}
    for m in mau:
        for ai, ten, lech, cach in m["tay"]:
            if cach > KHONG and ai not in tay_khong and not any(ai.startswith(t) for t in tay_khong):
                d = dem.setdefault((ai, ten), [0, lech, cach])
                d[0] += 1
    for (ai, ten), (k, lech, cach) in dem.items():
        if k * 2 >= n or k >= 3:
            loi.append(("TAY_KHONG", ai, f"{ten} giơ/đưa ra {lech}° mà không cầm gì (vật gần nhất {cach * 100:.0f} cm) "
                                         f"ở {k}/{n} khung mẫu: cầm không khí; thêm đạo cụ hoặc khai tay_khong nếu là vẫy/chỉ"))
    return loi


def _tu_thu():
    # phần chữ: không cần Blender
    dv = {"thước": ("Thuoc", True), "tấm bạt": ("Bat", True), "võng": "Vong", "cân": None}
    can, thieu = tu_trong_loi(["Kay", "chạy", "qua", "đầu", "với", "cây", "thước"], dv)
    assert can == [("thước", "Thuoc", True)] and thieu == [], (can, thieu)
    can, thieu = tu_trong_loi("Anh ấy nằm trên võng, tay cầm chổi.", dv)
    assert can == [("võng", "Vong", True)] and thieu == ["chổi"], (can, thieu)
    can, thieu = tu_trong_loi("Cả nhà lên cân", dv)
    assert can == [] and thieu == [], (can, thieu)
    try:
        import bpy
    except ImportError:
        print("@@TU_THU OK (phần chữ; chạy trong Blender để thử phần khung)", flush=True)
        return
    import bmesh
    from mathutils import Vector
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o)

    def hop(ten, loc, kich, cha=None, rot=None):
        me = bpy.data.meshes.new(ten)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o)
        o.location = loc; o.scale = kich
        if rot: o.rotation_euler = rot
        if cha: o.parent = cha
        return o

    def nguoi(ten, x, gio=False):
        r = bpy.data.objects.new(ten, None); sc.collection.objects.link(r); r.location = (x, 0, 0)
        hop(ten + "_Than", (0, 0, 1.2), (0.6, 0.3, 0.7), r)
        vai = bpy.data.objects.new(ten + "_Vai_P", None); sc.collection.objects.link(vai)
        vai.parent = r; vai.location = (0.42, 0, 1.55)
        t = hop(ten + "_Tay_P", (0, 0, -0.33), (0.2, 0.2, 0.66), vai)
        hop(ten + "_Tay_T", (-0.42, 0, 1.22), (0.2, 0.2, 0.66), r)
        if gio: vai.rotation_euler = (0, math.radians(-170), 0)      # giơ tay qua đầu
        return r, t
    a, ta = nguoi("A", 0, gio=True)                        # giơ tay không: TAY_KHONG
    b, tb = nguoi("B", 3, gio=True)                        # giơ tay cầm thước
    bpy.context.view_layer.update()
    dau_b = _ban_tay(b)
    p = next(p for n_, p, _ in dau_b if n_.endswith("_P"))
    hop("Thuoc", tuple(p + Vector((0, 0, 0.05))), (0.04, 0.04, 0.6))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    cam.location = (1.5, -9, 1.5); cam.rotation_euler = (math.radians(90), 0, 0); sc.camera = cam
    can, thieu = tu_trong_loi("Kay giơ cây thước qua đầu, rồi căng tấm bạt", dv)
    mau = [doc([a, b], cam, can) for _ in range(3)]
    loi = kiem(mau, can, thieu)
    loai = {(l[0], l[1]) for l in loi}
    assert ("DO_VANG", "tấm bạt") in loai, loi           # bạt chưa dựng
    assert not any(l[0] in ("DO_VANG", "DO_ROI") and l[1] == "thước" for l in loi), loi
    assert ("TAY_KHONG", "A") in loai and ("TAY_KHONG", "B") not in loai, loi
    thuoc = [c for c in can if c[0] == "thước"]
    assert not kiem(mau, thuoc, tay_khong=("A",)), kiem(mau, thuoc, tay_khong=("A",))
    bpy.data.objects["Thuoc"].location.x += 1.0           # thước rời tay B
    mau = [doc([a, b], cam, can) for _ in range(3)]
    assert ("DO_ROI", "thước") in {(l[0], l[1]) for l in kiem(mau, can)}, kiem(mau, can)
    print("@@TU_THU OK", flush=True)


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if "--tu-thu" in av:
        _tu_thu()
    else:
        print(__doc__)
