"""Soi KHUNG MẶT trong cảnh Blender trước khi render (bài học tập Cây Cầu, 16/12/2026).

Tập Cây Cầu có cận mặt sát tới mức đầu tràn cả bề ngang khung, mắt và miệng rơi đúng
dải phụ đề nên chữ đè lên mắt (giây 75 "chỉ cần tôi nói không", giây 105 mẹ khóc).
Kênh mẫu cận mặt nhiều (≥1/6 số góc, đầu rộng ≥1/4 khung) nhưng mặt không bao giờ nằm trong dải phụ đề.

Script này chiếu hộp bao của từng cái ĐẦU lên khung camera và báo:
  TRAN   : đầu CẬN (cao ≥25% khung) bị mép trái/phải cắt mất >15% bề ngang (mặt mất một bên,
           hoặc đầu rộng hơn khung). Đầu nhỏ hơn bị mép cắt là người tiền cảnh/đám đông: không báo.
  CAT_MAT: vùng mặt (30–85% chiều cao đầu, tính từ đỉnh) bị mép trên/dưới cắt quá 2% khung.
  PHU_DE : vùng mặt chạm dải phụ đề (mặc định 60–76% chiều cao khung, tính từ trên xuống).
  Bỏ qua: đầu nhỏ hơn 8% chiều cao khung (người đứng xa) và đầu quay lưng về máy
  (mặt nhìn theo trục -Y cục bộ của đầu, như avatar dựng bằng code; đổi bằng truoc=...).

Chạy độc lập (cảnh đã keyframe sẵn trong .blend):
  blender -b canh.blend --factory-startup -P soi_khung_mat.py -- --dau _Dau,Head --khung 1,48,96 --json kq.json
    --dau    tên (hoặc phần đuôi) của object ĐẦU, cách nhau bằng dấu phẩy (mặc định "_Dau,Head")
    --khung  các khung cần soi (nên lấy 15% / 50% / 85% mỗi góc máy)
    --dai    dải phụ đề, ví dụ 0.60,0.76
  Thử nhanh không cần file: blender -b --factory-startup -P soi_khung_mat.py -- --tu-thu

Dùng trong script quay (cảnh dựng bằng code):
  import soi_khung_mat
  loi = soi_khung_mat.soi(scene.camera, [kay_dau, me_dau])
  # loi = [(tên đầu, "PHU_DE", {"dinh": .., "day": .., "trai": .., "phai": ..}), ...]

Cách sửa: lùi máy hoặc giảm tiêu cự cho đầu ≤ khoảng 45% chiều cao khung, hoặc nâng điểm nhìn
(frac) cho mặt lên nửa trên khung; mắt nên ở 30–45% chiều cao tính từ trên.
"""
import sys, json
import bpy
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

DAI_PHU_DE = (0.60, 0.76)
CAN = 0.25                  # đầu cao từ mức này trở lên mới tính là cận (luật TRAN)
DU = 0.02                   # mép cắt vào vùng mặt dưới mức này (theo chiều cao khung) thì bỏ qua
MAT = (0.30, 0.85)          # vùng mắt–miệng trong chiều cao đầu, tính từ đỉnh đầu
NHO = 0.08


def khung_dau(cam, dau, scene=None):
    """Hộp bao của đầu trên khung: trái/phải theo bề ngang (0–1), đỉnh/đáy tính từ TRÊN xuống (0–1)."""
    scene = scene or bpy.context.scene
    ds = [world_to_camera_view(scene, cam, dau.matrix_world @ Vector(c)) for c in dau.bound_box]
    if any(d.z <= 0.01 for d in ds):
        return None
    xs = [d.x for d in ds]; ys = [1 - d.y for d in ds]
    return {"trai": min(xs), "phai": max(xs), "dinh": min(ys), "day": max(ys)}


def quay_ve_may(cam, dau, truoc=(0, -1, 0)):
    """Mặt (trục `truoc` cục bộ của đầu) có hướng về phía máy không."""
    mt = dau.matrix_world.to_3x3() @ Vector(truoc)
    toi_may = cam.matrix_world.translation - dau.matrix_world.translation
    return mt.length > 0 and toi_may.length > 0 and mt.normalized().dot(toi_may.normalized()) > 0.15


