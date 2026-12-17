# -*- coding: utf-8 -*-
"""
Nhân vật tập 2 "Nhà cao người thấp" (avatar Roblox hiện đại, dùng bộ avatar tập 1 chép ở lib/).
  Dùng lại: Kay, Mẹ (thu nhỏ 51–56 phân), cô Ba, thị trưởng, dân thị trấn.
  Mới: Tin (áo khoác bóng chày xanh cô-ban, mũ lưỡi trai trắng đội ngược), tên trộm (áo sọc trắng–xám than,
       mũ len xám, băng bịt mắt, túi vải, cao 80 phân), trẻ lớp 6A, lính cứu hỏa.
Gốc nhân vật = sàn giữa hai bàn chân, mặt hướng -Y.
"""
import bpy, math, os, sys
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "lib")
if LIB not in sys.path: sys.path.insert(0, LIB)
import dung_set_cau40 as S
import nhan_vat_cau40 as NV
import nhan_vat_phu_cau40 as NP
import nhan_vat_dan_cau40 as ND          # đăng ký mặt "danong"/"danba"
import avatar_roblox as AV

M, MB = S.M, S.MB
rbox, finish, lock = NV.rbox, NV.finish, NV.lock
rotx, roty, rotz = S.rotx, S.roty, S.rotz
R_ = math.radians

# Mặt mới: Tin (lém, lông mày đậm hơi xếch), tên trộm (mày rậm), trẻ lớp 6A, lính cứu hỏa
NV.FACE_ARGS["tin"] = dict(brow_thick=0.034, eye_w=0.13, eye_h=0.128, eye_dx=0.19, eye_y=0.49, mouth_s=1.3)
NV.FACE_ARGS["trom"] = dict(brow_thick=0.042, eye_w=0.124, eye_h=0.12, eye_dx=0.186, eye_y=0.49, mouth_s=1.3)
NV.FACE_ARGS["tre"] = dict(brow_thick=0.028, eye_w=0.13, eye_h=0.128, eye_dx=0.19, eye_y=0.49, mouth_s=1.3)
NV.FACE_ARGS["tre_nu"] = dict(lashes=True, lip_col=(0.6, 0.22, 0.2), brow_thick=0.022, eye_w=0.13, eye_h=0.128,
                              eye_dx=0.19, eye_y=0.49, mouth_s=1.25)

ME_CAO = 0.54            # mẹ cao 54 phân (51–56), chưa tới hông Kay (0,62 m)
TROM_CAO = 0.80          # tên trộm cao 80 phân


