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
    --ca-chan   soi cả bàn chân/giày (mặc định bỏ, vì chân chạm sàn là bình thường)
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
    return BVHTree.FromPolygons(vs, ps), (lo, hi)


def _hop(o):
    bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
    return (Vector([min(v[j] for v in bb) for j in range(3)]),
            Vector([max(v[j] for v in bb) for j in range(3)]))


def _tach(lo1, hi1, lo2, hi2):
    return any(hi1[j] < lo2[j] or lo1[j] > hi2[j] for j in range(3))


def soi(roots, cam=None, bo_qua=(), ca_chan=False, nguong=3):
    """Soi khung hiện tại. roots: object gốc từng nhân vật. Trả dict xuyen/che."""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    cua = {}                                   # tên mesh -> tên nhân vật sở hữu
    phan = {}
    for r in roots:
        ms = [o for o in _con_chau(r) if _hien(o)]
        phan[r.name] = ms
        for o in _con_chau(r):
            cua[o.name] = r.name
    vis = [o for o in bpy.data.objects if _hien(o) and not any(b in o.name for b in bo_qua)]
    cache = {}

    def bv(o):
        if o.name not in cache:
            cache[o.name] = _bvh_the_gioi(o, dg)
        return cache[o.name]

    xuyen = {}
    for r in roots:
        for a in phan[r.name]:
            if not ca_chan and any(k in a.name for k in CHAN):
                continue
            if any(b in a.name for b in bo_qua):
                continue
            ta, ba = bv(a)
            if ta is None:
                continue
            for o in vis:
                if cua.get(o.name) == r.name:
                    continue
                lo, hi = _hop(o)
                if _tach(ba[0], ba[1], lo, hi):
                    continue
                tb, _ = bv(o)
                if tb is None:
                    continue
                n = len(ta.overlap(tb))
                if n >= nguong:
                    k = tuple(sorted((a.name, o.name))) if o.name in cua else (a.name, o.name)
                    xuyen[k] = max(xuyen.get(k, 0), n)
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
    return {"xuyen": sorted(((k[0], k[1], n) for k, n in xuyen.items()), key=lambda x: -x[2]), "che": che}


def run(nhan_vat, khung=None, cam=False, bo_qua=(), ca_chan=False, nguong=3):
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
        kq[f] = r
        for a, b, n in r["xuyen"][:15]:
            print(f"@@XUYEN khung {f}: {a} <-> {b} ({n})", flush=True)
        for a, b in r["che"]:
            print(f"@@CHE khung {f}: {b} che {a}", flush=True)
    tong = sum(len(r["xuyen"]) + len(r["che"]) for r in kq.values())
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
    kq = run(["A", "B", "C", "D", "E"], cam=True, bo_qua=("San",))
    r = kq[sc.frame_current]
    cap = {tuple(sorted(x[:2])) for x in r["xuyen"]}
    assert ("A_Tay_P", "B_Than") in cap, r
    assert any(x[0] == "C_Tay_P" and x[1] == "Tuong" for x in r["xuyen"]), r
    assert ("D", "E_Dau") in r["che"] or ("E", "D_Dau") in r["che"], r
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
        kq = run(nv, kh, "--cam" in av, bq, "--ca-chan" in av, int(lay("--nguong", "3")))
        if lay("--json"):
            json.dump({str(k): v for k, v in kq.items()}, open(lay("--json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
