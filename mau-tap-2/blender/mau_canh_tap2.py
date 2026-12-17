# -*- coding: utf-8 -*-
"""
Ảnh mẫu các nơi mới của tập 2 (trong nhà, trên cao, cháy) cho anh duyệt.
Chạy: blender -b --factory-startup --python-exit-code 1 -P mau_canh_tap2.py -- [--res 1080 --mau 32 --chi F,G]
Ra: ../render/khung_mau/<tên>.png
"""
import bpy, sys, os, math, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
import dung_set_tap2 as D
import nhan_vat_tap2 as T
import canh_tap2 as C
W, S, NV, NP, AV = D.W, T.S, T.NV, T.NP, T.AV
R_ = math.radians

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def _a(n, d): return type(d)(argv[argv.index(n) + 1]) if n in argv else d
RES, MAU = _a("--res", 1080), _a("--mau", 32)
CHI = [x for x in _a("--chi", "").split(",") if x]
OUT = os.path.normpath(os.path.join(HERE, "..", "render", "khung_mau"))
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene

D.dung(luu=False)
C.dung_them()
W.cai_render(RES, MAU)
CNV = W.coll("T2_NhanVat")
cam_d = bpy.data.cameras.new("CamMau"); cam = bpy.data.objects.new("CamMau", cam_d); CNV.objects.link(cam); sc.camera = cam
cam_d.clip_end = 30000; cam_d.dof.use_dof = False
TT = W.NHA["ThapTT"]; NK = W.NHA["Nha_Kay"]


def nhin(loc, tgt, lens=35, roll=0.0):
    cam.location = Vector(loc)
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    cam.rotation_euler.rotate_axis('Z', R_(roll))
    cam_d.lens = lens


def hien(root, v=True):
    for o in [root] + list(root.children_recursive): o.hide_render = not v


def coll_hien(ten, v):
    W.coll(ten).hide_render = not v


def thap_rong(v):
    """True: bỏ các mảng tầng tháp thị trưởng (để quay bên trong tháp ở trên cao)"""
    for k in ("tangA", "tangB"):
        TT[k].hide_render = v


def tat_ca_lai():
    for ob in CNV.objects:
        if ob.type != 'CAMERA': ob.hide_render = True
    for nm in ("T2_N3", "T2_N11", "T2_N13"): coll_hien(nm, False)
    thap_rong(False)
    TT["tret"].hide_render = False
    for k in ("khoi_thap", "lua_thap", "lua_nho", "khoi_nho"): C.CANH[k].hien(False)
    C.CANH["lua_den"].data.energy = 0
    W.dat_tang("Nha_Kay", 1); W.dat_so_tang("Nha_Kay", 1)
    C.mo_cs268(0)
    for o in NK["chen_ngua"]: o.hide_render = True
    for o in NK["chen_up"]: o.hide_render = False
    NK["am_ban"].hide_render = False


def shoot(ten, muc=0.49):
    W._nut_hau_ky("BaoHoa").inputs['Saturation'].default_value = W.BAO_HOA
    sc.view_settings.exposure = -0.1
    e, l, bh = W.tu_phoi_sang(muc)
    print(f"@@PHOI {ten} exposure {e:+.2f} bão hòa x{bh:.2f} (sáng nhỏ {l:.3f})")
    p = os.path.join(OUT, ten + ".png")
    sc.render.filepath = p
    bpy.ops.render.render(write_still=True)
    print("@@ANH", p)
    return p


def dat(root, loc, rz=0.0):
    root.location = Vector(loc); root.rotation_euler = (0, 0, R_(rz))
    hien(root)


def the_gioi(root_nha, lx, ly, lz=0.0):
    """toạ độ cục bộ của một nhà -> thế giới"""
    return root_nha.matrix_world @ Vector((lx, ly, lz))


