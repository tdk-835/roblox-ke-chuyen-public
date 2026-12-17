# -*- coding: utf-8 -*-
"""
Dân thị trấn + đạo cụ cho phần quay bản 2.1 (dùng chung khung thân áo bà ba của Mẹ/cô Ba).
Màu dân làng theo HoSoNhanVat 3B.5: nâu / xám tro / xanh xám (không trùng hồng phấn của Mẹ, vàng đất của cô Ba,
xanh rêu của Kay). Cô dâu đỏ, chú rể xanh dương chỉ có ở cảnh cưới.
  build_dan(...)        dân làng nam/nữ, có thể đội nón lá, mặc áo dài (tà trước/sau) + khăn đóng
  build_tt_gay(...)     ông thị trưởng hồi còn gầy (áo the đen, khăn xếp, ria) — câu 4
  can_dong_ho(...)      cân đồng hồ bàn (mặt số 0–120 kg, kim tách riêng xoay được)
  duoc(...)             đuốc cầm tay (lửa phát sáng + đèn điểm)
  te_nuoc(...), gon_song(...)  nước bắn hình vương miện + vòng gợn sóng (co giãn theo thời gian)
"""
import bpy, math, random
import numpy as np
from mathutils import Vector, Matrix

import dung_set_cau40 as S
import nhan_vat_cau40 as NV
import nhan_vat_phu_cau40 as NP

MB, M = S.MB, S.M
rotx, roty, rotz = S.rotx, S.roty, S.rotz
rbox, finish, lock = NV.rbox, NV.finish, NV.lock

# mặt dân: mắt trắng tròn to viền đen như 5 vai chính (16/12, avatar Roblox)
NV.FACE_ARGS["danong"] = dict(brow_thick=0.03, eye_w=0.116, eye_h=0.114, eye_dx=0.182, eye_y=0.49, mouth_s=1.25)
NV.FACE_ARGS["danba"] = dict(lashes=True, lip_col=(0.55, 0.17, 0.15), brow_thick=0.022, eye_w=0.12, eye_h=0.118, eye_dx=0.186, eye_y=0.49,
                             mouth_s=1.2, blush=0.2)

AO = {"nau": ((0.34, 0.2, 0.11), (0.22, 0.12, 0.06)),
      "xamtro": ((0.3, 0.29, 0.28), (0.19, 0.185, 0.18)),
      "xanhxam": ((0.25, 0.34, 0.37), (0.15, 0.22, 0.25)),
      "nauden": ((0.19, 0.12, 0.075), (0.11, 0.065, 0.04)),
      "do": ((0.62, 0.055, 0.045), (0.42, 0.03, 0.025)),
      "xanhduong": ((0.07, 0.16, 0.46), (0.04, 0.09, 0.28)),
      "the": None}
SKINS = [(0.68, 0.45, 0.32), (0.6, 0.39, 0.27), (0.73, 0.5, 0.36), (0.64, 0.42, 0.29), (0.7, 0.47, 0.34)]


def _cloth(key, col, **kw):
    if key not in M:
        NV.m_cloth(key, col, **kw); NV.add_ao(M[key])
    return M[key]


def _mats():
    NP.mats()
    _cloth("Quan_Trang", (0.78, 0.76, 0.7), fold_scale=2.4, fold_amt=0.3, dir_='X')
    _cloth("Quan_XamDen", (0.09, 0.09, 0.1), fold_scale=2.4, fold_amt=0.3, dir_='X')
    if "KhanDong_Do" not in M:
        NV.m_cloth("KhanDong_Do", (0.6, 0.06, 0.04), fold_scale=14.0, fold_amt=0.5, rough=0.45, sheen=0.3)
        NV.m_cloth("KhanDong_Xanh", (0.06, 0.13, 0.4), fold_scale=14.0, fold_amt=0.5, rough=0.45, sheen=0.3)
        NV.m_plain("ChiVang", (0.9, 0.62, 0.18), 0.3, metal=1.0)
        NV.m_cloth("TapDe", (0.3, 0.36, 0.42), fold_scale=3.0, fold_amt=0.3)


