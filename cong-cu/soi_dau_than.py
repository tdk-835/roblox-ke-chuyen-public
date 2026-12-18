"""Soi ĐẦU RỜI THÂN (khe cổ) trong cảnh Blender trước khi render (bài học tập 5, 17/12/2026).

Anh xem bản 360p tập 5 (bảng soát cuối đã báo ĐẠT) và chửi: "tại sao đầu lại rời cơ thể". Avatar dựng
bằng khối rời: thân (Than), cổ (Co), đầu (Dau) là các object riêng, đầu và cổ thường gắn vào GỐC nhân vật
chứ không gắn vào thân. Khi thân cúi, lắc, nghiêng (tư thế, lớp cử động "sống") mà đầu không theo, hoặc đầu
nghiêng/ngửa quanh TÂM đầu thay vì quanh cổ, thì giữa cổ và đầu (hoặc cổ và thân) hở ra một khe nhìn thấy.
Mắt soát dễ bỏ sót ở cỡ điện thoại, nên đo bằng số:

  CỔ–ĐẦU:  lấy vành trên của cổ (các đỉnh cao nhất theo trục cổ), bắn tia dọc trục cổ lên phía đầu.
           Khe = khoảng cách tới mặt đầu (đỉnh đã nằm trong đầu = 0). Khe lớn nhất > 1,2 cm -> ROI.
  CỔ–THÂN: vành dưới của cổ bắn tia xuống thân, như trên.
  Không có cổ: vành dưới của đầu bắn tia xuống thân.
  Đỉnh nằm ngoài khối thì khe = khoảng cách tới mặt gần nhất. Mọi tia trượt (đầu trượt hẳn khỏi cổ) -> "không chạm".
  (Ở tư thế gốc của bộ avatar mau-tap-2 khe cổ–đầu là 0,5 cm, cổ cắm sẵn 2 cm trong thân.)

Chạy độc lập (cảnh đã keyframe sẵn trong .blend):
  blender -b canh.blend --factory-startup -P soi_dau_than.py -- --nhan-vat Kay,Me,DAN_ --khung 1,48,96 --cam
    --nhan-vat  tên (hoặc tiền tố) object GỐC từng nhân vật
    --khung     các khung cần soi (15% / 50% / 85% mỗi góc máy)
    --cam       chỉ xét nhân vật có đầu trong khung máy
    --nguong    khe cho phép, mét (mặc định 0.012)
  Thử nhanh không cần file: blender -b --factory-startup -P soi_dau_than.py -- --tu-thu

Dùng trong script quay (mau-tap-2 đã gọi sẵn trong --soi, dòng @@DAU):
  import soi_dau_than
  kq = soi_dau_than.soi([kay_root, me_root], cam=scene.camera)
  # kq["roi"] = [(tên nhân vật, "Co-Dau" | "Co-Than" | "Dau-Than", khe m hoặc None), ...]

Cách sửa: cho đầu và cổ đi theo thân. Xoay đầu quanh khớp cổ (đáy đầu), không quanh tâm đầu; thân cúi/lắc
bao nhiêu thì cổ + đầu xoay cùng quanh khớp vai-cổ bấy nhiêu (hoặc gắn cha Dau, Co vào Than với
matrix_parent_inverse đúng). Nghiêng/ngửa đầu tối đa khoảng 10°. Xong soi lại cả 3 khung của góc.
"""
import sys, json
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

NGUONG = 0.012
TEN = {"Dau": ("Dau", "Head"), "Co": ("Co", "Neck"), "Than": ("Than", "Torso")}


def _con_chau(ob):
    out = [ob]
    for c in ob.children:
        out += _con_chau(c)
    return out


def _hien(o):
    return (o.type == 'MESH' and not o.hide_render and o.visible_get()
            and not any(c.hide_render for c in o.users_collection))


