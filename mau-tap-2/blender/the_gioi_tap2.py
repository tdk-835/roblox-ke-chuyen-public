# -*- coding: utf-8 -*-
"""
Thị trấn Tháp — bối cảnh tập 2 "Nhà cao người thấp" (Blender 5.3, Eevee), kiểu thị trấn Roblox hiện đại, ban ngày nắng.
Luật: khách tới nhà lần đầu thấp 1 phân, nhà cao thêm 1 tầng (tầng mới mọc ngay dưới mái).

Trục: phố chính chạy dọc X (mặt đường y -4..4). Dãy nhà bắc: mặt tiền y = 9, quay về -Y. Dãy nam: mặt tiền y = -9, quay về +Y.
Tầng trệt cao H_TRET, mỗi tầng trên cao FH. Tháp thị trưởng x -8..8; nhà Kay sát vách phía đông (x 8,4..15,4).
Mỗi nhà: tầng trệt (cửa + thước đo chiều cao trên khung cửa + biển "N TẦNG"), hai mảng tầng xen màu (Array), mái + biển trên nóc.
"""
import bpy, bmesh, math, random, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(HERE, "lib")
if LIB not in sys.path: sys.path.insert(0, LIB)
import dung_set_cau40 as S

MB, M, N, L = S.MB, S.M, S.N, S.L
math_node, mixc = S.math_node, S.mixc
rotx, roty, rotz = S.rotx, S.roty, S.rotz
R_ = math.radians
FONT = r"C:\Windows\Fonts\seguibl.ttf"       # Segoe UI Black: đủ dấu tiếng Việt
FONT_B = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_PHAN = r"C:\Windows\Fonts\Candaraz.ttf"   # chữ kiểu viết tay (bảng phấn, bìa các-tông); Segoe Print thiếu Ệ, Ờ, Ầ
H_TRET, FH = 3.4, 3.0
CHUA_CAY = (-17.5, 21.5)   # x cửa nhà phía bắc có cảnh cận: không trồng cây che
TROI = 0.5            # cường độ trời (ánh sáng nền xanh); thấp hơn = tương phản + bão hòa cao hơn
NHIN = ('Standard', 'High Contrast', -0.1)
BAO_HOA = 1.4
TUONG_PHAN = 4.0   # view transform, look, exposure (đo bằng do_anh_mau / do_boi_canh)
sc = bpy.context.scene
random.seed(2)

NHA = {}          # tên nhà -> dict thông tin (root, mảng tầng, mái, biển...)


def coll(name, parent=None):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or sc.collection).children.link(c)
    return c


# =====================================================================
# Vật liệu kiểu nhựa Roblox: màu đặc, vân đơn giản, nhám 0,4–0,6
# =====================================================================
def _noi(nt, b, col, amt=0.06, scale=6.0, coord='Object'):
    tc = N(nt, 'ShaderNodeTexCoord')
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 2.0
    L(nt, tc.outputs[coord], nz.inputs['Vector'])
    f = math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', nz.outputs['Fac'], 0.5), amt * 2)
    dark = tuple(max(0.0, c * (1 - amt * 3)) for c in col)
    lite = tuple(min(1.0, c * (1 + amt * 3)) for c in col)
    c_ = mixc(nt, math_node(nt, 'ADD', f, 0.5, clamp=True), dark, lite)
    L(nt, c_, b.inputs['Base Color'])
    return tc


def m_mau(nm, col, rough=0.5, coat=0.15, amt=0.05, metal=0.0):
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    _noi(nt, b, col, amt)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.25
    M[nm] = m
    return m


def m_phat(nm, col, strength=3.0):
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    b.inputs['Base Color'].default_value = col + (1,)
    b.inputs['Emission Color'].default_value = col + (1,)
    b.inputs['Emission Strength'].default_value = strength
    M[nm] = m
    return m


