# -*- coding: utf-8 -*-
"""
Nhân vật đợt 2 tập "Cây Cầu Bốn Mươi Cân", theo HoSoNhanVat.md mục 3B (cùng kiểu khối với Kay/ông Sáu):
  - Mẹ: áo bà ba hồng phấn bạc màu, quần đen, tóc đen búi thấp lẫn sợi bạc, vòng bạc tay trái;
        cao hơn Kay nửa cái đầu. Biến thể: phình to (cảnh twist, b≈2.2) và gầy nhỏ (cảnh kết, 37 cân).
  - Cô Ba bán xôi: mẫu dân làng vàng đất nhạt, nón lá, thúng xôi bên hông.
  - Ông thị trưởng: khổng lồ béo, áo the đen bóng, khăn xếp, cười gượng / mặt đỏ gay.
Dùng sau khi đã import dung_set_cau40 as S (cần S.M có vật liệu set: Go, Tre, PhenTre, De_Dep...).
"""
import bpy, math
import numpy as np
from mathutils import Vector
import dung_set_cau40 as S
import nhan_vat_cau40 as NV

MB, M, N, L = S.MB, S.M, S.N, S.L
math_node, mixc, ramp, bump, noise_tex = S.math_node, S.mixc, S.ramp, S.bump, S.noise_tex
rotx, roty, rotz = S.rotx, S.roty, S.rotz
rbox, finish, lock = NV.rbox, NV.finish, NV.lock

SKIN_ME = (0.66, 0.44, 0.31)
SKIN_COBA = (0.71, 0.48, 0.33)
SKIN_TT = (0.72, 0.44, 0.31)
SKIN_TT_DO = (0.82, 0.29, 0.2)          # mặt đỏ gay (câu 40)