def _bo_phan(r):
    """tìm Than, Co, Dau theo HẬU TỐ tên (phần sau tên gốc), không theo tên người"""
    out = {}
    for o in _con_chau(r):
        if not _hien(o):
            continue
        hau = o.name[len(r.name):].lstrip("_.") if o.name.startswith(r.name) else o.name.rsplit("_", 1)[-1]
        hau = hau.split(".")[0]
        for k, ds in TEN.items():
            if hau in ds and k not in out:
                out[k] = o
    return out


def _luoi(o, dg):
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    mw = oe.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    ps = [tuple(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    return vs, ps, mw


def _vanh(vs, truc, tren=True, day=0.006):
    """các đỉnh ở mút trên (hoặc dưới) theo trục"""
    ds = [v.dot(truc) for v in vs]
    m = max(ds) if tren else min(ds)
    return [v for v, d in zip(vs, ds) if abs(d - m) <= day]


def _ban(bvh, p, huong):
    """bắn tia; trượt thì bắn lại với 3 độ lệch rất nhỏ (<1 mm) vuông góc với tia rồi mới coi là trượt.
    (Luồng tập 4, 18/12/2026: thân cúi 20–35°, tia từ đỉnh mép cổ lướt đúng mép lưới đầu nên trả trượt,
    rơi xuống nhánh find_nearest và báo khe giả 1,5–2,6 cm dù các khối gắn cứng.)"""
    loc, n, i, d = bvh.ray_cast(p - huong * 0.0005, huong, 3.0)
    if loc is not None:
        return loc, n, i, d
    a = huong.orthogonal().normalized()
    b = huong.cross(a).normalized()
    for lech in (a * 0.0007, b * 0.0007, (-a - b) * 0.0005):
        loc, n, i, d = bvh.ray_cast(p + lech - huong * 0.0005, huong, 3.0)
        if loc is not None:
            return loc, n, i, d
    return None, None, None, None


def _khe(diem, huong, bvh, gan_nhat=False):
    """khe lớn nhất từ các điểm, bắn theo huong tới mặt bvh. Điểm đã ở trong = 0. Trượt -> None.
    gan_nhat=True: khe NHỎ nhất (đầu không cổ đặt trên thân: đáy đầu bo tròn, chạm ở một chỗ là liền)."""
    if gan_nhat:
        ks = [_khe([p], huong, bvh) for p in diem]
        ks = [k for k in ks if k is not None]
        return min(ks) if ks else None
    xa = 0.0
    truot = True
    for p in diem:
        loc, n, _i, d = _ban(bvh, p, huong)
        if loc is not None and n.dot(huong) > 0:     # trúng mặt trong: điểm nằm trong khối
            truot = False
            continue
        if loc is not None and d <= 0.1:
            truot = False
        gan = bvh.find_nearest(p)                    # điểm ở ngoài: khe = khoảng cách tới mặt gần nhất
        if gan[0] is not None:
            xa = max(xa, (gan[0] - p).length)
    return None if truot and xa > 0.05 else xa


def soi(roots, cam=None, nguong=NGUONG):
    """Soi khung hiện tại. Trả {"roi": [(tên, cặp, khe)]}"""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    sc = bpy.context.scene
    roi = []
    for r in roots:
        if r.hide_render:
            continue
        bp = _bo_phan(r)
        if "Dau" not in bp or "Than" not in bp:
            continue
        L = {k: _luoi(o, dg) for k, o in bp.items()}
        if cam is not None:
            from bpy_extras.object_utils import world_to_camera_view
            tam = sum(L["Dau"][0], Vector()) / max(1, len(L["Dau"][0]))
            c = world_to_camera_view(sc, cam, tam)
            if not (0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0):
                continue
        bvh = {k: BVHTree.FromPolygons(v[0], v[1]) for k, v in L.items() if v[1]}
        cap = []
        if "Co" in L:
            vs, _, mw = L["Co"]
            truc = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
            cap.append(("Co-Dau", _vanh(vs, truc, True), truc, "Dau"))
            cap.append(("Co-Than", _vanh(vs, truc, False), -truc, "Than"))
        else:
            vs, _, mw = L["Dau"]
            truc = (mw.to_3x3() @ Vector((0, 0, 1))).normalized()
            day = _vanh(vs, truc, False)
            tam = sum(day, Vector()) / len(day)
            # chỉ lấy phần đáy gần tâm (bán kính 6 cm), kẻo mép đầu rộng hơn thân báo nhầm
            day = [v for v in day if (v - tam).length <= 0.06] or [tam]
            cap.append(("Dau-Than", day + [min(vs, key=lambda v: v.dot(truc))], -truc, "Than"))
        for ten, diem, huong, dich in cap:
            if dich not in bvh or not diem:
                continue
            k = _khe(diem, huong, bvh[dich], gan_nhat=(ten == "Dau-Than"))
            if k is None or k > nguong:
                roi.append((r.name, ten, None if k is None else round(k, 3)))
    return {"roi": roi}


def _lay_goc(ten_ds):
    out = []
    for t in ten_ds:
        if t in bpy.data.objects:
            out.append(bpy.data.objects[t])
        else:
            out += [o for o in bpy.data.objects if o.name.startswith(t) and o.parent is None]
    return list(dict.fromkeys(out))


def run(nhan_vat, khung=None, cam=False, nguong=NGUONG):
    sc = bpy.context.scene
    roots = _lay_goc(nhan_vat)
    kq = {}
    for f in (khung or [sc.frame_current]):
        sc.frame_set(f)
        r = soi(roots, sc.camera if cam else None, nguong)
        kq[f] = r
        for a, cap, k in r["roi"]:
            kk = "không chạm" if k is None else f"hở {k * 100:.1f} cm"
            print(f"@@DAU_ROI khung {f}: {a} {cap} {kk}", flush=True)
    tong = sum(len(r["roi"]) for r in kq.values())
    print(f"@@TONG {len(roots)} nhân vật, {len(kq)} khung, {tong} lỗi đầu rời thân", flush=True)
    return kq


def _tu_thu():
    """Avatar khối: thân hộp, cổ trụ, đầu trụ (đáy đầu cách đỉnh cổ 0,5 cm như mau-tap-2), đầu+cổ gắn GỐC.
    Đúng: đứng thẳng, quay đầu, gật nhẹ 6° quanh cổ. Sai: nghiêng đầu 20° quanh TÂM đầu, thân cúi 25°
    mà đầu không theo, đầu trượt hẳn khỏi cổ."""
    import bmesh, math
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o)

    def mesh(ten, tao, loc, cha, rot=(0, 0, 0)):
        me = bpy.data.meshes.new(ten)
        bm = bmesh.new(); tao(bm); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o)
        o.parent = cha; o.location = loc; o.rotation_euler = rot
        return o

    def hop(sx, sy, sz, dz=0.0):
        def f(bm):
            bmesh.ops.create_cube(bm, size=1.0)
            bmesh.ops.scale(bm, vec=(sx, sy, sz), verts=bm.verts)
            bmesh.ops.translate(bm, vec=(0, 0, dz), verts=bm.verts)
        return f

    def tru(r, h, dz):
        def f(bm):
            bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=r, radius2=r, depth=h)
            bmesh.ops.translate(bm, vec=(0, 0, dz), verts=bm.verts)
        return f

    HIP, TH, HH = 0.8, 0.6, 0.34

    def nguoi(ten, x):
        r = bpy.data.objects.new(ten, None); sc.collection.objects.link(r); r.location = (x, 0, 0)
        th = mesh(ten + "_Than", hop(0.5, 0.28, TH, TH / 2), (0, 0, HIP), r)       # gốc thân = hông
        co = mesh(ten + "_Co", tru(0.066, 0.05, 0.005), (0, 0, HIP + TH), r)        # z -0.02..0.03
        dau = mesh(ten + "_Dau", tru(0.18, HH, 0), (0, 0, HIP + TH + 0.035 + HH / 2), r)
        return r, th, co, dau

    nguoi("A_Dung", 0)
    _, _, co, dau = nguoi("B_QuayDau", 1)
    dau.rotation_euler.z = math.radians(40); co.rotation_euler.z = math.radians(40)
    _, _, co, dau = nguoi("C_GatNhe", 2)                       # gật 6° quanh khớp cổ (đáy cổ): đúng
    goc = Vector((0, 0, HIP + TH - 0.02))
    for o in (co, dau):
        v = o.location - goc
        o.location = goc + Vector((0, v.y * math.cos(0.105) - v.z * math.sin(0.105), v.y * math.sin(0.105) + v.z * math.cos(0.105)))
        o.rotation_euler.x = 0.105
    _, _, _, dau = nguoi("D_NghiengTamDau", 3)                 # nghiêng 20° quanh TÂM đầu: hở khe
    dau.rotation_euler.y = math.radians(20)
    _, th, _, _ = nguoi("E_ThanCui", 4)                        # thân cúi 25° quanh hông, đầu đứng yên
    th.rotation_euler.x = math.radians(25)
    _, _, _, dau = nguoi("F_DauTruot", 5)                      # đầu trượt 25 cm ra trước
    dau.location.y -= 0.25

    # G, H: cổ lọt sâu 1,5 cm trong đầu, thân + cổ + đầu gắn cứng rồi cúi 21° (+ gật 8°) và 35° quanh hông: đúng
    # (trước vá _ban: báo khe giả 2,4 và 1,5 cm, luồng tập 4 18/12/2026)
    for ten_, cui, gat in (("G_Cui21Gat8", 21, 8), ("H_Cui35", 35, 0)):
        _, th, co, dau = nguoi(ten_, 6 if cui == 21 else 7)
        dau.location.z -= 0.05                                   # đáy đầu thấp hơn đỉnh cổ 1,5 cm
        bpy.context.view_layer.update()
        for o in (co, dau):
            mw = o.matrix_world.copy(); o.parent = th; o.matrix_world = mw
        if gat:
            goc = co.matrix_world.translation.copy()
            for o in (co, dau):
                mw = o.matrix_world.copy()
                from mathutils import Matrix
                R = Matrix.Translation(goc) @ Matrix.Rotation(math.radians(gat), 4, 'X') @ Matrix.Translation(-goc)
                o.matrix_world = R @ mw
        th.rotation_euler.x = math.radians(cui)

    # I, K: không cổ (luật 17–18/12): đầu đặt thẳng lên thân thì đúng; đầu hở 3 cm trên thân thì lỗi
    for ten_, ho in (("I_KhongCoLien", 0.0), ("K_KhongCoHo", 0.03)):
        _, _, co, dau = nguoi(ten_, 8 if ho == 0 else 9)
        bpy.data.objects.remove(co)
        dau.location.z = HIP + TH + HH / 2 + ho

    kq = run(["A_", "B_", "C_", "D_", "E_", "F_", "G_", "H_", "I_", "K_"])
    r = kq[sc.frame_current]["roi"]
    ten = {a for a, _, _ in r}
    assert ten == {"D_NghiengTamDau", "E_ThanCui", "F_DauTruot", "K_KhongCoHo"}, r
    assert any(a == "E_ThanCui" and c == "Co-Than" for a, c, _ in r), r
    assert any(a == "D_NghiengTamDau" and c == "Co-Dau" and k and k > NGUONG for a, c, k in r), r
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
            sys.exit("Thiếu --nhan-vat")
        kh = [int(s) for s in (lay("--khung", "") or "").split(",") if s] or None
        kq = run(nv, kh, "--cam" in av, float(lay("--nguong", NGUONG)))
        if lay("--json"):
            json.dump({str(k): v for k, v in kq.items()}, open(lay("--json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
