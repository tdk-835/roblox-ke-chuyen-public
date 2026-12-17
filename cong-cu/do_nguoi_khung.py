"""Đo NGƯỜI TRONG KHUNG: mỗi góc máy có người không, người to cỡ nào (bài học tập 2, 17/12/2026).

Anh so tập 2 "Nhà cao người thấp" với kênh mẫu và bắt: khung của mình nhiều cảnh không người, người nhỏ và xa,
ít cảnh hai người nói chuyện. Đếm bằng mắt 1 khung mỗi 3 giây trên 3 video kênh mẫu (157 khung):
  người TO (cao ≥ nửa khung): 23–53% thời lượng, giữa 43%
  KHÔNG người: 13–30%, phần lớn là cận biển/đạo cụ; cảnh trơn (không người, không biển) chỉ 4–14%
Tập 2 bản đầu đo ra: to 23%, không người 32% (cảnh trơn 23%, phần lớn là góc drone bay trên phố).

Cách đo (trong Blender, cảnh dựng bằng code): ở 15/50/85% mỗi góc, chiếu hộp bao từng nhân vật lên khung,
lấy chiều cao phần nằm trong khung. Nhân vật chỉ tính khi ĐẦU nằm trong khung và tia từ máy tới đầu không
vướng vật đang hiện (vật ẩn khi render được bỏ qua). Mỗi góc lấy trung vị 3 thời điểm.
  h  = chiều cao (phần khung) của người to nhất     so = số người cao ≥ 8% khung
Hạng: TO h ≥ 0,5 | VỪA 0,25–0,5 | NHỎ 0,08–0,25 | KHÔNG h < 0,08

Dùng trong vòng lặp góc máy:
  import do_nguoi_khung as DN
  ds, che = DN.do(scene.camera, nhan_vat, dau=lambda r: r["dau"].matrix_world.translation, scene=sc)
  # ds = [(0.62, "Kay"), (0.31, "Me"), ...] xếp từ to tới nhỏ; che = {"Dan3": "Cot_Den"}
  hoặc đo gọn cả góc (15/50/85%):  kq[gid] = dict(dur=giay, **DN.do_goc(cam, nhan_vat, dau, f0, f1, dat_khung=...))
  lưu {góc: {"dur": giây, "h": .., "ai": .., "so": ..}} ra nguoi.json, rồi chấm:

  python do_nguoi_khung.py tong nguoi.json [--dao-cu 01c,03b,...]
    --dao-cu: các góc KHÔNG người mà cố ý là cận biển/đạo cụ (Kênh mẫu có 5–11%); số còn lại là cảnh trơn.
  Thử nhanh trong Blender: blender -b --factory-startup -P do_nguoi_khung.py -- --tu-thu

Đạt (chuẩn kênh mẫu): TO ≥ 40% thời lượng; KHÔNG ≤ 22%; cảnh trơn ≤ 10%; NHỎ ≤ 12%.
Cách sửa góc thua: đưa máy xuống ngang người và lại gần (cách 0,9–2,3 m, tiêu cự 20–28), để người ở tiền cảnh
chiếm nửa khung, phía sau là nhà/tháp/đám đông; góc drone bay trên phố thay bằng máy thấp lướt theo người đi;
góc hai người nói chuyện đặt máy qua vai người này nhìn người kia.
"""
import sys, json

TO, VUA, NHO = 0.5, 0.25, 0.08
DAT = dict(to=0.40, khong=0.22, tron=0.10, nho=0.12)


def hang(h):
    return "to" if h >= TO else "vua" if h >= VUA else "nho" if h >= NHO else "khong"


def do(cam, nhan_vat, dau, scene=None, nguong_che=0.35):
    """chiếu từng nhân vật lên khung camera ở khung hiện tại; trả (danh sách (h, tên) to→nhỏ, {tên: vật che})"""
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view as w2c
    sc = scene or bpy.context.scene
    dg = bpy.context.evaluated_depsgraph_get()
    an = set()

    def walk(c, a):
        a = a or c.hide_render
        if a: an.add(c.name)
        for k in c.children: walk(k, a)
    walk(sc.collection, False)

    def hien(ob):
        return (not ob.hide_render) and any(c.name not in an for c in ob.users_collection)

    o_ = cam.matrix_world.translation.copy()
    ds, che = [], {}
    for r in nhan_vat:
        obs = [o for o in [r] + list(r.children_recursive) if o.type == 'MESH' and hien(o)]
        if not obs: continue
        hd = Vector(dau(r))
        vh = w2c(sc, cam, hd)
        if not (vh.z > 0.05 and -0.02 <= vh.x <= 1.02 and -0.02 <= vh.y <= 1.02): continue
        dn_, ga_, bi_che = (hd - o_).normalized(), o_.copy(), None
        for _ in range(40):
            hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, ga_, dn_, distance=max(0.0, (hd - ga_).length - nguong_che))
            if not hit: break
            if not hien(ob):
                ga_ = loc + dn_ * 0.002; continue
            cha = ob
            while cha is not None and cha != r: cha = cha.parent
            if cha is None and not ob.name.startswith(r.name + "_"):
                bi_che = ob.name
            break
        if bi_che:
            che[r.name] = bi_che; continue
        ys = []
        for o in obs:
            oe = o.evaluated_get(dg)
            for c in oe.bound_box:
                v = w2c(sc, cam, oe.matrix_world @ Vector(c))
                if v.z > 0.05: ys.append(v.y)
        if ys:
            ds.append((round(max(0.0, min(1.0, max(ys)) - max(0.0, min(ys))), 3), r.name))
    ds.sort(reverse=True)
    return ds, che


