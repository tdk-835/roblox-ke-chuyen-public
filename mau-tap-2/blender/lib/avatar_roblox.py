# -*- coding: utf-8 -*-
"""
Avatar Roblox hiện đại cho tập "Cây Cầu Bốn Mươi Cân" (anh chốt 16/12/2026: "Đổi avatar Roblox").
  - Thân khối kiểu R15 lộ rõ: thân vuông, tay chân vuông, mỗi chân = nửa bề ngang thân, tay dày bằng thân sâu.
  - Mặt dán Roblox cổ điển, to (FACE_ARGS ở nhan_vat_cau40.py), dùng chung bộ biểu cảm kiểu kênh mẫu.
  - Đồ thường ngày kiểu game: hoodie, áo thun, cardigan, vest; quần jean; giày thể thao. Tóc kiểu kho avatar.
  - GIỮ tên khớp cũ (Chan_T/P, OngChan_T/P, Than, Tay_T/P, CangTay_T/P, Dau, Toc) và cách đặt gốc
    -> chuyển động 71 góc trong quay_cau40.py chạy nguyên.
Gốc nhân vật = sàn giữa hai bàn chân, mặt hướng -Y.
"""
import bpy, math, random, os
import numpy as np
from mathutils import Vector
import dung_set_cau40 as S
from dung_set_cau40 import N, L, math_node, mixc, ramp, bump, noise_tex
import nhan_vat_cau40 as NV

MB, M = S.MB, S.M
rotx, roty, rotz = S.rotx, S.roty, S.rotz
rbox, finish, lock = NV.rbox, NV.finish, NV.lock
R_ = math.radians


# ---------------------------------------------------------------------
# Vật liệu
# ---------------------------------------------------------------------
def _cl(nm, col, **kw):
    """vải áo game: nếp nhẹ, sạch (ít nhăn hơn vải bà ba cũ)"""
    if nm in M: return M[nm]
    kw.setdefault("fold_amt", 0.1); kw.setdefault("fold_scale", 1.8); kw.setdefault("sheen", 0.3)
    NV.m_cloth(nm, col, **kw)
    NV.add_ao(M[nm], 0.38)
    return M[nm]


def _pl(nm, col, rough=0.55, metal=0.0, coat=0.0):
    if nm in M: return M[nm]
    m = NV.m_plain(nm, col, rough, metal)
    if coat:
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.2
    return m


# ---------------------------------------------------------------------
# Hoa văn vải (ảnh lặp 512 vẽ bằng numpy, chiếu hộp theo toạ độ vật):
#   R = độ cao (nổi khối + tối khe), G = sắc độ (0,5 = giữ màu; jean bạc, sợi lẫn màu), B = mặt nạ sọc
# ---------------------------------------------------------------------
_HV = {}
_rng = np.random.default_rng(16)
# 16/12 anh chọn "Nhựa bóng, giữ hoa văn" (giống kênh mẫu / Lego): hoa văn vẫn in trên mặt khối nhưng bề mặt là nhựa bóng nhẹ,
# gần như không gân nổi, không ánh lông vải. NHUA = False -> quay về vải thật (len, jean nổi gân).
NHUA = True


def _nz(n, px, py):
    """nhiễu lặp liền mép, hạt cỡ px (ngang) x py (dọc) điểm ảnh, chuẩn hoá 0..1"""
    f = _rng.standard_normal((n, n))
    kx = np.fft.fftfreq(n)[None, :]; ky = np.fft.fftfreq(n)[:, None]
    F = np.fft.fft2(f) * np.exp(-2 * np.pi ** 2 * ((kx * px) ** 2 + (ky * py) ** 2))
    r = np.fft.ifft2(F).real
    return (r - r.min()) / max(1e-9, r.max() - r.min())


def _ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def _mui_len(x, y, cx, cy):
    """mũi đan chữ V (vải len / thun): cx mũi ngang, cy hàng dọc mỗi ô"""
    u = (x * cx) % 1.0; v = (y * cy) % 1.0
    l1 = np.clip(1 - ((u - 0.28 + (v - 0.5) * 0.3) / 0.23) ** 2, 0, 1)
    l2 = np.clip(1 - ((u - 0.72 - (v - 0.5) * 0.3) / 0.23) ** 2, 0, 1)
    return np.sqrt(np.maximum(l1, l2)) * (0.55 + 0.45 * np.sin(np.pi * v))


def _anh_hoa_van(kieu, n=512):
    if kieu in _HV: return _HV[kieu]
    y, x = np.mgrid[0:n, 0:n] / float(n)
    R = np.full((n, n), 0.5); G = np.full((n, n), 0.5); B = np.zeros((n, n))
    if kieu == "thun":                       # vải thun / nỉ: mũi đan nhỏ + sợi lẫn màu dọc
        R = 0.45 + 0.55 * _mui_len(x, y, 16, 22)
        G = 0.5 + 0.28 * (_nz(n, 1.2, 22) - 0.5) + 0.12 * (_nz(n, 30, 30) - 0.5)
    elif kieu == "gan":                      # len gân (bo tay, gấu, nẹp)
        R = (0.5 + 0.5 * np.cos(2 * np.pi * x * 12)) ** 0.7 * (0.78 + 0.22 * _mui_len(x, y, 24, 30))
        G = 0.5 + 0.15 * (_nz(n, 1.5, 20) - 0.5)
    elif kieu == "len_thung":                # áo len vặn thừng: 2 cột thừng xen cột gân
        st = _mui_len(x, y, 40, 52)
        H = 0.18 + 0.12 * st                  # nền len lùi xuống
        for x0, x1, ph in ((0.1, 0.4, 0.0), (0.6, 0.9, 0.5)):
            m = (x >= x0) & (x < x1)
            u = (x - x0) / (x1 - x0); v = (y * 2 + ph) % 1.0
            s_ = np.sin(2 * np.pi * v)
            c1 = 0.5 + 0.27 * s_; c2 = 0.5 - 0.27 * s_
            h1 = np.sqrt(np.clip(1 - ((u - c1) / 0.24) ** 2, 0, 1)); h2 = np.sqrt(np.clip(1 - ((u - c2) / 0.24) ** 2, 0, 1))
            tren1 = np.cos(2 * np.pi * v) > 0
            h = np.maximum(np.where(tren1, h1, h1 * 0.6), np.where(tren1, h2 * 0.6, h2))
            H = np.where(m, np.maximum(H, h * (0.75 + 0.25 * st)), H)
        for x0, x1 in ((0.0, 0.1), (0.4, 0.6), (0.9, 1.0)):     # cột gân giữa các thừng
            m = (x >= x0) & (x < x1)
            g_ = (0.5 + 0.5 * np.cos(2 * np.pi * (x - x0) / (x1 - x0) * (2 if x1 - x0 > 0.15 else 1))) ** 0.8
            H = np.where(m, np.maximum(H, g_ * (0.7 + 0.3 * st)), H)
        R = H
        G = 0.5 + 0.14 * (_nz(n, 1.5, 18) - 0.5)
    elif kieu == "jean":                     # jean: vân chéo + bạc màu dọc ống + mảng phai
        tw = 0.5 + 0.5 * np.sin(2 * np.pi * (x * 90 + y * 45))
        R = 0.55 + 0.45 * tw * (0.7 + 0.3 * _nz(n, 0.8, 6))
        G = 0.5 + 0.55 * (_nz(n, 1.0, 40) - 0.5) + 0.4 * (_nz(n, 50, 90) - 0.5)
        G = np.clip(G + 0.25 * (tw - 0.5) * 0.5, 0, 1)
    elif kieu == "bo":                       # vải bố / kaki (túi, tạp dề, mũ bucket, sơ mi)
        a = 0.5 + 0.5 * np.sin(2 * np.pi * x * 48); b_ = 0.5 + 0.5 * np.sin(2 * np.pi * y * 48)
        chk = (np.sin(2 * np.pi * x * 24) * np.sin(2 * np.pi * y * 24)) > 0
        R = 0.5 + 0.4 * np.where(chk, a, b_) * 0.8
        G = 0.5 + 0.22 * (_nz(n, 1.0, 12) - 0.5) + 0.12 * (_nz(n, 25, 25) - 0.5)
    elif kieu == "tweed":                    # mũ nồi tweed: xương cá + hạt lốm đốm
        col_ = np.floor(x * 10); s_ = np.where(col_ % 2 == 0, 1.0, -1.0)
        R = 0.5 + 0.5 * np.sin(2 * np.pi * (y * 36 + s_ * ((x * 10) % 1.0) * 1.5))
        fl = _nz(n, 1.0, 1.0)
        G = 0.5 + 0.35 * (np.where(fl > 0.72, 1.0, np.where(fl < 0.25, 0.0, 0.5)) - 0.5) + 0.1 * (R - 0.5)
    elif kieu == "soc_chi":                  # vest sọc chỉ mảnh + len mịn
        R = 0.5 + 0.35 * _mui_len(x, y, 60, 80)
        d = np.abs(((x * 5) % 1.0) - 0.5)
        B = _ss(0.474, 0.494, d)              # vạch mảnh ở mép mỗi ô
        G = 0.5 + 0.1 * (_nz(n, 2, 2) - 0.5)
    elif kieu == "soc_cheo":                 # cà vạt sọc chéo
        t = (x + y) * 4 % 1.0
        B = _ss(0.0, 0.03, t) * _ss(0.2, 0.17, t)
        R = 0.55 + 0.3 * (0.5 + 0.5 * np.sin(2 * np.pi * (x + y) * 60))
    img = np.stack([R, G, B, np.ones_like(R)], -1).astype(np.float32)
    im = bpy.data.images.new(f"hv_{kieu}", n, n, alpha=False)
    im.colorspace_settings.name = 'Non-Color'        # đặt TRƯỚC khi đổ điểm ảnh (đổi sau thì ảnh sinh bị tạo lại thành đen)
    im.pixels.foreach_set(np.clip(img, 0, 1)[::-1].ravel())
    p = os.path.join(S.TEX, f"hv_{kieu}.png")
    im.filepath_raw = p; im.file_format = 'PNG'; im.save(); im.pack()
    _HV[kieu] = im
    return im