QUAN = {"den": "Quan_Den", "nausam": "Quan_NauSam", "trang": "Quan_Trang", "xamden": "Quan_XamDen"}


def _skin(i):
    nm = f"Da_Dan_{i}"
    if nm not in M:
        NV.m_skin(nm, SKINS[i])
    return M[nm], SKINS[i]


def _khan_dong(g, km, gold=None, k=1.05):
    """khăn đóng (giống ông Sáu, nới theo đầu): vành quấn nhiều lớp, đỉnh phẳng"""
    g.lathe([(r * k, z) for (r, z) in [(0.0, 0.215), (0.16, 0.215), (0.188, 0.205), (0.196, 0.17), (0.196, 0.11), (0.19, 0.075),
                                       (0.172, 0.068), (0.165, 0.09)]], (0, 0, 0), km, segs=40)
    for j in range(4):
        zc = 0.09 + j * 0.03
        g.lathe([(0.193 * k, zc - 0.012), (0.2 * k, zc), (0.193 * k, zc + 0.012)], (0, 0, 0), gold if (gold and j == 1) else km, segs=40,
                R=rotx(math.radians(4 * (1 if j % 2 else -1))))


def build_dan(name, gioi="nam", ao="nau", quan="den", face="thuong", coll=None, b=1.0, da=0, non=False, khan=None,
              tadai=False, toc="den", tapde=False):
    """dân thị trấn: từ 16/12 dùng avatar Roblox (avatar_roblox.build_dan). Bản áo bà ba cũ: build_dan_cu."""
    import avatar_roblox as AV
    return AV.build_dan(name, gioi, ao, quan, face, coll, b=b, da=da, non=non, khan=khan, tadai=tadai, toc=toc, tapde=tapde)


