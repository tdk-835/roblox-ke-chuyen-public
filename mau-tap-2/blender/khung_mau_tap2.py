# -*- coding: utf-8 -*-
"""
Khung mẫu tập 2 cho anh duyệt hình (bối cảnh + nhân vật trong cảnh).
Chạy: blender -b --factory-startup --python-exit-code 1 -P khung_mau_tap2.py -- [--res 1080 --mau 32 --chi A,B,C]
Ra: ../render/khung_mau/<tên>.png
"""
import bpy, sys, os, math, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
import dung_set_tap2 as D
import nhan_vat_tap2 as T
W, S, NV, NP, AV = D.W, T.S, T.NV, T.NP, T.AV
R_ = math.radians

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def _a(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
RES, MAU = _a("--res", 1080), _a("--mau", 32)
CHI = [x for x in _a("--chi", "").split(",") if x]
EXPO = _a("--expo", -0.1)
T.KAY_AO = _a("--kay", "tim")
HAU_TO = "" if T.KAY_AO == "tim" else "_" + T.KAY_AO
OUT = os.path.normpath(os.path.join(HERE, "..", "render", "khung_mau"))
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene

D.dung(luu=False)
W.cai_render(RES, MAU)
sc.view_settings.exposure = EXPO
CNV = W.coll("T2_NhanVat")

cam_d = bpy.data.cameras.new("CamMau"); cam = bpy.data.objects.new("CamMau", cam_d); CNV.objects.link(cam); sc.camera = cam
cam_d.clip_end = 30000; cam_d.dof.use_dof = False


def nhin(loc, tgt, lens=35, roll=0.0):
    cam.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.rotation_euler.rotate_axis('Z', R_(roll))
    cam_d.lens = lens


def di(parts, pha=0.0, amp=26):
    """tư thế bước đi (pha 0..1)"""
    s = math.sin(pha * 2 * math.pi)
    parts["Chan_T"].rotation_euler = (R_(-amp * s), 0, 0)
    parts["Chan_P"].rotation_euler = (R_(amp * s), 0, 0)
    for k, sg in (("OngChan_T", 1), ("OngChan_P", -1)):
        if k in parts: parts[k].rotation_euler = (R_(max(0.0, sg * s) * 30), 0, 0)
    parts["Tay_T"].rotation_euler = (R_(amp * 0.8 * s), 0, R_(-4))
    parts["Tay_P"].rotation_euler = (R_(-amp * 0.8 * s), 0, R_(4))
    for k in ("CangTay_T", "CangTay_P"):
        if k in parts: parts[k].rotation_euler = (R_(-18), 0, 0)


def an_tat_ca_nv():
    for ob in CNV.objects:
        if ob.type != 'CAMERA': ob.hide_render = True


def hien(root, v=True):
    for o in [root] + list(root.children_recursive): o.hide_render = not v


def shoot(ten):
    W._nut_hau_ky("BaoHoa").inputs['Saturation'].default_value = W.BAO_HOA
    e, l, bh = W.tu_phoi_sang()
    print(f"@@PHOI {ten} exposure {e:+.2f} bão hòa x{bh:.2f} (sáng nhỏ {l:.3f})")
    p = os.path.join(OUT, ten + HAU_TO + ".png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("@@ANH", p)
    return p


# ---------------- nhân vật ----------------
kay, kp = T.kay("Kay", "thuong", CNV)
me, mp = T.me_nho("Me", "cuoi", CNV)
am = T.am_tra("AmTra", CNV)
khach, khp = T.dan("Khach1", gioi="nam", ao="nau", quan="den", face="ngac_nhien", coll=CNV, da=1)
tin, tp = T.tin("Tin", "tu_dac", CNV)
anh = []

# ===== A: mở đầu — khách bước qua cửa nhà 4 tầng, vạch đỏ trên thước tụt 1 nấc =====
if not CHI or "A" in CHI:
    an_tat_ca_nv(); hien(khach)
    nc = W.NHA["Nha_C"]
    x0 = -17.5
    khach.location = (x0 - 0.05, 8.72, 0.26); khach.rotation_euler = (0, 0, R_(180 + 12))
    di(khp, 0.15, amp=18)
    bpy.context.view_layer.update()
    cao = T._cao(khach)
    nc["vach"].location.z = 0.26 + cao                      # vạch đỏ ngay đỉnh đầu khách
    nhin((x0 + 1.9, 6.35, 1.35), (x0 + 0.35, 9.0, 1.85), lens=26)
    anh.append(shoot("A_thuoc_cua"))

# ===== B: Kay đứng cạnh mẹ (mẹ chưa tới hông), sau lưng là nhà một tầng sát vách tháp 299 tầng =====
if not CHI or "B" in CHI:
    an_tat_ca_nv(); hien(kay); hien(me); am.hide_render = False
    kay.location = (12.5, 6.1, 0.15); kay.rotation_euler = (0, 0, R_(-20))
    NV.pose_cay(kp, "dung")
    me.location = (11.75, 5.55, 0.15); me.rotation_euler = (0, 0, R_(-5))
    NP.pose_me(mp, "dung")
    T.me_om_am(me, mp, am)
    nhin((13.0, 3.05, 0.5), (11.9, 6.5, 1.55), lens=22)
    anh.append(shoot("B_kay_me_nha"))

# ===== C: drone trên cao — rừng tháp, biển số tầng trên nóc, tháp thị trưởng chọc mây =====
if not CHI or "C" in CHI:
    an_tat_ca_nv()
    nhin((70, -120, 190), (0, 16, 330), lens=20)
    anh.append(shoot("C_drone_rung_thap"))

# ===== D: Tin khoe "120 TẦNG" trước nhà mình (biển nóc nhìn từ dưới) =====
if not CHI or "D" in CHI:
    an_tat_ca_nv(); hien(tin)
    tin.location = (-53.6, 6.3, 0.15); tin.rotation_euler = (0, 0, R_(18))
    tp["Tay_P"].rotation_euler = (R_(-150), 0, R_(10)); tp["CangTay_P"].rotation_euler = (R_(-10), 0, 0)
    tp["Dau"].rotation_euler = (R_(8), 0, R_(-10))
    nhin((-55.2, 3.6, 1.15), (-53.9, 8.6, 2.35), lens=24)
    anh.append(shoot("D_tin_nha_120"))

# ===== E: bảng nhân vật đứng giữa phố, sau lưng là tháp thị trưởng + nhà Kay (khung ngang, chỉ để duyệt) =====
if not CHI or "E" in CHI:
    an_tat_ca_nv()
    th_, thp = T.trom("Trom", "gian", CNV)
    cr, cp = T.co_ba("CoBa", "cuoi", CNV); NP.pose_co_ba(cr, cp)
    tt, ttp = T.thi_truong("ThiTruong", "cuoi_guong", CNV); AV.pose_thi_truong(ttp)
    t1, _ = T.tre("Tre1", 1, "cuoi", CNV)
    ch, _ = T.cuu_hoa("CuuHoa", "quyet_tam", CNV)
    NV.pose_cay(kp, "dung"); NP.pose_me(mp, "cuoi" if False else "dung"); T.me_om_am(me, mp, am)
    for o in (tp["Tay_P"], tp["CangTay_P"], tp["Dau"]): o.rotation_euler = (0, 0, 0)
    hang = [kay, me, tin, th_, cr, tt, t1, ch]
    for i, r in enumerate(hang):
        hien(r)
        r.location = (9.6 + (i - 3.5) * 1.3, 2.6, 0.0); r.rotation_euler = (0, 0, R_(0))
    am.hide_render = False
    sc.render.resolution_x, sc.render.resolution_y = RES * 16 // 9, RES
    nhin((9.6, -3.5, 1.0), (9.6, 2.6, 1.5), lens=21)
    bpy.context.view_layer.update()
    cao = {n: round(T._cao(r), 3) for n, r in zip(("kay", "me", "tin", "trom", "coba", "thitruong", "tre", "cuuhoa"), hang)}
    print("@@CAO", json.dumps(cao))
    anh.append(shoot("E_bang_nhan_vat"))
    sc.render.resolution_x, sc.render.resolution_y = RES, RES * 16 // 9

print("@@XONG", json.dumps(anh))