def _bsdf(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def m_non_la(name="NonLa"):
    """lá nón vàng rơm: vòng nan đồng tâm quanh chóp + đường ghép lá xuyên tâm (gốc object = chóp nón)"""
    m, nt, b, o = S.mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    wv = N(nt, 'ShaderNodeTexWave'); wv.wave_type = 'RINGS'; wv.rings_direction = 'SPHERICAL'
    wv.inputs['Scale'].default_value = 10.5; wv.inputs['Distortion'].default_value = 0.4
    L(nt, tc.outputs['Object'], wv.inputs['Vector'])
    ring = ramp(nt, wv.outputs['Fac'], [(0.0, (1, 1, 1)), (0.1, (0, 0, 0)), (0.9, (0, 0, 0)), (1.0, (1, 1, 1))])
    ang = math_node(nt, 'ARCTAN2', sep.outputs[1], sep.outputs[0])
    seam = ramp(nt, math_node(nt, 'SINE', math_node(nt, 'MULTIPLY', ang, 18.0)), [(0.9, (0, 0, 0)), (0.99, (1, 1, 1))])
    n1 = noise_tex(nt, tc.outputs['Object'], 22.0, 3, 0.5)
    base = mixc(nt, ramp(nt, n1.outputs[0], [(0.35, (0, 0, 0)), (0.7, (1, 1, 1))]), (0.6, 0.48, 0.27), (0.74, 0.62, 0.38))
    lines = math_node(nt, 'MAXIMUM', ring, math_node(nt, 'MULTIPLY', seam, 0.6))
    L(nt, mixc(nt, lines, base, (0.34, 0.25, 0.12)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.66
    b.inputs['Sheen Weight'].default_value = 0.2
    L(nt, bump(nt, lines, 0.3, 0.004), b.inputs['Normal'])
    M[name] = m
    return m


def m_xoi(name="Xoi"):
    m, nt, b, o = S.mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    vo = N(nt, 'ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 140.0
    L(nt, tc.outputs['Object'], vo.inputs['Vector'])
    g = ramp(nt, vo.outputs['Distance'], [(0.0, (1, 1, 1)), (0.55, (0, 0, 0))])
    L(nt, mixc(nt, g, (0.6, 0.57, 0.47), (0.86, 0.84, 0.76)), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.5
    b.inputs['Subsurface Weight'].default_value = 0.25
    b.inputs['Subsurface Radius'].default_value = (0.5, 0.45, 0.35)
    b.inputs['Subsurface Scale'].default_value = 0.01
    L(nt, bump(nt, g, 0.5, 0.004), b.inputs['Normal'])
    M[name] = m
    return m


_DONE = False
def mats():
    global _DONE
    NV.build_char_materials()
    if _DONE:
        return
    _DONE = True
    NV.m_cloth("BaBa_HongPhan", (0.55, 0.31, 0.30), fold_scale=2.2, fold_amt=0.2, sheen=0.3)
    NV.m_cloth("BaBa_HongPhanDam", (0.40, 0.205, 0.2), fold_scale=5.0, fold_amt=0.08)
    NV.m_cloth("BaBa_VangDat", (0.62, 0.46, 0.21), fold_scale=2.2, fold_amt=0.2, sheen=0.3)
    NV.m_cloth("BaBa_VangDatDam", (0.44, 0.30, 0.12), fold_scale=5.0, fold_amt=0.08)
    NV.m_cloth("Quan_NauSam", (0.075, 0.05, 0.035), fold_scale=2.6, fold_amt=0.25, dir_='X', sheen=0.3)
    ql = NV.m_cloth("Quan_Lanh", (0.026, 0.022, 0.024), fold_scale=2.4, fold_amt=0.4, rough=0.55, sheen=0.25, dir_='X', weave=150)
    bq = _bsdf(ql); bq.inputs['Coat Weight'].default_value = 0.1; bq.inputs['Coat Roughness'].default_value = 0.35   # quần lãnh đen, ánh mềm
    bq.inputs['Sheen Tint'].default_value = (0.5, 0.45, 0.45, 1)
    NV.m_plain("De_DepTong", (0.2, 0.12, 0.065), 0.7)
    NV.m_plain("Quai_DepTong", (0.16, 0.05, 0.035), 0.5)
    the = NV.m_cloth("AoThe_Den", (0.026, 0.025, 0.03), fold_scale=1.8, fold_amt=0.45, rough=0.3, sheen=0.55, weave=160)
    bt = _bsdf(the); bt.inputs['Coat Weight'].default_value = 0.22; bt.inputs['Coat Roughness'].default_value = 0.35
    bt.inputs['Roughness'].default_value = 0.5           # bóng dịu như lụa the, không thành đốm sáng lớn
    NV.m_cloth("AoThe_Vien", (0.06, 0.055, 0.06), fold_scale=5.0, fold_amt=0.1, rough=0.35, sheen=0.4)
    NV.m_cloth("KhanXep_Den", (0.022, 0.02, 0.022), fold_scale=14.0, fold_amt=0.55, rough=0.42, sheen=0.25)
    NV.m_hair("Toc_DenMe", (0.02, 0.017, 0.016), (0.055, 0.045, 0.04))
    NV.m_skin("Da_Me", SKIN_ME)
    NV.m_skin("Da_CoBa", SKIN_COBA)
    NV.m_skin("Da_ThiTruong", SKIN_TT)
    for nm in ("BaBa_HongPhan", "BaBa_HongPhanDam", "BaBa_VangDat", "BaBa_VangDatDam", "Quan_NauSam", "Quan_Lanh",
               "AoThe_Den", "AoThe_Vien", "KhanXep_Den", "Toc_DenMe"):
        NV.add_ao(M[nm])
    NV.m_plain("Bac_Vong", (0.92, 0.92, 0.94), 0.16, metal=1.0)
    NV.m_plain("Nut_Vang", (0.85, 0.6, 0.22), 0.28, metal=1.0)
    NV.m_plain("Quai_Non", (0.07, 0.045, 0.03), 0.6)          # quai nón nâu sẫm (tránh hồng = màu riêng của Mẹ)
    NV.m_plain("LaChuoi", (0.1, 0.27, 0.05), 0.45)
    m_xoi("Xoi")
    m_non_la("NonLa")


def _ring(g, mat, center, R, r, segs=24, rsegs=10):
    """vòng tròn (xuyến) quanh trục Z tại center"""
    prof = [(R + r * math.cos(2 * math.pi * k / rsegs), r * math.sin(2 * math.pi * k / rsegs)) for k in range(rsegs + 1)]
    g.lathe(prof, center, mat, segs=segs)


CAP_R, CAP_DOME, CAP_TOP = NV.HEAD_R + 0.014, 0.09, 0.226


def _cap_in(p):
    rxy = math.hypot(p.x, p.y)
    if p.z <= CAP_DOME:
        return rxy - CAP_R
    q = (p.z - CAP_DOME) / (CAP_TOP - CAP_DOME)
    return (rxy / CAP_R) ** 2 + q * q - 1.0


def _cap_pt(d, off):
    """điểm trên mặt mũ tóc theo hướng d (từ tâm đầu), đẩy ra ngoài off mét"""
    d = d.normalized(); lo, hi = 0.0, 0.5
    for _ in range(28):
        m = (lo + hi) / 2
        if _cap_in(d * m) < 0: lo = m
        else: hi = m
    return d * (lo + off)


def _comb_path(sx, u, n=11):
    """đường một sợi tóc chải từ đường ngôi giữa (u=0 mép trán → u=1 đỉnh đầu), vòng qua thái dương, về búi ở gáy"""
    a = Vector((sx * 0.012, -0.175 + 0.2 * u, 0.14 + 0.08 * u)).normalized()
    b = Vector((sx * (0.95 - 0.45 * u), -0.05 + 0.35 * u, 0.22 + 0.25 * u)).normalized()
    c = Vector((sx * 0.18, 0.95, -0.32)).normalized()
    out = []
    for t in np.linspace(0, 1, n):
        out.append(a.slerp(b, t * 2) if t < 0.5 else b.slerp(c, (t - 0.5) * 2))
    return out


def _head_hair_women(g, tm, style, silver=()):
    """tóc phụ nữ: mũ tóc rẽ ngôi giữa, các sợi chải ôm thái dương về búi thấp ở gáy"""
    NV.hair_cap(g, tm, front_z=0.125 if style == "me" else 0.11, back_z=-0.06, side_z=0.0, r=CAP_R, top=CAP_TOP)
    K = 8
    for sx in (-1, 1):
        lock(g, tm, [tuple(_cap_pt(d, 0.004)) for d in _comb_path(sx, -0.16)], 0.026, 0.02)   # mảng mép tóc che viền mũ
        for k in range(K):
            u = k / (K - 1)
            sv = (sx, k) in silver
            pts = [tuple(_cap_pt(d, 0.009 if sv else 0.002)) for d in _comb_path(sx, u)]
            lock(g, M["Toc_Bac"] if sv else tm, pts, 0.012 if sv else 0.015, 0.009 if sv else 0.012)
    if style == "coba":          # cô Ba: tóc mái ngắn lệch trên trán
        for k, x in enumerate((-0.1, -0.05, 0.0, 0.05)):
            pts = [(x, -0.16, 0.2), (x + 0.02, -0.185, 0.16), (x + 0.045, -0.18, 0.125 - 0.01 * (k % 2))]
            lock(g, tm, pts, 0.04, 0.012)
    bun_c = Vector((0, 0.19, -0.065))
    g.lathe([(0.0, -0.06), (0.06, -0.05), (0.078, -0.02), (0.075, 0.01), (0.0, 0.02)], bun_c, tm, segs=22, R=rotx(math.radians(90)))
    # búi cuộn: một dải tóc cuộn xoắn ốc từ ngoài vào giữa, nhô dần ra sau (nhìn sau thấy rõ là búi tóc)
    pts = []
    for t in np.linspace(0, 1, 40):
        a = t * 2.3 * 2 * math.pi
        rr = 0.07 * (1 - t) + 0.012
        pts.append(tuple(bun_c + Vector((rr * math.cos(a), 0.03 + 0.045 * t ** 0.7, rr * math.sin(a)))))
    lock(g, tm, pts, 0.03, 0.022)
    return bun_c


def taper_box(g, c, s, mat, bot=(1.0, 1.0), top=(1.0, 1.0)):
    """hộp vát: mặt dưới/trên co giãn theo (x, y) quanh tâm -> ống quần loe, đùi thuôn"""
    g.box(c, s, mat, jitter_uv=True)
    g.bm.verts.ensure_lookup_table()
    c = Vector(c)
    for v in g.bm.verts[-8:]:
        k = bot if v.co.z < c.z else top
        v.co.x = c.x + (v.co.x - c.x) * k[0]
        v.co.y = c.y + (v.co.y - c.y) * k[1]


def _women_body(name, who, face, coll, ao, aod, quan, da, skin, HIP=0.8, TW=0.42, TD=0.23, TH=0.54, b=1.0, vong=False):
    """phụ nữ mặc áo bà ba (Mẹ, cô Ba). b = độ phình thân (1 = thường). Gốc = sàn giữa hai bàn chân, mặt hướng -Y."""
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = {}
    bl = 1 + (b - 1) * 0.55              # tay chân phình ít hơn thân
    LX = 0.104 * (1 + (b - 1) * 0.8)
    THIGH = HIP / 2; SH = HIP - THIGH
    for sx, nm in ((-1, "Chan_T"), (1, "Chan_P")):
        # MỘT ống quần rộng liền từ hông tới mắt cá (kiểu chân Roblox, quần ống rộng che gối): không còn bậc ở đầu gối.
        # Đỉnh kéo lên trên khớp hông 0.08 cho giấu trong vạt áo khi bước.
        g = MB(f"{name}_{nm}")
        hem = -HIP + 0.085
        taper_box(g, (0, 0, (0.08 + hem) / 2), (0.182 * bl, 0.215 * bl, 0.08 - hem), quan, bot=(1.07, 1.05))   # chừa khe giữa hai ống
        F_ = -HIP                                                                                 # mặt đất (tọa độ khớp hông)
        rbox(g, (0, 0.0, F_ + 0.075), (0.085 * bl, 0.09 * bl, 0.06), da)                         # cổ chân dưới gấu
        rbox(g, (0, -0.055, F_ + 0.044), (0.108 * bl, 0.22, 0.05), da)                           # bàn chân, mũi lộ ra trước gấu
        rbox(g, (0, -0.05, F_ + 0.011), (0.13 * bl, 0.27, 0.022), M["De_DepTong"])               # đế dép tông
        for qx in (-1, 1):                                                                        # quai chữ V
            g.cyl((0.0, -0.13, F_ + 0.072), (qx * 0.052 * bl, -0.035, F_ + 0.076), 0.009, M["Quai_DepTong"], segs=6)
        g.cyl((0.0, -0.13, F_ + 0.03), (0.0, -0.13, F_ + 0.075), 0.006, M["Quai_DepTong"], segs=6)    # chốt kẹp ngón
        chan = finish(g, root, (sx * LX, 0.015, HIP), coll)               # khớp hông lùi ra sau chút: bước không lòi trước vạt áo
        parts[nm] = chan
        # giữ khớp gối (Empty) để code tư thế cũ không lỗi; ống quần liền nên gối không gập
        kn = bpy.data.objects.new(f"{name}_Ong{nm}", None); coll.objects.link(kn)
        kn.parent = chan; kn.location = (0, 0, -THIGH)
        parts["Ong" + nm] = kn
    # thân áo bà ba (gốc hông)
    g = MB(f"{name}_Than")
    W, D = TW * b, TD * b
    big = b > 1.3
    if big:
        return _women_big(name, who, face, coll, ao, aod, quan, da, skin, root, parts, HIP, W, D, TH, bl, vong)
    rbox(g, (0, 0, TH / 2 - 0.02), (W, D, TH + 0.04), ao)
    rbox(g, (0, 0, -0.07), (W + 0.012, D + 0.012, 0.15), ao)                 # vạt áo phủ hông
    rbox(g, (0, 0, -0.142), (W + 0.016, D + 0.016, 0.022), aod)              # gấu áo
    for sx in (-1, 1):                                                       # xẻ tà hai bên
        rbox(g, (sx * (W / 2 + 0.009), 0, -0.085), (0.006, 0.05 * b, 0.12), aod)
    g.lathe([(0.07, 0.0), (0.096, 0.0), (0.096, 0.014), (0.07, 0.014)], (0, 0, TH - 0.006), aod, segs=24)   # cổ tròn
    rbox(g, (0, -D / 2 - 0.004, (TH - 0.03 - 0.13) / 2), (0.03, 0.01, TH + 0.1), aod)                      # nẹp khuy
    for k in range(5):
        z = TH - 0.07 - k * (TH - 0.0) / 5.0
        g.lathe([(0.0, 0.0), (0.012, 0.0), (0.012, 0.006), (0.0, 0.008)], (0, -D / 2 - 0.01, z), M["Nut_Vai"], segs=10, R=rotx(math.radians(90)))
    for sx in (-1, 1):                                                       # hai túi vạt trước
        rbox(g, (sx * 0.11 * b, -D / 2 - 0.009, -0.065), (0.1, 0.012, 0.085), aod)
        rbox(g, (sx * 0.11 * b, -D / 2 - 0.012, -0.022), (0.108, 0.014, 0.022), ao)
    th = finish(g, root, (0, 0, HIP), coll)
    parts["Than"] = th
    return _women_upper(name, who, face, coll, ao, aod, da, skin, root, parts, HIP, TH, W / 2 + 0.07 * bl, bl, vong)


def _women_big(name, who, face, coll, ao, aod, quan, da, skin, root, parts, HIP, W, D, TH, bl, vong):
    """thân phình to như bao lúa (cảnh twist): tiện tròn rồi ép dẹt trước-sau; giữ đủ khuy, túi, cổ tròn"""
    R0, ys = W / 2, 0.72
    prof = [(0.0, TH + 0.02), (R0 * 0.35, TH + 0.015), (R0 * 0.75, TH - 0.03), (R0 * 0.95, TH * 0.72), (R0, TH * 0.4),
            (R0 * 0.98, 0.05), (R0 * 0.93, -0.1), (R0 * 0.9, -0.15), (R0 * 0.86, -0.152), (R0 * 0.8, -0.14)]
    def rz(z):
        pr = sorted(prof[:8], key=lambda p: p[1])
        for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
            if z0 <= z <= z1: return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
        return pr[-1][0]
    g = MB(f"{name}_Than")
    g.lathe(prof, (0, 0, 0), ao, segs=44)
    _ring(g, aod, (0, 0, -0.145), R0 * 0.9, 0.013, segs=44, rsegs=8)                  # gấu áo
    g.lathe([(0.07, 0.0), (0.1, 0.0), (0.1, 0.014), (0.07, 0.014)], (0, 0, TH + 0.012), aod, segs=24)   # cổ tròn
    zs = np.linspace(TH - 0.02, -0.13, 9)
    g.tube([(0, -rz(z) - 0.002, z) for z in zs], 0.016, aod, segs=8)                   # nẹp khuy
    for z in np.linspace(TH - 0.07, -0.08, 5):
        g.lathe([(0.0, 0.0), (0.013, 0.0), (0.013, 0.006), (0.0, 0.009)], (0, -rz(z) - 0.014, z), M["Nut_Vai"], segs=10, R=rotx(math.radians(90)))
    for sx in (-1, 1):
        x = sx * R0 * 0.48; z = -0.06
        yy = -math.sqrt(max(0.0, rz(z) ** 2 - x * x))
        a = math.atan2(x, -yy)
        rbox(g, (x * 1.02, yy * 1.02, z), (0.13, 0.014, 0.1), aod, rotz(a))
    th = finish(g, root, (0, 0, HIP), coll, bevel=0)
    th.scale = (1, ys, 1)
    parts["Than"] = th
    return _women_upper(name, who, face, coll, ao, aod, da, skin, root, parts, HIP, TH, rz(TH - 0.08) + 0.075 * bl, bl, vong)


def _women_upper(name, who, face, coll, ao, aod, da, skin, root, parts, HIP, TH, SX, bl, vong):
    # tay (gốc vai) + cẳng tay (gốc khuỷu)
    for sx, nm in ((-1, "Tay_T"), (1, "Tay_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, 0, -0.14), (0.135 * bl, 0.155 * bl, 0.3), ao)
        tay = finish(g, root, (sx * SX, 0, HIP + TH - 0.06), coll)
        parts[nm] = tay
        g = MB(f"{name}_Cang{nm}")
        rbox(g, (0, 0, -0.11), (0.135 * bl, 0.155 * bl, 0.24), ao)
        rbox(g, (0, 0, -0.235), (0.15 * bl, 0.17 * bl, 0.03), aod)          # gấu tay áo
        rbox(g, (0, 0, -0.31), (0.115 * bl, 0.135 * bl, 0.12), da)          # bàn tay
        if vong and nm == "Tay_T":                                           # vòng bạc cổ tay trái
            _ring(g, M["Bac_Vong"], (0, 0, -0.27), 0.094 * bl, 0.017)
        parts["Cang" + nm] = finish(g, root, (0, 0, -0.28), coll, parent=tay)
    # cổ + đầu
    g = MB(f"{name}_Co")
    g.cyl((0, 0, -0.02), (0, 0, 0.05), 0.062, da, segs=16)
    finish(g, root, (0, 0, HIP + TH), coll, bevel=0)
    face_img = NV.make_face(f"mat_{who}_{face}", face, **NV.FACE_ARGS[who])
    hm = NV.m_head(f"Dau_{who}_{face}", skin, face_img)
    g = MB(f"{name}_Dau")
    NV.head_mesh(g, hm)
    dau = finish(g, root, (0, 0, HIP + TH + 0.04 + NV.HEAD_H / 2), coll, bevel=0)
    parts["Dau"] = dau
    return root, parts


# ---------------------------------------------------------------------
# MẸ
# ---------------------------------------------------------------------
def build_me(name="NV_Me", face="thuong", coll=None, b=1.0, scale=1.0):
    """Mẹ bản avatar Roblox: cardigan hồng phấn, jean xanh nhạt, vòng bạc, tóc ngang vai lẫn sợi bạc"""
    import avatar_roblox as AV
    return AV.build_me(name, face, coll or S.C_NV, b=b, scale=scale)

def _build_me_cu(name="NV_Me", face="thuong", coll=None, b=1.0, scale=1.0):
    mats()
    coll = coll or S.C_NV
    root, parts = _women_body(name, "me", face, coll, M["BaBa_HongPhan"], M["BaBa_HongPhanDam"], M["Quan_Lanh"], M["Da_Me"], SKIN_ME,
                              HIP=0.8, TW=0.42, TD=0.23, TH=0.54, b=b, vong=True)
    g = MB(f"{name}_Toc")
    tm = M["Toc_DenMe"]
    bun_c = _head_hair_women(g, tm, "me", silver=((-1, 1), (-1, 4), (1, 2), (1, 5)))   # lẫn sợi bạc
    g.cyl(bun_c + Vector((-0.12, 0.03, 0.03)), bun_c + Vector((0.12, 0.03, -0.02)), 0.008, M["Go"], segs=8)   # trâm gỗ cài búi
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    root.scale = (scale, scale, scale)
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


def pose_me(parts, kind="dung"):
    for k, p in parts.items():
        if k != "Toc": p.rotation_euler = (0, 0, 0)
    if kind == "dung":           # đứng, tay trái gập nhẹ ra trước (thấy vòng bạc), đầu hơi nghiêng
        parts["Tay_T"].rotation_euler = (math.radians(-10), math.radians(4), 0)
        parts["CangTay_T"].rotation_euler = (math.radians(-38), 0, 0)
        parts["Tay_P"].rotation_euler = (math.radians(2), math.radians(-3), 0)
        parts["CangTay_P"].rotation_euler = (math.radians(-10), 0, 0)
        parts["Dau"].rotation_euler = (math.radians(-4), 0, math.radians(-6))
    elif kind == "phinh":        # phình to: tay xuôi dạng ra theo thân
        parts["Tay_T"].rotation_euler = (math.radians(-6), math.radians(14), 0)
        parts["Tay_P"].rotation_euler = (math.radians(-6), math.radians(-14), 0)
        parts["CangTay_T"].rotation_euler = (math.radians(-20), 0, 0)
        parts["CangTay_P"].rotation_euler = (math.radians(-20), 0, 0)
        parts["Dau"].rotation_euler = (math.radians(-6), 0, math.radians(8))


# ---------------------------------------------------------------------
# CÔ BA BÁN XÔI
# ---------------------------------------------------------------------
def non_la(name, coll):
    """nón lá: gốc object = chóp nón (vòng nan tính theo khoảng cách tới chóp)"""
    g = MB(name)
    Hc, R = 0.25, 0.37
    prof = [(0.0, 0.0), (R * 0.25, -Hc * 0.25), (R * 0.6, -Hc * 0.6), (R, -Hc), (R + 0.004, -Hc - 0.006),
            (R - 0.01, -Hc - 0.004), (R * 0.6 - 0.006, -Hc * 0.6 - 0.006), (0.0, -0.008)]
    g.lathe(prof, (0, 0, 0), M["NonLa"], segs=48)
    g.lathe([(R - 0.004, -Hc - 0.002), (R + 0.008, -Hc + 0.002), (R + 0.008, -Hc - 0.008), (R - 0.004, -Hc - 0.009)], (0, 0, 0), M["Tre"], segs=48)  # vành nón
    return g.done(coll)


def thung_xoi(name, coll):
    g = MB(name)
    g.lathe([(0.0, 0.0), (0.13, 0.0), (0.185, 0.03), (0.205, 0.09), (0.21, 0.15), (0.198, 0.15), (0.192, 0.095), (0.172, 0.04), (0.12, 0.014), (0.0, 0.014)],
            (0, 0, 0), M["PhenTre"], segs=32)
    _ring(g, M["Tre"], (0, 0, 0.152), 0.21, 0.014, segs=32, rsegs=8)          # vành tre
    for k in range(7):                                                        # lá chuối lót vểnh ra mép
        a = k * 2 * math.pi / 7 + 0.3
        rbox(g, (0.19 * math.cos(a), 0.19 * math.sin(a), 0.172), (0.13, 0.075, 0.006), M["LaChuoi"], rotz(a) @ roty(-0.5))
    g.lathe([(0.0, 0.24), (0.09, 0.23), (0.15, 0.205), (0.19, 0.17), (0.196, 0.15)], (0, 0, 0), M["Xoi"], segs=32)   # xôi vun đầy
    return g.done(coll)


def build_co_ba(name="NV_CoBa", face="thuong", coll=None):
    """cô Ba bản avatar Roblox: áo thun vàng đất + tạp dề, jean đen, mũ bucket, tóc đuôi ngựa, thúng xôi"""
    import avatar_roblox as AV
    return AV.build_co_ba(name, face, coll or S.C_NV)

def _build_co_ba_cu(name="NV_CoBa", face="thuong", coll=None):
    mats()
    coll = coll or S.C_NV
    root, parts = _women_body(name, "coba", face, coll, M["BaBa_VangDat"], M["BaBa_VangDatDam"], M["Quan_NauSam"], M["Da_CoBa"], SKIN_COBA,
                              HIP=0.78, TW=0.45, TD=0.245, TH=0.52)
    g = MB(f"{name}_Toc")
    _head_hair_women(g, M["Toc_DenMe"], "coba")
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    # nón lá đội lệch ra sau cho thấy mặt + quai nón
    non = non_la(f"{name}_NonLa", coll)
    non.parent = parts["Dau"]; non.location = (0, 0.03, 0.115 + 0.25); non.rotation_euler = (math.radians(-14), 0, 0)
    parts["NonLa"] = non
    g = MB(f"{name}_QuaiNon")
    for sx in (-1, 1):
        pts = [(sx * 0.182, 0.0, 0.12), (sx * 0.181, -0.04, -0.02), (sx * 0.135, -0.115, -0.13), (sx * 0.04, -0.158, -0.166), (0.0, -0.16, -0.168)]
        g.tube(pts, 0.0045, M["Quai_Non"], segs=6, cap=False)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    thung = thung_xoi(f"{name}_ThungXoi", coll)
    thung.parent = root
    parts["ThungXoi"] = thung
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


def pose_co_ba(root, parts):
    for k, p in parts.items():
        if k in ("Toc", "NonLa", "ThungXoi"): continue
        p.rotation_euler = (0, 0, 0)
    # tay trái ôm thúng xôi bên hông: dạng vai, gập khuỷu ra trước
    parts["Tay_T"].rotation_euler = (math.radians(-6), math.radians(24), 0)
    parts["CangTay_T"].rotation_euler = (math.radians(-78), 0, math.radians(18))
    parts["Tay_P"].rotation_euler = (math.radians(-14), math.radians(-6), 0)
    parts["CangTay_P"].rotation_euler = (math.radians(-40), 0, 0)
    parts["Dau"].rotation_euler = (math.radians(-3), 0, math.radians(8))
    bpy.context.view_layer.update()
    # thúng nằm dưới cẳng tay trái, tựa vào hông
    mid = root.matrix_world.inverted() @ (parts["CangTay_T"].matrix_world @ Vector((0, 0, -0.17)))
    parts["ThungXoi"].location = (mid.x - 0.01, mid.y + 0.02, mid.z - 0.27)


# ---------------------------------------------------------------------
# ÔNG THỊ TRƯỞNG
# ---------------------------------------------------------------------
_TT_PROF = [(0.0, 0.765), (0.16, 0.76), (0.36, 0.7), (0.49, 0.55), (0.55, 0.35), (0.56, 0.15), (0.52, -0.05), (0.48, -0.2),
            (0.47, -0.42), (0.45, -0.435), (0.42, -0.42)]
_TT_YS = 0.82                                  # ép dẹt trước-sau


def _tt_r(z):
    pr = sorted(_TT_PROF[:9], key=lambda p: p[1])
    for (r0, z0), (r1, z1) in zip(pr, pr[1:]):
        if z0 <= z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return pr[-1][0]


def build_thi_truong(name="NV_ThiTruong", face="cuoi_guong", coll=None):
    """thị trưởng bản avatar Roblox: thân khối béo vest đen bóng, sơ mi trắng, cà vạt đỏ, tóc vuốt keo, ria"""
    import avatar_roblox as AV
    return AV.build_thi_truong(name, face, coll or S.C_NV)

def _build_thi_truong_cu(name="NV_ThiTruong", face="cuoi_guong", coll=None):
    mats()
    coll = coll or S.C_NV
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = {}
    the, thv, da = M["AoThe_Den"], M["AoThe_Vien"], M["Da_ThiTruong"]
    HIP = 0.62
    for sx, nm in ((-1, "Chan_T"), (1, "Chan_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, 0, -0.155), (0.3, 0.32, 0.31), M["Quan_Den"])
        chan = finish(g, root, (sx * 0.2, 0, HIP), coll)
        parts[nm] = chan
        g = MB(f"{name}_Ong{nm}")
        rbox(g, (0, 0, -0.125), (0.28, 0.3, 0.25), M["Quan_Den"])
        rbox(g, (0, -0.045, -0.27), (0.3, 0.4, 0.08), M["De_Dep"])                 # giày hài đen
        parts["Ong" + nm] = finish(g, root, (0, 0, -0.31), coll, parent=chan)
    # thân bụng tròn (tiện tròn rồi ép dẹt) + vạt chéo viền khuy vàng
    g = MB(f"{name}_Than")
    g.lathe(_TT_PROF, (0, 0, 0), the, segs=44)
    g.lathe([(0.11, 0.755), (0.125, 0.755), (0.125, 0.83), (0.11, 0.83)], (0, 0, 0), thv, segs=24)       # cổ đứng
    vc = []
    for phi, z in ((4, 0.745), (30, 0.68), (55, 0.57), (72, 0.38), (80, 0.12), (83, -0.15), (84, -0.42)):
        r = _tt_r(z) + 0.006 if z > -0.2 else 0.475
        a = math.radians(phi)
        vc.append((r * math.sin(a), -r * math.cos(a), z))
    g.tube(vc, 0.016, thv, segs=8)
    for p in vc[:5]:
        g.lathe([(0.0, 0.0), (0.02, 0.0), (0.02, 0.01), (0.0, 0.016)], Vector(p) * 1.02, M["Nut_Vang"], segs=12,
                R=rotz(math.atan2(p[0], -p[1])) @ rotx(math.radians(90)))
    th = finish(g, root, (0, 0, HIP), coll, bevel=0)
    th.scale = (1, _TT_YS, 1)
    parts["Than"] = th
    for sx, nm in ((-1, "Tay_T"), (1, "Tay_P")):
        g = MB(f"{name}_{nm}")                                               # bắp tay tròn (vai tròn liền với thân tròn)
        g.lathe([(0.0, 0.13), (0.085, 0.12), (0.122, 0.075), (0.13, 0.0), (0.13, -0.27), (0.12, -0.33), (0.08, -0.37), (0.0, -0.38)], (0, 0, 0), the, segs=24)
        tay = finish(g, root, (sx * 0.47, 0, HIP + 0.55), coll, bevel=0)
        parts[nm] = tay
        g = MB(f"{name}_Cang{nm}")                                           # cẳng tay + tay áo the loe rộng + bàn tay
        g.lathe([(0.0, 0.06), (0.1, 0.05), (0.125, 0.0), (0.13, -0.12), (0.165, -0.2), (0.17, -0.225), (0.12, -0.225), (0.11, -0.2)], (0, 0, 0), the, segs=24)
        _ring(g, thv, (0, 0, -0.215), 0.165, 0.012, segs=24, rsegs=6)
        rbox(g, (0, 0, -0.28), (0.17, 0.19, 0.14), da)
        parts["Cang" + nm] = finish(g, root, (0, 0, -0.3), coll, parent=tay, bevel=0)
    face_img = NV.make_face(f"mat_thitruong_{face}", face, **NV.FACE_ARGS["thitruong"])
    hm = NV.m_head(f"Dau_ThiTruong_{face}", SKIN_TT_DO if face == "do_gay" else SKIN_TT, face_img)
    g = MB(f"{name}_Dau")
    NV.head_mesh(g, hm, r=0.2, h=0.36)
    dau = finish(g, root, (0, 0, HIP + 0.765 + 0.17), coll, bevel=0)
    parts["Dau"] = dau
    # cằm ngấn mỡ + ria mép đen
    g = MB(f"{name}_Cam")
    g.lathe([(0.0, -0.2), (0.15, -0.2), (0.205, -0.185), (0.215, -0.16), (0.2, -0.13), (0.17, -0.125)], (0, 0, 0), da, segs=32)
    for sx in (-1, 1):
        lock(g, M["Toc_Den"], [(sx * 0.008, -0.198, -0.046), (sx * 0.05, -0.2, -0.052), (sx * 0.085, -0.19, -0.04), (sx * 0.1, -0.175, -0.02)], 0.017, 0.005)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau)
    # khăn xếp: vành nếp ngang, hai nếp bắt chéo chữ nhân ở trán
    g = MB(f"{name}_Khan")
    km = M["KhanXep_Den"]
    g.lathe([(0.0, 0.245), (0.19, 0.245), (0.217, 0.235), (0.224, 0.2), (0.224, 0.1), (0.217, 0.07), (0.2, 0.065), (0.195, 0.09)], (0, 0, 0), km, segs=44)
    for k in range(4):
        _ring(g, km, (0, 0, 0.095 + k * 0.038), 0.222, 0.0075, segs=44, rsegs=6)
    for sx in (-1, 1):          # nếp chữ nhân (^) ở trán
        g.tube([(sx * 0.12, -0.19, 0.1), (sx * 0.06, -0.217, 0.14), (0.0, -0.225, 0.172)], 0.011, km, segs=8)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau)
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


def pose_thi_truong(parts):
    import avatar_roblox as AV
    return AV.pose_thi_truong(parts)

def _pose_thi_truong_cu(parts):
    for k, p in parts.items():
        p.rotation_euler = (0, 0, 0)
    parts["Tay_T"].rotation_euler = (math.radians(-8), math.radians(27), 0)       # xuôi theo bụng
    parts["Tay_P"].rotation_euler = (math.radians(-8), math.radians(-27), 0)
    parts["CangTay_T"].rotation_euler = (math.radians(-48), math.radians(-30), 0)  # hai tay đặt lên bụng
    parts["CangTay_P"].rotation_euler = (math.radians(-48), math.radians(30), 0)
    parts["Dau"].rotation_euler = (math.radians(-2), 0, math.radians(-5))