# ---------------- nhân vật (dựng một lần) ----------------
kay, kp = T.kay("Kay", "thuong", CNV)
me, mp = T.me_nho("Me", "cuoi", CNV)
am = T.am_tra("AmTraMe", CNV)
tin, tp = T.tin("Tin", "tu_dac", CNV)
tt, ttp = T.thi_truong("ThiTruong", "cuoi_guong", CNV)
DAN = [T.dan(f"Dan{k}", gioi=("nam", "nu")[k % 2], ao=("nau", "xanhxam", "xamtro", "nauden")[k], quan="den", face="so", coll=CNV, da=k)
       for k in range(4)]
tre = [T.tre(f"Tre{k}", k, ["cuoi", "cuoi_lon", "ngac_nhien", "cuoi_nhe", "so", "hoang", "cuoi", "cuoi_lon"][k % 8], CNV) for k in range(8)]
bpy.context.view_layer.update()
anh = []
NK_ROOT = NK["root"]
Z_SAN_KAY = 0.2                       # mặt sàn gỗ trong nhà Kay

# ===== F: phòng khách nhà Kay (câu 15) — mẹ kiễng chân bên bàn thấp, ấm trà, 12 chén úp, biển NHÀ TA: 1 TẦNG =====
if not CHI or "F" in CHI:
    tat_ca_lai()
    NK["am_ban"].hide_render = True
    p = the_gioi(NK_ROOT, 0.35, 0.05, Z_SAN_KAY)
    dat(me, p, -45)
    NP.pose_me(mp, "dung"); T.me_om_am(me, mp, am, nghieng=-25); am.hide_render = False
    dat(kay, the_gioi(NK_ROOT, 0.9, 1.3, Z_SAN_KAY), 0)
    NV.pose_cay(kp, "dung")
    NV.set_face(kp, "cay", "xuc_dong") if hasattr(NV, "set_face") else None
    for k, o in enumerate(NK["hoi"]):
        o.hide_render = False
        o.location = (-0.55 + 0.02 * k, 0.3 - 0.1, 0.75 + 0.09 * k); s_ = 1.0 + 0.6 * k; o.scale = (s_, s_, s_)
        o.location = NK_ROOT.matrix_world.inverted() @ (me.matrix_world @ Vector((0.0, -0.75, 0.5 + 0.09 * k)))
    nhin(the_gioi(NK_ROOT, 1.9, -2.6, 1.25), the_gioi(NK_ROOT, -0.2, 0.6, 0.8), lens=22)
    anh.append(shoot("F_phong_khach"))
    for o in NK["hoi"]: o.hide_render = True

# ===== G: sảnh thang máy (câu 19) — hai bảng KẸT đỏ =====
if not CHI or "G" in CHI:
    tat_ca_lai()
    TT["tret"].hide_render = True; coll_hien("T2_N3", True)
    r = TT["root"]
    dat(tre[2][0], the_gioi(r, 0.0, 5.7, 0.2), 30)
    NV.set_face(tre[2][1], "tre", "hoang")
    nhin(the_gioi(r, 1.9, 2.4, 1.5), the_gioi(r, -0.6, 6.4, 1.25), lens=20)
    anh.append(shoot("G_sanh_ket"))

# ===== H: lớp 6A (câu 8) — xếp hàng đo chiều cao, Kay cao nhất =====
if not CHI or "H" in CHI:
    tat_ca_lai()
    L_ = C.LOP
    z0 = L_["z0"] + 0.06
    dat(kay, (9.5, -32.45, z0), -90); NV.pose_cay(kp, "dung")
    for i, (y, k) in enumerate(((-31.55, 0), (-30.75, 1), (-34.35, 2), (-35.15, 3), (-35.95, 4))):
        r_, p_ = tre[k]
        dat(r_, (9.35 - 0.12 * (i % 2), y, z0), -90 + (10 if y > -32 else -10))
    nhin((5.6, -33.35, z0 + 1.75), (9.6, -32.9, z0 + 1.45), lens=20)
    anh.append(shoot("H_lop_6A"))