def soi(cam, daus, scene=None, dai=DAI_PHU_DE, nho=NHO, truoc=(0, -1, 0)):
    loi = []
    for d in daus:
        if d is None or d.hide_render or not d.visible_get():
            continue
        if truoc is not None and not quay_ve_may(cam, d, truoc):
            continue
        k = khung_dau(cam, d, scene)
        if k is None:
            continue
        h = k["day"] - k["dinh"]; w = k["phai"] - k["trai"]
        if h < nho or k["phai"] < 0 or k["trai"] > 1 or k["day"] < 0 or k["dinh"] > 1:
            continue
        so = {x: round(v, 3) for x, v in k.items()}
        hien = (min(k["phai"], 1) - max(k["trai"], 0)) / max(w, 1e-6)
        if hien < 0.85 and h >= CAN:
            loi.append((d.name, "TRAN", dict(so, hien_ngang=round(hien, 2))))
        m0 = k["dinh"] + MAT[0] * h; m1 = k["dinh"] + MAT[1] * h
        if m0 < -DU or m1 > 1 + DU:
            loi.append((d.name, "CAT_MAT", dict(so, mat=(round(m0, 3), round(m1, 3)))))
        if m0 < dai[1] and m1 > dai[0]:
            loi.append((d.name, "PHU_DE", dict(so, mat=(round(m0, 3), round(m1, 3)))))
    return loi


def run(ten_dau=("_Dau", "Head"), khung=None, dai=DAI_PHU_DE):
    sc = bpy.context.scene
    daus = [o for o in sc.objects if o.type == 'MESH' and any(o.name.endswith(t) or t in o.name for t in ten_dau)]
    out = {}
    for f in (khung or [sc.frame_current]):
        sc.frame_set(f)
        out[f] = soi(sc.camera, daus, sc, dai)
        for ten, kieu, so in out[f]:
            print(f"@@KHUNG_MAT khung {f} {kieu} {ten} {json.dumps(so, ensure_ascii=False)}")
    print(f"@@KHUNG_MAT tổng: {sum(len(v) for v in out.values())} lỗi / {len(out)} khung, {len(daus)} đầu")
    return out


def _tu_thu():
    """Ba góc: trung cảnh (đạt), cận vừa mặt ở nửa trên (đạt), cận sát mặt tràn khung (lỗi)."""
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
    me = bpy.data.meshes.new("hop")
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    dau = bpy.data.objects.new("Kay_Dau", me); sc.collection.objects.link(dau)
    dau.scale = (0.32, 0.3, 0.3); dau.location = (0, 0, 1.6)
    cd = bpy.data.cameras.new("cam"); cd.lens = 50; cd.sensor_fit = 'AUTO'
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    kq = {}
    for ten, y, z_nhin in (("trung_canh", -6.0, 1.0), ("can_vua", -1.6, 1.35), ("can_sat", -0.45, 1.75)):
        cam.location = (0, y, 1.6)
        cam.rotation_euler = (Vector((0, 0, z_nhin)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
        bpy.context.view_layer.update()
        kq[ten] = [k for _, k, _ in soi(cam, [dau], sc)]
        print("@@TU_THU", ten, kq[ten], {k: round(v, 2) for k, v in khung_dau(cam, dau, sc).items()})
    dung = not kq["trung_canh"] and not kq["can_vua"] and "TRAN" in kq["can_sat"]
    print("@@TU_THU", "ĐẠT" if dung else "SAI")


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def lay(k, mac=None):
        return av[av.index(k) + 1] if k in av else mac
    if "--tu-thu" in av:
        _tu_thu()
    else:
        kh = [int(x) for x in lay("--khung", "").split(",") if x]
        dai = tuple(float(x) for x in lay("--dai", "0.60,0.76").split(","))
        kq = run(tuple(lay("--dau", "_Dau,Head").split(",")), kh or None, dai)
        if lay("--json"):
            json.dump({str(k): v for k, v in kq.items()}, open(lay("--json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
