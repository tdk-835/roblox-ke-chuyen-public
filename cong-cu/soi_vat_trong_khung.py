"""Dò xem một vật (biển chữ, đạo cụ) có lọt vào khung máy quay không, để sửa vật đó xong chỉ render lại đúng các góc thấy nó.

Bài học tập 2 (17/12/2026): anh xem bản đã duyệt rồi bảo "Sửa nhà ta thành nhà Kay đi" (biển trong nhà ghi
"NHÀ TA: 1 TẦNG"). Dò cả 102 góc bằng công cụ này ra 8 góc thấy biển; render lại 8 góc mất 7 phút thay vì 80 phút.

Cách dò: lấy lưới điểm trên mặt trước của vật (mặc định 5x3, theo hộp bao cục bộ, mặt z lớn nhất như chữ Text),
chiếu vào khung máy; điểm nào nằm trong khung thì bắn tia từ máy tới điểm đó, tia chạm chính vật (hoặc vật cha,
ví dụ tấm bảng) hoặc không chạm gì trước điểm thì tính là thấy. Vật đang ẩn khỏi render (của vật, của collection
hoặc collection cha) thì coi như không thấy; các vật ẩn khỏi render khác được tạm ẩn khỏi viewport để khỏi chặn tia.

Dùng trong script dựng cảnh, sau khi đã đặt khung (dat_khung) cho từng thời điểm của góc:
    import soi_vat_trong_khung as SV
    for k in (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95):
        dat_khung(f0 + int(k * (f1 - f0)))
        n, tong, rong = SV.thay(CAM, bpy.data.objects["KayTrong_BienTang_Chu"])
        if n: print(gid, k, n, tong, rong)          # rong = bề ngang vật chiếm trong khung (0..1)
Góc nào có n > 0 ở bất kỳ thời điểm nào thì render lại (chuyển khung cũ ra thư mục khác trước).
Chạy thử không cần file: blender -b --factory-startup -P soi_vat_trong_khung.py -- --tu-thu
"""
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view


def _cay_collection(sc):
    cha = {}

    def di(c):
        for ch in c.children:
            cha[ch.name] = c
            di(ch)
    di(sc.collection)
    return cha


def an_render(o, cha):
    if o is None or o.hide_render: return True
    for c in o.users_collection:
        x = c
        while x is not None:
            if x.hide_render: return True
            x = cha.get(x.name)
    return False


def thay(cam, ob, scene=None, nx=5, ny=3, mat="z"):
    """-> (số điểm thấy, tổng điểm, bề ngang chiếm khung). mat: trục mặt trước của vật trong toạ độ cục bộ ('z' cho Text)"""
    sc = scene or bpy.context.scene
    cha = _cay_collection(sc)
    tong = nx * ny
    if an_render(ob, cha) or (ob.parent is not None and an_render(ob.parent, cha)): return 0, tong, 0.0
    bpy.context.view_layer.update()
    an_tam = [o for o in sc.objects if not o.hide_viewport and an_render(o, cha)]
    for o in an_tam: o.hide_viewport = True
    try:
        dg = bpy.context.evaluated_depsgraph_get()
        mw = ob.matrix_world
        bb = [Vector(v) for v in ob.bound_box]
        lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
        ax = "xyz".index(mat); u_, v_ = [i for i in range(3) if i != ax]
        cp = cam.matrix_world.translation
        ten_ok = {ob.name} | ({ob.parent.name} if ob.parent else set())
        n, xs = 0, []
        for i in range(nx):
            for j in range(ny):
                q = Vector(hi)
                q[u_] = lo[u_] + (i + 0.5) / nx * (hi[u_] - lo[u_])
                q[v_] = lo[v_] + (j + 0.5) / ny * (hi[v_] - lo[v_])
                p = mw @ q
                c = world_to_camera_view(sc, cam, p)
                if c.z <= 0 or not (0 <= c.x <= 1 and 0 <= c.y <= 1): continue
                d = p - cp
                ok, loc, _, _, hit, _ = sc.ray_cast(dg, cp, d.normalized(), distance=d.length + 0.2)
                if not ok or hit.name in ten_ok or (loc - cp).length >= d.length - 0.03:
                    n += 1; xs.append(c.x)
        return n, tong, (max(xs) - min(xs)) if xs else 0.0
    finally:
        for o in an_tam: o.hide_viewport = False


def _tu_thu():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cd); sc.collection.objects.link(cam)
    cam.location = (0, -6, 1.5); cam.rotation_euler = (1.5708, 0, 0); sc.camera = cam
    td = bpy.data.curves.new("Chu", "FONT"); td.body = "NHÀ KAY: 1 TẦNG"; td.align_x = 'CENTER'
    chu = bpy.data.objects.new("Chu", td); sc.collection.objects.link(chu)
    chu.location = (0, 0, 1.5); chu.rotation_euler = (1.5708, 0, 0); chu.scale = (0.3, 0.3, 0.3)
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -3, 1.5)); tuong = bpy.context.active_object; tuong.name = "Tuong"
    tuong.scale = (4, 0.1, 3)
    kq = []
    tuong.hide_render = True;  kq.append(("thấy rõ (tường ẩn khỏi render)", thay(cam, chu), lambda r: r[0] == r[1]))
    tuong.hide_render = False; kq.append(("bị tường che", thay(cam, chu), lambda r: r[0] == 0))
    tuong.hide_render = True; cam.rotation_euler = (1.5708, 0, 3.1416)
    kq.append(("ngoài khung (máy quay lưng)", thay(cam, chu), lambda r: r[0] == 0))
    cam.rotation_euler = (1.5708, 0, 0); chu.hide_render = True
    kq.append(("vật ẩn khỏi render", thay(cam, chu), lambda r: r[0] == 0))
    ok = True
    for ten, r, dk in kq:
        d = dk(r); ok &= d
        print(f"  {'ĐẠT' if d else 'SAI'}  {ten}: {r[0]}/{r[1]} điểm, rộng {r[2]:.2f}")
    print("TỰ THỬ:", "ĐẠT" if ok else "SAI")
    return ok


if __name__ == "__main__":
    import sys
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    if "--tu-thu" in argv:
        sys.exit(0 if _tu_thu() else 1)