# ===== I: sân thượng tháp thị trưởng (câu 17) — băng rôn, bóng bay, mây ngang tầm =====
if not CHI or "I" in CHI:
    tat_ca_lai()
    mai = TT["mai"]
    Z = C.CANH["san_thuong"]["z"]
    def mg(x, y): return mai.matrix_world @ Vector((x, y, Z))
    dat(tt, mg(0.0, 2.6), 0); AV.pose_thi_truong(ttp)
    dat(me, mg(0.95, -3.25), -70); NP.pose_me(mp, "dung"); T.me_om_am(me, mp, am, nghieng=-20); am.hide_render = False
    cho = [(-3.9, -1.75, 0), (-2.2, -1.85, 10), (2.3, -1.8, -10), (3.8, -1.75, 5), (-0.9, -4.0, 60), (1.9, -4.3, -40),
           (-5.2, 1.0, 20), (5.0, 0.9, -25)]
    for k, (x, y, rz) in enumerate(cho):
        dat(tre[k][0], mg(x, y), rz)
    dat(tin, mg(0.6, -1.4), 15)
    nhin(mai.matrix_world @ Vector((8.0, -11.5, 5.0)), mai.matrix_world @ Vector((0.3, 0.3, 1.0)), lens=24)
    anh.append(shoot("I_san_thuong"))

# ===== J: kho pháo hoa tầng 150 (câu 18) — thùng PHÁO HOA · CẤM LỬA bén lửa =====
if not CHI or "J" in CHI:
    tat_ca_lai()
    thap_rong(True); coll_hien("T2_N11", True)
    k_ = C.CANH["kho"]
    goc = Vector((-3.94, 12.0, k_["z0"] + 0.62))
    C.CANH["lua_nho"].hien(True); C.CANH["lua_nho"].bung(0.37, goc, rr=0.55, toc=1.2)
    C.CANH["khoi_nho"].hien(True); C.CANH["khoi_nho"].cot(0.37, goc + Vector((0, 0, 0.4)), 1.3, rong=0.35, toc=1.2, r0=0.12, r1=0.32,
                                                         lech=Vector((-0.3, 0.2, 0)))
    ld = C.CANH["lua_den"]; ld.location = goc + Vector((0, -0.3, 0.3)); ld.data.energy = 140
    nhin((-2.3, 10.0, k_["z0"] + 1.35), (-5.0, 14.4, k_["z0"] + 0.85), lens=18)
    anh.append(shoot("J_kho_phao"))

# ===== K: cầu thang tầng 280 (câu 32) — các bạn chạy xuống, khói dưới chân =====
if not CHI or "K" in CHI:
    tat_ca_lai()
    thap_rong(True); coll_hien("T2_N13", True)
    ct = C.CANH["cau_thang"]
    zb = ct["z0"] + 1 * W.FH                      # chiếu nghỉ tầng 280
    C.dat_so_cau_thang(279)
    xv = ct["X0"] + 0.06 + ct["wv"] / 2
    Lb = (ct["Y1"] - 1.55) - (ct["Y0"] + 1.55)
    def bac(k): return (ct["Y0"] + 1.55 + (k + 0.5) * Lb / 9, zb + (k + 1) * W.FH / 2 / 10 + 0.08)
    for i, (k, dx, r_) in enumerate(((1, -0.25, tin), (4, 0.3, tre[1][0]), (7, -0.2, tre[3][0]))):
        y, z = bac(k)
        dat(r_, (xv + dx, y, z), 0)
    NV.set_face(tp, "tin", "so") if hasattr(NV, "set_face") else None
    C.CANH["khoi_nho"].hien(True)
    C.CANH["khoi_nho"].cot(0.5, Vector((xv + 1.0, ct["Y0"] + 4.2, zb - 1.2)), 2.6, rong=0.45, toc=1.0,
                           r0=0.18, r1=0.5, lech=Vector((0.15, 0.4, 0)))
    ct["lua"].data.energy = 250
    nhin((ct["X1"] - 0.35, ct["Y0"] + 0.45, zb + 1.25), (xv - 0.3, ct["Y0"] + 3.2, zb + 1.2), lens=17)
    anh.append(shoot("K_cau_thang"))