# ---------------------------------------------------------------------
# Vật liệu mới
# ---------------------------------------------------------------------
def _soc_ngang(nm, c1, c2, n=9.0):
    """vải sọc ngang to (áo tên trộm): sọc theo trục Z của vật, bề mặt nhựa bóng nhẹ như bộ avatar"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = S.N(nt, 'ShaderNodeTexCoord')
    sep = S.N(nt, 'ShaderNodeSeparateXYZ'); S.L(nt, tc.outputs['Object'], sep.inputs[0])
    mz = S.math_node(nt, 'MULTIPLY', sep.outputs['Z'], n)
    fr = S.math_node(nt, 'FRACT', mz)
    st = S.math_node(nt, 'GREATER_THAN', fr, 0.5)
    mix = S.mixc(nt, st, c1 + (1.0,), c2 + (1.0,))
    S.L(nt, mix, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45
    b.inputs['Coat Weight'].default_value = 0.25; b.inputs['Coat Roughness'].default_value = 0.25
    M[nm] = m
    return m


DA_TRE = ((0.62, 0.42, 0.3), (0.45, 0.29, 0.19), (0.76, 0.54, 0.42), (0.55, 0.36, 0.25))
_DONE = False
def mats():
    global _DONE
    if "PhenTre" not in M: S.build_materials()      # vật liệu set tập 1 mà đạo cụ nhân vật dùng (thúng xôi...)
    AV.mats()
    AV._dan_mats()
    if _DONE: return
    _DONE = True
    # Tin: áo khoác bóng chày xanh cô-ban, bo gân trắng, quần jean xám, giày trắng đế xanh
    AV._vai("T2_BongChay_CoBan", "thun", (0.02, 0.09, 0.42), sc=15, dk=0.75, tone=0.25)
    AV._vai("T2_BongChay_CoBanDam", "gan", (0.012, 0.05, 0.26), sc=22, dk=0.55)
    AV._vai("T2_Gan_Trang", "gan", (0.85, 0.85, 0.83), sc=22, dk=0.6)
    AV._vai("T2_Thun_Trang", "thun", (0.82, 0.82, 0.8), sc=15, dk=0.8, tone=0.15)
    AV._vai("T2_Jean_Xam", "jean", (0.16, 0.16, 0.17), sc=9, dk=0.62, tone=0.7, rough=0.9, sheen=0.15)
    AV._vai("T2_Jean_XamSang", "jean", (0.26, 0.26, 0.28), sc=9, dk=0.62, tone=0.6, rough=0.9, sheen=0.15)
    AV._pl("T2_Mu_Trang", (0.9, 0.9, 0.88), 0.5)
    AV._pl("T2_Mu_TrangVien", (0.02, 0.09, 0.42), 0.5)
    AV._pl("T2_De_CoBan", (0.02, 0.09, 0.42), 0.6)
    AV._da("T2_Da_Tin", (0.62, 0.4, 0.27))
    # tên trộm: áo sọc trắng–xám than, quần đen, mũ len xám, túi vải bố
    _soc_ngang("T2_Soc_Trom", (0.82, 0.82, 0.8), (0.07, 0.075, 0.085), n=8.0)
    AV._vai("T2_SocTrom_Dam", "gan", (0.06, 0.065, 0.075), sc=22, dk=0.55)
    AV._vai("T2_MuLen_Xam", "gan", (0.3, 0.3, 0.31), sc=18, dk=0.5, bstr=0.5)
    AV._vai("T2_TuiVai", "bo", (0.55, 0.47, 0.33), sc=8, dk=0.7, tone=0.4)
    AV._pl("T2_BitMat", (0.012, 0.012, 0.014), 0.4)
    AV._da("T2_Da_Trom", (0.6, 0.39, 0.27))
    # trẻ lớp 6A: áo nhiều màu, tránh màu cấm (tím của Kay, xanh rêu, hồng phấn, vàng đất, đen vest, xanh cô-ban, sọc trắng-xám)
    for nm_, rgb_ in (("T2_Tre_Do", (0.6, 0.06, 0.05)), ("T2_Tre_Cam", (0.85, 0.32, 0.04)), ("T2_Tre_XanhDuong", (0.2, 0.5, 0.88)),
                      ("T2_Tre_XanhLa", (0.08, 0.42, 0.12)), ("T2_Tre_XanhNgoc", (0.02, 0.4, 0.38)), ("T2_Tre_Vang", (0.9, 0.72, 0.05)),
                      ("T2_Tre_TrangXam", (0.6, 0.62, 0.64)), ("T2_Tre_Nau", (0.32, 0.18, 0.08))):
        AV._vai(nm_, "thun", rgb_, sc=15, dk=0.75, tone=0.25)
        AV._vai(nm_ + "Dam", "gan", tuple(c * 0.6 for c in rgb_), sc=22, dk=0.55)
    for k, rgb_ in enumerate(DA_TRE):
        AV._da(f"T2_Da_Tre{k}", rgb_)
    # lính cứu hỏa: đỏ tươi, sọc phản quang vàng chanh, mũ vàng
    AV._vai("T2_CuuHoa_Do", "bo", (0.7, 0.04, 0.03), sc=9, dk=0.75, tone=0.25)
    AV._vai("T2_CuuHoa_DoDam", "gan", (0.4, 0.02, 0.02), sc=22, dk=0.55)
    AV._pl("T2_PhanQuang", (0.85, 0.95, 0.1), 0.35)
    AV._pl("T2_Mu_CuuHoa", (0.95, 0.72, 0.05), 0.3, coat=0.5)
    AV._da("T2_Da_CuuHoa", (0.66, 0.44, 0.31))


# ---------------------------------------------------------------------
# Kay, Mẹ thu nhỏ, cô Ba, thị trưởng (dùng lại)
# ---------------------------------------------------------------------
KAY_AO = "tim"                       # anh chốt 16/12: da trắng + hoodie tím như ảnh đại diện kênh | "reu": hoodie xanh rêu (brief cũ)
DA_KAY_TRANG = (0.8, 0.55, 0.45)


def kay(name="NV_Kay", face="thuong", coll=None):
    mats()
    if KAY_AO == "tim":
        AV.P_KAY["skin_rgb"] = DA_KAY_TRANG
        cu = AV.M.get("AV_Da_Kay")
        if cu is not None and not cu.get("t2_trang"):
            AV.M.pop("AV_Da_Kay"); cu.name = "AV_Da_Kay_cu"
            AV._da("AV_Da_Kay", DA_KAY_TRANG)["t2_trang"] = True
        AV._vai("T2_Hoodie_Tim", "thun", (0.26, 0.045, 0.4), sc=15, dk=0.72, tone=0.3)
        AV._vai("T2_Hoodie_TimDam", "gan", (0.14, 0.025, 0.22), sc=22, dk=0.55)
    root, parts = AV.build_kay(name, face, coll or S.C_NV)
    if KAY_AO == "tim":
        doi = {"AV_Hoodie_Reu": AV.M["T2_Hoodie_Tim"], "AV_Hoodie_ReuDam": AV.M["T2_Hoodie_TimDam"]}
        for o in [root] + list(root.children_recursive):
            for sl in getattr(o, "material_slots", []):
                if sl.material and sl.material.name in doi:
                    sl.material = doi[sl.material.name]
    return root, parts


def me_nho(name="NV_Me", face="thuong", coll=None):
    """mẹ sau 99 lần tới nhà người: thu nhỏ đều cả người còn 54 phân (giữ đủ nhận diện: tóc, cardigan hồng, vòng bạc)"""
    mats()
    root, parts = AV.build_me(name, face, coll or S.C_NV)
    bpy.context.view_layer.update()
    h = _cao(root)
    s = ME_CAO / h
    root.scale = (s, s, s)
    root["ti_le"] = s
    return root, parts


def co_ba(name="NV_CoBa", face="thuong", coll=None):
    mats()
    return AV.build_co_ba(name, face, coll or S.C_NV)


def thi_truong(name="NV_ThiTruong", face="cuoi_guong", coll=None):
    mats()
    return AV.build_thi_truong(name, face, coll or S.C_NV)


def dan(name, **kw):
    mats()
    return AV.build_dan(name, **kw)


# ---------------------------------------------------------------------
# Tin — bạn cùng lớp 6A
# ---------------------------------------------------------------------
P_TIN = dict(HIP=0.58, TH=0.53, TW=0.5, TD=0.26, AW=0.225, AD=0.245, EL=0.26, LA=0.24, KN=0.28,
             skin_mat="T2_Da_Tin", skin_rgb=(0.62, 0.4, 0.27), top_m="T2_BongChay_CoBan",
             bot=dict(m="T2_Jean_Xam", hem="T2_Jean_XamSang", kind="jean", cuff=False),
             shoe=dict(up="AV_Giay_Trang", sole="T2_De_CoBan", lace="AV_Day_Trang"),
             sleeve=dict(m="T2_BongChay_CoBan", cuff="T2_Gan_Trang", stripe="T2_Gan_Trang"))


def _ao_bong_chay(g, W, D, TH):
    """áo khoác bóng chày (varsity): thân xanh cô-ban, bo gân trắng có sọc xanh, hàng cúc bấm, chữ T trên ngực"""
    m, md, gt = M["T2_BongChay_CoBan"], M["T2_BongChay_CoBanDam"], M["T2_Gan_Trang"]
    rbox(g, (0, 0, 0.0), (W + 0.016, D + 0.016, 0.07), gt)                            # bo gấu trắng
    rbox(g, (0, 0, 0.02), (W + 0.02, D + 0.02, 0.016), md)                            # sọc xanh trên bo gấu
    rbox(g, (0, -D / 2 - 0.002, TH / 2 + 0.03), (0.1, 0.008, TH - 0.06), M["T2_Thun_Trang"])   # áo thun trắng lộ giữa
    for sx in (-1, 1):
        rbox(g, (sx * 0.058, -D / 2 - 0.007, TH / 2), (0.02, 0.012, TH), md)          # nẹp cúc
        for k in range(5):
            z = 0.1 + k * (TH - 0.16) / 4
            g.lathe([(0.0, 0.0), (0.012, 0.0), (0.012, 0.006), (0.0, 0.009)], (sx * 0.058, -D / 2 - 0.014, z), M["AV_KimLoai"],
                    segs=10, R=rotx(R_(90)))
        rbox(g, (sx * W * 0.3, -D / 2 - 0.006, 0.14), (0.012, 0.012, 0.13), gt, roty(R_(sx * 10)))   # túi xẻ viền trắng
    g.lathe([(0.075, -0.004), (0.115, -0.004), (0.12, 0.034), (0.085, 0.04)], (0, 0.0, TH), gt, segs=24)  # cổ bo gân trắng
    g.lathe([(0.118, 0.012), (0.122, 0.012), (0.122, 0.02), (0.118, 0.02)], (0, 0.0, TH), md, segs=24)
    # chữ T (miếng nỉ trắng viền xanh) trên ngực trái
    cx = -W * 0.25
    rbox(g, (cx, -D / 2 - 0.009, TH - 0.12), (0.11, 0.012, 0.03), gt)
    rbox(g, (cx, -D / 2 - 0.009, TH - 0.18), (0.032, 0.012, 0.11), gt)


def _mu_nguoc(name, root, coll, parts):
    """mũ lưỡi trai trắng đội ngược (lưỡi trai ra sau gáy)"""
    g = MB(f"{name}_NonLa")
    AV.mu_luoi_trai(g, M["T2_Mu_Trang"], M["T2_Mu_TrangVien"])
    mu = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    mu.rotation_euler = (0, 0, R_(180))
    return mu


def tin(name="NV_Tin", face="tu_dac", coll=None):
    mats()
    coll = coll or S.C_NV
    root, parts = AV.than_dung(name, "tin", face, coll, P_TIN, _ao_bong_chay)
    g = MB(f"{name}_Toc")
    AV.toc_dan_nam(g, M["AV_Toc_Den"], 2)                                             # tóc ngắn sát dưới mũ
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    parts["NonLa"] = _mu_nguoc(name, root, coll, parts)
    root["parts"] = [p.name for p in parts.values()]
    root["who"] = "tin"
    return root, parts


# ---------------------------------------------------------------------
# Tên trộm — 80 phân
# ---------------------------------------------------------------------
P_TROM = dict(HIP=0.8, TH=0.58, TW=0.54, TD=0.27, AW=0.23, AD=0.25, EL=0.27, LA=0.26, KN=0.4,
              skin_mat="T2_Da_Trom", skin_rgb=(0.6, 0.39, 0.27), top_m="T2_Soc_Trom",
              bot=dict(m="AV_Jean_Den", hem="AV_Jean_Den", kind="jean"),
              shoe=dict(up="AV_Giay_DaDen", sole="AV_Giay_DaDen", kind="da"),
              sleeve=dict(m="T2_Soc_Trom", cuff="T2_SocTrom_Dam"))


def _mat_trom(face):
    """mặt dán tên trộm + băng bịt mắt đen có hai lỗ mắt (vẽ thẳng lên ảnh mặt)"""
    nm = f"mat_trom_{face}"
    im = bpy.data.images.get(nm + "_bit")
    if im: return im
    src = NV.make_face(nm, face, **NV.FACE_ARGS["trom"])
    n = src.size[0]
    px = np.array(src.pixels[:], np.float32).reshape(n, n, 4)
    fa = NV.FACE_ARGS["trom"]
    yc = fa["eye_y"]; ew, eh = fa["eye_w"], fa["eye_h"]
    vv = (np.arange(n) + 0.5) / n
    # dải băng (theo v): phủ quanh mắt, cao hơn mắt một chút; giữ lòng trắng + con ngươi (lỗ mắt)
    band = (np.abs(vv - yc) < eh * 0.95)[:, None] & np.ones((1, n), bool)
    lum = px[..., :3].mean(-1)
    giu = (px[..., 3] > 0.5) & (lum > 0.75)                       # lòng trắng mắt
    uu = (np.arange(n) + 0.5) / n
    U, V = np.meshgrid(uu, vv)
    for sx in (-1, 1):                                            # giữ cả con ngươi bên trong lỗ mắt
        cx = 0.5 + sx * fa["eye_dx"]
        giu |= (((U - cx) / (ew * 0.62)) ** 2 + ((V - yc) / (eh * 0.62)) ** 2) < 1.0
    vung = band & ~giu
    px[vung] = (0.015, 0.015, 0.018, 1.0)
    im = bpy.data.images.new(nm + "_bit", n, n, alpha=True)
    im.pixels.foreach_set(px.ravel())
    im.filepath_raw = os.path.join(S.TEX, nm + "_bit.png"); im.file_format = 'PNG'; im.save(); im.pack()
    return im


def dat_mat_trom(parts, face):
    im = _mat_trom(face)
    m = parts["Dau"].data.materials[0]
    for nd in m.node_tree.nodes:
        if nd.type == 'TEX_IMAGE': nd.image = im


def trom(name="NV_Trom", face="gian", coll=None):
    mats()
    coll = coll or S.C_NV
    root, parts = AV.than_dung(name, "trom", face, coll, P_TROM,
                               lambda g, W, D, TH: AV.ao_thun(g, W, D, TH, M["T2_Soc_Trom"], M["T2_SocTrom_Dam"]))
    dat_mat_trom(parts, face)
    # dây buộc băng bịt mắt vòng ra sau đầu + hai đuôi dây
    g = MB(f"{name}_BitMat")
    HR = NV.HEAD_R
    zc = (NV.FACE_ARGS["trom"]["eye_y"] - 0.5) * NV.HEAD_H
    for k in range(13):
        a = R_(40 + k * (280 / 12))                                # chỉ vòng sau, chừa mặt trước
        x, y = math.sin(a) * (HR + 0.008), -math.cos(a) * (HR + 0.008)
        rbox(g, (x, y, zc), (0.05, 0.016, 0.075), M["T2_BitMat"], rotz(a))
    for sx in (-1, 1):
        rbox(g, (sx * 0.03, HR + 0.03, zc - 0.05), (0.03, 0.012, 0.12), M["T2_BitMat"], roty(R_(sx * 18)) @ rotx(R_(12)))
    parts["BitMat"] = finish(g, root, (0, 0, 0), coll, bevel=0.004, parent=parts["Dau"])
    # mũ len xám (beanie gập vành)
    g = MB(f"{name}_NonLa")
    g.lathe([(0.0, 0.3), (0.09, 0.295), (0.16, 0.26), (0.195, 0.2), (0.198, 0.12)], (0, 0, 0), M["T2_MuLen_Xam"], segs=36)
    g.lathe([(0.2, 0.1), (0.212, 0.1), (0.214, 0.17), (0.2, 0.175)], (0, 0, 0), M["T2_MuLen_Xam"], segs=36)
    parts["NonLa"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    # túi vải bố đeo sau lưng (dây chéo)
    th = parts["Than"]; W, D, TH = P_TROM["TW"], P_TROM["TD"], P_TROM["TH"]
    g = MB(f"{name}_Tui")
    g.lathe([(0.0, -0.17), (0.14, -0.15), (0.17, 0.0), (0.12, 0.13), (0.04, 0.18), (0.0, 0.19)], (0, D / 2 + 0.16, TH * 0.45),
            M["T2_TuiVai"], segs=20)
    for sy in (-1, 1):
        a = Vector((-W * 0.3, sy * (D / 2 + 0.008), TH)); b_ = Vector((W * 0.3, sy * (D / 2 + 0.008), 0.08))
        mid = (a + b_) / 2; ang = math.atan2(b_.x - a.x, b_.z - a.z)
        rbox(g, mid, (0.04, 0.012, (b_ - a).length), M["T2_TuiVai"], roty(ang))
    parts["Tui"] = finish(g, root, (0, 0, 0), coll, bevel=0.006, parent=th)
    root["parts"] = [p.name for p in parts.values()]
    root["who"] = "trom"
    bpy.context.view_layer.update()
    s = TROM_CAO / _cao(root)
    root.scale = (s, s, s)
    root["ti_le"] = s
    return root, parts


# ---------------------------------------------------------------------
# Trẻ lớp 6A, lính cứu hỏa
# ---------------------------------------------------------------------
_MAU_TRE = ["T2_Tre_Do", "T2_Tre_Cam", "T2_Tre_XanhDuong", "T2_Tre_XanhLa", "T2_Tre_XanhNgoc", "T2_Tre_Vang", "T2_Tre_TrangXam", "T2_Tre_Nau"]


def tre(name, k=0, face="thuong", coll=None, nu=None):
    """bạn lớp 6A: cao 1,35–1,5 m (Kay cao nhất), mỗi bạn một màu áo, nam/nữ xen kẽ"""
    mats()
    coll = coll or S.C_NV
    nu = (k % 2 == 1) if nu is None else nu
    ao = _MAU_TRE[k % len(_MAU_TRE)]
    da = f"T2_Da_Tre{k % 4}"
    h = 0.9 + 0.08 * ((k * 37) % 5) / 4.0
    P = dict(HIP=0.52 * h, TH=0.5 * h, TW=0.48, TD=0.25, AW=0.215, AD=0.235, EL=0.24 * h, LA=0.22 * h, KN=0.25 * h,
             skin_mat=da, skin_rgb=DA_TRE[k % 4], top_m=ao,
             bot=dict(m=["AV_Jean_Than", "T2_Jean_Xam", "AV_Jean_XanhNhat", "AV_Kaki_Nau"][k % 4],
                      hem=["AV_Jean_ThanSang", "T2_Jean_XamSang", "AV_Jean_XanhNhatSang", "AV_Kaki_Nau"][k % 4], kind="jean"),
             shoe=dict(up="AV_Giay_Trang", sole="AV_De_Xam", lace="AV_Day_Trang"),
             sleeve=dict(m=ao, cuff=ao + "Dam"))
    kieu = k % 3
    def ao_fn(g, W, D, TH):
        if kieu == 0: AV.ao_hoodie(g, W, D, TH, M[ao], M[ao + "Dam"])
        else: AV.ao_thun(g, W, D, TH, M[ao], M[ao + "Dam"])
    root, parts = AV.than_dung(name, "tre_nu" if nu else "tre", face, coll, P, ao_fn, head_mat=f"Dau_tre{int(nu)}_{face}_{k % 4}")
    g = MB(f"{name}_Toc")
    tm = M["AV_Toc_NauDen" if (k % 3 == 2 and "AV_Toc_NauDen" in M) else "AV_Toc_Den"]
    if nu: AV.toc_dan_nu(g, tm, k % 3)
    else: AV.toc_dan_nam(g, tm, k % 2)
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    root["parts"] = [p.name for p in parts.values()]
    root["who"] = "tre_nu" if nu else "tre"
    return root, parts


def cuu_hoa(name, face="quyet_tam", coll=None):
    mats()
    coll = coll or S.C_NV
    P = dict(HIP=0.82, TH=0.6, TW=0.56, TD=0.29, AW=0.24, AD=0.26, EL=0.28, LA=0.27, KN=0.41,
             skin_mat="T2_Da_CuuHoa", skin_rgb=(0.66, 0.44, 0.31), top_m="T2_CuuHoa_Do",
             bot=dict(m="T2_CuuHoa_Do", hem="T2_CuuHoa_DoDam", kind="jean"),
             shoe=dict(up="AV_Giay_DaDen", sole="AV_Giay_DaDen", kind="da"),
             sleeve=dict(m="T2_CuuHoa_Do", cuff="T2_PhanQuang"))
    def ao_fn(g, W, D, TH):
        rbox(g, (0, 0, 0.0), (W + 0.016, D + 0.016, 0.06), M["T2_CuuHoa_DoDam"])
        rbox(g, (0, 0, 0.16), (W + 0.02, D + 0.02, 0.04), M["T2_PhanQuang"])          # sọc phản quang ngang
        rbox(g, (0, 0, TH - 0.14), (W + 0.02, D + 0.02, 0.04), M["T2_PhanQuang"])
        rbox(g, (0, -D / 2 - 0.007, TH / 2), (0.02, 0.012, TH), M["T2_CuuHoa_DoDam"])
    root, parts = AV.than_dung(name, "danong", face, coll, P, ao_fn, head_mat=f"Dau_cuuhoa_{face}")
    g = MB(f"{name}_NonLa")                                                           # mũ cứu hỏa vàng có vành sau
    g.lathe([(0.0, 0.31), (0.12, 0.3), (0.19, 0.25), (0.215, 0.16), (0.22, 0.1)], (0, 0, 0), M["T2_Mu_CuuHoa"], segs=36)
    rbox(g, (0, 0.12, 0.1), (0.42, 0.26, 0.02), M["T2_Mu_CuuHoa"], rotx(R_(-10)))
    rbox(g, (0, -0.2, 0.2), (0.12, 0.02, 0.09), M["T2_PhanQuang"])
    parts["NonLa"] = finish(g, root, (0, 0, 0), coll, bevel=0.004, parent=parts["Dau"])
    root["parts"] = [p.name for p in parts.values()]
    root["who"] = "danong"
    return root, parts


# ---------------------------------------------------------------------
# Đạo cụ: ấm trà của mẹ + chén
# ---------------------------------------------------------------------
def _gom(nm, col):
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    b.inputs['Base Color'].default_value = col + (1,)
    b.inputs['Roughness'].default_value = 0.18
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.08
    M[nm] = m
    return m


def am_tra(name, coll, s=1.0):
    """ấm trà sứ xanh ngọc vẽ hoa trắng, quai mây; gốc = đáy ấm. Cao ~0,22 m (khi s=1)"""
    mg = _gom("T2_Su_XanhNgoc", (0.02, 0.38, 0.33))
    mt = _gom("T2_Su_Trang", (0.85, 0.85, 0.8))
    mq = AV._pl("T2_Quai_May", (0.42, 0.26, 0.1), 0.6)
    g = MB(name)
    g.lathe([(0.0, 0.0), (0.075, 0.0), (0.105, 0.03), (0.12, 0.08), (0.112, 0.13), (0.085, 0.16), (0.055, 0.17)],
            (0, 0, 0), mg, segs=40)
    g.lathe([(0.0, 0.18), (0.06, 0.178), (0.062, 0.168), (0.05, 0.165)], (0, 0, 0), mg, segs=32)      # nắp
    g.lathe([(0.0, 0.18), (0.016, 0.18), (0.02, 0.2), (0.0, 0.215)], (0, 0, 0), mt, segs=16)           # núm nắp
    g.lathe([(0.12, 0.078), (0.123, 0.078), (0.123, 0.092), (0.12, 0.092)], (0, 0, 0), mt, segs=40)    # viền trắng
    # vòi: chuỗi trụ cong ra trước (-Y)
    pts = [Vector((0, -0.1, 0.06)), Vector((0, -0.15, 0.09)), Vector((0, -0.185, 0.13)), Vector((0, -0.2, 0.165))]
    for a, b_ in zip(pts, pts[1:]):
        g.cyl(a, b_, 0.022 - 0.004 * pts.index(a), mg, segs=14)
    # quai mây cong trên nắp
    for k in range(9):
        t0, t1 = k / 9, (k + 1) / 9
        p0 = Vector((math.cos(math.pi * t0) * 0.085, 0, 0.17 + math.sin(math.pi * t0) * 0.09))
        p1 = Vector((math.cos(math.pi * t1) * 0.085, 0, 0.17 + math.sin(math.pi * t1) * 0.09))
        g.cyl(p0, p1, 0.009, mq, segs=10)
    ob = finish(g, None, (0, 0, 0), coll, bevel=0)
    ob.scale = (s, s, s)
    return ob


def chen(name, coll, up=True):
    """chén trà sứ trắng viền xanh; up=False: úp ngược"""
    mt = _gom("T2_Su_Trang", (0.85, 0.85, 0.8))
    mg = _gom("T2_Su_XanhNgoc", (0.02, 0.38, 0.33))
    g = MB(name)
    prof = [(0.0, 0.0), (0.022, 0.0), (0.026, 0.006), (0.04, 0.045), (0.036, 0.045), (0.02, 0.01), (0.0, 0.01)]
    if not up: prof = [(r, 0.045 - z) for r, z in prof]
    g.lathe(prof, (0, 0, 0), mt, segs=24)
    zc = 0.041 if up else 0.004
    g.lathe([(0.039, zc), (0.0405, zc), (0.0405, zc + 0.004), (0.039, zc + 0.004)], (0, 0, 0), mg, segs=24)
    return finish(g, None, (0, 0, 0), coll, bevel=0)


def _cao(root):
    zs = []
    for ob in [root] + list(root.children_recursive):
        if ob.type == 'MESH':
            for c in ob.bound_box:
                zs.append((ob.matrix_world @ Vector(c)).z)
    return max(zs) - root.matrix_world.translation.z


def me_om_am(me_root, mp, am, nghieng=0.0):
    """mẹ ôm ấm trà trước bụng (ấm to gần bằng nửa người mẹ): ấm gắn vào gốc mẹ, đi theo mẹ"""
    s = me_root.get("ti_le", 1.0)
    for k in ("Tay_T", "Tay_P"):
        sg = 1 if k == "Tay_T" else -1
        mp[k].rotation_euler = (math.radians(-62), math.radians(sg * -14), 0)
    for k in ("CangTay_T", "CangTay_P"):
        mp[k].rotation_euler = (math.radians(-28), 0, 0)
    am.parent = me_root
    am.matrix_parent_inverse.identity()
    am.location = (0.0, -0.2 / s, 0.13 / s)
    am.rotation_euler = (0, 0, math.radians(90 + nghieng))
    am.scale = (1 / s, 1 / s, 1 / s)
