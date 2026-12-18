"""Soi XUYÊN và CHE trong cảnh Blender trước khi render (bài học tập Cây Cầu, 16/12/2026).

Anh bắt lỗi: người xuyên người, tay xuyên cửa/tường, khách đứng che người đang làm việc chính.
Script này đo bằng số, không cần nhìn ảnh:

  XUYÊN: mỗi bộ phận (mesh con) của từng nhân vật được so với mọi mesh đang hiện khác
         (người khác, tường, cửa, cột, đạo cụ) bằng BVH overlap trong toạ độ thế giới.
  CHE:   (--cam) bắn tia từ camera tới đầu từng nhân vật đang nằm trong khung;
         tia chạm người/vật khác trước thì báo "che".

Chạy độc lập (cảnh đã keyframe sẵn trong .blend):
  blender -b canh.blend --factory-startup -P soi_xuyen.py -- \
      --nhan-vat Kay,Me,CHO_ --khung 1,48,96 --cam --bo-qua DiaHinh,Thung --json kq.json
    --nhan-vat  tên (hoặc tiền tố) object GỐC của từng nhân vật; nhân vật = gốc + mọi con cháu
    --khung     các khung cần soi (nên lấy 15% / 50% / 85% mỗi góc máy)
    --bo-qua    bỏ các mesh có tên chứa chuỗi này (đất, đạo cụ đang cầm...)
    --bo-chan   bỏ chân (mặc định SOI cả chân, chỉ bỏ 3 cm đáy là chỗ chạm sàn; tập 5: bụi cây xuyên chân)
    --canh      soi thêm vật cảnh xuyên vật cảnh (cây đâm vào cây...) > 5 cm
    --nguong    số cặp tam giác chồng tối thiểu để tính là xuyên (mặc định 3)
  Thử nhanh không cần file: blender -b --factory-startup -P soi_xuyen.py -- --tu-thu

Dùng trong script quay (cảnh dựng bằng code):
  import soi_xuyen
  kq = soi_xuyen.soi([kay_root, me_root], cam=scene.camera, bo_qua=("DiaHinh",))
  # kq["xuyen"] = [(bộ phận, vật bị xuyên, số chồng), ...]  kq["che"] = [(nhân vật, vật che), ...]

Đọc kết quả: mọi dòng XUYEN/CHE phải được xem ảnh rồi sửa, hoặc ghi rõ là chấp nhận
(tay đang cầm thúng/bao/sổ, hai bàn tay đang nắm nhau). Cách sửa: dịch gốc nhân vật theo lưới
±0,75 m bước 0,15 m, chọn ô 0 chạm gần chỗ cũ nhất; xem luật khoảng cách trong SKILL.md.
"""
import sys, json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

CHAN = ("Chan", "OngChan", "Giay", "Foot", "Shoe")
TAY = ("Tay", "CangTay", "BanTay", "Hand", "Arm")
SAU_CHO_PHEP = 0.015   # lún sâu > 1,5 cm mới tính với chân và mặt đỡ (chạm nhẹ, bo cạnh không tính)
SAU_BO_QUA = 0.03      # vật trong bo_qua (võng, ghế, giường, phao, đồ cầm) vẫn báo khi thân/chân/đầu lún sâu > 3 cm
DAY_CHAN = 0.03        # 3 cm đáy chân là chuyện chạm sàn (soi_cham_san lo), không tính xuyên
SAU_CANH = 0.05        # vật cảnh xuyên vật cảnh sâu > 5 cm (cây đâm vào cây, bụi cây đâm vào nhà)
CANH_TO = 8.0          # vật cảnh to hơn 8 m (đất, đường, nhà lớn) không soi xuyên cảnh
NEN = ("San", "Dat", "DiaHinh", "Duong", "ViaHe", "Nen", "Ground", "Floor", "Terrain", "Nuoc", "Water", "Troi", "Sky",
       "Khoi", "Lua", "HoiAm")


def _con_chau(ob):
    out = [ob]
    for c in ob.children:
        out += _con_chau(c)
    return out