# ===== L: mái nhà Kay dừng ở tầng 268, cửa sổ 268 mở, mẹ và các bạn ló ra (câu 33) =====
if not CHI or "L" in CHI:
    tat_ca_lai()
    W.dat_tang("Nha_Kay", 268); W.dat_so_tang("Nha_Kay", 268)
    C.mo_cs268(1.0)
    cs = C.CANH["cs268"]
    bpy.context.view_layer.update()
    mai = NK["mai"]
    pk = mai.matrix_world @ Vector((-1.85, -0.3, 0.3))
    dat(kay, pk, -80); NV.pose_cay(kp, "dung"); NV.set_face(kp, "cay", "cuoi_nhe")
    zc = cs["z0"]
    dat(me, (8.2, cs["y0"], zc + 0.04), 105); NP.pose_me(mp, "dung"); NV.set_face(mp, "me", "xuc_dong")
    dat(tin, (8.12, cs["y0"] - 0.37, zc - 0.42), 90)
    dat(tre[5][0], (8.12, cs["y0"] + 0.38, zc - 0.36), 90)
    nhin((9.7, 8.2, zc + 1.5), (9.0, 12.1, zc + 0.55), lens=28)
    anh.append(shoot("L_mai_268"))

# ===== M: đầu thang cứu hỏa ở tầng 30, biển TỐI ĐA 30 TẦNG (câu 20) =====
if not CHI or "M" in CHI:
    tat_ca_lai()
    x = C.CANH["xe"]
    x["root"].location = (-2.6, -1.6, 0.0)
    C.dat_thang(85, 83)
    bpy.context.view_layer.update()
    dau = x["dau"].matrix_world.translation
    cam_m = dau + Vector((-1.8, -3.2, -1.2))                 # ngay dưới biển, ngửa theo mặt tháp: thang dừng, tháp còn vút lên
    nhin(cam_m, dau + Vector((0.3, 2.0, 5.0)), lens=20)
    anh.append(shoot("M_thang_30"))

# ===== N: khói bung ở tầng 150 trên nền trời xanh, cả phố đứng nhìn (câu 18–21) =====
if not CHI or "N" in CHI:
    tat_ca_lai()
    z150 = W.z_tang(150)
    goc = Vector((-8.6, 13.0, z150 + 1.2))
    C.CANH["khoi_thap"].hien(True)
    C.CANH["khoi_thap"].cot(3.0, goc, 120, rong=7, toc=6, r0=2.0, r1=9.0, lech=Vector((-0.6, -0.3, 0)))
    C.CANH["lua_thap"].hien(True); C.CANH["lua_thap"].bung(0.4, goc + Vector((-0.6, 0, 0)), rr=2.2, toc=1.0)
    ld = C.CANH["lua_den"]; ld.location = goc + Vector((-2, 0, 1)); ld.data.energy = 60000
    x = C.CANH["xe"]; x["root"].location = (-2.6, -1.6, 0.0); C.dat_thang(85, 83)
    W.dat_dong_ho(4, 2)
    dat(kay, (1.2, -13.2, 0.0), -160); NV.pose_cay(kp, "dung"); NV.set_face(kp, "cay", "so")
    for k_, (x_, y_, rz_) in enumerate(((-0.4, -12.5, -150), (2.7, -12.3, -165), (0.6, -11.0, -155), (-1.8, -11.7, -145))):
        dat(DAN[k_][0], (x_, y_, 0.0), rz_)
    nhin((2.0, -16.0, 0.45), (-1.43, -6.61, 10.45), lens=16)
    anh.append(shoot("N_khoi_tang150"))

print("@@XONG", json.dumps(anh))