def m_gach(nm, col, vua=None, sc_=2.6):
    """gạch kiểu Roblox: viên to, vữa sáng, gợn nhẹ"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = N(nt, 'ShaderNodeTexCoord')
    br = N(nt, 'ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = sc_
    br.inputs['Mortar Size'].default_value = 0.03
    br.inputs['Color1'].default_value = col + (1,)
    br.inputs['Color2'].default_value = tuple(c * 0.8 for c in col) + (1,)
    lum = 0.2126 * col[0] + 0.7152 * col[1] + 0.0722 * col[2]
    if vua is None:                                     # vữa sáng trên gạch đậm, vữa đậm trên gạch sáng
        vua = (0.86, 0.84, 0.8) if lum < 0.4 else tuple(c * 0.5 for c in col)
    br.inputs['Mortar'].default_value = vua + (1,)
    br.offset = 0.5; br.squash = 1.0
    L(nt, tc.outputs['UV'], br.inputs['Vector'])
    L(nt, br.outputs['Color'], b.inputs['Base Color'])
    bp = S.bump(nt, math_node(nt, 'SUBTRACT', 1.0, br.outputs['Fac']), 0.25, 0.01)
    L(nt, bp, b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.62
    M[nm] = m
    return m


def m_van(nm, col, buoc=0.2):
    """ván gỗ sơn chạy ngang (siding): rãnh theo trục Z của vật"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = _noi(nt, b, col, 0.04)
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    fr = math_node(nt, 'FRACT', math_node(nt, 'DIVIDE', sep.outputs['Z'], buoc))
    ran = math_node(nt, 'GREATER_THAN', fr, 0.86)
    c_ = mixc(nt, ran, b.inputs['Base Color'].links[0].from_socket, tuple(c * 0.55 for c in col))
    L(nt, c_, b.inputs['Base Color'])
    bp = S.bump(nt, math_node(nt, 'SUBTRACT', 1.0, ran), 0.35, 0.01)
    L(nt, bp, b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.55
    b.inputs['Coat Weight'].default_value = 0.1
    M[nm] = m
    return m


def m_kinh(nm="T2_Kinh", col=(0.16, 0.3, 0.45)):
    """kính cửa sổ ban ngày: xanh trời bóng, phản chiếu trời"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    g = math_node(nt, 'FRACT', math_node(nt, 'MULTIPLY', math_node(nt, 'ADD', sep.outputs['X'], sep.outputs['Z']), 0.9))
    sheen = math_node(nt, 'LESS_THAN', g, 0.22)                     # vệt sáng chéo trên kính kiểu game
    c_ = mixc(nt, math_node(nt, 'MULTIPLY', sheen, 0.55), col, (0.75, 0.88, 1.0))
    L(nt, c_, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.06
    b.inputs['Coat Weight'].default_value = 0.6; b.inputs['Coat Roughness'].default_value = 0.02
    b.inputs['Specular IOR Level'].default_value = 0.7
    M[nm] = m
    return m


def m_xa(nm, col, cot=4.0):
    """tháp xa: một khối, cửa sổ vẽ bằng shader (lưới theo tầng FH)"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    z = math_node(nt, 'FRACT', math_node(nt, 'DIVIDE', sep.outputs['Z'], FH))
    u = math_node(nt, 'FRACT', math_node(nt, 'DIVIDE', math_node(nt, 'ADD', sep.outputs['X'], sep.outputs['Y']), 2.4))
    wz = math_node(nt, 'MULTIPLY', math_node(nt, 'GREATER_THAN', z, 0.3), math_node(nt, 'LESS_THAN', z, 0.8))
    wu = math_node(nt, 'MULTIPLY', math_node(nt, 'GREATER_THAN', u, 0.2), math_node(nt, 'LESS_THAN', u, 0.8))
    win = math_node(nt, 'MULTIPLY', wz, wu)
    band = math_node(nt, 'LESS_THAN', z, 0.06)
    c0 = mixc(nt, band, col, tuple(min(1, c * 1.25 + 0.08) for c in col))
    c_ = mixc(nt, win, c0, (0.2, 0.34, 0.5))
    L(nt, c_, b.inputs['Base Color'])
    L(nt, mixc(nt, win, (0.55, 0.55, 0.55), (0.08, 0.08, 0.08)), b.inputs['Roughness'])
    M[nm] = m
    return m


def m_nen_xa(nm="T2_NenXa"):
    """đất xa: cỏ + lưới đường phố (nhìn từ trên tháp xuống vẫn ra thị trấn)"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    def luoi(ax, buoc, rong):
        f = math_node(nt, 'FRACT', math_node(nt, 'DIVIDE', ax, buoc))
        return math_node(nt, 'LESS_THAN', f, rong / buoc)
    road = math_node(nt, 'MAXIMUM', luoi(sep.outputs['X'], 46.0, 9.0), luoi(sep.outputs['Y'], 38.0, 9.0))
    nz = N(nt, 'ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.02
    L(nt, tc.outputs['Object'], nz.inputs['Vector'])
    co = mixc(nt, nz.outputs['Fac'], (0.1, 0.22, 0.06), (0.17, 0.3, 0.1))
    c_ = mixc(nt, road, co, (0.28, 0.28, 0.29))
    L(nt, c_, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    M[nm] = m
    return m


def m_thuoc(nm="T2_Thuoc"):
    """thước đo chiều cao dán khung cửa: nền trắng, vạch 5 phân ngắn, 10 phân dài (theo Z/X của vật)"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    f5 = math_node(nt, 'FRACT', math_node(nt, 'MULTIPLY', sep.outputs['Z'], 20.0))
    f10 = math_node(nt, 'FRACT', math_node(nt, 'MULTIPLY', sep.outputs['Z'], 10.0))
    vach5 = math_node(nt, 'MULTIPLY', math_node(nt, 'LESS_THAN', f5, 0.12),
                      math_node(nt, 'LESS_THAN', sep.outputs['X'], -0.005))      # vạch ngắn: nửa trái
    vach10 = math_node(nt, 'LESS_THAN', f10, 0.07)                            # vạch dài: cả bề ngang
    v = math_node(nt, 'MAXIMUM', vach5, vach10)
    c_ = mixc(nt, v, (0.92, 0.9, 0.82), (0.02, 0.02, 0.02))
    L(nt, c_, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.4
    M[nm] = m
    return m


def m_troi():
    """trời xanh kiểu game: thiên đỉnh xanh đậm, chân trời nhạt; chiếu sáng nền xanh cho bóng không đen"""
    w = bpy.data.worlds.get("T2_Troi") or bpy.data.worlds.new("T2_Troi")
    sc.world = w
    nt = w.node_tree
    for n_ in list(nt.nodes):
        if n_.type not in ('BACKGROUND', 'OUTPUT_WORLD'): nt.nodes.remove(n_)
    bg = next(n_ for n_ in nt.nodes if n_.type == 'BACKGROUND')
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Generated'], sep.inputs[0])
    z = math_node(nt, 'POWER', math_node(nt, 'MAXIMUM', sep.outputs['Z'], 0.0), 0.6)
    c_ = mixc(nt, z, (0.62, 0.78, 0.97), (0.12, 0.33, 0.85))
    lo = math_node(nt, 'LESS_THAN', sep.outputs['Z'], 0.0)
    c2 = mixc(nt, lo, c_, (0.5, 0.6, 0.7))
    L(nt, c2, bg.inputs['Color'])
    bg.inputs['Strength'].default_value = TROI
    return w


def vat_lieu():
    """bảng màu tập 2: tường cam/kem/bạc hà/hồng san hô... trên trời xanh; điểm nhấn xanh ngọc (ấm trà)"""
    for nm, col in (("T2_Gach_Cam", (0.62, 0.22, 0.08)), ("T2_Gach_Do", (0.45, 0.1, 0.06)), ("T2_Gach_Kem", (0.8, 0.58, 0.34)),
                    ("T2_Gach_Xam", (0.45, 0.45, 0.47))):
        m_gach(nm, col)
    for nm, col in (("T2_Van_BacHa", (0.32, 0.62, 0.5)), ("T2_Van_Vang", (0.86, 0.66, 0.16)), ("T2_Van_Hong", (0.82, 0.36, 0.3)),
                    ("T2_Van_Lam", (0.3, 0.5, 0.72)), ("T2_Van_Tim", (0.46, 0.36, 0.66)), ("T2_Van_Trang", (0.84, 0.8, 0.7)),
                    ("T2_Van_Cu", (0.36, 0.64, 0.52)), ("T2_Van_Cam", (0.88, 0.45, 0.14))):
        m_van(nm, col)
    for nm, col in (("T2_Son_Kem", (0.88, 0.74, 0.46)), ("T2_Son_Trang", (0.88, 0.88, 0.85)), ("T2_Son_XanhNgoc", (0.06, 0.48, 0.44)),
                    ("T2_Son_Hong", (0.85, 0.5, 0.45)), ("T2_Son_Vang", (0.9, 0.74, 0.3))):
        m_mau(nm, col, 0.55, 0.05, 0.04)
    m_mau("T2_Vien_Trang", (0.9, 0.9, 0.87), 0.4, 0.2, 0.02)
    m_mau("T2_Vien_Nau", (0.25, 0.14, 0.07), 0.5, 0.1)
    m_mau("T2_Vien_Den", (0.03, 0.03, 0.035), 0.35, 0.3, 0.02)
    m_mau("T2_Vang_Kim", (0.85, 0.6, 0.16), 0.3, 0.2, 0.03, metal=1.0)
    m_mau("T2_Mai_Xam", (0.16, 0.17, 0.2), 0.6, 0.05)
    m_mau("T2_Mai_Do", (0.5, 0.12, 0.08), 0.55, 0.05)
    m_mau("T2_BeTong", (0.46, 0.44, 0.42), 0.75, 0.0, 0.08)
    m_mau("T2_Duong", (0.07, 0.07, 0.08), 0.75, 0.0, 0.1)
    m_mau("T2_Son_VachTrang", (0.9, 0.9, 0.88), 0.5, 0.0)
    m_mau("T2_Son_VachVang", (0.9, 0.7, 0.08), 0.5, 0.0)
    m_gach("T2_Via", (0.56, 0.36, 0.24), (0.36, 0.3, 0.26), sc_=1.3)
    m_mau("T2_Co", (0.1, 0.42, 0.04), 0.85, 0.0, 0.12)
    m_mau("T2_La1", (0.1, 0.42, 0.06), 0.6, 0.05, 0.1)
    m_mau("T2_La2", (0.2, 0.52, 0.08), 0.6, 0.05, 0.1)
    m_mau("T2_ThanCay", (0.25, 0.14, 0.06), 0.7, 0.0)
    m_mau("T2_SatDen", (0.04, 0.045, 0.05), 0.35, 0.2, 0.02, metal=0.6)
    m_mau("T2_Kim", (0.7, 0.7, 0.72), 0.25, 0.0, 0.02, metal=1.0)
    m_mau("T2_DoTuoi", (0.75, 0.05, 0.04), 0.4, 0.3)
    m_mau("T2_XanhLaCay", (0.05, 0.35, 0.12), 0.45, 0.2)
    m_mau("T2_Go", (0.42, 0.24, 0.1), 0.6, 0.05, 0.08)
    m_mau("T2_Go_Sam", (0.22, 0.12, 0.05), 0.55, 0.05, 0.08)
    m_mau("T2_Cua_XanhNgoc", (0.04, 0.42, 0.4), 0.45, 0.3)
    m_mau("T2_Cua_Do", (0.55, 0.08, 0.06), 0.45, 0.3)
    m_mau("T2_Cua_Vang", (0.85, 0.62, 0.12), 0.45, 0.3)
    m_mau("T2_Cua_Lam", (0.1, 0.25, 0.55), 0.45, 0.3)
    m_mau("T2_May", (0.96, 0.97, 1.0), 0.9, 0.0, 0.02)
    m_mau("T2_Chu_Trang", (0.95, 0.95, 0.93), 0.4, 0.1, 0.0)
    m_mau("T2_Chu_Den", (0.02, 0.02, 0.025), 0.4, 0.1, 0.0)
    m_mau("T2_Chu_Do", (0.8, 0.03, 0.02), 0.4, 0.1, 0.0)
    m_mau("T2_Bang_Den", (0.04, 0.06, 0.05), 0.7, 0.0)
    m_mau("T2_Bang_Kem", (0.92, 0.88, 0.75), 0.5, 0.1, 0.02)
    m_mau("T2_Bang_Xanh", (0.03, 0.2, 0.4), 0.45, 0.2)
    m_mau("T2_Bang_Do", (0.6, 0.04, 0.03), 0.45, 0.2)
    m_mau("T2_Bang_Vang", (0.95, 0.75, 0.1), 0.45, 0.2)
    m_mau("T2_Hoa_Do", (0.8, 0.08, 0.1), 0.5, 0.1)
    m_mau("T2_Hoa_Vang", (0.95, 0.75, 0.1), 0.5, 0.1)
    m_mau("T2_Hoa_Tim", (0.55, 0.2, 0.7), 0.5, 0.1)
    m_mau("T2_Dat", (0.25, 0.15, 0.08), 0.85, 0.0, 0.1)
    m_mau("T2_CatTong", (0.6, 0.45, 0.26), 0.8, 0.0, 0.08)
    m_mau("T2_Ga_Trang", (0.92, 0.9, 0.85), 0.6, 0.05)
    m_mau("T2_Ga_Mao", (0.85, 0.06, 0.05), 0.5, 0.1)
    m_mau("T2_Ga_Mo", (0.95, 0.62, 0.08), 0.5, 0.1)
    m_mau("T2_MangNhen", (0.9, 0.9, 0.9), 0.9, 0.0, 0.0)
    m_kinh()
    m_thuoc()
    m_nen_xa()
    m_phat("T2_Den_Am", (1.0, 0.82, 0.5), 2.0)
    for nm, col in (("T2_Xa_Kem", (0.78, 0.7, 0.55)), ("T2_Xa_Cam", (0.7, 0.36, 0.16)), ("T2_Xa_Lam", (0.42, 0.55, 0.7)),
                    ("T2_Xa_BacHa", (0.42, 0.64, 0.55)), ("T2_Xa_Hong", (0.8, 0.5, 0.45)), ("T2_Xa_Xam", (0.6, 0.6, 0.62))):
        m_xa(nm, col)


# =====================================================================
# Chữ trên bối cảnh
# =====================================================================
def chu(name, body, size, loc, rot, mat="T2_Chu_Trang", coll_=None, font=FONT, extrude=0.01, align='CENTER', parent=None):
    ob = S.text_obj(name, body, font, size, loc, rot, M[mat], extrude=extrude, align=align, coll_=coll_ or sc.collection)
    if parent is not None:
        ob.parent = parent
    return ob


def bien(name, body, w, h, loc, rot_z, nen="T2_Bang_Xanh", mau_chu="T2_Chu_Trang", coll_=None, size=None, vien="T2_Vien_Trang",
         font=FONT, day=0.06, parent=None, tilt=0.0):
    """biển chữ: tấm bảng + viền + chữ nổi (mặt chữ quay theo rot_z, hướng -Y khi rot_z = 0)"""
    g = MB(name)
    g.box((0, 0, 0), (w, day, h), M[nen])
    t = 0.05
    for (cx, cz, sx, sz) in ((0, h / 2, w + t, t), (0, -h / 2, w + t, t), (w / 2, 0, t, h), (-w / 2, 0, t, h)):
        g.box((cx, -0.01, cz), (sx, day + 0.03, sz), M[vien])
    ob = g.done(coll_ or sc.collection, bevel=0.01)
    ob.location = loc; ob.rotation_euler = (R_(tilt), 0, rot_z)
    if parent is not None: ob.parent = parent
    tx = chu(name + "_Chu", body, size or h * 0.5, (0, -day / 2 - 0.012, 0), (R_(90), 0, 0), mau_chu, coll_, font=font, extrude=0.008)
    tx.parent = ob
    tx.data.align_y = 'CENTER'
    return ob, tx


# =====================================================================
# Đồ phố (3 lớp: nền - vật chính - chi tiết)
# =====================================================================
def cay(c, x, y, s=1.0, z=0.0):
    g = MB(f"Cay_{x:.0f}_{y:.0f}")
    g.box((0, 0, 1.0 * s), (0.32 * s, 0.32 * s, 2.0 * s), M["T2_ThanCay"])
    for (dx, dy, dz, k, ml) in ((0, 0, 2.6, 1.7, "T2_La1"), (0.5, 0.3, 2.2, 1.2, "T2_La2"), (-0.5, -0.2, 2.3, 1.25, "T2_La2"),
                                (0.1, -0.45, 3.2, 1.1, "T2_La2"), (-0.2, 0.4, 3.3, 1.0, "T2_La1")):
        g.box((dx * s, dy * s, dz * s), (k * s, k * s, k * 0.85 * s), M[ml], rotz(R_(random.uniform(-20, 20))))
    ob = g.done(c, bevel=0.08); ob.location = (x, y, z)
    ob.modifiers["Bevel"].segments = 2
    return ob


def den_duong(c, x, y, huong=1):
    g = MB(f"DenDuong_{x:.0f}_{y:.0f}")
    g.cyl((0, 0, 0), (0, 0, 4.6), 0.07, M["T2_SatDen"], segs=12)
    g.box((0, 0, 0.15), (0.32, 0.32, 0.3), M["T2_SatDen"])
    g.cyl((0, 0, 4.5), (0, -0.9 * huong, 4.75), 0.05, M["T2_SatDen"], segs=10)
    g.box((0, -0.95 * huong, 4.68), (0.36, 0.5, 0.16), M["T2_SatDen"])
    g.box((0, -0.95 * huong, 4.58), (0.3, 0.42, 0.05), M["T2_Den_Am"])
    ob = g.done(c, bevel=0.01); ob.location = (x, y, 0.15)
    return ob


def ghe(c, x, y, rz=0.0):
    g = MB(f"Ghe_{x:.0f}_{y:.0f}")
    for sx in (-0.7, 0.7):
        g.box((sx, 0, 0.22), (0.08, 0.5, 0.44), M["T2_SatDen"])
    for k in range(3):
        g.box((0, -0.18 + k * 0.17, 0.46), (1.7, 0.13, 0.05), M["T2_Go"])
    for k in range(2):
        g.box((0, 0.27, 0.62 + k * 0.17), (1.7, 0.05, 0.13), M["T2_Go"])
    ob = g.done(c, bevel=0.012); ob.location = (x, y, 0.15); ob.rotation_euler = (0, 0, rz)
    return ob


def tru_cuu_hoa(c, x, y):
    g = MB(f"TruNuoc_{x:.0f}_{y:.0f}")
    g.cyl((0, 0, 0), (0, 0, 0.6), 0.13, M["T2_DoTuoi"], segs=14)
    g.lathe([(0.0, 0.6), (0.15, 0.6), (0.12, 0.7), (0.0, 0.74)], (0, 0, 0), M["T2_DoTuoi"], segs=14)
    for a in (0, 180):
        g.cyl((0, 0, 0.42), (0.22 * math.cos(R_(a)), 0.22 * math.sin(R_(a)), 0.42), 0.06, M["T2_DoTuoi"], segs=10)
    ob = g.done(c); ob.location = (x, y, 0.15)
    return ob


def thung_rac(c, x, y):
    g = MB(f"ThungRac_{x:.0f}_{y:.0f}")
    g.box((0, 0, 0.45), (0.55, 0.55, 0.9), M["T2_XanhLaCay"])
    g.box((0, 0, 0.93), (0.62, 0.62, 0.08), M["T2_XanhLaCay"])
    ob = g.done(c, bevel=0.03); ob.location = (x, y, 0.15)
    return ob


def xe(c, x, y, rz, mau):
    """xe hơi khối kiểu Roblox"""
    g = MB(f"Xe_{x:.0f}_{y:.0f}")
    g.box((0, 0, 0.62), (4.0, 1.8, 0.7), M[mau])
    g.box((-0.2, 0, 1.25), (2.2, 1.62, 0.62), M[mau])
    g.box((0.87, 0, 1.25), (0.05, 1.5, 0.5), M["T2_Kinh"])
    g.box((-1.29, 0, 1.25), (0.05, 1.5, 0.5), M["T2_Kinh"])
    for sy in (-1, 1):
        g.box((-0.2, sy * 0.82, 1.25), (2.0, 0.03, 0.45), M["T2_Kinh"])
        for sx in (-1.3, 1.3):
            g.cyl((sx, sy * 0.86, 0.36), (sx, sy * 0.98, 0.36), 0.36, M["T2_Chu_Den"], segs=16)
            g.cyl((sx, sy * 0.97, 0.36), (sx, sy * 1.0, 0.36), 0.18, M["T2_Kim"], segs=12)
    for sy in (-0.6, 0.6):
        g.box((2.0, sy, 0.72), (0.05, 0.36, 0.18), M["T2_Den_Am"])
    g.box((2.02, 0, 0.45), (0.1, 1.8, 0.16), M["T2_Kim"])
    ob = g.done(c, bevel=0.05); ob.location = (x, y, 0.0); ob.rotation_euler = (0, 0, rz)
    return ob


def bon_hoa(c, x, y, rz=0.0, w=1.0, hoa="T2_Hoa_Do"):
    g = MB(f"BonHoa_{x:.1f}_{y:.1f}")
    g.box((0, 0, 0.2), (w, 0.4, 0.4), M["T2_Go_Sam"])
    g.box((0, 0, 0.4), (w - 0.06, 0.34, 0.04), M["T2_Dat"])
    for k in range(int(w / 0.22)):
        xx = -w / 2 + 0.12 + k * 0.22
        g.box((xx, random.uniform(-0.08, 0.08), 0.52), (0.18, 0.18, 0.18), M["T2_La2"])
        g.box((xx + 0.04, random.uniform(-0.08, 0.08), 0.64), (0.1, 0.1, 0.1), M[hoa])
    ob = g.done(c, bevel=0.015); ob.location = (x, y, 0.15); ob.rotation_euler = (0, 0, rz)
    return ob


def may(c, x, y, z, s=1.0, seed=0):
    """cụm mây trắng khối tròn kiểu Roblox"""
    rnd = random.Random(seed)
    me_name = f"May_{seed}"
    bm = bmesh.new()
    for k in range(rnd.randint(5, 9)):
        r = rnd.uniform(0.5, 1.0) * s
        ce = Vector((rnd.uniform(-1.6, 1.6) * s, rnd.uniform(-0.8, 0.8) * s, rnd.uniform(-0.2, 0.5) * s * (1 - abs(k - 3) / 6)))
        res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
        bmesh.ops.translate(bm, verts=res['verts'], vec=ce)
    me = bpy.data.meshes.new(me_name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(M["T2_May"])
    ob = bpy.data.objects.new(me_name, me); c.objects.link(ob)
    ob.location = (x, y, z); ob.scale = (1, 1, 0.65)
    ob.visible_shadow = False
    return ob


def ga(c, name, loc, rz=0.0):
    """con gà khối trên nóc nhà Kay"""
    g = MB(name)
    g.box((0, 0, 0.22), (0.26, 0.38, 0.24), M["T2_Ga_Trang"])
    g.box((0, -0.2, 0.4), (0.18, 0.16, 0.2), M["T2_Ga_Trang"])
    g.box((0, -0.2, 0.53), (0.05, 0.12, 0.08), M["T2_Ga_Mao"])
    g.box((0, -0.3, 0.4), (0.06, 0.07, 0.04), M["T2_Ga_Mo"])
    g.box((0, -0.27, 0.35), (0.04, 0.03, 0.06), M["T2_Ga_Mao"])
    g.box((0, 0.22, 0.3), (0.2, 0.1, 0.2), M["T2_Ga_Trang"], rotx(R_(-30)))
    for sx in (-0.06, 0.06):
        g.box((sx, 0, 0.06), (0.025, 0.025, 0.12), M["T2_Ga_Mo"])
    for sx in (-0.091, 0.091):
        g.box((sx, -0.24, 0.43), (0.005, 0.03, 0.03), M["T2_Chu_Den"])
    ob = g.done(c, bevel=0.01); ob.location = loc; ob.rotation_euler = (0, 0, rz)
    return ob


# =====================================================================
# Nhà tháp
# =====================================================================
KIEU = {   # tường tầng trên (2 màu xen kẽ), tường trệt, viền, cửa
    "cam": ("T2_Gach_Cam", "T2_Son_Kem", "T2_Gach_Do", "T2_Vien_Trang", "T2_Cua_XanhNgoc"),
    "kem": ("T2_Son_Kem", "T2_Gach_Cam", "T2_Gach_Kem", "T2_Vien_Trang", "T2_Cua_Do"),
    "bacha": ("T2_Van_BacHa", "T2_Van_Trang", "T2_Gach_Xam", "T2_Vien_Trang", "T2_Cua_Vang"),
    "vang": ("T2_Van_Vang", "T2_Son_Trang", "T2_Gach_Do", "T2_Vien_Nau", "T2_Cua_Lam"),
    "hong": ("T2_Van_Hong", "T2_Son_Kem", "T2_Gach_Kem", "T2_Vien_Trang", "T2_Cua_XanhNgoc"),
    "lam": ("T2_Van_Lam", "T2_Son_Trang", "T2_Gach_Xam", "T2_Vien_Trang", "T2_Cua_Vang"),
    "tim": ("T2_Van_Tim", "T2_Son_Kem", "T2_Gach_Kem", "T2_Vien_Trang", "T2_Cua_Do"),
    "thitruong": ("T2_Son_Trang", "T2_Son_Kem", "T2_Gach_Kem", "T2_Vang_Kim", "T2_Cua_Do"),
    "kay": ("T2_Van_Cu", "T2_Van_Cu", "T2_Van_Cu", "T2_Vien_Trang", "T2_Cua_XanhNgoc"),
}


def _cua_so(g, x, y_mat, z, w, h, vien, ra=-1, sill=True, rz=None):
    """cửa sổ trên mặt tường song song mặt XZ (ra = -1: mặt tường hướng -Y). Kính lùi vào, khung + bậu nhô ra"""
    t = 0.09
    g.box((x, y_mat - ra * 0.04, z), (w, 0.04, h), M["T2_Kinh"])
    for (cx, cz, sx, sz) in ((x, z + h / 2, w + 2 * t, t), (x, z - h / 2, w + 2 * t, t), (x - w / 2 - t / 2, z, t, h), (x + w / 2 + t / 2, z, t, h)):
        g.box((cx, y_mat + ra * 0.04, cz), (sx, 0.12, sz), M[vien])
    g.box((x, y_mat + ra * 0.04, z), (0.06, 0.1, h), M[vien])                      # song chia đôi
    if sill:
        g.box((x, y_mat + ra * 0.1, z - h / 2 - 0.07), (w + 0.3, 0.22, 0.08), M[vien])


def _cua_so_ben(g, x_mat, y, z, w, h, vien, ra=1):
    t = 0.09
    g.box((x_mat - ra * 0.04, y, z), (0.04, w, h), M["T2_Kinh"])
    for (cy, cz, sy, sz) in ((y, z + h / 2, w + 2 * t, t), (y, z - h / 2, w + 2 * t, t), (y - w / 2 - t / 2, z, t, h), (y + w / 2 + t / 2, z, t, h)):
        g.box((x_mat + ra * 0.04, cy, cz), (0.12, sy, sz), M[vien])
    g.box((x_mat + ra * 0.1, y, z - h / 2 - 0.07), (0.22, w + 0.3, 0.08), M[vien])


def _module_tang(name, w, d, tuong, vien, seed, ban_cong=False, may_lanh=True, cs_ben=True, ds_cs_dong=None):
    """một tầng (gốc = sàn tầng, tâm XY = tâm nhà, mặt tiền ở y = -d/2)"""
    rnd = random.Random(seed)
    g = MB(name)
    g.box((0, 0, FH / 2), (w, d, FH), M[tuong])
    g.box((0, 0, 0.09), (w + 0.16, d + 0.16, 0.18), M[vien])                     # gờ sàn
    n = max(1, int((w - 0.6) / 2.3))
    xs = [(-w / 2 + 0.3) + (k + 0.5) * (w - 0.6) / n for k in range(n)]
    for k, x in enumerate(xs):
        _cua_so(g, x, -d / 2, FH * 0.55, 1.15, 1.45, vien, ra=-1)
        _cua_so(g, -x, d / 2, FH * 0.55, 1.15, 1.45, vien, ra=1)                  # mặt sau
    if ban_cong:
        g.box((0, -d / 2 - 0.45, 0.22), (w * 0.6, 0.9, 0.12), M[vien])
        for k in range(9):
            g.box((-w * 0.3 + k * w * 0.6 / 8, -d / 2 - 0.86, 0.6), (0.05, 0.05, 0.75), M["T2_SatDen"])
        g.box((0, -d / 2 - 0.86, 0.98), (w * 0.6, 0.07, 0.07), M["T2_SatDen"])
    if may_lanh and rnd.random() < 0.7:
        xx = rnd.choice(xs) + 0.95 * rnd.choice((-1, 1))
        if abs(xx) < w / 2 - 0.4:
            g.box((xx, -d / 2 - 0.22, FH * 0.22), (0.62, 0.36, 0.42), M["T2_Son_Trang"])
            g.cyl((xx, -d / 2 - 0.41, FH * 0.22), (xx, -d / 2 - 0.43, FH * 0.22), 0.14, M["T2_Vien_Den"], segs=12)
    if cs_ben:
        m = max(1, int((d - 0.6) / 2.6))
        ys = ds_cs_dong or [(-d / 2 + 0.3) + (k + 0.5) * (d - 0.6) / m for k in range(m)]
        for y in ys:
            _cua_so_ben(g, w / 2, y, FH * 0.55, 1.0, 1.4, vien, ra=1)
            _cua_so_ben(g, -w / 2, y, FH * 0.55, 1.0, 1.4, vien, ra=-1)
    return g


def _mang(ob, count, buoc):
    """Array dọc Z; count 0 thì ẩn"""
    a = ob.modifiers.get("Mang") or ob.modifiers.new("Mang", 'ARRAY')
    a.use_relative_offset = False; a.use_constant_offset = True
    a.constant_offset_displace = (0, 0, buoc)
    a.count = max(1, count)
    ob.hide_render = ob.hide_viewport = count < 1


def _do_noc(g, w, d):
    tx, ty = -w * 0.22, d * 0.15
    g.cyl((tx, ty, 1.3), (tx, ty, 2.5), 0.75, M["T2_Kim"], segs=20)
    for sx in (-0.5, 0.5):
        for sy in (-0.5, 0.5):
            g.box((tx + sx, ty + sy, 0.8), (0.08, 0.08, 1.0), M["T2_SatDen"])
    g.box((w * 0.25, d * 0.2, 0.65), (1.0, 0.7, 0.7), M["T2_Son_Trang"])          # cục nóng điều hòa
    g.cyl((w * 0.25, d * 0.2 - 0.36, 0.65), (w * 0.25, d * 0.2 - 0.37, 0.65), 0.26, M["T2_Vien_Den"], segs=14)


def _mai_doc(g, w, d, t_tren, vien):
    hm = 1.6
    bm_ = g.bm
    idx = g.mi(M["T2_Mai_Do"])
    v = [bm_.verts.new(p) for p in ((-w / 2 - 0.4, -d / 2 - 0.4, 0), (w / 2 + 0.4, -d / 2 - 0.4, 0), (w / 2 + 0.4, 0, hm), (-w / 2 - 0.4, 0, hm),
                                    (-w / 2 - 0.4, d / 2 + 0.4, 0), (w / 2 + 0.4, d / 2 + 0.4, 0))]
    for f in ((v[0], v[1], v[2], v[3]), (v[3], v[2], v[5], v[4])):
        ff = bm_.faces.new(f); ff.material_index = idx
    g.box((0, 0, 0.1), (w, d, 0.2), M[vien])
    for sx in (-1, 1):
        tri = [bm_.verts.new(p) for p in ((sx * w / 2, -d / 2, 0), (sx * w / 2, d / 2, 0), (sx * w / 2, 0, hm - 0.1))]
        ff = bm_.faces.new(tri); ff.material_index = g.mi(M[t_tren])
    g.box((w * 0.25, d * 0.15, hm), (0.5, 0.5, 1.2), M["T2_Gach_Do"])            # ống khói


def nha_thap(name, x, n, w=8.0, d=7.0, kieu="cam", bac=True, mai="phang", coll_=None, seed=0, cs_dong=None,
             bien_noc=True, thuoc=True, ban_cong=False, quay=0.0, y_mat=9.0, do_noc=True):
    """nhà n tầng (trệt + n-1 tầng trên). bac = dãy bắc (mặt tiền -Y); dãy nam xoay 180°"""
    c = coll_ or coll("T2_Pho")
    t_tren, t_tren2, t_tret, vien, cua = KIEU[kieu]
    root = bpy.data.objects.new(name, None); c.objects.link(root)
    yc = (y_mat + d / 2) if bac else -(y_mat + d / 2)
    root.location = (x, yc, 0.0)
    root.rotation_euler = (0, 0, 0 if bac else R_(180))
    info = dict(root=root, n=n, w=w, d=d, kieu=kieu)
    # ---- tầng trệt: tường hai bên cửa + cửa + thước + biển số tầng + cửa sổ có bồn hoa
    g = MB(f"{name}_Tret")
    dw, dh = 1.3, 2.45
    g.box((-(w + dw) / 4 - 0.0, 0, H_TRET / 2), ((w - dw) / 2, d, H_TRET), M[t_tret])
    g.box(((w + dw) / 4, 0, H_TRET / 2), ((w - dw) / 2, d, H_TRET), M[t_tret])
    g.box((0, 0.1, (dh + H_TRET) / 2), (dw, d - 0.2, H_TRET - dh), M[t_tret])
    g.box((0, 0.05, dh / 2), (dw, d - 0.1, dh), M[t_tret])                          # khối sau cửa (cửa lùi 0,1)
    g.box((0, -d / 2 + 0.06, dh / 2), (dw - 0.04, 0.06, dh - 0.02), M[cua])         # cánh cửa
    for k in range(2):
        g.box((0, -d / 2 + 0.025, 0.75 + k * 1.0), (dw - 0.36, 0.02, 0.7), M[cua])   # pa-nô cửa
    g.cyl((0.45, -d / 2 + 0.02, 1.1), (0.45, -d / 2 - 0.06, 1.1), 0.045, M["T2_Vang_Kim"], segs=10)
    # khung cửa trắng (bản rộng để dán thước bên phải)
    for (cx, cz, sx, sz) in ((-dw / 2 - 0.09, dh / 2, 0.18, dh + 0.1), (dw / 2 + 0.11, dh / 2, 0.22, dh + 0.1), (0, dh + 0.1, dw + 0.44, 0.2)):
        g.box((cx, -d / 2 - 0.05, cz), (sx, 0.14, sz), M[vien])
    g.box((0, -d / 2 - 0.55, 0.08), (dw + 1.0, 1.1, 0.16), M["T2_BeTong"])             # bậc thềm
    g.box((0, -d / 2 - 0.3, 0.2), (dw + 0.6, 0.6, 0.12), M["T2_BeTong"])
    for sx in (-1, 1):
        xw = sx * (w / 2 - 0.95)
        if w > 4.5:
            _cua_so(g, xw, -d / 2, 1.65, 0.9, 1.25, vien, ra=-1)
            g.box((xw, -d / 2 - 0.25, 0.82), (1.1, 0.4, 0.34), M["T2_Go_Sam"])          # bồn hoa dưới cửa sổ
            for k in range(4):
                g.box((xw - 0.38 + k * 0.25, -d / 2 - 0.25, 1.05), (0.2, 0.2, 0.2), M["T2_La2"])
                g.box((xw - 0.34 + k * 0.25, -d / 2 - 0.27, 1.18), (0.1, 0.1, 0.1), M["T2_Hoa_Do" if k % 2 else "T2_Hoa_Vang"])
    # đèn tường bên phải cửa
    g.box((1.44, -d / 2 - 0.08, 2.15), (0.16, 0.16, 0.26), M["T2_SatDen"])
    g.box((1.44, -d / 2 - 0.17, 2.15), (0.12, 0.02, 0.2), M["T2_Den_Am"])
    if cs_dong is not None or True:
        m = max(1, int((d - 0.6) / 2.6))
        for k in range(m):
            y = (-d / 2 + 0.3) + (k + 0.5) * (d - 0.6) / m
            _cua_so_ben(g, w / 2, y, 1.75, 1.0, 1.3, vien, ra=1)
            _cua_so_ben(g, -w / 2, y, 1.75, 1.0, 1.3, vien, ra=-1)
    g.box((0, 0, H_TRET - 0.12), (w + 0.24, d + 0.24, 0.24), M[vien])              # gờ đầu trệt
    tret = g.done(c, bevel=0.012); tret.parent = root
    info["tret"] = tret
    # thước đo chiều cao trên khung cửa phải + vạch đỏ (con trượt) + chữ số
    if thuoc:
        g = MB(f"{name}_Thuoc")
        g.box((0, 0, 0), (0.16, 0.012, 1.0), M["T2_Thuoc"])
        th = g.done(c); th.parent = root
        th.location = (dw / 2 + 0.11, -d / 2 - 0.125, 1.5)
        info["thuoc"] = th
        for k, so in enumerate((110, 130, 150, 170, 190)):
            z = 1.0 + (so - 100) / 100.0
            if z > 1.98: continue
            t = chu(f"{name}_ThuocSo{so}", str(so), 0.04, (dw / 2 + 0.115, -d / 2 - 0.133, z + 0.012), (R_(90), 0, 0), "T2_Chu_Den", c,
                    font=FONT_B, extrude=0.002, parent=root)
            t.data.align_x = 'LEFT'
        g = MB(f"{name}_VachDo")
        g.box((0, 0, 0), (0.24, 0.02, 0.024), M["T2_Chu_Do"])
        g.box((-0.15, 0, 0), (0.07, 0.024, 0.07), M["T2_Chu_Do"], roty(R_(45)))
        vd = g.done(c); vd.parent = root
        vd.location = (dw / 2 + 0.11, -d / 2 - 0.14, 1.55)
        info["vach"] = vd
        # bảng luật trên cửa: "-1 PHÂN · +1 TẦNG"
        b, t = bien(f"{name}_BienLuat", "KHÁCH MỚI: -1 PHÂN · +1 TẦNG", 2.8, 0.34, (0, -d / 2 - 0.16, dh + 0.43), 0,
                    nen="T2_Bang_Kem", mau_chu="T2_Chu_Do", coll_=c, size=0.15, vien="T2_Vien_Nau", parent=root)
        info["bien_luat"] = b
    # biển số tầng cạnh cửa (trái)
    b, t = bien(f"{name}_BienTang", f"{n} TẦNG", 0.9, 0.4, (-1.44, -d / 2 - 0.08, 2.0), 0,
                nen="T2_Bang_Xanh", mau_chu="T2_Chu_Trang", coll_=c, size=0.17, parent=root)
    info["bien_tang_bang"] = b
    info["bien_tang"] = t
    # ---- tầng trên: 2 mảng xen màu
    gA = _module_tang(f"{name}_TangA", w, d, t_tren, vien, seed, ban_cong=ban_cong)
    tA = gA.done(c, bevel=0.012); tA.parent = root; tA.location = (0, 0, H_TRET)
    gB = _module_tang(f"{name}_TangB", w, d, t_tren2, vien, seed + 1, ban_cong=False)
    tB = gB.done(c, bevel=0.012); tB.parent = root; tB.location = (0, 0, H_TRET + FH)
    gM = _module_tang(f"{name}_TangMoi", w, d, t_tren, vien, seed + 2)
    tM = gM.done(c, bevel=0.012); tM.parent = root; tM.hide_render = True
    info.update(tangA=tA, tangB=tB, tang_moi=tM)
    # ---- mái
    g = MB(f"{name}_Mai")
    if mai == "phang":
        g.box((0, 0, 0.15), (w + 0.3, d + 0.3, 0.3), M[vien])
        for (cx, cy, sx, sy) in ((0, -d / 2, w + 0.3, 0.2), (0, d / 2, w + 0.3, 0.2), (-w / 2, 0, 0.2, d + 0.3), (w / 2, 0, 0.2, d + 0.3)):
            g.box((cx, cy, 0.62), (sx, sy, 0.7), M[t_tren2])
        g.box((0, 0, 0.31), (w - 0.1, d - 0.1, 0.02), M["T2_BeTong"])
        if do_noc:
            _do_noc(g, w, d)
    else:   # mái dốc
        _mai_doc(g, w, d, t_tren, vien)
    mai_ob = g.done(c, bevel=0.0); mai_ob.parent = root
    info["mai"] = mai_ob
    if bien_noc:
        z0 = 0.95 if mai == "phang" else 2.0
        b, t = bien(f"{name}_BienNoc", f"{n} TẦNG", max(3.0, w * 0.55), 1.2, (0, -d / 2 + 0.2, z0 + 0.9), 0, nen="T2_Bang_Vang",
                    mau_chu="T2_Chu_Den", coll_=c, size=0.62, vien="T2_Vien_Den", parent=mai_ob, tilt=0)
        for sx in (-1, 1):
            g = MB(f"{name}_ChanBien{sx}")
            g.box((sx * max(3.0, w * 0.55) * 0.35, -d / 2 + 0.25, z0 * 0.5 + 0.15), (0.1, 0.1, z0 + 0.6), M["T2_SatDen"])
            cb = g.done(c); cb.parent = mai_ob
        info["bien_noc"] = t
    NHA[name] = info
    dat_tang(name, n)
    return info


def dat_tang(name, n, moc=1.0):
    """đặt nhà còn n tầng (số thực: phần lẻ = tầng mới đang mọc, cao theo tỉ lệ). moc: chiều cao tầng mới 0..1"""
    info = NHA[name]
    n_nguyen = int(math.floor(n + 1e-6))
    le = n - n_nguyen
    tren = max(0, n_nguyen - 1)
    _mang(info["tangA"], (tren + 1) // 2, 2 * FH)
    _mang(info["tangB"], tren // 2, 2 * FH)
    tm = info["tang_moi"]
    if le > 1e-4:
        tm.hide_render = tm.hide_viewport = False
        tm.location = (0, 0, H_TRET + tren * FH)
        tm.scale = (1, 1, le)
    else:
        tm.hide_render = tm.hide_viewport = True
    info["mai"].location = (0, 0, H_TRET + (tren + le) * FH)
    info["n_hien"] = n


def dat_so_tang(name, so):
    info = NHA[name]
    for k in ("bien_tang", "bien_noc"):
        if k in info: info[k].data.body = f"{so} TẦNG"


def z_tang(k):
    """cao độ sàn của tầng thứ k (k = 1 là tầng trệt)"""
    return 0.0 if k <= 1 else H_TRET + (k - 2) * FH


# =====================================================================
# Phố chính, quảng trường, nền xa, mây
# =====================================================================
def pho(c):
    # mặt đường + vạch
    g = MB("Pho_Duong")
    g.box((0, 0, -0.05), (260, 8, 0.1), M["T2_Duong"])
    for k in range(-64, 65):
        g.box((k * 2.0, 0, 0.005), (1.1, 0.14, 0.01), M["T2_Son_VachVang"])
    for sy in (-1, 1):
        g.box((0, sy * 3.7, 0.005), (260, 0.12, 0.01), M["T2_Son_VachTrang"])
    # vạch qua đường trước quảng trường
    for k in range(10):
        g.box((4 + 0, -3.2 + k * 0.72, 0.006), (3.0, 0.4, 0.012), M["T2_Son_VachTrang"])
    g.done(c)
    # vỉa hè + bó vỉa + sân trước
    g = MB("Pho_ViaHe")
    for sy in (-1, 1):
        g.box((0, sy * 5.5, 0.075), (260, 3.0, 0.15), M["T2_Via"])
        g.box((0, sy * 4.05, 0.08), (260, 0.16, 0.17), M["T2_BeTong"])
        g.box((0, sy * 8.0, 0.06), (260, 2.0, 0.12), M["T2_Co"])
    g.done(c)
    # nền xa
    g = MB("NenXa")
    g.box((0, 0, -0.2), (40000, 40000, 0.2), M["T2_NenXa"])
    ob = g.done(c); ob.location = (0, 0, -0.02)
    # đèn đường, cây, ghế, trụ nước, thùng rác, xe đỗ
    for k, x in enumerate(range(-117, 125, 11)):
        den_duong(c, x, 4.6, 1); den_duong(c, x + 5.5, -4.6, -1)
        if abs(x + 3.0) > 3.5 and not (8 < x + 3.0 < 16) and min(abs(x + 3.0 - h) for h in CHUA_CAY) > 3.6:
            cay(c, x + 3.0, 6.3, random.uniform(0.85, 1.1), 0.15)
        cay(c, x - 2.6, -6.3, random.uniform(0.85, 1.1), 0.15)
        if k % 3 == 0 and not (6 < x + 1.2 < 17): thung_rac(c, x + 1.2, 6.6)
        if k % 4 == 1: tru_cuu_hoa(c, x - 1.0, 4.5)
        if k % 4 == 2: ghe(c, x + 6.5, -6.2, R_(180))
    mau_xe = ["T2_Cua_Do", "T2_Cua_Vang", "T2_Son_Trang", "T2_Cua_Lam", "T2_Cua_XanhNgoc", "T2_Son_Hong"]
    for k, x in enumerate((-58, -41, -29, 27, 39, 52, 68, -75)):
        xe(c, x, -2.3 if k % 2 else 2.3, 0 if k % 2 else R_(180), mau_xe[k % len(mau_xe)])


def quang_truong(c):
    """quảng trường phía nam, đối diện tháp thị trưởng và nhà Kay: đài phun nước, đồng hồ, bảng luật thị trấn"""
    g = MB("QT_San")
    g.box((5, -16, 0.08), (34, 14, 0.16), M["T2_Via"])
    g.box((5, -16, 0.17), (34.2, 14.2, 0.02), M["T2_BeTong"])
    # đài phun nước
    g.cyl((5, -16, 0.15), (5, -16, 0.7), 3.0, M["T2_Gach_Kem"], segs=40)
    g.cyl((5, -16, 0.66), (5, -16, 0.72), 2.75, M["T2_Kinh"], segs=40)
    g.cyl((5, -16, 0.7), (5, -16, 2.0), 0.35, M["T2_Gach_Kem"], segs=20)
    g.cyl((5, -16, 2.0), (5, -16, 2.15), 1.1, M["T2_Gach_Kem"], segs=30)
    g.done(c, bevel=0.03)
    # cột đồng hồ (mặt hướng +Y về phía tháp + mặt -Y)
    g = MB("QT_DongHo")
    g.box((-6, -11.5, 2.2), (0.35, 0.35, 4.4), M["T2_SatDen"])
    g.box((-6, -11.5, 4.9), (1.5, 0.5, 1.5), M["T2_SatDen"])
    for sy in (-1, 1):
        g.cyl((-6, -11.5 + sy * 0.26, 4.9), (-6, -11.5 + sy * 0.28, 4.9), 0.62, M["T2_Bang_Kem"], segs=32)
    dh = g.done(c, bevel=0.02)
    kim = []
    for sy in (-1, 1):
        for (nm, ln, wd) in (("Gio", 0.36, 0.06), ("Phut", 0.52, 0.04)):
            gk = MB(f"QT_Kim{nm}{sy}")
            gk.box((0, 0, ln / 2), (wd, 0.02, ln), M["T2_Chu_Den"])
            k_ = gk.done(c); k_.location = (-6, -11.5 + sy * 0.3, 4.9)
            k_.rotation_euler = (0, 0, R_(180) if sy < 0 else 0)
            kim.append((nm, sy, k_))
    NHA["_dongho"] = kim
    # bảng luật thị trấn (nhìn về phía phố)
    bien("QT_BienLuat", "THỊ TRẤN THÁP\nTỚI NHÀ LẦN ĐẦU:\nKHÁCH -1 PHÂN · NHÀ +1 TẦNG", 5.2, 2.4, (14, -9.6, 2.4), R_(180),
         nen="T2_Bang_Xanh", mau_chu="T2_Chu_Trang", coll_=c, size=0.34)
    g = MB("QT_ChanBien")
    for sx in (-2.0, 2.0):
        g.box((14 + sx, -9.6, 0.65), (0.14, 0.14, 1.3), M["T2_SatDen"])
    g.done(c)
    for (x, y) in ((-8, -20), (18, -20), (-8, -12), (18, -12)):
        cay(c, x, y, 1.1, 0.16)
    for (x, y, rz) in ((0, -21.5, 0), (10, -21.5, 0), (-3, -14, R_(90)), (13, -14, R_(-90))):
        ghe(c, x, y, rz)
    for (x, y) in ((-2, -10.2), (12, -10.2)):
        bon_hoa(c, x, y, 0, 2.2, "T2_Hoa_Tim")


def dat_dong_ho(gio, phut):
    for nm, sy, k_ in NHA["_dongho"]:
        a = (gio % 12 + phut / 60.0) / 12.0 * 2 * math.pi if nm == "Gio" else phut / 60.0 * 2 * math.pi
        k_.rotation_euler = (0, a * (1 if sy > 0 else -1), R_(0) if sy > 0 else R_(180))


def thap_xa(c, n=70, seed=5):
    """rừng tháp phía sau hai dãy phố (một khối mỗi tháp, cửa sổ bằng shader) + biển nóc"""
    rnd = random.Random(seed)
    mats = ["T2_Xa_Kem", "T2_Xa_Cam", "T2_Xa_Lam", "T2_Xa_BacHa", "T2_Xa_Hong", "T2_Xa_Xam"]
    out = []
    pts = []
    for k in range(n * 4):
        if len(pts) >= n: break
        x = rnd.uniform(-260, 260); y = rnd.choice((-1, 1)) * rnd.uniform(34, 260)
        if any((x - px) ** 2 + (y - py) ** 2 < 22 ** 2 for px, py in pts): continue
        pts.append((x, y))
    for k, (x, y) in enumerate(pts):
        tang = int(rnd.choice((rnd.uniform(5, 40), rnd.uniform(20, 120), rnd.uniform(60, 200))))
        h = H_TRET + (tang - 1) * FH
        w = rnd.uniform(8, 14); d = rnd.uniform(8, 14)
        g = MB(f"ThapXa_{k}")
        g.box((0, 0, h / 2), (w, d, h), M[rnd.choice(mats)])
        g.box((0, 0, h + 0.3), (w + 0.4, d + 0.4, 0.6), M["T2_Vien_Trang"])
        ob = g.done(c); ob.location = (x, y, 0)
        out.append(ob)
        if tang > 30:
            b, t = bien(f"ThapXa_{k}_Bien", f"{tang} TẦNG", 6.0, 2.2, (x, y - d / 2 * (1 if y > 0 else -1), h + 2.0),
                        0 if y > 0 else R_(180), nen="T2_Bang_Vang", mau_chu="T2_Chu_Den", coll_=c, size=1.2, vien="T2_Vien_Den")
    return out


def may_troi(c):
    rnd = random.Random(9)
    k = 0
    while k < 70:
        x = rnd.uniform(-700, 700); y = rnd.uniform(-300, 1100); z = rnd.uniform(160, 980)
        if math.hypot(x - 10, y + 40) < 160: continue                 # chừa hành lang máy bay drone quanh tháp thị trưởng
        may(c, x, y, z, rnd.uniform(14, 34), seed=100 + k)
        k += 1
    # vài cụm mây quanh ngọn tháp thị trưởng (tầng 200–299) cho cảnh drone xuyên mây
    for k, (x, y, z, s) in enumerate(((-30, 20, 760, 16), (34, 10, 820, 18), (-12, -30, 700, 14), (18, 46, 900, 20),
                                      (-40, -10, 870, 15), (40, -20, 640, 13))):
        may(c, x, y, z, s, seed=300 + k)


def anh_sang():
    for ob in [o for o in sc.objects if o.type == 'LIGHT' and o.name.startswith("T2_")]:
        bpy.data.objects.remove(ob)
    sd = bpy.data.lights.new("T2_Nang", 'SUN'); sd.energy = 4.6; sd.angle = R_(2.0); sd.color = (1.0, 0.96, 0.9)
    so = bpy.data.objects.new("T2_Nang", sd); coll("T2_Den").objects.link(so)
    so.rotation_euler = (R_(42), 0, R_(-28))
    return so


def cai_render(res=540, mau=32):
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = res, res * 16 // 9
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    e = sc.eevee
    e.taa_render_samples = mau
    e.use_shadows = True
    try: e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'
    except Exception: pass
    for v in ('4096', '2048', '1024'):
        try: e.shadow_pool_size = v; break
        except Exception: pass
    e.use_fast_gi = True
    try: e.clamp_surface_indirect = 10.0
    except Exception: pass
    sc.view_settings.view_transform = NHIN[0]
    sc.view_settings.look = NHIN[1]
    sc.view_settings.exposure = NHIN[2]
    sc.render.image_settings.file_format = 'PNG'
    ng = bpy.data.node_groups.get("T2_HauKy") or bpy.data.node_groups.new("T2_HauKy", 'CompositorNodeTree')
    if not ng.nodes:
        ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
        rl = ng.nodes.new('CompositorNodeRLayers')
        gl = ng.nodes.new('CompositorNodeGlare')
        for t in ('BLOOM', 'Bloom'):
            try: gl.inputs['Type'].default_value = t; break
            except Exception: pass
        gl.inputs['Threshold'].default_value = 1.5
        gl.inputs['Strength'].default_value = 0.25
        out = ng.nodes.new('NodeGroupOutput')
        hs = ng.nodes.new('CompositorNodeHueSat')                       # tăng bão hòa đều (không ngả màu)
        hs.name = "BaoHoa"
        hs.inputs['Saturation'].default_value = BAO_HOA
        ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
        bc = ng.nodes.new('CompositorNodeBrightContrast')                 # tương phản đều, không ngả màu
        bc.name = "TuongPhan"
        bc.inputs['Contrast'].default_value = TUONG_PHAN
        ng.links.new(gl.outputs['Image'], hs.inputs['Image'])
        ng.links.new(hs.outputs['Image'], bc.inputs['Image'])
        ng.links.new(bc.outputs['Image'], out.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True


def _nut_hau_ky(ten):
    ng = getattr(sc, "compositing_node_group", None)
    return ng.nodes.get(ten) if ng else None


def tu_phoi_sang(muc=0.49, lan=4, res=144):
    """render nhỏ, đo độ sáng TB (Rec.709 trên ảnh ra, như do_anh_mau), chỉnh exposure cho tới khi gần mức"""
    import numpy as np, tempfile
    r = sc.render
    cu = (r.resolution_x, r.resolution_y, r.resolution_percentage, sc.eevee.taa_render_samples, r.filepath, r.image_settings.file_format)
    r.resolution_x, r.resolution_y, r.resolution_percentage = res, max(8, round(res * cu[1] / cu[0])), 100
    sc.eevee.taa_render_samples = 4
    r.image_settings.file_format = 'PNG'
    tmp = os.path.join(tempfile.gettempdir(), "t2_phoi.png")
    l = 0.0
    for _ in range(lan):
        r.filepath = tmp
        bpy.ops.render.render(write_still=True)
        im = bpy.data.images.load(tmp, check_existing=False)
        px = np.array(im.pixels[:], dtype=np.float32).reshape(-1, 4)
        bpy.data.images.remove(im)
        l = float((0.2126 * px[:, 0] + 0.7152 * px[:, 1] + 0.0722 * px[:, 2]).mean())
        mx, mn = px[:, :3].max(1), px[:, :3].min(1)
        bh = float(np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-9), 0).mean())
        hs = _nut_hau_ky("BaoHoa")
        ok_bh = hs is None or 0.43 <= bh <= 0.53
        if abs(l - muc) < 0.015 and ok_bh: break
        sc.view_settings.exposure += max(-1.5, min(1.5, 0.9 * math.log2(muc / max(l, 0.02))))
        if not ok_bh:
            v = hs.inputs['Saturation'].default_value * (0.47 / max(bh, 0.05)) ** 0.8
            hs.inputs['Saturation'].default_value = max(1.0, min(1.6, v))
    r.resolution_x, r.resolution_y, r.resolution_percentage, sc.eevee.taa_render_samples, r.filepath, r.image_settings.file_format = cu
    hs = _nut_hau_ky("BaoHoa")
    return sc.view_settings.exposure, l, (hs.inputs['Saturation'].default_value if hs else 1.0)