def _vai(nm, kieu, col, sc=10.0, dk=0.7, tone=0.25, bstr=0.25, rough=0.85, sheen=0.3, soc=None, coat=0.0, ao=0.38):
    """vải có hoa văn thật (len, jean, bố...) thay cho vải trơn một màu"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = N(nt, 'ShaderNodeTexCoord')
    mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (sc, sc, sc)
    L(nt, tc.outputs['Object'], mp.inputs['Vector'])
    tx = N(nt, 'ShaderNodeTexImage'); tx.image = _anh_hoa_van(kieu)
    tx.projection = 'BOX'; tx.projection_blend = 0.35; tx.interpolation = 'Linear'
    L(nt, mp.outputs[0], tx.inputs['Vector'])
    sp = N(nt, 'ShaderNodeSeparateColor'); L(nt, tx.outputs['Color'], sp.inputs[0])
    shade = math_node(nt, 'ADD', dk, math_node(nt, 'MULTIPLY', sp.outputs[0], 1.0 - dk))
    tonef = math_node(nt, 'ADD', 1.0 - tone * 0.5, math_node(nt, 'MULTIPLY', sp.outputs[1], tone))
    c = mixc(nt, 1.0, col, math_node(nt, 'MULTIPLY', shade, tonef), 'MULTIPLY')
    if soc is not None: c = mixc(nt, sp.outputs[2], c, soc)
    n2 = noise_tex(nt, tc.outputs['Object'], 1.6, 2, 0.45)          # mảng sáng tối lớn (nếp, bạc màu)
    lo_ = 0.95 if NHUA else 0.86                                     # nhựa: màu đều, chỉ loang rất nhẹ
    c = mixc(nt, 1.0, c, ramp(nt, n2.outputs[0], [(0.32, (lo_, lo_, lo_)), (0.68, (1, 1, 1))]), 'MULTIPLY')
    L(nt, c, b.inputs['Base Color'])
    if NHUA:                                                         # hoa văn in: gân gần như phẳng, nhựa bóng nhẹ + phủ bóng
        L(nt, bump(nt, sp.outputs[0], bstr * 0.12, 0.002), b.inputs['Normal'])
        b.inputs['Roughness'].default_value = 0.34
        b.inputs['Sheen Weight'].default_value = 0.0
        b.inputs['Coat Weight'].default_value = max(coat, 0.28); b.inputs['Coat Roughness'].default_value = 0.16
    else:
        L(nt, bump(nt, sp.outputs[0], bstr, 0.004), b.inputs['Normal'])
        b.inputs['Roughness'].default_value = rough
        b.inputs['Sheen Weight'].default_value = sheen
        b.inputs['Sheen Tint'].default_value = (1.0, 0.95, 0.88, 1)
        if coat:
            b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.35
    m["mau_goc"] = tuple(col)          # màu phẳng đại diện (mau_phang_tay_chan của bộ máy dùng)
    M[nm] = m
    if ao: NV.add_ao(m, ao)
    return m


def _nhua_hoa(m, rough=0.32, coat=0.3):
    """biến vật liệu da/đầu thành nhựa bóng: bỏ tán xạ dưới da, thêm lớp phủ bóng"""
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Subsurface Weight'].default_value = 0.0
    if not b.inputs['Roughness'].is_linked: b.inputs['Roughness'].default_value = rough
    b.inputs['Coat Roughness'].default_value = 0.15
    tx = next((n for n in nt.nodes if n.type == 'TEX_IMAGE'), None)
    if tx is not None:      # đầu có mặt dán: mắt/lông mày/miệng không phủ bóng (đèn lớn làm mắt đen thành xám)
        L(nt, math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', 1.0, tx.outputs['Alpha']), coat), b.inputs['Coat Weight'])
    else:
        b.inputs['Coat Weight'].default_value = coat
    return m


def _da(nm, rgb):
    if nm not in M:
        NV.m_skin(nm, rgb)
        if NHUA: _nhua_hoa(M[nm])
    return M[nm]


def _toc_mat(nm, col, tip, shine=0.3):
    """tóc kiểu kho avatar: vệt sợi chạy dọc lọn + ánh bóng"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = N(nt, 'ShaderNodeTexCoord')
    mp = N(nt, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (70.0, 70.0, 7.0)
    L(nt, tc.outputs['Object'], mp.inputs['Vector'])
    n1 = noise_tex(nt, mp.outputs[0], 1.0, 4, 0.6)
    n2 = noise_tex(nt, tc.outputs['Object'], 6.0, 3, 0.5)
    st = ramp(nt, n1.outputs[0], [(0.3, (0, 0, 0)), (0.7, (1, 1, 1))])
    c = mixc(nt, st, col, tip)
    c = mixc(nt, ramp(nt, n2.outputs[0], [(0.35, (0.8, 0.8, 0.8)), (0.7, (1.1, 1.1, 1.1))]), c, c, 'MIX')
    L(nt, c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.26 if NHUA else 0.3
    b.inputs['Coat Weight'].default_value = max(shine, 0.45) if NHUA else shine
    b.inputs['Coat Roughness'].default_value = 0.14 if NHUA else 0.22
    b.inputs['Sheen Weight'].default_value = 0.0 if NHUA else 0.08
    L(nt, bump(nt, n1.outputs[0], 0.08 if NHUA else 0.35, 0.004), b.inputs['Normal'])      # tóc nhựa: vệt sợi in, gần phẳng
    M[nm] = m
    NV.add_ao(m, 0.5, 0.06)
    return m


SKIN = {"AV_Da_Kay": (0.7, 0.46, 0.31), "AV_Da_Me": (0.84, 0.6, 0.5), "AV_Da_OngSau": (0.33, 0.21, 0.15),
        "AV_Da_CoBa": (0.5, 0.315, 0.175), "AV_Da_ThiTruong": (0.78, 0.43, 0.31)}   # độ "đỏ" R/B ≤ 2,8: góc tăng bão hoà không đỏ gay       # tuyến tính (sRGB ~ x^0.45)

_DONE = False
def mats():
    global _DONE
    NV.build_char_materials()
    import nhan_vat_phu_cau40 as NP
    NP.mats()                      # da Mẹ/cô Ba/thị trưởng, vòng bạc, thúng xôi
    if _DONE: return
    _DONE = True
    # Kay: hoodie nỉ xanh rêu (rêu thật, ngả ô liu), jean than chì bạc màu, túi đeo chéo vải bố kaki
    # nền ngả vàng ô liu (R cao, B thấp): trời xanh + bão hoà từng góc kéo màu về phía lục lam, bù trước để lên hình ra rêu
    _vai("AV_Hoodie_Reu", "thun", (0.14, 0.135, 0.045), sc=15, dk=0.72, tone=0.3)
    _vai("AV_Hoodie_ReuDam", "gan", (0.075, 0.072, 0.022), sc=22, dk=0.55)
    _vai("AV_Jean_Than", "jean", (0.06, 0.066, 0.085), sc=9, dk=0.62, tone=0.75, rough=0.9, sheen=0.15)
    _vai("AV_Jean_ThanSang", "jean", (0.12, 0.13, 0.16), sc=9, dk=0.62, tone=0.6, rough=0.9, sheen=0.15)
    _vai("AV_Tui_Kaki", "bo", (0.5, 0.4, 0.25), sc=9, dk=0.72, tone=0.35)
    _vai("AV_Tui_KakiDam", "bo", (0.27, 0.2, 0.12), sc=9, dk=0.72, tone=0.3)
    # Mẹ: cardigan len vặn thừng hồng phấn, áo thun trắng trong, jean xanh nhạt bạc màu
    _vai("AV_Cardi_Hong", "len_thung", (0.7, 0.38, 0.4), sc=6.5, dk=0.5, tone=0.2, bstr=0.55, sheen=0.5)
    _vai("AV_Cardi_HongDam", "gan", (0.5, 0.25, 0.27), sc=20, dk=0.55, bstr=0.4, sheen=0.5)
    _vai("AV_Thun_Trang", "thun", (0.8, 0.79, 0.76), sc=15, dk=0.8, tone=0.15)
    _vai("AV_Jean_XanhNhat", "jean", (0.2, 0.3, 0.48), sc=9, dk=0.62, tone=0.8, rough=0.9, sheen=0.15)
    _vai("AV_Jean_XanhNhatSang", "jean", (0.32, 0.43, 0.6), sc=9, dk=0.62, tone=0.6, rough=0.9, sheen=0.15)
    # ông Sáu: cardigan len vặn thừng trắng ngà, áo thun xám, quần kaki nâu, mũ nồi tweed
    _vai("AV_Len_TrangNga", "len_thung", (0.76, 0.69, 0.55), sc=6.5, dk=0.5, tone=0.2, bstr=0.55, sheen=0.5)
    _vai("AV_Len_TrangNgaDam", "gan", (0.56, 0.5, 0.38), sc=20, dk=0.55, bstr=0.4, sheen=0.5)
    _vai("AV_Thun_Xam", "thun", (0.32, 0.33, 0.34), sc=15, dk=0.75, tone=0.3)
    _vai("AV_Kaki_Nau", "jean", (0.3, 0.22, 0.13), sc=14, dk=0.75, tone=0.25, rough=0.85)
    _vai("AV_Mu_Tweed", "tweed", (0.22, 0.18, 0.13), sc=12, dk=0.6, tone=0.7, bstr=0.35, sheen=0.45)
    # cô Ba: áo thun vàng đất, tạp dề vải bố nâu, quần jean đen bạc, mũ bucket vải bố kem
    _vai("AV_Thun_VangDat", "thun", (0.72, 0.5, 0.15), sc=15, dk=0.74, tone=0.3)
    _vai("AV_Thun_VangDatDam", "gan", (0.52, 0.34, 0.08), sc=22, dk=0.55)
    _vai("AV_TapDe_Nau", "bo", (0.25, 0.15, 0.085), sc=8, dk=0.7, tone=0.4)
    _vai("AV_Jean_Den", "jean", (0.04, 0.04, 0.046), sc=9, dk=0.6, tone=0.9, rough=0.9, sheen=0.15)
    _vai("AV_Bucket_Kem", "bo", (0.78, 0.72, 0.58), sc=8, dk=0.75, tone=0.3)
    # thị trưởng: vest đen sọc chỉ xám, sơ mi trắng vải oxford, cà vạt đỏ sọc chéo xanh than
    _vai("AV_Vest_Den", "soc_chi", (0.032, 0.032, 0.04), sc=5.5, dk=0.75, tone=0.2, bstr=0.08, rough=0.5, sheen=0.35,
         soc=(0.17, 0.17, 0.19), coat=0.12)
    _vai("AV_Vest_DenVien", "thun", (0.05, 0.05, 0.06), sc=20, dk=0.85, rough=0.3)
    _vai("AV_SoMi_Trang", "bo", (0.86, 0.86, 0.85), sc=16, dk=0.86, tone=0.12, bstr=0.12)
    _vai("AV_CaVat_Do", "soc_cheo", (0.55, 0.04, 0.05), sc=9, dk=0.75, tone=0.0, bstr=0.15, rough=0.4, soc=(0.03, 0.04, 0.12))
    _vai("AV_Quan_Den", "thun", (0.03, 0.03, 0.034), sc=20, dk=0.8, tone=0.2, rough=0.6)
    # da mỗi người một tông (Kay sáng ấm, Mẹ trắng hồng, ông Sáu nâu rám nắng, cô Ba bánh mật, thị trưởng hồng hào)
    for nm_, rgb_ in SKIN.items(): _da(nm_, rgb_)
    # giày, đồ nhỏ
    _pl("AV_Giay_Trang", (0.86, 0.86, 0.84), 0.45)
    _pl("AV_De_Trang", (0.93, 0.93, 0.92), 0.6)
    _pl("AV_De_Xam", (0.3, 0.3, 0.3), 0.7)
    _pl("AV_Giay_Be", (0.62, 0.55, 0.44), 0.6)
    _pl("AV_Giay_DaNau", (0.16, 0.08, 0.04), 0.35, coat=0.3)
    _pl("AV_Giay_DaDen", (0.012, 0.012, 0.014), 0.25, coat=0.6)
    _pl("AV_Soc_Reu", (0.1, 0.095, 0.03), 0.5)
    _pl("AV_Soc_VangDat", (0.6, 0.4, 0.1), 0.5)
    _pl("AV_Day_Trang", (0.9, 0.9, 0.88), 0.5)
    _pl("AV_KimLoai", (0.75, 0.75, 0.78), 0.25, metal=1.0)
    _pl("AV_Vang", (0.85, 0.62, 0.22), 0.25, metal=1.0)
    _pl("AV_Nut_Nau", (0.2, 0.12, 0.06), 0.35)
    _pl("AV_Nut_Trang", (0.92, 0.9, 0.86), 0.35)
    _pl("AV_Kem", (0.86, 0.8, 0.62), 0.5)
    _toc_mat("AV_Toc_Den", (0.008, 0.007, 0.008), (0.032, 0.026, 0.022), 0.35)
    _toc_mat("AV_Toc_Bac", (0.5, 0.5, 0.5), (0.86, 0.85, 0.83), 0.3)


# ---------------------------------------------------------------------
# Khối dùng chung
# ---------------------------------------------------------------------
def bo_min(ob):
    """thân bo tròn lớn: mặt bo mịn, mặt phẳng vẫn phẳng (không gợn sọc)"""
    for p in ob.data.polygons: p.use_smooth = True
    bv = ob.modifiers.get("Bevel")
    if bv is not None:
        bv.harden_normals = True; bv.limit_method = 'NONE'


def bam_khoi_bo(ob, c, h, r):
    """kéo đỉnh chi tiết áo (nằm trên mặt hộp vuông tâm c, nửa cạnh h) về bám mặt hộp bo tròn bán kính r,
    giữ nguyên độ nổi -> túi, nẹp, cà vạt không lơ lửng ở chỗ thân bo"""
    c = Vector(c); h = Vector(h); hi = h - Vector((r, r, r))
    for v in ob.data.vertices:
        p = v.co - c
        s0 = max(abs(p.x) - h.x, abs(p.y) - h.y, abs(p.z) - h.z)
        if s0 < -0.03: continue
        q = Vector((max(-hi.x, min(hi.x, p.x)), max(-hi.y, min(hi.y, p.y)), max(-hi.z, min(hi.z, p.z))))
        n = p - q
        if n.length < 1e-6: continue
        n.normalize()
        v.co = c + q + n * (r + s0)

def _ring(g, mat, center, R, r, segs=24, rsegs=8, R3=None):
    prof = [(R + r * math.cos(2 * math.pi * k / rsegs), r * math.sin(2 * math.pi * k / rsegs)) for k in range(rsegs + 1)]
    g.lathe(prof, center, mat, segs=segs, R=R3)


def giay(g, z0, LW, LD, up, sole, acc=None, lace=None, kind="sneaker"):
    """giày: đáy ở z0 (tọa độ khớp gối), mũi hướng -Y"""
    L_ = LD + 0.075; yc = -0.035
    if kind == "sneaker":
        rbox(g, (0, yc, z0 + 0.018), (LW + 0.014, L_ + 0.012, 0.036), sole)              # đế dày
        rbox(g, (0, yc + 0.012, z0 + 0.066), (LW + 0.004, L_ - 0.03, 0.068), up)          # thân giày
        rbox(g, (0, yc - L_ / 2 + 0.055, z0 + 0.054), (LW - 0.004, 0.09, 0.044), up)     # mũi bo thấp
        rbox(g, (0, yc + L_ / 2 - 0.03, z0 + 0.09), (LW - 0.02, 0.05, 0.05), up)          # gót cao
        if acc is not None:                                                               # sọc hông chéo
            for sx in (-1, 1):
                rbox(g, (sx * (LW / 2 + 0.004), yc + 0.005, z0 + 0.064), (0.008, L_ * 0.5, 0.026), acc, rotx(R_(-16)))
        for k in range(3):                                                                # dây giày
            rbox(g, (0, yc - 0.045 + k * 0.032, z0 + 0.102), (LW * 0.5, 0.012, 0.008), lace or sole)
    else:   # giày da / giày lười
        rbox(g, (0, yc, z0 + 0.012), (LW + 0.01, L_ + 0.01, 0.024), sole)
        rbox(g, (0, yc + 0.012, z0 + 0.055), (LW + 0.002, L_ - 0.03, 0.065), up)
        rbox(g, (0, yc - L_ / 2 + 0.05, z0 + 0.045), (LW - 0.006, 0.09, 0.045), up)


def chan(name, root, coll, P, parent=None):
    """hai chân khối: đùi (gốc hông) + ống chân có giày (gốc gối)"""
    parts = {}
    HIP, LW, LD, LX = P["HIP"], P["LW"], P["LD"], P["LX"]
    KN = P.get("KN", HIP * 0.48)
    SHIN = HIP - KN
    bot = P["bot"]
    mq = M[bot["m"]]; mqs = M[bot.get("hem", bot["m"])]
    kind = bot.get("kind", "jean")
    for sx, nm in ((-1, "Chan_T"), (1, "Chan_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, 0, (0.07 - KN) / 2), (LW, LD, KN + 0.07), mq)              # đùi: giấu 7 cm trong thân
        if kind == "jean":                                                   # đường may hông + túi sau
            rbox(g, (sx * (LW / 2 + 0.002), 0, -KN / 2), (0.004, 0.012, KN), mqs)
            rbox(g, (0, LD / 2 + 0.003, -0.07), (LW * 0.6, 0.006, 0.08), mqs)
        c_ = finish(g, parent or root, (sx * LX, P.get("LY", 0.0), HIP), coll, bevel=0.02)
        parts[nm] = c_
        g = MB(f"{name}_Ong{nm}")
        SHZ = 0.105                                                           # cao giày
        rbox(g, (0, 0, (0.025 - (SHIN - SHZ)) / 2), (LW - 0.003, LD - 0.003, SHIN - SHZ + 0.025), mq)
        if bot.get("cuff"):                                                  # gấu xắn
            rbox(g, (0, 0, -(SHIN - SHZ) + 0.025), (LW + 0.01, LD + 0.01, 0.05), mqs)
        sh = P["shoe"]
        giay(g, -SHIN, LW, LD, M[sh["up"]], M[sh["sole"]], M[sh["acc"]] if sh.get("acc") else None,
             M[sh["lace"]] if sh.get("lace") else None, sh.get("kind", "sneaker"))
        parts["Ong" + nm] = finish(g, root, (0, 0, -KN), coll, parent=c_, bevel=0.016)
    return parts


def tay(name, root, coll, P, top_z, parent=None, pz0=0.0):
    """tay khối kiểu R15: bắp tay (gốc vai) + cẳng tay & bàn tay (gốc khuỷu). top_z = mặt trên thân (tọa độ parent)."""
    parts = {}
    TW, AW, AD = P["TW_eff"], P["AW"], P["AD"]
    EL, LA = P["EL"], P["LA"]
    up = P.get("SH_UP", 0.075)                    # vai nằm dưới mặt trên thân
    zs = top_z - up
    SX = TW / 2 + AW / 2 + 0.006
    sl = P["sleeve"]
    msl, mcu = M[sl["m"]], M[sl.get("cuff", sl["m"])]
    skin = M[P["skin_mat"]]
    for sx, nm in ((-1, "Tay_T"), (1, "Tay_P")):
        g = MB(f"{name}_{nm}")
        if sl.get("short"):
            cut = EL * 0.62
            rbox(g, (0, 0, (up - cut) / 2), (AW, AD, up + cut), msl)
            rbox(g, (0, 0, -cut + 0.012), (AW + 0.012, AD + 0.012, 0.04), mcu)
            rbox(g, (0, 0, (-cut - EL - 0.01) / 2), (AW * 0.9, AD * 0.9, EL - cut + 0.01), skin)
        else:
            rbox(g, (0, 0, (up - EL - 0.01) / 2), (AW, AD, up + EL + 0.01), msl)
            if sl.get("stripe"):                                             # sọc thể thao trên tay áo
                rbox(g, (0, 0, -EL * 0.42), (AW + 0.01, AD + 0.01, 0.038), M[sl["stripe"]])
        tay_ = finish(g, parent or root, (sx * SX, 0, zs + pz0), coll, bevel=0.02)
        parts[nm] = tay_
        g = MB(f"{name}_Cang{nm}")
        HD = P.get("HAND", 0.1)
        L2 = LA - HD
        if sl.get("short"):
            rbox(g, (0, 0, (0.02 - L2) / 2), (AW * 0.9, AD * 0.9, L2 + 0.02), skin)
        else:
            rbox(g, (0, 0, (0.02 - L2) / 2), (AW - 0.004, AD - 0.004, L2 + 0.02), msl)
            rbox(g, (0, 0, -L2 + 0.022), (AW + 0.008, AD + 0.008, 0.045), mcu)            # bo tay áo
        rbox(g, (0, 0, -(L2 + HD / 2) + 0.004), (AW * 0.82, AD * 0.82, HD + 0.008), skin)  # bàn tay khối
        if P.get("vong") and nm == "Tay_T":                                              # vòng bạc cổ tay trái
            _ring(g, M["Bac_Vong"], (0, 0, -L2 + 0.0), AW * 0.56, 0.016, segs=24, rsegs=8)
        parts["Cang" + nm] = finish(g, root, (0, 0, -EL), coll, parent=tay_, bevel=0.018)
        parts["Cang" + nm]["hand_z"] = -(L2 + HD / 2) + 0.004          # tâm bàn tay (ND.cam_tay dùng để đặt đồ cầm)
    return parts


def dau(name, root, coll, P, who, face, top_z, parent=None, head_mat=None):
    """cổ ngắn + đầu trụ Roblox (mặt dán)"""
    parts = {}
    skin = M[P["skin_mat"]]
    HR, HH = P.get("HR", NV.HEAD_R), P.get("HH", NV.HEAD_H)
    g = MB(f"{name}_Co")
    g.cyl((0, 0, -0.02), (0, 0, 0.05), 0.066, skin, segs=16)
    finish(g, parent or root, (0, 0, top_z), coll, bevel=0)
    face_img = NV.make_face(f"mat_{who}_{face}", face, **NV.FACE_ARGS[who])
    hm = NV.m_head(head_mat or f"Dau_{who}_{face}", P["skin_rgb"], face_img)
    if NHUA: _nhua_hoa(hm)
    g = MB(f"{name}_Dau")
    NV.head_mesh(g, hm, r=HR, h=HH)
    parts["Dau"] = finish(g, parent or root, (0, 0, top_z + 0.035 + HH / 2), coll, bevel=0)
    return parts


# ---------------------------------------------------------------------
# Áo (vẽ lên thân; gốc thân = khớp hông, z lên, mặt -Y)
# ---------------------------------------------------------------------
def ao_hoodie(g, W, D, TH, m, md, acc=None, chu=None):
    rbox(g, (0, 0, 0.0), (W + 0.016, D + 0.016, 0.075), md)                       # bo gấu
    rbox(g, (0, -D / 2 - 0.006, 0.19), (W * 0.64, 0.012, 0.17), m)                # túi kangaroo
    rbox(g, (0, -D / 2 - 0.009, 0.272), (W * 0.64, 0.012, 0.016), md)             # mép túi
    for sx in (-1, 1):                                                            # miệng túi xiên hai bên
        rbox(g, (sx * W * 0.3, -D / 2 - 0.013, 0.19), (0.012, 0.008, 0.15), md, roty(R_(sx * 14)))
    # mũ trùm sau gáy (cuộn dày) + viền cổ
    rbox(g, (0, D / 2 - 0.02, TH + 0.04), (W * 0.64, 0.17, 0.11), m, rotx(R_(-18)))
    rbox(g, (0, D / 2 + 0.03, TH - 0.06), (W * 0.56, 0.06, 0.16), m, rotx(R_(8)))
    g.lathe([(0.075, -0.004), (0.12, -0.004), (0.13, 0.03), (0.11, 0.05), (0.08, 0.04)], (0, -0.01, TH), md, segs=24)
    for sx in (-1, 1):                                                            # dây rút + đầu dây
        a = Vector((sx * 0.045, -D / 2 - 0.012, TH - 0.025)); b_ = Vector((sx * 0.052, -D / 2 - 0.016, TH - 0.2))
        g.cyl(a, b_, 0.008, M["AV_Day_Trang"], segs=8)
        g.cyl(b_, b_ + Vector((0, 0, -0.035)), 0.011, M["AV_KimLoai"], segs=8)
    if acc is not None:                                                           # logo ngực
        rbox(g, (-W * 0.24, -D / 2 - 0.004, TH - 0.15), (0.085, 0.008, 0.07), acc)


def ao_cardigan(g, W, D, TH, m, md, inner, nut, so_nut=5, vneck=0.2):
    """cardigan mở cúc phía trên: thân màu cardigan, lộ áo thun trong hình chữ V"""
    rbox(g, (0, 0, 0.0), (W + 0.016, D + 0.016, 0.075), md)                       # bo gấu len
    # áo thun trong: chữ V
    rbox(g, (0, -D / 2 - 0.002, TH - vneck / 2), (0.15, 0.008, vneck), inner)
    for sx in (-1, 1):
        a = Vector((sx * 0.08, -D / 2 - 0.007, TH - 0.005)); b_ = Vector((sx * 0.014, -D / 2 - 0.007, TH - vneck))
        mid = (a + b_) / 2; ang = math.atan2(b_.x - a.x, b_.z - a.z)
        rbox(g, mid, (0.04, 0.012, (b_ - a).length + 0.02), md, roty(ang))        # nẹp cổ V
    rbox(g, (0.0, -D / 2 - 0.007, (TH - vneck) / 2 + 0.02), (0.04, 0.012, TH - vneck + 0.02), md)   # nẹp cúc
    for k in range(so_nut):
        z = TH - vneck - 0.02 - k * (TH - vneck - 0.06) / max(1, so_nut - 1)
        g.lathe([(0.0, 0.0), (0.014, 0.0), (0.014, 0.007), (0.0, 0.01)], (0, -D / 2 - 0.013, z), nut, segs=12, R=rotx(R_(90)))
    for sx in (-1, 1):                                                            # túi đắp
        rbox(g, (sx * W * 0.26, -D / 2 - 0.006, 0.12), (W * 0.26, 0.012, 0.12), m)
        rbox(g, (sx * W * 0.26, -D / 2 - 0.009, 0.178), (W * 0.26, 0.012, 0.018), md)
    g.lathe([(0.072, -0.004), (0.1, -0.004), (0.104, 0.022), (0.08, 0.026)], (0, 0.02, TH), md, segs=24)  # cổ sau


def ao_thun(g, W, D, TH, m, md, in_hinh=None):
    rbox(g, (0, 0, 0.0), (W + 0.012, D + 0.012, 0.05), md)                        # gấu
    g.lathe([(0.075, -0.004), (0.105, -0.004), (0.108, 0.02), (0.08, 0.024)], (0, 0, TH), md, segs=24)   # cổ tròn
    if in_hinh is not None:
        in_hinh(g)


# ---------------------------------------------------------------------
# Thân chuẩn (đứng)
# ---------------------------------------------------------------------
def than_dung(name, who, face, coll, P, ao_fn, head_mat=None):
    """nhân vật đứng: trả root, parts (khớp như bản cũ)"""
    mats()
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = {}
    b = P.get("b", 1.0)
    HIP, TH = P["HIP"], P["TH"]
    W, D = P["TW"] * b, P["TD"] * b
    big = b > 1.3
    bl = 1 + (b - 1) * 0.5
    P = dict(P)
    P["LW"] = P.get("LW", P["TW"] / 2 - 0.012) * (1 + (b - 1) * 0.6)
    P["LD"] = P.get("LD", P["TD"] - 0.006) * (1 + (b - 1) * 0.5)
    P["LX"] = P["LW"] / 2 + 0.008
    parts.update(chan(name, root, coll, P))
    g = MB(f"{name}_Than")
    rbox(g, (0, 0, (TH - 0.045) / 2), (W, D, TH + 0.045), M[P["top_m"]])
    th = finish(g, root, (0, 0, HIP), coll, bevel=(0.2 if big else 0.024), seg=(8 if big else 3))
    if big: bo_min(th)
    parts["Than"] = th
    g = MB(f"{name}_AoChiTiet")
    ao_fn(g, W, D, TH)
    ct = finish(g, root, (0, 0, 0), coll, bevel=0.006, parent=th)
    if big:
        bam_khoi_bo(ct, (0, 0, (TH - 0.045) / 2), (W / 2, D / 2, (TH + 0.045) / 2), 0.2)
    P["TW_eff"] = W
    P["AW"], P["AD"] = P["AW"] * bl, P["AD"] * bl
    parts.update(tay(name, root, coll, P, HIP + TH))
    parts.update(dau(name, root, coll, P, who, face, HIP + TH, head_mat=head_mat))
    return root, parts


# ---------------------------------------------------------------------
# Tóc kiểu kho avatar (tọa độ đầu: tâm đầu, -Y trước; đầu r 0.175, nửa cao 0.17)
# ---------------------------------------------------------------------
def _cum(g, tm, pts, r0, r1=0.008, soi=2, tam=(0.0, 0.0, 0.04)):
    """lọn tóc + (soi) sợi mảnh chạy dọc hai mép lọn, ngọn tách xoè -> tóc nhiều lớp như tóc kho avatar"""
    pts = [Vector(p) for p in pts]
    lock(g, tm, [tuple(p) for p in pts], r0, r1)
    if soi <= 0 or len(pts) < 3 or r0 < 0.025: return
    c = Vector(tam)
    for k_ in range(soi):
        sd = 1 if k_ % 2 == 0 else -1
        q = []
        for i, p in enumerate(pts):
            d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
            rad = (p - c).normalized()
            lat = d.cross(rad)
            if lat.length < 1e-4: lat = Vector((1, 0, 0))
            lat.normalize()
            t = i / (len(pts) - 1)
            q.append(p + lat * sd * r0 * (0.55 + 0.25 * t) + rad * r0 * 0.38)
        d_end = (q[-1] - q[-2]).normalized()
        q[-1] = q[-1] + d_end * 0.018 + (q[-1] - c).normalized() * 0.006
        lock(g, tm, [tuple(p) for p in q], r0 * 0.42, max(0.003, r1 * 0.4))


def toc_kay(g, tm):
    """tóc đen bồng mái dày ('fluffy hair'): mái rủ lệch phải, che kín đỉnh và gáy, không dựng"""
    R0 = NV.HEAD_R
    NV.hair_cap(g, tm, front_z=0.112, back_z=-0.12, side_z=0.01, r=R0 + 0.022, top=0.25)
    random.seed(21)
    # mái trước: 7 cụm dày từ đỉnh đổ ra trước, ngọn hất sang phải, dừng trên lông mày
    for k, x in enumerate(np.linspace(-0.15, 0.13, 7)):
        zt = 0.118 + 0.01 * (k % 2) + (0.012 if abs(x) > 0.12 else 0.0)
        _cum(g, tm, [(x * 0.55, -0.04, 0.258), (x * 0.9 + 0.008, -0.16, 0.236), (x + 0.03, -0.205, 0.18),
                     (x + 0.05, -0.198, zt)], 0.052, 0.01)
    # hai bên thái dương: cụm rủ che vành tai trên
    for sx in (-1, 1):
        for k, (yy, zz) in enumerate(((-0.08, 0.0), (0.0, -0.02), (0.08, -0.03))):
            _cum(g, tm, [(sx * 0.15, yy * 0.6, 0.22), (sx * 0.2, yy, 0.13), (sx * 0.205, yy + 0.01, zz)], 0.05, 0.012)
    # đỉnh + sau đầu: các cụm xoáy ra sau, phủ xuống gáy
    for k in range(9):
        a = R_(-70 + k * 17.5)
        sx_, sy_ = math.sin(a), math.cos(a)
        _cum(g, tm, [(sx_ * 0.05, 0.02 + sy_ * 0.03, 0.262), (sx_ * 0.15, sy_ * 0.14, 0.23),
                     (sx_ * 0.2, sy_ * 0.2, 0.12), (sx_ * 0.205, sy_ * 0.205, -0.07 - 0.03 * random.random())], 0.056, 0.014)
    # vài cụm nhỏ tạo độ bồng trên đỉnh (thấp, không dựng)
    for k, (x, y) in enumerate(((-0.06, -0.06), (0.04, -0.03), (0.0, 0.05))):
        _cum(g, tm, [(x, y, 0.25), (x + 0.04, y - 0.03, 0.285), (x + 0.1, y - 0.02, 0.27)], 0.045, 0.01)


def toc_me(g, tm, bac):
    """tóc ngang vai (bob dài) rẽ ngôi lệch, mái chéo; lẫn vài sợi bạc"""
    NV.hair_cap(g, tm, front_z=0.122, back_z=-0.06, side_z=0.03, r=0.194, top=0.238)
    # mái chéo từ ngôi lệch phải quét sang trái
    for k in range(4):
        x0 = 0.07 - k * 0.012
        _cum(g, tm, [(x0, -0.06, 0.24), (x0 - 0.06, -0.17, 0.215), (x0 - 0.15 - k * 0.012, -0.185, 0.15),
                     (-0.18 - k * 0.006, -0.12, 0.06 - k * 0.02)], 0.042, 0.012)
    for k in range(2):
        _cum(g, tm, [(0.08 + k * 0.03, -0.07, 0.235), (0.15 + k * 0.02, -0.15, 0.19), (0.19, -0.1, 0.08)], 0.04, 0.012)
    # tóc dài phủ hai bên + sau, tới ngang cằm/vai, đuôi hơi cụp vào
    for k in range(15):
        a = R_(66 + k * (228 / 14))                  # 0° = phía trước: chỉ phủ từ thái dương vòng ra sau
        sx_, sy_ = math.sin(a), -math.cos(a)
        r1 = 0.2
        _cum(g, tm, [(sx_ * 0.17, sy_ * 0.17, 0.2), (sx_ * r1, sy_ * r1, 0.08), (sx_ * (r1 + 0.02), sy_ * (r1 + 0.02), -0.1),
                     (sx_ * (r1 + 0.005), sy_ * (r1 + 0.005), -0.215)], 0.052, 0.022)
    for k in bac:                                    # vài sợi bạc mảnh nằm trên lớp tóc đen
        a = R_(66 + k * (228 / 14))
        sx_, sy_ = math.sin(a), -math.cos(a)
        r1 = 0.232
        _cum(g, M["AV_Toc_Bac"], [(sx_ * 0.2, sy_ * 0.2, 0.2), (sx_ * r1, sy_ * r1, 0.08), (sx_ * (r1 + 0.018), sy_ * (r1 + 0.018), -0.1)], 0.012, 0.008, soi=0)


def toc_ongsau(g, tm):
    """tóc bạc cắt ngắn sát hai bên + gáy (đỉnh đội mũ)"""
    for k in range(29):
        th_ = R_(-115 + k * (230 / 28)) + math.pi
        sx_, sy_ = math.sin(th_), -math.cos(th_)
        r0 = 0.17
        zt = -0.015 - 0.008 * ((k * 7) % 3)
        _cum(g, tm, [(sx_ * r0, sy_ * r0, 0.09), (sx_ * (r0 + 0.008), sy_ * (r0 + 0.008), 0.04), (sx_ * (r0 + 0.004), sy_ * (r0 + 0.004), zt)],
             0.03, 0.02)


def mu_luoi_trai_det(g, m, mnut, r=0.2):
    """mũ nồi lưỡi trai (flat cap / newsboy): chóp dẹt phồng nhẹ đổ về trước + lưỡi trai ngắn"""
    prof = [(0.0, 0.0), (0.0, 0.112), (0.1, 0.108), (0.17, 0.09), (r + 0.01, 0.055), (r + 0.012, 0.02), (r - 0.004, -0.004), (r - 0.02, 0.004)]
    g.lathe([(p[0], p[1]) for p in prof[1:]], (0, 0.0, 0.0), m, segs=40)
    g.lathe([(0.0, 0.112), (0.018, 0.113), (0.018, 0.124), (0.0, 0.128)], (0, 0, 0), mnut, segs=12)   # nút chóp
    # lưỡi trai
    rbox(g, (0, -r - 0.035, 0.0), (0.27, 0.09, 0.02), m, rotx(R_(14)))
    rbox(g, (0, -r - 0.005, 0.012), (0.3, 0.04, 0.03), m, rotx(R_(8)))


def toc_coba(g, tm):
    """tóc buộc đuôi ngựa cao, mái ngắn hai bên (đầu đội mũ bucket)"""
    NV.hair_cap(g, tm, front_z=0.12, back_z=-0.08, side_z=0.02, r=0.192, top=0.236)
    for sx in (-1, 1):                         # tóc mai rủ hai bên
        _cum(g, tm, [(sx * 0.12, -0.13, 0.17), (sx * 0.18, -0.12, 0.09), (sx * 0.19, -0.1, -0.03)], 0.034, 0.01)
    # đuôi ngựa: buộc cao sau gáy, đổ xuống lưng, đuôi cong
    c = Vector((0, 0.19, 0.1))
    _ring(g, M["AV_Soc_VangDat"], c + Vector((0, 0.025, 0)), 0.036, 0.016, segs=16, rsegs=8, R3=rotx(R_(80)))
    _cum(g, tm, [c + Vector((0, 0.03, 0.0)), c + Vector((0, 0.1, -0.04)), c + Vector((0, 0.11, -0.17)),
                 c + Vector((0, 0.08, -0.3)), c + Vector((0, 0.1, -0.36))], 0.06, 0.012)
    _cum(g, tm, [c + Vector((0.02, 0.03, 0.0)), c + Vector((0.05, 0.09, -0.08)), c + Vector((0.05, 0.08, -0.25))], 0.04, 0.01)


def mu_bucket(g, m, mvien):
    prof = [(0.0, 0.25), (0.14, 0.248), (0.185, 0.232), (0.205, 0.16), (0.212, 0.12)]
    g.lathe(prof, (0, 0, 0), m, segs=40)
    g.lathe([(0.212, 0.12), (0.26, 0.085), (0.3, 0.062), (0.305, 0.054), (0.298, 0.05), (0.255, 0.075), (0.205, 0.108)], (0, 0, 0), m, segs=48)
    g.lathe([(0.207, 0.118), (0.214, 0.118), (0.214, 0.16), (0.207, 0.16)], (0, 0, 0), mvien, segs=40)   # dây viền


def toc_tt(g, tm):
    """tóc đen vuốt keo rẽ ngôi lệch, mái bồng vuốt ngược"""
    NV.hair_cap(g, tm, front_z=0.13, back_z=-0.09, side_z=0.025, r=0.218, top=0.262)
    for k in range(3):
        _cum(g, tm, [(-0.1 + k * 0.02, -0.15, 0.24), (0.0 + k * 0.02, -0.2, 0.27 - k * 0.012), (0.12 + k * 0.01, -0.18, 0.25 - k * 0.01),
                     (0.2, -0.11, 0.2 - k * 0.01)], 0.05 - k * 0.006, 0.02)
    for sx in (-1, 1):                         # tóc mai gọn
        rbox(g, (sx * 0.205, -0.07, 0.02), (0.03, 0.06, 0.1), tm)


# ---------------------------------------------------------------------
# NHÂN VẬT
# ---------------------------------------------------------------------
P_KAY = dict(HIP=0.62, TH=0.56, TW=0.52, TD=0.27, AW=0.235, AD=0.255, EL=0.27, LA=0.245, KN=0.3,
             skin_mat="AV_Da_Kay", skin_rgb=SKIN["AV_Da_Kay"], top_m="AV_Hoodie_Reu",
             bot=dict(m="AV_Jean_Than", hem="AV_Jean_ThanSang", kind="jean", cuff=True),
             shoe=dict(up="AV_Giay_Trang", sole="AV_De_Trang", acc="AV_Soc_Reu", lace="AV_Day_Trang"),
             sleeve=dict(m="AV_Hoodie_Reu", cuff="AV_Hoodie_ReuDam", stripe="AV_Kem"))


def build_kay(name, face, coll):
    mats()
    m, md = M["AV_Hoodie_Reu"], M["AV_Hoodie_ReuDam"]
    root, parts = than_dung(name, "cay", face, coll, P_KAY, lambda g, W, D, TH: ao_hoodie(g, W, D, TH, m, md, M["AV_Kem"]),
                            head_mat=f"Dau_Cay_{face}")
    # túi đeo chéo: quai từ vai trái xuống hông phải (trước + sau), khóa cài ở ngực, túi bao tử bên hông phải
    th = parts["Than"]
    W, D, TH = P_KAY["TW"], P_KAY["TD"], P_KAY["TH"]
    g = MB(f"{name}_TuiCheo")
    a = Vector((-0.2, 0, TH + 0.005)); b_ = Vector((0.22, 0, 0.1))
    for sy in (-1, 1):
        pa = a + Vector((0, sy * (D / 2 + 0.008), 0)); pb = b_ + Vector((0, sy * (D / 2 + 0.008), 0))
        mid = (pa + pb) / 2; ln = (pb - pa).length; ang = math.atan2(pb.x - pa.x, pb.z - pa.z)
        rbox(g, mid, (0.05, 0.012, ln), M["AV_Tui_KakiDam"], roty(ang))
    rbox(g, (-0.2, 0, TH + 0.01), (0.06, D + 0.02, 0.022), M["AV_Tui_KakiDam"])
    mid = a + (b_ - a) * 0.3 + Vector((0, -D / 2 - 0.016, 0))
    rbox(g, mid, (0.065, 0.014, 0.05), M["AV_KimLoai"], roty(math.atan2(b_.x - a.x, b_.z - a.z)))        # khóa cài
    rbox(g, (0.2, -D / 2 - 0.05, 0.1), (0.2, 0.085, 0.14), M["AV_Tui_Kaki"])                             # thân túi trước hông phải
    rbox(g, (0.2, -D / 2 - 0.095, 0.1), (0.17, 0.008, 0.006), M["AV_KimLoai"])                           # khóa kéo
    rbox(g, (0.2, -D / 2 - 0.094, 0.06), (0.12, 0.006, 0.04), M["AV_Tui_KakiDam"])                       # túi nhỏ phía trước
    finish(g, root, (0, 0, 0), coll, bevel=0.008, parent=th)
    g = MB(f"{name}_Toc")
    toc_kay(g, M["AV_Toc_Den"])
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


def P_ME(b=1.0):
    return dict(HIP=0.8, TH=0.56, TW=0.5, TD=0.26, AW=0.22, AD=0.24, EL=0.26, LA=0.25, KN=0.39, b=b,
                skin_mat="AV_Da_Me", skin_rgb=SKIN["AV_Da_Me"], top_m="AV_Cardi_Hong",
                bot=dict(m="AV_Jean_XanhNhat", hem="AV_Jean_XanhNhatSang", kind="jean"),
                shoe=dict(up="AV_Giay_Be", sole="AV_De_Trang", lace="AV_Day_Trang"),
                sleeve=dict(m="AV_Cardi_Hong", cuff="AV_Cardi_HongDam"), vong=True)


def build_me(name, face, coll, b=1.0, scale=1.0):
    mats()
    m, md = M["AV_Cardi_Hong"], M["AV_Cardi_HongDam"]
    root, parts = than_dung(name, "me", face, coll, P_ME(b),
                            lambda g, W, D, TH: ao_cardigan(g, W, D, TH, m, md, M["AV_Thun_Trang"], M["AV_Nut_Trang"],
                                                            so_nut=5, vneck=0.22 if b < 1.3 else 0.26))
    g = MB(f"{name}_Toc")
    toc_me(g, M["AV_Toc_Den"], bac={2, 6, 11})
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    root.scale = (scale, scale, scale)
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


P_COBA = dict(HIP=0.78, TH=0.54, TW=0.5, TD=0.26, AW=0.22, AD=0.24, EL=0.25, LA=0.25, KN=0.38,
              skin_mat="AV_Da_CoBa", skin_rgb=SKIN["AV_Da_CoBa"], top_m="AV_Thun_VangDat",
              bot=dict(m="AV_Jean_Den", hem="AV_Jean_Den", kind="jean", cuff=True),
              shoe=dict(up="AV_Giay_Trang", sole="AV_De_Xam", acc="AV_Soc_VangDat", lace="AV_Day_Trang"),
              sleeve=dict(m="AV_Thun_VangDat", cuff="AV_Thun_VangDatDam", short=True))


def build_co_ba(name, face, coll):
    mats()
    m, md = M["AV_Thun_VangDat"], M["AV_Thun_VangDatDam"]
    def ao(g, W, D, TH):
        ao_thun(g, W, D, TH, m, md)
        # tạp dề nâu: yếm ngực + vạt dưới + túi to + dây cổ
        mt = M["AV_TapDe_Nau"]
        rbox(g, (0, -D / 2 - 0.008, TH - 0.17), (W * 0.52, 0.014, 0.2), mt)
        rbox(g, (0, -D / 2 - 0.01, 0.02), (W * 0.78, 0.016, 0.3), mt)
        rbox(g, (0, -D / 2 - 0.02, 0.02), (W * 0.5, 0.012, 0.12), mt)
        rbox(g, (0, -D / 2 - 0.024, 0.081), (W * 0.5, 0.01, 0.014), M["AV_Kem"])
        for sx in (-1, 1):
            rbox(g, (sx * W * 0.22, -0.01, TH + 0.005), (0.03, D + 0.02, 0.02), mt)
            rbox(g, (sx * (W / 2 + 0.006), 0, 0.14), (0.012, D * 0.9, 0.03), mt)
    root, parts = than_dung(name, "coba", face, coll, P_COBA, ao)
    g = MB(f"{name}_Toc")
    toc_coba(g, M["AV_Toc_Den"])
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    g = MB(f"{name}_Mu")
    mu_bucket(g, M["AV_Bucket_Kem"], M["AV_Thun_VangDatDam"])
    mu = finish(g, root, (0, 0.012, 0.03), coll, bevel=0, parent=parts["Dau"])
    mu.rotation_euler = (R_(-8), 0, 0)
    parts["NonLa"] = mu                          # giữ khóa cũ: code góc máy coi đây là đồ đội đầu
    import nhan_vat_phu_cau40 as NP
    NP.mats()
    thung = NP.thung_xoi(f"{name}_ThungXoi", coll)
    thung.parent = root
    parts["ThungXoi"] = thung
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


P_TT = dict(HIP=0.6, TH=0.8, TW=0.94, TD=0.7, AW=0.27, AD=0.3, EL=0.3, LA=0.29, KN=0.29,
            LW=0.33, LD=0.36, SH_UP=0.12, HR=0.2, HH=0.36,
            skin_mat="AV_Da_ThiTruong", skin_rgb=SKIN["AV_Da_ThiTruong"], top_m="AV_Vest_Den",
            bot=dict(m="AV_Quan_Den", kind="tay"),
            shoe=dict(up="AV_Giay_DaDen", sole="AV_Giay_DaDen", kind="da"),
            sleeve=dict(m="AV_Vest_Den", cuff="AV_SoMi_Trang"))


def build_thi_truong(name, face, coll):
    mats()
    import nhan_vat_phu_cau40 as NP
    NP.mats()
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = {}
    P = dict(P_TT)
    if face == "do_gay": P["skin_rgb"] = NP.SKIN_TT_DO
    HIP, TH, W, D = P["HIP"], P["TH"], P["TW"], P["TD"]
    P["LX"] = 0.2
    parts.update(chan(name, root, coll, P))
    g = MB(f"{name}_Than")
    rbox(g, (0, 0, (TH - 0.06) / 2), (W, D, TH + 0.06), M["AV_Vest_Den"])
    RB = 0.26
    th = finish(g, root, (0, 0, HIP), coll, bevel=RB, seg=9)
    bo_min(th)
    parts["Than"] = th
    g = MB(f"{name}_AoChiTiet")
    fy = -D / 2
    # sơ mi trắng chữ V + cà vạt đỏ + ve áo + khuy vàng + huy hiệu
    rbox(g, (0, fy - 0.004, TH - 0.15), (0.2, 0.01, 0.26), M["AV_SoMi_Trang"])
    rbox(g, (0, fy - 0.012, TH - 0.035), (0.06, 0.012, 0.05), M["AV_CaVat_Do"])
    g.lathe([(0.0, 0.0), (0.04, 0.0), (0.05, -0.2), (0.025, -0.25), (0.0, -0.26)], (0, fy - 0.014, TH - 0.06), M["AV_CaVat_Do"], segs=4,
            R=rotx(R_(0)))
    for sx in (-1, 1):
        a = Vector((sx * 0.11, fy - 0.012, TH - 0.01)); b_ = Vector((sx * 0.02, fy - 0.012, TH - 0.3))
        mid = (a + b_) / 2; ang = math.atan2(b_.x - a.x, b_.z - a.z)
        rbox(g, mid, (0.09, 0.016, (b_ - a).length), M["AV_Vest_DenVien"], roty(ang))
    for k in range(2):
        g.lathe([(0.0, 0.0), (0.022, 0.0), (0.022, 0.01), (0.0, 0.016)], (0.0, fy - 0.012, TH - 0.4 - k * 0.14), M["AV_Vang"], segs=14, R=rotx(R_(90)))
    g.lathe([(0.0, 0.0), (0.03, 0.0), (0.03, 0.008), (0.0, 0.012)], (-0.28, fy - 0.01, TH - 0.14), M["AV_Vang"], segs=6, R=rotx(R_(90)))   # huy hiệu
    rbox(g, (0.25, fy - 0.008, TH - 0.2), (0.12, 0.01, 0.025), M["AV_Vest_DenVien"])                   # túi ngực
    rbox(g, (0.25, fy - 0.012, TH - 0.18), (0.05, 0.008, 0.03), M["AV_SoMi_Trang"])                  # khăn cài túi
    ct = finish(g, root, (0, 0, 0), coll, bevel=0.006, parent=th)
    bam_khoi_bo(ct, (0, 0, (TH - 0.06) / 2), (W / 2, D / 2, (TH + 0.06) / 2), RB)
    P["TW_eff"] = W - 0.07
    parts.update(tay(name, root, coll, P, HIP + TH))
    parts.update(dau(name, root, coll, P, "thitruong", face, HIP + TH, head_mat=f"Dau_ThiTruong_{face}"))
    g = MB(f"{name}_Toc")
    toc_tt(g, M["AV_Toc_Den"])
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    g = MB(f"{name}_Cam")                         # ria mép đen
    for sx in (-1, 1):
        lock(g, M["AV_Toc_Den"], [(sx * 0.008, -0.198, -0.046), (sx * 0.05, -0.2, -0.052), (sx * 0.085, -0.19, -0.04), (sx * 0.1, -0.175, -0.02)], 0.017, 0.005)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    root["parts"] = [p.name for p in parts.values()]
    return root, parts


def pose_thi_truong(parts):
    for k, p in parts.items():
        if k != "Toc": p.rotation_euler = (0, 0, 0)
    parts["Tay_T"].rotation_euler = (R_(-6), 0, R_(-8))
    parts["Tay_P"].rotation_euler = (R_(-6), 0, R_(8))
    parts["CangTay_T"].rotation_euler = (R_(-30), 0, 0)
    parts["CangTay_P"].rotation_euler = (R_(-30), 0, 0)
    parts["Dau"].rotation_euler = (R_(-2), 0, R_(-5))


# ông Sáu: ngồi ghế đẩu (gốc = sàn dưới ghế)
P_OS = dict(TH=0.6, TW=0.5, TD=0.26, AW=0.22, AD=0.24, EL=0.27, LA=0.33,
            skin_mat="AV_Da_OngSau", skin_rgb=SKIN["AV_Da_OngSau"], top_m="AV_Len_TrangNga",
            sleeve=dict(m="AV_Len_TrangNga", cuff="AV_Len_TrangNgaDam"))


def build_ong_sau(name, face, coll, lantern_energy=24.0):
    mats()
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = {}
    HIP = 0.46
    P = dict(P_OS)
    TW, TD, TH = P["TW"], P["TD"], P["TH"]
    # ghế đẩu gỗ (giữ như cũ)
    g = MB(f"{name}_Ghe")
    GY, GZ = -0.03, 0.34
    rbox(g, (0, GY, GZ), (0.44, 0.38, 0.05), M["GoSang"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(g, (sx * 0.17, GY + sy * 0.15, 0.16), (0.045, 0.045, 0.33), M["Go"], roty(sx * 0.06) @ rotx(-sy * 0.06))
    for sy in (-1, 1):
        rbox(g, (0, GY + sy * 0.155, 0.09), (0.38, 0.028, 0.028), M["Go"])
    finish(g, root, (0, 0, 0), coll, bevel=0.008)
    # chân ngồi: đùi nằm ngang ra trước, ống chân thẳng xuống, giày da nâu
    LW, LD = TW / 2 - 0.012, TD - 0.006
    mq = M["AV_Kaki_Nau"]
    for sx, nm in ((-1, "Chan_T"), (1, "Chan_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, -0.2, 0.0), (LW, 0.48, LD - 0.02), mq)
        c_ = finish(g, root, (sx * (LW / 2 + 0.008), 0.02, HIP), coll, bevel=0.02)
        parts[nm] = c_
        g = MB(f"{name}_Ong{nm}")
        rbox(g, (0, 0, -0.17), (LW - 0.004, LD - 0.03, 0.36), mq)
        giay(g, -HIP, LW, LD - 0.03, M["AV_Giay_DaNau"], M["AV_Giay_DaNau"], kind="da")
        parts["Ong" + nm] = finish(g, root, (0, -0.42, 0.0), coll, parent=c_, bevel=0.016)
    # thân: áo len cardigan trắng ngà + áo thun xám trong, hơi nghiêng tới
    g = MB(f"{name}_Than")
    rbox(g, (0, 0, (TH - 0.045) / 2), (TW, TD, TH + 0.045), M["AV_Len_TrangNga"])
    th = finish(g, root, (0, 0.02, HIP), coll, bevel=0.024)
    g = MB(f"{name}_AoChiTiet")
    ao_cardigan(g, TW, TD, TH, M["AV_Len_TrangNga"], M["AV_Len_TrangNgaDam"], M["AV_Thun_Xam"], M["AV_Nut_Nau"], so_nut=4, vneck=0.24)
    finish(g, root, (0, 0, 0), coll, bevel=0.006, parent=th)
    th.rotation_euler = (R_(-6), 0, 0)
    parts["Than"] = th
    P["TW_eff"] = TW
    parts.update(tay(name, root, coll, P, TH, parent=th))
    parts.update(dau(name, root, coll, P, "ongsau", face, TH, parent=th, head_mat=f"Dau_OngSau_{face}"))
    dau_ = parts["Dau"]
    g = MB(f"{name}_Khan")                       # mũ nồi lưỡi trai (khóa "Khan" giữ cho code cũ)
    mu_luoi_trai_det(g, M["AV_Mu_Tweed"], M["AV_Mu_Tweed"])
    mu = finish(g, root, (0, 0.006, 0.128), coll, bevel=0, parent=dau_)
    mu.rotation_euler = (R_(-6), 0, 0)
    g = MB(f"{name}_TocGay")
    toc_ongsau(g, M["AV_Toc_Bac"])
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau_, subsurf=1)
    # râu bạc dài + ria (như cũ)
    g = MB(f"{name}_Rau")
    rm = M["Rau_Bac"]
    for k, x in enumerate((-0.07, -0.035, 0.0, 0.035, 0.07)):
        ln = 0.24 - abs(x) * 1.6
        pts = [(x, -0.148, -0.128), (x * 1.05, -0.164, -0.175), (x * 0.8, -0.174, -0.175 - ln * 0.55), (x * 0.4, -0.17, -0.175 - ln)]
        lock(g, rm, pts, 0.044 - abs(x) * 0.1, 0.006)
    lock(g, rm, [(-0.078, -0.146, -0.124), (-0.04, -0.163, -0.13), (0.0, -0.168, -0.132), (0.04, -0.163, -0.13), (0.078, -0.146, -0.124)], 0.03, 0.026)
    for sx in (-1, 1):
        pts = [(sx * 0.008, -0.17, -0.036), (sx * 0.05, -0.172, -0.046), (sx * 0.085, -0.164, -0.07), (sx * 0.1, -0.15, -0.088)]
        lock(g, rm, pts, 0.02, 0.007)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau_)
    den = NV.storm_lantern(f"{name}_DenBao", coll, energy=lantern_energy)
    so = NV.thick_book(f"{name}_So", coll)
    so.parent = root
    root["parts"] = [p.name for p in parts.values()]
    return root, parts, den, so


# ---------------------------------------------------------------------
# DÂN THỊ TRẤN: khách chợ, khách cưới, dân cầm đuốc, cô dâu chú rể, thị trưởng hồi gầy
# Cùng kiểu avatar với 5 vai chính. Màu dân: nâu / xám tro / xanh xám (HoSoNhanVat 3B.5),
# không trùng hồng phấn (Mẹ), vàng đất (cô Ba), xanh rêu (Kay). Đỏ + xanh dương chỉ ở cảnh cưới.
# ---------------------------------------------------------------------
DA_DAN = [(0.62, 0.42, 0.3), (0.42, 0.28, 0.19), (0.74, 0.52, 0.4), (0.52, 0.35, 0.24), (0.66, 0.45, 0.33)]   # R/B ≤ 2,2: bão hoà góc không đẩy ra cam
QUAN_DAN = {"den": ("AV_Jean_Den", "AV_Jean_Den", "jean"), "nausam": ("AV_Kaki_Nau", "AV_Kaki_Nau", "jean"),
            "trang": ("AV_Quan_Trang", "AV_Quan_Trang", "tay"), "xamden": ("AV_Quan_Den", "AV_Quan_Den", "tay")}


def _dan_mats():
    mats()
    if "AV_Dan_Nau" in M: return
    _vai("AV_Dan_Nau", "bo", (0.17, 0.11, 0.07), sc=9, dk=0.7, tone=0.35)                 # áo khoác kaki nâu
    _vai("AV_Dan_NauDam", "gan", (0.095, 0.06, 0.038), sc=22, dk=0.55)
    _vai("AV_Dan_XamTro", "thun", (0.3, 0.3, 0.3), sc=15, dk=0.72, tone=0.45)               # nỉ xám tro
    _vai("AV_Dan_XamTroDam", "gan", (0.16, 0.16, 0.17), sc=22, dk=0.55)
    _vai("AV_Dan_XanhXam", "jean", (0.11, 0.14, 0.17), sc=9, dk=0.62, tone=0.6, rough=0.9, sheen=0.15)   # khoác jean xanh xám
    _vai("AV_Dan_XanhXamDam", "gan", (0.06, 0.08, 0.1), sc=22, dk=0.55)
    _vai("AV_Dan_NauDen", "bo", (0.12, 0.075, 0.045), sc=9, dk=0.65, tone=0.4)              # khoác vải dù nâu đen
    _vai("AV_Dan_NauDenDam", "gan", (0.06, 0.04, 0.025), sc=22, dk=0.55)
    _vai("AV_Dan_Do", "thun", (0.55, 0.035, 0.03), sc=15, dk=0.82, tone=0.12, rough=0.45, sheen=0.6)   # váy cưới đỏ satin
    _vai("AV_Dan_DoDam", "gan", (0.36, 0.02, 0.02), sc=22, dk=0.6, sheen=0.5)
    _vai("AV_Dan_XanhDuong", "soc_chi", (0.025, 0.045, 0.14), sc=5.5, dk=0.75, tone=0.2, bstr=0.06, rough=0.5, sheen=0.35,
         soc=(0.08, 0.1, 0.2), coat=0.1)                                                     # vest chú rể xanh than
    _vai("AV_Dan_XanhDuongDam", "thun", (0.015, 0.025, 0.08), sc=20, dk=0.85, rough=0.3)
    _vai("AV_Thun_TrangDan", "thun", (0.78, 0.77, 0.74), sc=15, dk=0.8, tone=0.15)
    _vai("AV_Thun_XamNhat", "thun", (0.5, 0.5, 0.49), sc=15, dk=0.78, tone=0.3)
    _vai("AV_Quan_Trang", "bo", (0.78, 0.76, 0.7), sc=12, dk=0.8, tone=0.15)
    _vai("AV_TapDe_Xam", "bo", (0.26, 0.32, 0.38), sc=8, dk=0.7, tone=0.35)                 # tạp dề vải bố xanh xám
    _vai("AV_Mu_XanhThan", "thun", (0.03, 0.05, 0.12), sc=15, dk=0.75, tone=0.3)            # mũ lưỡi trai
    _vai("AV_Mu_Kaki", "bo", (0.42, 0.33, 0.2), sc=9, dk=0.72, tone=0.3)
    _toc_mat("AV_Toc_NauDen", (0.022, 0.012, 0.007), (0.07, 0.04, 0.022), 0.35)
    _pl("AV_Hoa_Do", (0.7, 0.04, 0.05), 0.5)
    for i, rgb in enumerate(DA_DAN): _da(f"AV_Da_Dan{i}", rgb)


def ao_khoac(g, W, D, TH, m, md, inner, co=True):
    """áo khoác mở khóa: hai vạt trước, lộ áo thun trong dải giữa, cổ bẻ, túi hông, khóa kéo"""
    rbox(g, (0, 0, 0.0), (W + 0.016, D + 0.016, 0.06), md)                         # gấu
    rbox(g, (0, -D / 2 - 0.002, TH / 2 + 0.01), (0.11, 0.008, TH - 0.02), inner)    # áo trong lộ giữa
    for sx in (-1, 1):
        rbox(g, (sx * 0.062, -D / 2 - 0.007, TH / 2), (0.016, 0.012, TH), md)        # nẹp khóa
        rbox(g, (sx * 0.062, -D / 2 - 0.012, TH / 2), (0.005, 0.006, TH - 0.04), M["AV_KimLoai"])
        rbox(g, (sx * W * 0.3, -D / 2 - 0.006, 0.13), (W * 0.22, 0.012, 0.012), md)   # miệng túi
        if co:                                                                     # cổ bẻ
            rbox(g, (sx * 0.1, -D / 2 + 0.02, TH + 0.012), (0.1, 0.06, 0.03), md, rotz(R_(sx * 18)) @ rotx(R_(-25)))
    if co:
        rbox(g, (0, D / 2 - 0.01, TH + 0.025), (W * 0.5, 0.05, 0.06), md, rotx(R_(12)))
    else:
        g.lathe([(0.075, -0.004), (0.105, -0.004), (0.108, 0.02), (0.08, 0.024)], (0, 0, TH), md, segs=24)


def ao_vest(g, W, D, TH, m, mvien, mshirt, mtie, nut, no=False):
    """vest: sơ mi chữ V + cà vạt (hoặc nơ) + ve áo + 2 khuy + túi ngực"""
    fy = -D / 2
    rbox(g, (0, 0, 0.0), (W + 0.012, D + 0.012, 0.04), m)
    rbox(g, (0, fy - 0.004, TH - 0.12), (0.16, 0.01, 0.22), mshirt)
    if no:                                                                         # nơ
        for sx in (-1, 1):
            rbox(g, (sx * 0.03, fy - 0.014, TH - 0.04), (0.05, 0.014, 0.04), mtie, roty(R_(sx * 12)))
        rbox(g, (0, fy - 0.018, TH - 0.04), (0.022, 0.016, 0.026), mtie)
    else:
        rbox(g, (0, fy - 0.012, TH - 0.035), (0.05, 0.012, 0.04), mtie)
        g.lathe([(0.0, 0.0), (0.032, 0.0), (0.04, -0.17), (0.02, -0.21), (0.0, -0.22)], (0, fy - 0.014, TH - 0.055), mtie, segs=4)
    for sx in (-1, 1):
        a = Vector((sx * 0.09, fy - 0.012, TH - 0.01)); b_ = Vector((sx * 0.016, fy - 0.012, TH - 0.26))
        mid = (a + b_) / 2; ang = math.atan2(b_.x - a.x, b_.z - a.z)
        rbox(g, mid, (0.07, 0.016, (b_ - a).length), mvien, roty(ang))
    for k in range(2):
        g.lathe([(0.0, 0.0), (0.016, 0.0), (0.016, 0.008), (0.0, 0.012)], (0.0, fy - 0.012, TH - 0.32 - k * 0.11), nut, segs=12, R=rotx(R_(90)))
    rbox(g, (0.15, fy - 0.008, TH - 0.17), (0.09, 0.01, 0.02), mvien)


def toc_dan_nam(g, tm, v):
    """tóc nam: 0 mái lệch ngắn, 1 vuốt dựng nhẹ (quiff), 2 cắt ngắn sát (đội mũ được)"""
    if v == 2:
        NV.hair_cap(g, tm, front_z=0.13, back_z=-0.1, side_z=0.03, r=0.186, top=0.228)
        for k, x in enumerate((-0.09, -0.03, 0.03, 0.09)):
            _cum(g, tm, [(x, -0.12, 0.215), (x + 0.01, -0.18, 0.17), (x + 0.015, -0.185, 0.14)], 0.03, 0.012, soi=0)
        return
    NV.hair_cap(g, tm, front_z=0.12, back_z=-0.1, side_z=0.01, r=0.192, top=0.236)
    if v == 0:                                     # mái lệch phải, ngọn dừng trên lông mày
        for k, x in enumerate(np.linspace(-0.13, 0.11, 6)):
            _cum(g, tm, [(x * 0.5, -0.05, 0.25), (x * 0.9, -0.16, 0.225), (x + 0.04, -0.2, 0.17), (x + 0.06, -0.196, 0.13 + 0.01 * (k % 2))],
                 0.044, 0.01)
    else:                                          # vuốt ngược dựng: các cụm hất lên sau
        for k, x in enumerate(np.linspace(-0.12, 0.12, 6)):
            _cum(g, tm, [(x, -0.19, 0.17), (x * 1.02, -0.2, 0.25), (x * 0.95, -0.12, 0.3), (x * 0.9, -0.02, 0.29)], 0.046, 0.014)
    for sx in (-1, 1):                             # tóc mai + cụm sau gáy
        _cum(g, tm, [(sx * 0.16, -0.06, 0.2), (sx * 0.2, -0.04, 0.1), (sx * 0.2, -0.03, 0.02)], 0.04, 0.012)
    for k in range(6):
        a = R_(-60 + k * 24)
        sx_, sy_ = math.sin(a), math.cos(a)
        _cum(g, tm, [(sx_ * 0.08, sy_ * 0.08, 0.25), (sx_ * 0.18, sy_ * 0.18, 0.18), (sx_ * 0.2, sy_ * 0.2, 0.02)], 0.05, 0.014)


def toc_dan_nu(g, tm, v):
    """tóc nữ: 0 bob ngang cằm mái thưa, 1 đuôi ngựa thấp, 2 búi cao"""
    NV.hair_cap(g, tm, front_z=0.124, back_z=-0.07, side_z=0.03, r=0.193, top=0.236)
    if v == 0:
        for k in range(5):
            x = -0.12 + k * 0.06
            _cum(g, tm, [(x * 0.5, -0.06, 0.24), (x, -0.17, 0.21), (x * 1.05, -0.2, 0.14)], 0.042, 0.012)
        for k in range(13):
            a = R_(72 + k * (216 / 12))
            sx_, sy_ = math.sin(a), -math.cos(a)
            _cum(g, tm, [(sx_ * 0.17, sy_ * 0.17, 0.2), (sx_ * 0.2, sy_ * 0.2, 0.06), (sx_ * 0.215, sy_ * 0.215, -0.09),
                         (sx_ * 0.2, sy_ * 0.2, -0.13)], 0.05, 0.022)
        return
    for sx in (-1, 1):                             # mái chẻ đôi + tóc mai
        _cum(g, tm, [(sx * 0.01, -0.1, 0.25), (sx * 0.1, -0.18, 0.2), (sx * 0.17, -0.15, 0.1), (sx * 0.19, -0.11, 0.0)], 0.04, 0.012)
    if v == 1:
        c = Vector((0, 0.2, 0.02))
        _ring(g, M["AV_Nut_Nau"], c + Vector((0, 0.02, 0)), 0.034, 0.014, segs=16, rsegs=8, R3=rotx(R_(80)))
        _cum(g, tm, [c + Vector((0, 0.02, 0.0)), c + Vector((0, 0.07, -0.08)), c + Vector((0, 0.06, -0.22)), c + Vector((0, 0.05, -0.3))],
             0.055, 0.014)
    else:
        c = Vector((0, 0.07, 0.28))
        g.lathe([(0.0, -0.06), (0.06, -0.05), (0.085, 0.0), (0.07, 0.05), (0.0, 0.07)], tuple(c), tm, segs=24)
        _ring(g, M["AV_Nut_Nau"], c + Vector((0, 0, -0.045)), 0.07, 0.012, segs=20, rsegs=8)


def mu_luoi_trai(g, m, mvien):
    """mũ lưỡi trai (baseball cap): chóp tròn + lưỡi trai cong ra trước"""
    g.lathe([(0.0, 0.29), (0.1, 0.285), (0.17, 0.25), (0.2, 0.19), (0.205, 0.13), (0.2, 0.12)], (0, 0, 0), m, segs=40)
    g.lathe([(0.0, 0.288), (0.016, 0.29), (0.016, 0.3), (0.0, 0.302)], (0, 0, 0), mvien, segs=10)
    rbox(g, (0, -0.25, 0.128), (0.24, 0.13, 0.018), m, rotx(R_(-8)))
    rbox(g, (0, -0.2, 0.135), (0.3, 0.04, 0.022), mvien)


def build_dan(name, gioi="nam", ao="nau", quan="den", face="thuong", coll=None, b=1.0, da=0, non=False, khan=None,
              tadai=False, toc="den", tapde=False):
    """dân thị trấn kiểu avatar Roblox. Chữ ký như ND.build_dan cũ để 71 góc chạy nguyên.
    ao: nau | xamtro | xanhxam | nauden | do (cô dâu) | xanhduong (chú rể). non: đội mũ. tapde: tạp dề hàng cá."""
    _dan_mats()
    coll = coll or S.C_NV
    da = da % len(DA_DAN)
    v = (da + (2 if gioi == "nu" else 0) + len(name)) % 3                    # biến thể tóc/áo theo người
    who = "danong" if gioi == "nam" else "danba"
    qm, qh, qk = QUAN_DAN.get(quan, QUAN_DAN["den"])
    if gioi == "nam":
        P = dict(HIP=0.8, TH=0.58, TW=0.54, TD=0.27, AW=0.23, AD=0.25, EL=0.27, LA=0.26, KN=0.4)
        shoe = (dict(up="AV_Giay_DaNau", sole="AV_Giay_DaNau", kind="da") if v == 1 else
                dict(up="AV_Giay_Trang", sole="AV_De_Xam", lace="AV_Day_Trang"))
    else:
        P = dict(HIP=0.78, TH=0.54, TW=0.5, TD=0.26, AW=0.22, AD=0.24, EL=0.25, LA=0.25, KN=0.38)
        shoe = dict(up="AV_Giay_Be", sole="AV_De_Trang", lace="AV_Day_Trang")
    if ao in ("do", "xanhduong"):
        shoe = dict(up="AV_Giay_DaDen", sole="AV_Giay_DaDen", kind="da")
    m = M[{"nau": "AV_Dan_Nau", "xamtro": "AV_Dan_XamTro", "xanhxam": "AV_Dan_XanhXam", "nauden": "AV_Dan_NauDen",
           "do": "AV_Dan_Do", "xanhduong": "AV_Dan_XanhDuong"}.get(ao, "AV_Dan_Nau")]
    md = M[m.name + "Dam"]
    inner = M["AV_Thun_XamNhat" if ao in ("xamtro",) else "AV_Thun_TrangDan"]
    P.update(b=b, skin_mat=f"AV_Da_Dan{da}", skin_rgb=DA_DAN[da], top_m=m.name,
             bot=dict(m=qm, hem=qh, kind=qk, cuff=(qk == "jean" and v == 0)), shoe=shoe,
             sleeve=dict(m=m.name, cuff=md.name))
    if ao == "xanhduong":
        P["sleeve"] = dict(m=m.name, cuff="AV_SoMi_Trang")
    tdx = (P["TW"] * b, P["TD"] * b)

    def ao_fn(g, W, D, TH):
        if ao == "xanhduong":
            ao_vest(g, W, D, TH, m, md, M["AV_SoMi_Trang"], M["AV_CaVat_Do"], M["AV_Vang"], no=True)
        elif ao == "do":
            ao_thun(g, W, D, TH, m, md)
            rbox(g, (0, 0, 0.06), (W + 0.02, D + 0.02, 0.04), M["AV_Vang"])            # đai lưng vàng
        elif ao == "xamtro" and gioi == "nam":
            ao_hoodie(g, W, D, TH, m, md)
        elif ao == "xamtro":
            ao_cardigan(g, W, D, TH, m, md, M["AV_Thun_TrangDan"], M["AV_Nut_Trang"], so_nut=4, vneck=0.2)
        elif ao == "xanhxam" and gioi == "nu":
            ao_thun(g, W, D, TH, m, md)
        else:
            ao_khoac(g, W, D, TH, m, md, inner, co=(ao != "nauden" or v != 2))
        if tapde:                                                                  # tạp dề bà hàng cá
            mt = M["AV_TapDe_Xam"]
            rbox(g, (0, -D / 2 - 0.012, TH * 0.5), (W * 0.6, 0.016, TH * 0.75), mt)
            rbox(g, (0, -D / 2 - 0.022, TH * 0.28), (W * 0.42, 0.012, 0.12), mt)
            rbox(g, (0, -D / 2 - 0.026, TH * 0.28 + 0.06), (W * 0.42, 0.01, 0.014), M["AV_Kem"])
            for sx in (-1, 1):
                rbox(g, (sx * W * 0.2, -0.01, TH + 0.005), (0.03, D + 0.02, 0.02), mt)

    root, parts = than_dung(name, who, face, coll, P, ao_fn, head_mat=f"Dau_{who}_{face}_{da}")
    th = parts["Than"]
    if ao == "do":                                                                 # chân váy dài xòe
        g = MB(f"{name}_TaAo")
        Lf = P["HIP"] - 0.16
        import nhan_vat_phu_cau40 as NP
        NP.taper_box(g, (0, 0, -Lf / 2 + 0.04), (tdx[0] + 0.03, tdx[1] + 0.03, Lf), m, bot=(1.35, 1.3))
        rbox(g, (0, 0, -Lf + 0.05), ((tdx[0] + 0.03) * 1.35, (tdx[1] + 0.03) * 1.3, 0.025), M["AV_Vang"])
        parts["TaAo"] = finish(g, root, (0, 0, 0), coll, bevel=0.01, parent=th)
    # tóc
    tm = M["AV_Toc_Bac"] if toc == "bac" else M["AV_Toc_NauDen" if (da % 2 == 1 and ao not in ("do", "xanhduong")) else "AV_Toc_Den"]
    g = MB(f"{name}_Toc")
    if gioi == "nam":
        toc_dan_nam(g, tm, 2 if non else (1 if ao == "xanhduong" else v % 2))
    else:
        toc_dan_nu(g, tm, 2 if ao == "do" else (1 if non else v))
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    if ao == "do":                                                                 # hoa đỏ + cài vàng trên búi
        g = MB(f"{name}_Khan")
        for k in range(5):
            a = R_(k * 72)
            g.lathe([(0.0, 0.0), (0.03, 0.006), (0.026, 0.02), (0.0, 0.024)],
                    (0.07 + 0.03 * math.cos(a), 0.0 + 0.03 * math.sin(a), 0.27), M["AV_Hoa_Do"], segs=10)
        g.lathe([(0.0, 0.0), (0.016, 0.0), (0.016, 0.03), (0.0, 0.034)], (0.07, 0.0, 0.27), M["AV_Vang"], segs=10)
        parts["Khan"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    if non:
        g = MB(f"{name}_NonLa")
        if gioi == "nam":
            mu_luoi_trai(g, M["AV_Mu_XanhThan" if v != 1 else "AV_Mu_Kaki"], M["AV_Kem"])
            mu = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
        else:
            mu_bucket(g, M["AV_Bucket_Kem"], M["AV_Dan_NauDam"])
            mu = finish(g, root, (0, 0.012, 0.03), coll, bevel=0, parent=parts["Dau"])
            mu.rotation_euler = (R_(-8), 0, 0)
        parts["NonLa"] = mu
    root["parts"] = [p.name for p in parts.values()]
    root["who"] = who
    return root, parts


def build_tt_gay(name, face="cuoi", coll=None):
    """thị trưởng hồi còn gầy (câu 4): cùng vest đen sọc chỉ, cà vạt đỏ, tóc vuốt, ria như bản béo, người mảnh"""
    mats()
    coll = coll or S.C_NV
    P = dict(HIP=0.82, TH=0.58, TW=0.48, TD=0.25, AW=0.21, AD=0.23, EL=0.27, LA=0.26, KN=0.41,
             skin_mat="AV_Da_ThiTruong", skin_rgb=SKIN["AV_Da_ThiTruong"], top_m="AV_Vest_Den",
             bot=dict(m="AV_Quan_Den", kind="tay"), shoe=dict(up="AV_Giay_DaDen", sole="AV_Giay_DaDen", kind="da"),
             sleeve=dict(m="AV_Vest_Den", cuff="AV_SoMi_Trang"))
    root, parts = than_dung(name, "thitruong", face, coll, P,
                            lambda g, W, D, TH: ao_vest(g, W, D, TH, M["AV_Vest_Den"], M["AV_Vest_DenVien"], M["AV_SoMi_Trang"],
                                                        M["AV_CaVat_Do"], M["AV_Vang"]),
                            head_mat=f"Dau_ThiTruongGay_{face}")
    k = NV.HEAD_R / 0.2
    g = MB(f"{name}_Toc")
    toc_tt(g, M["AV_Toc_Den"])
    tc = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    tc.scale = (k, k, 0.95)
    parts["Toc"] = tc
    g = MB(f"{name}_Cam")
    for sx in (-1, 1):
        lock(g, M["AV_Toc_Den"], [(sx * 0.008 * k, -0.198 * k, -0.046), (sx * 0.05 * k, -0.2 * k, -0.052), (sx * 0.085 * k, -0.19 * k, -0.04),
                                  (sx * 0.1 * k, -0.175 * k, -0.02)], 0.015, 0.005)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"])
    root["parts"] = [p.name for p in parts.values()]
    return root, parts