def do_goc(cam, nhan_vat, dau, f0, f1, scene=None, dat_khung=None):
    """đo cả một góc (khung f0..f1) ở 15/50/85%; trả {"h", "ai", "so"} để ghi vào nguoi.json (thêm "dur" là giây của góc).
    dat_khung(f): hàm đặt cảnh về khung f (mặc định scene.frame_set) nếu cảnh có chuyển động/biểu cảm tự viết."""
    import bpy
    sc = scene or bpy.context.scene
    dk = dat_khung or sc.frame_set
    mau = []
    for k in (0.15, 0.5, 0.85):
        dk(f0 + int(k * (f1 - f0)))
        mau.append(do(cam, nhan_vat, dau, scene=sc)[0])
    h, ai, so = gop(mau)
    return {"h": h, "ai": ai, "so": so}


def gop(mau):
    """3 lần đo (15/50/85%) của một góc -> (h trung vị, tên người to nhất lúc giữa, số người trung vị)"""
    hs = sorted(m[0][0] if m else 0.0 for m in mau)
    so = sorted(sum(1 for h, _ in m if h >= NHO) for m in mau)
    giua = mau[len(mau) // 2]
    return hs[len(hs) // 2], (giua[0][1] if giua else "-"), so[len(so) // 2]


def tong(path, dao_cu=()):
    d = json.load(open(path, encoding="utf-8"))
    T = sum(v["dur"] for v in d.values()) or 1.0
    giay = dict(to=0.0, vua=0.0, nho=0.0, khong=0.0)
    ds = dict(to=[], vua=[], nho=[], khong=[])
    tron = 0.0
    for g, v in sorted(d.items()):
        k = hang(v["h"])
        giay[k] += v["dur"]; ds[k].append(g)
        if k == "khong" and g not in dao_cu: tron += v["dur"]
    pt = {k: giay[k] / T for k in giay}
    print(f"{len(d)} góc, {T:.1f} s")
    ten = dict(to="TO (≥½ khung)", vua="VỪA (¼–½)", nho="NHỎ (8–25%)", khong="KHÔNG người")
    for k in ("to", "vua", "nho", "khong"):
        print(f"  {ten[k]:15s} {pt[k]*100:5.1f}% thời lượng  {len(ds[k]):3d} góc: {','.join(ds[k])}")
    print(f"  cảnh trơn (không người, không phải cận biển/đạo cụ): {tron/T*100:.1f}%")
    kq = [("TO ≥ 40% (Kênh mẫu 23–53, giữa 43)", pt["to"] >= DAT["to"]),
          ("KHÔNG ≤ 22% (Kênh mẫu 13–30)", pt["khong"] <= DAT["khong"]),
          ("cảnh trơn ≤ 10% (Kênh mẫu 4–14)", tron / T <= DAT["tron"]),
          ("NHỎ ≤ 12% (Kênh mẫu ~9)", pt["nho"] <= DAT["nho"])]
    for t, ok in kq:
        print(f"  {'ĐẠT ' if ok else 'CHƯA'} {t}")
    hai = sum(v["dur"] for v in d.values() if v.get("so", 0) >= 2) / T
    print(f"  có ≥2 người rõ (cao ≥8% khung): {hai*100:.1f}% thời lượng")
    return all(ok for _, ok in kq)


def _tu_thu():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    bpy.ops.object.camera_add(location=(0, -2.5, 0.9), rotation=(1.5708, 0, 0))
    cam = bpy.context.object; sc.camera = cam; cam.data.lens = 28
    nv = []
    for i, (x, y) in enumerate([(0, 0), (1.2, 6)]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, 0.9)); b = bpy.context.object
        b.scale = (0.4, 0.25, 1.8); b.name = f"NV{i}"; nv.append(b)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(1.2, 4.0, 1.5)); bpy.context.object.name = "TuongChe"
    ds, che = do(cam, nv, dau=lambda r: r.location + __import__("mathutils").Vector((0, 0, 0.8)), scene=sc)
    print("do:", ds, "che:", che)
    assert ds and ds[0][1] == "NV0" and ds[0][0] > 0.5, ds
    assert che.get("NV1") == "TuongChe", che
    g = do_goc(cam, nv, dau=lambda r: r.location + __import__("mathutils").Vector((0, 0, 0.8)), f0=1, f1=24, scene=sc)
    print("do_goc:", g, "hạng:", hang(g["h"]))
    assert g["ai"] == "NV0" and hang(g["h"]) == "to" and g["so"] == 1, g
    print("TU_THU OK")


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if "--tu-thu" in av:
        _tu_thu()
    elif av and av[0] == "tong":
        dc = av[av.index("--dao-cu") + 1].split(",") if "--dao-cu" in av else ()
        sys.exit(0 if tong(av[1], dc) else 1)
    else:
        print(__doc__)
