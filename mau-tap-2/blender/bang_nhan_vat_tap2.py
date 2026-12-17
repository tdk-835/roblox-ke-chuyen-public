# -*- coding: utf-8 -*-
"""
Bảng xếp hàng nhân vật tập 2 cho anh duyệt (nắng ngày, nền trời).
Chạy: blender -b --factory-startup --python-exit-code 1 -P bang_nhan_vat_tap2.py [-- --res 1800 --mau 48]
Ra: ../render/nhan_vat/hang_truoc.png, hang_ba-phan-tu.png, can_mat.png
"""
import bpy, bmesh, sys, os, math, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
import nhan_vat_tap2 as T
S, NV, AV = T.S, T.NV, T.AV

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def _a(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
RES, MAU = _a("--res", 1800), _a("--mau", 48)
OUT = os.path.normpath(os.path.join(HERE, "..", "render", "nhan_vat"))
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene

sc.render.engine = 'BLENDER_EEVEE'
e = sc.eevee; e.taa_render_samples = MAU; e.use_shadows = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'Medium High Contrast'; sc.view_settings.exposure = 0.0
w = bpy.data.worlds.new("TroiBang"); sc.world = w
bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs['Color'].default_value = (0.42, 0.62, 0.95, 1); bg.inputs['Strength'].default_value = 0.9

C = bpy.data.collections.new("Bang"); sc.collection.children.link(C)
# sàn gạch lát sáng + phông xanh trời nhạt
bm = bmesh.new()
for (a, b_) in (((-12, -6, 0), (12, 6, 0)),):
    pass
me = bpy.data.meshes.new("San"); bm2 = bmesh.new()
v = [bm2.verts.new(p) for p in ((-14, -8, 0), (14, -8, 0), (14, 12, 0), (-14, 12, 0))]
bm2.faces.new(v); bm2.to_mesh(me); bm2.free()
san = bpy.data.objects.new("San", me); C.objects.link(san)
m, nt, b, o = S.mat_new("San_Mat")
bt = S.N(nt, 'ShaderNodeTexBrick'); bt.inputs['Scale'].default_value = 1.6
bt.inputs['Color1'].default_value = (0.62, 0.6, 0.56, 1); bt.inputs['Color2'].default_value = (0.55, 0.53, 0.5, 1)
bt.inputs['Mortar'].default_value = (0.4, 0.38, 0.36, 1); bt.inputs['Mortar Size'].default_value = 0.01
S.L(nt, bt.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6
me.materials.append(m)

sun_d = bpy.data.lights.new("Nang", 'SUN'); sun_d.energy = 4.2; sun_d.angle = math.radians(2); sun_d.color = (1.0, 0.96, 0.9)
sun = bpy.data.objects.new("Nang", sun_d); C.objects.link(sun)
sun.rotation_euler = (math.radians(48), 0, math.radians(-32))
fill_d = bpy.data.lights.new("Fill", 'AREA'); fill_d.energy = 900; fill_d.size = 8; fill_d.color = (0.85, 0.9, 1.0)
fill = bpy.data.objects.new("Fill", fill_d); C.objects.link(fill)
fill.location = (0, -10, 4); fill.rotation_euler = (math.radians(70), 0, 0)

cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d); C.objects.link(cam); sc.camera = cam

def subtree(ob): return [ob] + list(ob.children_recursive)
def bbox(objs):
    pts = [o.matrix_world @ Vector(c) for o in objs if o.type == 'MESH' and not o.hide_render for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    return lo, hi
def shoot(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True); print("@@ANH", path)

# ---------- dựng ----------
kr, kp = T.kay("Kay", "thuong", C); NV.pose_cay(kp, "dung")
mr, mp = T.me_nho("Me", "cuoi", C); T.NP.pose_me(mp, "dung")
am = T.am_tra("AmTra", C, s=1.0)
tr_, tp = T.tin("Tin", "tu_dac", C)
th_, thp = T.trom("Trom", "gian", C)
cr, cp = T.co_ba("CoBa", "cuoi", C); T.NP.pose_co_ba(cr, cp)
tt, ttp = T.thi_truong("ThiTruong", "cuoi_guong", C); AV.pose_thi_truong(ttp)
t1, _ = T.tre("Tre1", 1, "cuoi", C)
ch, _ = T.cuu_hoa("CuuHoa", "quyet_tam", C)
# mẹ xách ấm trà bằng tay phải (ấm to gần bằng nửa người mẹ)
bpy.context.view_layer.update()
row = [(kr, -3.3), (mr, -2.45), (tr_, -1.55), (th_, -0.75), (cr, 0.2), (tt, 1.35), (t1, 2.5), (ch, 3.4)]
info = {}

def dat_am():
    s = mr["ti_le"]
    am.location = mr.location + Vector((0.34 * s * 1.0 + 0.16, -0.05, 0.0))
    am.rotation_euler = (0, 0, math.radians(-90)) if False else mr.rotation_euler

def hang(ten, rot, tilt_deg=6):
    allo = []
    for ob, x in row:
        ob.location = (x, 0, 0); ob.rotation_euler = (0, 0, math.radians(rot)); allo += subtree(ob)
    dat_am(); allo.append(am)
    bpy.context.view_layer.update()
    lo, hi = bbox(allo); ctr = (lo + hi) / 2
    cam_d.type = 'ORTHO'; sc.render.resolution_x, sc.render.resolution_y = RES, RES // 2
    cam_d.sensor_fit = 'HORIZONTAL'; cam_d.ortho_scale = (hi.x - lo.x) * 1.08
    tilt = math.radians(tilt_deg)
    cam.location = Vector((ctr.x, -12.0 * math.cos(tilt), ctr.z + 12.0 * math.sin(tilt))); cam.rotation_euler = (math.radians(90) - tilt, 0, 0)
    shoot(os.path.join(OUT, f"hang_{ten}.png"))

hang("truoc", 0)
for nm_, (ob, x) in zip(("kay", "me", "tin", "trom", "coba", "thitruong", "tre", "cuuhoa"), row):
    info[nm_] = round(bbox(subtree(ob))[1].z, 3)
info["am_tra"] = round(bbox([am])[1].z, 3)
info["hong_kay"] = round(T.AV.P_KAY["HIP"], 3)
hang("ba-phan-tu", -30)

# ---------- cận: Kay đứng cạnh mẹ (mẹ dưới hông Kay), phối cảnh 50 mm như trong video ----------
for ob, x in row:
    for o in subtree(ob): o.hide_render = ob not in (kr, mr)
kr.location = (0.0, 0, 0); kr.rotation_euler = (0, 0, math.radians(-15))
mr.location = (0.55, -0.1, 0); mr.rotation_euler = (0, 0, math.radians(-25))
dat_am()
cam_d.type = 'PERSP'; cam_d.lens = 50; cam_d.sensor_fit = 'AUTO'
sc.render.resolution_x, sc.render.resolution_y = 1080 * RES // 1800, 1920 * RES // 1800
cam.location = (0.9, -3.6, 0.85); cam.rotation_euler = (math.radians(88), 0, math.radians(8))
shoot(os.path.join(OUT, "kay_canh_me.png"))
json.dump(info, open(os.path.join(OUT, "chieu_cao.json"), "w"), indent=1)
print("@@CAO", info)