def _hien(o):
    return (o.type == 'MESH' and not o.hide_render and o.visible_get()
            and not any(c.hide_render for c in o.users_collection))


def _bvh_the_gioi(o, dg):
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    mw = oe.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    ps = [tuple(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    if not ps:
        return None, None
    lo = Vector([min(v[j] for v in vs) for j in range(3)])
    hi = Vector([max(v[j] for v in vs) for j in range(3)])
    return BVHTree.FromPolygons(vs, ps), (lo, hi, vs, ps)


_HUONG = (Vector((0.577, 0.577, 0.577)), Vector((-0.6, 0.48, -0.64)), Vector((0.31, -0.9, 0.3)))


def _trong(t, p):
    """điểm p nằm trong khối kín t? (đếm số lần tia cắt mặt, 3 hướng, lấy đa số)"""
    phieu = 0
    for d in _HUONG:
        n, o = 0, p.copy()
        for _ in range(40):
            hit = t.ray_cast(o, d)
            if hit[0] is None:
                break
            n += 1
            o = hit[0] + d * 1e-5
        phieu += n % 2
    return phieu >= 2


def _diem(tri, vs, ps, n=6):
    """điểm mẫu rải đều trên mặt (lưới tam giác n bậc): mặt to cắt nhau thì góc, tâm mặt có thể nằm ngoài khối kia"""
    pg = [vs[i] for i in ps[tri]]
    out = []
    for k in range(1, len(pg) - 1):               # chia đa giác thành quạt tam giác
        a, b, c = pg[0], pg[k], pg[k + 1]
        for i in range(n + 1):
            for j in range(n + 1 - i):
                out.append(a + (b - a) * (i / n) + (c - a) * (j / n))
    return out


def do_sau(ta, da, tb, db, cap, bo_day=None):
    """độ lún sâu nhất (m) giữa hai mesh theo các cặp tam giác chồng: điểm của mesh này nằm trong mesh kia
    sâu bao nhiêu (khoảng cách tới mặt gần nhất). bo_day: bỏ điểm thấp hơn cao độ này (đáy chân chạm sàn)."""
    sau = 0.0
    xa, xb = {i for i, _ in cap}, {j for _, j in cap}
    for (t_, d_), (t2, d2), tris in (((ta, da), (tb, db), xb), ((tb, db), (ta, da), xa)):
        for tri in list(tris)[:120]:
            for p in _diem(tri, d2[2], d2[3]):
                if bo_day is not None and p.z < bo_day:
                    continue
                if _trong(t_, p):
                    q = t_.find_nearest(p)
                    if q[0] is not None:
                        sau = max(sau, q[3])
    return sau


def _hop(o):
    bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return (Vector([min(v[j] for v in bb) for j in range(3)]),
            Vector([max(v[j] for v in bb) for j in range(3)]))


def _tach(lo1, hi1, lo2, hi2):
    return any(hi1[j] < lo2[j] or lo1[j] > hi2[j] for j in range(3))


def soi(roots, cam=None, bo_qua=(), ca_chan=True, nguong=3, cam_tay=()):
    """Soi khung hiện tại. roots: object gốc từng nhân vật. Trả dict xuyen/che.
    xuyen: (bộ phận, vật, số tam giác chồng, độ lún cm). Đo cả chân (bỏ 3 cm đáy), cả vật trong bo_qua khi thân,
    chân, đầu lún sâu > 3 cm (người nằm xuyên võng, chân xuyên phao, bụi cây: anh bắt tập 5, 18/12/2026).
    cam_tay: tên (chứa chuỗi) đồ đang cầm, được chồng vào người."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    cua = {}                                   # tên mesh -> tên nhân vật sở hữu
    phan = {}
    for r in roots:
        ms = [o for o in _con_chau(r) if _hien(o)]
        phan[r.name] = ms
        for o in _con_chau(r):
            cua[o.name] = r.name
    vis = [o for o in bpy.data.objects if _hien(o) and not any(b in o.name for b in cam_tay)]
    cache = {}

    def bv(o):
        if o.name not in cache:
            cache[o.name] = _bvh_the_gioi(o, dg)
        return cache[o.name]

    xuyen = {}
    for r in roots:
        lows = [bv(o)[1][0].z for o in phan[r.name] if bv(o)[0] is not None]
        day_r = min(lows) if lows else None          # đáy người: 3 cm dưới cùng là chuyện chạm sàn
        for a in phan[r.name]:
            la_chan = any(k in a.name for k in CHAN)
            if la_chan and not ca_chan:
                continue
            if any(b in a.name for b in bo_qua) or any(b in a.name for b in cam_tay):
                continue
            la_tay = any(k in a.name for k in TAY)
            ta, ba = bv(a)
            if ta is None:
                continue
            for o in vis:
                if cua.get(o.name) == r.name:
                    continue
                bq = any(b in o.name for b in bo_qua)
                if bq and la_tay:
                    continue                       # đồ cầm, mặt tựa tay: tay được chạm
                lo, hi = _hop(o)
                if _tach(ba[0], ba[1], lo, hi):
                    continue
                tb, db = bv(o)
                if tb is None:
                    continue
                cap = ta.overlap(tb)
                n = len(cap)
                if n < nguong:
                    continue
                if la_chan or bq or any(k in o.name for k in NEN):
                    sau = do_sau(ta, ba, tb, db, cap, bo_day=(day_r + DAY_CHAN) if la_chan and day_r is not None else None)
                    if sau <= (SAU_BO_QUA if bq else SAU_CHO_PHEP):
                        continue
                else:
                    sau = do_sau(ta, ba, tb, db, cap)
                k = tuple(sorted((a.name, o.name))) if o.name in cua else (a.name, o.name)
                if k not in xuyen or xuyen[k][0] < n:
                    xuyen[k] = (n, round(sau * 100, 1))
    che = []
    if cam is not None:
        from bpy_extras.object_utils import world_to_camera_view
        sc = bpy.context.scene
        goc = cam.matrix_world.translation
        for r in roots:
            dau = [o for o in phan[r.name] if "Dau" in o.name or "Head" in o.name]
            if dau:
                lo, hi = _hop(dau[0])
                dich = (lo + hi) / 2
            else:
                los = [_hop(o) for o in phan[r.name]] or [_hop(r)]
                lo = Vector([min(b[0][j] for b in los) for j in range(3)])
                hi = Vector([max(b[1][j] for b in los) for j in range(3)])
                dich = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + 0.85 * (hi.z - lo.z)))
            v = world_to_camera_view(sc, cam, dich)
            if not (0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0):
                continue                         # nhân vật ngoài khung: không xét che
            huong = dich - goc
            ok, _, _, _, ob, _ = sc.ray_cast(dg, goc, huong.normalized(), distance=huong.length - 0.05)
            if ok and ob is not None and cua.get(ob.name) != r.name and not any(b in ob.name for b in bo_qua):
                che.append((r.name, ob.name))
    return {"xuyen": sorted(((k[0], k[1], n, d) for k, (n, d) in xuyen.items()), key=lambda x: -x[2]), "che": che}


def _goc_cha(o):
    while o.parent is not None:
        o = o.parent
    return o


def soi_canh(cam=None, bo_qua=(), roots=(), sau_toi_thieu=SAU_CANH):
    """Vật cảnh xuyên vật cảnh (cây đâm vào cây, bụi cây đâm vào tường, ghế cắm vào bàn) sâu > 5 cm.
    Chỉ soi vật đang hiện, nằm trong khung máy (nếu có cam), nhỏ hơn 8 m, không phải đất/đường/nước;
    hai vật cùng một gốc cha (thân và tán của một cây, cửa sổ của một nhà) không tính."""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    nguoi = {o.name for r in roots for o in _con_chau(r)}
    ds = []
    for o in bpy.data.objects:
        if not _hien(o) or o.name in nguoi or any(b in o.name for b in tuple(bo_qua) + NEN):
            continue
        lo, hi = _hop(o)
        if max(hi - lo) > CANH_TO:
            continue
        if cam is not None:
            goc = [Vector((x, y, z)) for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)] + [(lo + hi) / 2]
            if not any(0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0 for v in (world_to_camera_view(sc, cam, p) for p in goc)):
                continue
        ds.append((o, lo, hi, _goc_cha(o)))
    cache, out = {}, []

    def bv(o):
        if o.name not in cache:
            cache[o.name] = _bvh_the_gioi(o, dg)
        return cache[o.name]
    for i in range(len(ds)):
        a, la, ha, ga = ds[i]
        for b, lb, hb, gb in ds[i + 1:]:
            if ga is gb or _tach(la, ha, lb, hb):
                continue
            ta, da = bv(a)
            tb, db = bv(b)
            if ta is None or tb is None:
                continue
            cap = ta.overlap(tb)
            if len(cap) < 3:
                continue
            sau = do_sau(ta, da, tb, db, cap)
            if sau > sau_toi_thieu:
                out.append((a.name, b.name, round(sau * 100, 1)))
    return sorted(out, key=lambda x: -x[2])


def run(nhan_vat, khung=None, cam=False, bo_qua=(), ca_chan=True, nguong=3, canh=False):
    sc = bpy.context.scene
    roots = []
    for t in nhan_vat:
        if t in bpy.data.objects:
            roots.append(bpy.data.objects[t])
        else:                                    # tiền tố: lấy các object gốc (không có cha) khớp tên
            roots += [o for o in bpy.data.objects if o.name.startswith(t) and o.parent is None]
    roots = list(dict.fromkeys(roots))
    kq = {}
    for f in (khung or [sc.frame_current]):
        sc.frame_set(f)
        r = soi(roots, sc.camera if cam else None, bo_qua, ca_chan, nguong)
        if canh:
            r["canh"] = soi_canh(sc.camera if cam else None, bo_qua, roots)
            for a, b, d in r["canh"][:15]:
                print(f"@@XUYEN_CANH khung {f}: {a} <-> {b} sâu {d} cm", flush=True)
        kq[f] = r
        for a, b, n, d in r["xuyen"][:15]:
            print(f"@@XUYEN khung {f}: {a} <-> {b} ({n}, sâu {d} cm)", flush=True)
        for a, b in r["che"]:
            print(f"@@CHE khung {f}: {b} che {a}", flush=True)
    tong = sum(len(r["xuyen"]) + len(r["che"]) + len(r.get("canh", ())) for r in kq.values())
    print(f"@@TONG {len(roots)} nhân vật, {len(kq)} khung, {tong} lỗi cần xem", flush=True)
    return kq


def _tu_thu():
    """Cảnh thử: 2 'người' hộp đứng sát nhau + 1 bức tường xuyên tay + 1 người che."""
    sc = bpy.context.scene
    for o in list(sc.objects):                  # chỉ chạy ở chế độ nền -b: dọn khối mặc định
        bpy.data.objects.remove(o)

    def hop(ten, loc, kich, cha=None):
        me = bpy.data.meshes.new(ten)
        import bmesh
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o)
        o.location = loc; o.scale = kich
        if cha:
            o.parent = cha
        return o

    def nguoi(ten, x, y):
        r = bpy.data.objects.new(ten, None); sc.collection.objects.link(r); r.location = (x, y, 0)
        hop(ten + "_Than", (0, 0, 1.2), (0.5, 0.3, 0.7), r)
        hop(ten + "_Dau", (0, 0, 1.85), (0.4, 0.4, 0.4), r)
        hop(ten + "_Tay_P", (0.4, 0, 1.2), (0.2, 0.2, 0.7), r)
        hop(ten + "_Chan_T", (-0.12, 0, 0.45), (0.22, 0.25, 0.9), r)
        return r
    nguoi("A", 0, 0); nguoi("B", 0.55, 0)          # tay phải A lọt vào thân B
    nguoi("C", 3, 0); hop("Tuong", (3.45, 0, 1.2), (0.1, 2, 2.4))   # tay C xuyên tường
    nguoi("D", 0, -3); nguoi("E", 0, -4.5)         # E đứng giữa máy (y -9) và D: E che D
    hop("San", (0, 0, -0.05), (20, 20, 0.1))
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    cam.location = (0, -9, 1.85); cam.rotation_euler = (1.5708, 0, 0); sc.camera = cam
    # tập 5 (18/12): nằm xuyên võng (võng trong bo_qua vẫn bắt khi lún sâu), chân xuyên phao, đứng trên bậc không báo,
    # đồ cầm tay không báo, hai cây xuyên nhau
    F = nguoi("F", 6, 0); hop("Vong", (6, 0, 1.2), (1.2, 1.2, 0.02))            # tấm võng cắt ngang thân F
    G = nguoi("G", 9, 0); hop("Phao", (9.12, 0, 0.45), (0.6, 0.3, 0.15))      # phao cắt ngang ống chân G
    H = nguoi("H", 12, 0); H.location.z = 0.2; hop("Bac", (12, 0, 0.1), (1, 1, 0.21))   # đứng trên bậc, lún 0,5 cm
    I = nguoi("I", 15, 0); hop("Thuoc", (15.4, 0, 0.9), (0.05, 0.05, 0.5))     # thước đang cầm, xuyên bàn tay
    for nm, x, y in (("Cay1", 18.0, 0.0), ("Cay2", 18.5, 0.13)):
        ca = bpy.data.objects.new(nm, None); sc.collection.objects.link(ca); ca.location = (x, y, 0.1 * y)
        hop(nm + "_Than", (0, 0, 1), (0.3, 0.3, 2), ca); hop(nm + "_Tan", (0, 0, 2.3), (1.2, 1.2, 1.2), ca)
    kq = run(["A", "B", "C", "D", "E", "F", "G", "H", "I"], cam=True, bo_qua=("San", "Vong", "Phao"), canh=True)
    r = kq[sc.frame_current]
    cap = {tuple(sorted(x[:2])) for x in r["xuyen"]}
    assert ("A_Tay_P", "B_Than") in cap, r
    assert any(x[0] == "C_Tay_P" and x[1] == "Tuong" for x in r["xuyen"]), r
    assert ("D", "E_Dau") in r["che"] or ("E", "D_Dau") in r["che"], r
    assert any(x[0] == "F_Than" and x[1] == "Vong" and x[3] > 3 for x in r["xuyen"]), r
    assert any(x[0] == "G_Chan_T" and x[1] == "Phao" for x in r["xuyen"]), r
    assert not any(x[0].startswith("H_") for x in r["xuyen"]), r
    r2 = soi([bpy.data.objects["I"]], cam_tay=("Thuoc",))
    assert not r2["xuyen"], r2
    assert r["canh"] == [], r["canh"]                 # hai cây ngoài khung máy: không soi
    rc = soi_canh(None, ("San",), [bpy.data.objects[t] for t in "ABCDEFGHI"])
    assert any({"Cay1_Tan", "Cay2_Tan"} == {a, b} for a, b, d in rc), rc
    assert not any("Than" in a and "Tan" in b and a[:4] == b[:4] for a, b, d in rc), rc   # thân + tán cùng một cây
    print("@@TU_THU OK", flush=True)


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def lay(k, mac=None):
        return av[av.index(k) + 1] if k in av else mac
    if "--tu-thu" in av:
        _tu_thu()
    else:
        nv = [s for s in (lay("--nhan-vat", "") or "").split(",") if s]
        if not nv:
            sys.exit("Thiếu --nhan-vat (tên object gốc của từng nhân vật, cách nhau dấu phẩy)")
        kh = [int(s) for s in lay("--khung", "").split(",") if s] or None
        bq = tuple(s for s in (lay("--bo-qua", "") or "").split(",") if s)
        kq = run(nv, kh, "--cam" in av, bq, "--bo-chan" not in av, int(lay("--nguong", "3")), "--canh" in av)
        if lay("--json"):
            json.dump({str(k): v for k, v in kq.items()}, open(lay("--json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