def build_dan_cu(name, gioi="nam", ao="nau", quan="den", face="thuong", coll=None, b=1.0, da=0, non=False, khan=None,
                 tadai=False, toc="den", tapde=False):
    """dân làng (bản áo bà ba cũ). gioi: nam|nu. khan: None|'do'|'xanh' (khăn đóng). tadai: thêm tà áo dài trước/sau."""
    _mats()
    coll = coll or S.C_NV
    if ao == "the":
        mao, maod = M["AoThe_Den"], M["AoThe_Vien"]
    else:
        a1, a2 = AO[ao]
        mao = _cloth(f"BaBa_{ao}", a1, fold_scale=2.2, fold_amt=0.2, sheen=0.3)
        maod = _cloth(f"BaBa_{ao}_Dam", a2, fold_scale=5.0, fold_amt=0.08)
    mq = M[QUAN[quan]]
    mda, skin = _skin(da)
    who = "danong" if gioi == "nam" else "danba"
    if gioi == "nam":
        HIP, TW, TD, TH = 0.84, 0.47, 0.25, 0.58
    else:
        HIP, TW, TD, TH = 0.79, 0.43, 0.235, 0.53
    root, parts = NP._women_body(name, who, face, coll, mao, maod, mq, mda, skin, HIP=HIP, TW=TW, TD=TD, TH=TH, b=b)
    # tóc
    g = MB(f"{name}_Toc")
    if gioi == "nam":
        tm = M["Toc_Bac"] if toc == "bac" else M["Toc_Den"]
        NV.hair_cap(g, tm, front_z=0.12, back_z=-0.1, side_z=0.0)
        for x in (-0.1, -0.045, 0.01):                       # mái rẽ ngôi lệch, chải sang phải
            lock(g, tm, [(x, -0.155, 0.19), (x + 0.05, -0.178, 0.2), (x + 0.11, -0.16, 0.185)], 0.034, 0.012)
    else:
        tm = M["Toc_Bac"] if toc == "bac" else M["Toc_DenMe"]
        NP._head_hair_women(g, tm, "dan")
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    if khan:
        g = MB(f"{name}_Khan")
        _khan_dong(g, M["KhanDong_Do" if khan == "do" else "KhanDong_Xanh"], M["ChiVang"])
        parts["Khan"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    if non:
        nl = NP.non_la(f"{name}_NonLa", coll)
        nl.parent = parts["Dau"]; nl.location = (0, 0.03, 0.365); nl.rotation_euler = (math.radians(-12), 0, 0)
        parts["NonLa"] = nl
    W, D = TW * b, TD * b
    if tadai:                                                # tà áo dài trước + sau, dài tới ống chân
        g = MB(f"{name}_TaAo")
        Lf = HIP - 0.24
        for sy in (-1, 1):
            NP.taper_box(g, (0, sy * (D / 2 + 0.004), -0.14 - Lf / 2), (W * 0.84, 0.016, Lf), mao, bot=(1.14, 1.0))
            rbox(g, (0, sy * (D / 2 + 0.006), -0.14 - Lf + 0.012), (W * 0.84 * 1.14, 0.02, 0.024), maod)
        parts["TaAo"] = finish(g, root, (0, 0, 0), coll, bevel=0.006, parent=parts["Than"])
    if tapde:                                                # tạp dề bà hàng cá
        g = MB(f"{name}_TapDe")
        R0 = W / 2 if b <= 1.3 else W / 2 * 0.98
        rbox(g, (0, -D / 2 * (0.72 if b > 1.3 else 1.0) - 0.02, -0.12), (W * 0.62, 0.02, 0.36), M["TapDe"])
        parts["TapDe"] = finish(g, root, (0, 0, 0), coll, bevel=0.006, parent=parts["Than"])
    root["parts"] = [p.name for p in parts.values()]
    root["who"] = who
    return root, parts


def pose_dan(parts, kind="dung", s=1.0):
    """tư thế dân làng: dung | vo_tay | chi | cam_duoc | khum_tay | om_bung"""
    for k, p in parts.items():
        if k in ("Toc", "Khan", "NonLa", "TaAo", "TapDe"): continue
        if p.type == 'EMPTY' and k.startswith("Ong"): continue
        p.rotation_euler = (0, 0, 0)
    R = math.radians
    if kind == "dung":
        parts["Tay_T"].rotation_euler = (R(-4), R(5), 0); parts["Tay_P"].rotation_euler = (R(-4), R(-5), 0)
        parts["CangTay_T"].rotation_euler = (R(-14), 0, 0); parts["CangTay_P"].rotation_euler = (R(-14), 0, 0)
    elif kind == "vo_tay":       # hai tay chụm trước ngực
        parts["Tay_T"].rotation_euler = (R(-40), R(-4), R(-18)); parts["Tay_P"].rotation_euler = (R(-40), R(4), R(18))
        parts["CangTay_T"].rotation_euler = (R(-70), 0, R(28)); parts["CangTay_P"].rotation_euler = (R(-70), 0, R(-28))
    elif kind == "chi":          # tay phải chỉ ra trước
        parts["Tay_P"].rotation_euler = (R(-82), R(-6), 0); parts["CangTay_P"].rotation_euler = (R(-6), 0, 0)
        parts["Tay_T"].rotation_euler = (R(-4), R(5), 0); parts["CangTay_T"].rotation_euler = (R(-16), 0, 0)
    elif kind == "cam_duoc":     # tay phải giơ đuốc ngang vai
        parts["Tay_P"].rotation_euler = (R(-62), R(-10), 0); parts["CangTay_P"].rotation_euler = (R(-58), 0, 0)
        parts["Tay_T"].rotation_euler = (R(-4), R(5), 0); parts["CangTay_T"].rotation_euler = (R(-16), 0, 0)
    elif kind == "khum_tay":     # hai tay khum quanh miệng gọi to
        parts["Tay_T"].rotation_euler = (R(-58), R(-6), R(-24)); parts["Tay_P"].rotation_euler = (R(-58), R(6), R(24))
        parts["CangTay_T"].rotation_euler = (R(-112), 0, R(36)); parts["CangTay_P"].rotation_euler = (R(-112), 0, R(-36))
    elif kind == "om_bung":      # hai tay ôm bụng (cười)
        parts["Tay_T"].rotation_euler = (R(-20), R(12), 0); parts["Tay_P"].rotation_euler = (R(-20), R(-12), 0)
        parts["CangTay_T"].rotation_euler = (R(-62), 0, R(30)); parts["CangTay_P"].rotation_euler = (R(-62), 0, R(-30))
    elif kind == "hua":          # tay phải giơ cao thề/hứa
        parts["Tay_P"].rotation_euler = (R(-30), R(-14), R(8)); parts["CangTay_P"].rotation_euler = (R(-120), 0, 0)
        parts["Tay_T"].rotation_euler = (R(-6), R(8), 0); parts["CangTay_T"].rotation_euler = (R(-30), 0, 0)


def build_tt_gay(name, face="cuoi", coll=None):
    """thị trưởng hồi gầy: từ 16/12 dùng avatar (vest đen sọc chỉ). Bản áo the cũ: build_tt_gay_cu."""
    import avatar_roblox as AV
    return AV.build_tt_gay(name, face, coll)


def build_tt_gay_cu(name, face="cuoi", coll=None):
    """ông thị trưởng hồi còn gầy (câu 4): cùng áo the đen viền, khăn xếp, ria như bản béo"""
    _mats()
    coll = coll or S.C_NV
    root, parts = NP._women_body(name, "thitruong", face, coll, M["AoThe_Den"], M["AoThe_Vien"], M["Quan_Den"], M["Da_ThiTruong"],
                                 NP.SKIN_TT, HIP=0.84, TW=0.4, TD=0.22, TH=0.58)
    D = 0.22
    g = MB(f"{name}_TaAo")
    Lf = 0.84 - 0.24
    for sy in (-1, 1):
        NP.taper_box(g, (0, sy * (D / 2 + 0.004), -0.14 - Lf / 2), (0.4 * 0.84, 0.016, Lf), M["AoThe_Den"], bot=(1.14, 1.0))
    finish(g, root, (0, 0, 0), coll, bevel=0.006, parent=parts["Than"])
    k = NV.HEAD_R / 0.2
    g = MB(f"{name}_Cam")
    for sx in (-1, 1):
        lock(g, M["Toc_Den"], [(sx * 0.008 * k, -0.198 * k, -0.046), (sx * 0.05 * k, -0.2 * k, -0.052), (sx * 0.085 * k, -0.19 * k, -0.04),
                                (sx * 0.1 * k, -0.175 * k, -0.02)], 0.015, 0.005)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    g = MB(f"{name}_Khan")
    km = M["KhanXep_Den"]
    g.lathe([(r * k, z) for (r, z) in [(0.0, 0.245), (0.19, 0.245), (0.217, 0.235), (0.224, 0.2), (0.224, 0.1), (0.217, 0.07), (0.2, 0.065), (0.195, 0.09)]],
            (0, 0, 0), km, segs=44)
    for j in range(4):
        NP._ring(g, km, (0, 0, 0.095 + j * 0.038), 0.222 * k, 0.0075, segs=44, rsegs=6)
    for sx in (-1, 1):
        g.tube([(sx * 0.12 * k, -0.19 * k, 0.1), (sx * 0.06 * k, -0.217 * k, 0.14), (0.0, -0.225 * k, 0.172)], 0.011, km, segs=8)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


# ---------------------------------------------------------------------
# CÂN ĐỒNG HỒ BÀN (0–120 kg) — gốc = giữa mặt bàn cân trên mặt đất, mặt số quay -Y, cột bên phải (+X)
# ---------------------------------------------------------------------
def _can_mats():
    if "Son_XanhCan" in M: return
    NV.m_plain("Son_XanhCan", (0.08, 0.26, 0.42), 0.38, metal=0.3)
    NV.m_plain("Cao_Su", (0.035, 0.035, 0.035), 0.85)
    NV.m_plain("MatSo_Kem", (0.92, 0.88, 0.76), 0.35)
    NV.m_plain("Kim_Do", (0.75, 0.04, 0.03), 0.35)
    NV.m_plain("Vach_Den", (0.03, 0.03, 0.03), 0.5)
    NV.m_plain("KinhMat", (0.9, 0.95, 1.0), 0.04)
    b = next(n for n in M["KinhMat"].node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Alpha'].default_value = 0.12; M["KinhMat"].surface_render_method = 'BLENDED'


def can_dong_ho(name, coll, vmax=120, side=1, cot=0.78):
    """side=1: cột + mặt số bên phải (+X); side=-1: bên trái (chữ không bị lật)
    cot: khoảng từ tâm bàn tới cột. 0.31 cũ thì tay người đứng cân (vươn tới 0.5–0.66 m) cắm vào cột + mặt số"""
    _can_mats()
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    g = MB(f"{name}_Than")
    rbox(g, (0, 0, 0.05), (0.5, 0.46, 0.1), M["Son_XanhCan"])
    rbox(g, (0, 0, 0.104), (0.44, 0.4, 0.012), M["Cao_Su"])
    for k in range(9):                                       # gân cao su
        rbox(g, (-0.18 + k * 0.045, 0, 0.112), (0.014, 0.38, 0.006), M["Cao_Su"])
    cx = cot * side
    rbox(g, ((0.25 + cot) / 2 * side, 0.0, 0.035), (cot - 0.25 + 0.04, 0.12, 0.07), M["Son_XanhCan"])   # thanh đế nối bàn ra cột
    rbox(g, (cx, 0.0, 0.04), (0.17, 0.17, 0.08), M["Son_XanhCan"])        # chân cột
    rbox(g, (cx, 0.0, 0.5), (0.07, 0.07, 0.9), M["Son_XanhCan"])          # cột
    dc = Vector((cx, -0.03, 1.02))
    Rd = rotx(math.radians(90))
    R = 0.17
    g.lathe([(0.0, -0.05), (R + 0.01, -0.05), (R + 0.025, -0.02), (R + 0.025, 0.03), (R + 0.005, 0.04), (R, 0.03)], dc, M["Son_XanhCan"], segs=48, R=Rd)
    g.lathe([(0.0, 0.0), (0.012, 0.0), (0.012, 0.012), (0.0, 0.014)], dc + Vector((0, -0.045, 0)), M["Son_XanhCan"], segs=12, R=Rd)
    than = g.done(coll, bevel=0.004)
    than.parent = root
    g = MB(f"{name}_MatSo")
    g.lathe([(R, 0.03), (0.0, 0.03)], dc, M["MatSo_Kem"], segs=48, R=Rd)
    fy = dc.y - 0.031
    def pt(v, rr):
        a = math.radians(-150 + 300 * v / vmax)
        return Vector((dc.x + rr * math.sin(a), fy, dc.z + rr * math.cos(a)))
    for v in range(0, vmax + 1):
        lg = v % 10 == 0; md = v % 5 == 0
        a = math.radians(-150 + 300 * v / vmax)
        ln = 0.026 if lg else (0.017 if md else 0.01)
        g.box(pt(v, R - 0.012 - ln / 2), (0.0035 if lg else 0.0022, 0.002, ln), M["Vach_Den"], roty(a), jitter_uv=False)
    ms = g.done(coll); ms.parent = root
    for v in range(0, vmax + 1, 20):
        p = pt(v, R - 0.062)
        S.text_obj(f"{name}_So{v}", str(v), S.FONT_SIGN, 0.03, (p.x, fy - 0.002, p.z), (math.radians(90), 0, 0), M["Vach_Den"], 0.0008, coll_=coll).parent = root
    S.text_obj(f"{name}_Kg", "kg", S.FONT_SIGN, 0.026, (dc.x, fy - 0.002, dc.z - 0.07), (math.radians(90), 0, 0), M["Kim_Do"], 0.0008, coll_=coll).parent = root
    # mặt kính
    g = MB(f"{name}_Kinh")
    g.lathe([(0.0, 0.0), (R, 0.0)], dc + Vector((0, -0.05, 0)), M["KinhMat"], segs=48, R=Rd)
    kn = g.done(coll); kn.parent = root; kn.visible_shadow = False
    # kim (gốc = tâm mặt số), quay quanh trục Y
    g = MB(f"{name}_Kim")
    g.box((0, -0.004, (R - 0.02) / 2 - 0.02), (0.006, 0.003, R - 0.02 + 0.04), M["Kim_Do"], jitter_uv=False)
    g.lathe([(0, 0), (0.008, 0), (0.008, 0.006), (0, 0.008)], (0, -0.006, 0), M["Kim_Do"], segs=10, R=Rd)
    kim = g.done(coll)
    kim.parent = root; kim.location = dc + Vector((0, -0.036, 0))
    kim["vmax"] = vmax
    root["kim"] = kim.name
    root["mat_so"] = tuple(dc)
    return root, kim


def set_kim(kim, v):
    """kim chỉ v kg (0 ở dưới-trái, tăng theo chiều kim đồng hồ khi nhìn từ trước)"""
    vmax = kim.get("vmax", 120)
    kim.rotation_euler = (0, math.radians(-150 + 300 * v / vmax), 0)


# ---------------------------------------------------------------------
# Đuốc, nước bắn, gợn sóng, băng rôn
# ---------------------------------------------------------------------
def duoc(name, coll, energy=60.0):
    """đuốc tre: gốc = chỗ tay cầm, cán chĩa lên +Z; lửa phát sáng + đèn điểm"""
    if "LuaDuoc" not in M:
        S.m_emit("LuaDuoc", (1.0, 0.5, 0.12), 22.0)
        S.m_emit("LuaDuocLoi", (1.0, 0.85, 0.45), 40.0)
    g = MB(name)
    g.cyl((0, 0, -0.25), (0, 0, 0.42), 0.022, M["TreGia"], segs=8)
    g.lathe([(0.0, 0.38), (0.045, 0.39), (0.05, 0.47), (0.04, 0.52), (0.0, 0.53)], (0, 0, 0), M["Day"], segs=12)
    g.lathe([(0.0, 0.5), (0.055, 0.53), (0.06, 0.6), (0.035, 0.7), (0.012, 0.79), (0.0, 0.83)], (0, 0, 0), M["LuaDuoc"], segs=14)
    g.lathe([(0.0, 0.52), (0.032, 0.55), (0.03, 0.63), (0.0, 0.7)], (0, 0, 0), M["LuaDuocLoi"], segs=10)
    ob = g.done(coll)
    ob.visible_shadow = False
    ld = bpy.data.lights.new(name + "_Lua", 'POINT')
    ld.energy = energy; ld.color = (1.0, 0.55, 0.22); ld.shadow_soft_size = 0.06
    lo = bpy.data.objects.new(name + "_Lua", ld); coll.objects.link(lo)
    lo.parent = ob; lo.location = (0, 0, 0.62)
    return ob


def cam_tay(obj, parts, side="P", off=(0, 0, -0.31), tilt=(0.0, 0.0, 0.0)):
    """gắn đồ vào bàn tay (con của cẳng tay) nhưng giữ đồ đứng thẳng theo thế giới (+ nghiêng tilt)"""
    obj.parent = parts["CangTay_" + side]
    obj.matrix_parent_inverse = Matrix.Identity(4)
    hz = obj.parent.get("hand_z")
    if hz is not None:                                   # avatar: off.z tính theo bàn tay cũ ở -0,31 -> dời về tâm bàn tay mới
        off = (off[0], off[1], off[2] + 0.31 + hz)
    obj.location = off
    bpy.context.view_layer.update()
    qp = obj.parent.matrix_world.to_quaternion()
    from mathutils import Euler
    obj.rotation_euler = (qp.inverted() @ Euler(tilt).to_quaternion()).to_euler()


def _nuoc_mat():
    if "NuocBan" not in M:
        m, nt, b, o = S.mat_new("NuocBan")
        b.inputs['Base Color'].default_value = (0.85, 0.95, 0.95, 1)
        b.inputs['Roughness'].default_value = 0.08
        b.inputs['Transmission Weight'].default_value = 0.4
        b.inputs['Emission Color'].default_value = (0.8, 0.95, 1.0, 1)
        b.inputs['Emission Strength'].default_value = 0.35
        M["NuocBan"] = m
    return M["NuocBan"]


def te_nuoc(name, coll, seed=3, n=22):
    """vương miện nước bắn: gốc = tâm mặt nước, cao ~0.35 khi scale 1"""
    mt = _nuoc_mat()
    rng = random.Random(seed)
    g = MB(name)
    for k in range(n):
        a = k * math.tau / n + rng.uniform(-0.1, 0.1)
        r0, h = 0.09, rng.uniform(0.16, 0.3)
        p0 = Vector((math.cos(a) * r0, math.sin(a) * r0, 0.0))
        p1 = Vector((math.cos(a) * (r0 + 0.07), math.sin(a) * (r0 + 0.07), h))
        g.cyl(p0, p1, 0.011, mt, segs=6)
        q = p1 + Vector((math.cos(a) * 0.03, math.sin(a) * 0.03, 0.03))
        g.lathe([(0, -0.016), (0.016, 0), (0, 0.016)], q, mt, segs=8)
    g.lathe([(0.0, 0.0), (0.045, 0.0), (0.03, 0.2), (0.018, 0.34), (0.0, 0.38)], (0, 0, 0), mt, segs=12)        # cột nước giữa
    g.lathe([(0.07, 0.0), (0.12, 0.0), (0.11, 0.05), (0.08, 0.04)], (0, 0, 0), mt, segs=32)                     # vành
    ob = g.done(coll); ob.visible_shadow = False
    return ob


def gon_song(name, coll, n=3):
    mt = _nuoc_mat()
    g = MB(name)
    for k in range(n):
        NP._ring(g, mt, (0, 0, 0), 0.25 + k * 0.22, 0.012 - 0.002 * k, segs=48, rsegs=6)
    ob = g.done(coll); ob.visible_shadow = False
    return ob


def bang_ron(name, coll, text, loc, w=2.6, h=0.5, rz=0.0, nen=(0.62, 0.05, 0.04), chu=(0.98, 0.82, 0.25), size=0.26, cot=True, z_cot=None):
    """băng rôn vải đỏ chữ vàng căng giữa 2 cột tre (gốc = giữa băng)"""
    key = f"VaiRon_{nen}"
    if key not in M:
        NV.m_cloth(key, nen, fold_scale=3.0, fold_amt=0.3, sheen=0.35)
    kc = f"ChuRon_{chu}"
    if kc not in M:
        NV.m_plain(kc, chu, 0.4, emit=chu, estr=0.12)
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    root.location = loc; root.rotation_euler = (0, 0, rz)
    g = MB(name + "_Vai")
    nseg = 12
    for k in range(nseg):                                   # vải hơi võng
        x0 = -w / 2 + k * w / nseg; x1 = x0 + w / nseg
        sag = lambda x: -0.05 * (1 - (2 * x / w) ** 2)
        g.quad(Vector((x0, 0, -h / 2 + sag(x0))), Vector((x1, 0, -h / 2 + sag(x1))), Vector((x1, 0, h / 2 + sag(x1) * 0.6)),
               Vector((x0, 0, h / 2 + sag(x0) * 0.6)), M[key])
    if cot:
        zc = z_cot if z_cot is not None else loc[2]
        for sx in (-1, 1):
            g.cyl(Vector((sx * (w / 2 + 0.04), 0.0, -zc - 0.1)), Vector((sx * (w / 2 + 0.04), 0.0, h / 2 + 0.25)), 0.03, M["TreGia"], segs=8)
    v = g.done(coll, recalc=False); v.parent = root
    t = S.text_obj(name + "_Chu", text, S.FONT_SIGN, size, (0, -0.012, -0.02), (math.radians(90), 0, 0), M[kc], 0.004, coll_=coll)
    t.parent = root
    return root
