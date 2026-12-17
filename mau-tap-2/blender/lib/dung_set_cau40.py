# -*- coding: utf-8 -*-
"""
Tập "Cây Cầu Bốn Mươi Cân" — Đợt 1: set chính + ánh sáng (Blender 5.3, Eevee).
Chạy:  blender -b --factory-startup -P dung_set_cau40.py
Ra:    cau40_set_v1.blend (cùng thư mục), tex/face_normal_cay.png

Toàn bộ dựng thủ tục bằng bpy (chưa dùng tài nguyên tải ngoài).
Bố cục: trục cầu dọc +Y. Bờ làng y<0, bờ mẹ y>47, mặt nước z=0, đáy sông z≈-2.6.
"""
import bpy, bmesh, math, random, os
import numpy as np
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT_BLEND = os.path.join(HERE, "cau40_set_v1.blend")
TEX = os.path.join(HERE, "tex")
os.makedirs(TEX, exist_ok=True)
FONT_SIGN = r"C:\Windows\Fonts\seguibl.ttf"   # Segoe UI Black: đủ dấu tiếng Việt
FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_CHALK = r"C:\Windows\Fonts\segoeprb.ttf" # Segoe Print Bold: có Đ Ê Â (đủ cho "ĐÊM NAY: 38 CÂN")

random.seed(40)
# Chạy trực tiếp (-P) thì dựng set mới từ đầu; import từ script khác (khung mẫu) thì dùng lại scene đang mở.
BUILD = (__name__ == "__main__")
if BUILD:
    bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# =====================================================================
# Collections
# =====================================================================
def coll(name, parent=None):
    if not BUILD and name in bpy.data.collections:
        return bpy.data.collections[name]
    c = bpy.data.collections.new(name)
    (parent or sc.collection).children.link(c)
    return c

C_NEN = coll("00_NenDuong")
C_SET = coll("01_SetChinh")
C_TT = coll("02_TrangTri")
C_DEN = coll("03_DenSang")
C_NV = coll("04_NhanVat")
C_CAM = coll("05_Camera")

def link(ob, c):
    c.objects.link(ob)
    return ob

# =====================================================================
# Node helpers
# =====================================================================
def mat_new(name):
    m = bpy.data.materials.new(name)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    return m, nt, bsdf, out

def N(nt, typ, **kw):
    n = nt.nodes.new(typ)
    for k, v in kw.items():
        if k.startswith("p_"):
            setattr(n, k[2:], v)
        else:
            n.inputs[k].default_value = v
    return n

def L(nt, a, b):
    nt.links.new(a, b)

def math_node(nt, op, a=None, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
    for i, v in enumerate((a, b)):
        if v is None: continue
        if isinstance(v, (int, float)): n.inputs[i].default_value = v
        else: L(nt, v, n.inputs[i])
    return n.outputs[0]

def mixc(nt, fac, c1, c2, blend='MIX'):
    n = nt.nodes.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = blend
    for sock, v in ((n.inputs[0], fac), (n.inputs[6], c1), (n.inputs[7], c2)):
        if isinstance(v, (int, float)): sock.default_value = v
        elif isinstance(v, tuple): sock.default_value = (*v, 1.0) if len(v) == 3 else v
        else: L(nt, v, sock)
    return n.outputs[2]

def ramp(nt, inp, stops):
    n = nt.nodes.new('ShaderNodeValToRGB')
    els = n.color_ramp.elements
    while len(els) > len(stops): els.remove(els[-1])
    while len(els) < len(stops): els.new(0.5)
    for e, (p, c) in zip(els, stops):
        e.position = p
        e.color = (*c, 1.0) if len(c) == 3 else c
    L(nt, inp, n.inputs[0])
    return n.outputs[0]

def bump(nt, height, strength=0.3, dist=0.02, normal=None):
    b = nt.nodes.new('ShaderNodeBump')
    b.inputs['Strength'].default_value = strength
    b.inputs['Distance'].default_value = dist
    L(nt, height, b.inputs['Height'])
    if normal is not None: L(nt, normal, b.inputs['Normal'])
    return b.outputs[0]

def uvsep(nt):
    uv = N(nt, 'ShaderNodeUVMap')
    s = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, uv.outputs[0], s.inputs[0])
    return uv.outputs[0], s

def comb(nt, x, y, z=0.0):
    c = N(nt, 'ShaderNodeCombineXYZ')
    for i, v in enumerate((x, y, z)):
        if isinstance(v, (int, float)): c.inputs[i].default_value = v
        else: L(nt, v, c.inputs[i])
    return c.outputs[0]

def noise_tex(nt, vec, scale, detail=4.0, rough=0.55, dist=0.0, w=None):
    n = N(nt, 'ShaderNodeTexNoise')
    n.inputs['Scale'].default_value = scale
    n.inputs['Detail'].default_value = detail
    n.inputs['Roughness'].default_value = rough
    n.inputs['Distortion'].default_value = dist
    if vec is not None: L(nt, vec, n.inputs['Vector'])
    return n

def objinfo_rand(nt):
    return N(nt, 'ShaderNodeObjectInfo').outputs['Random']

# =====================================================================
# Materials (procedural PBR, có vân)
# =====================================================================
M = {}

def m_bamboo(name="Tre", c_base=(0.40, 0.33, 0.16), c_dark=(0.22, 0.17, 0.08)):
    m, nt, b, o = mat_new(name)
    uv, s = uvsep(nt)
    r = objinfo_rand(nt)
    # đốt tre theo chiều dài (UV.y tính bằng mét)
    seg = math_node(nt, 'DIVIDE', s.outputs[1], 0.36)
    seg = math_node(nt, 'ADD', seg, r)
    fr = math_node(nt, 'FRACT', seg)
    ring = math_node(nt, 'SUBTRACT', 1.0, math_node(nt, 'MULTIPLY', math_node(nt, 'ABSOLUTE', math_node(nt, 'SUBTRACT', fr, 0.5)), 2.0))
    ring = math_node(nt, 'POWER', math_node(nt, 'SUBTRACT', 1.0, ring), 18.0)  # nhọn ở đốt
    streak = noise_tex(nt, comb(nt, math_node(nt, 'MULTIPLY', s.outputs[0], 30.0), math_node(nt, 'MULTIPLY', s.outputs[1], 1.2), r), 3.0, 6, 0.6)
    blot = noise_tex(nt, comb(nt, math_node(nt, 'MULTIPLY', s.outputs[0], 3.0), s.outputs[1], math_node(nt, 'MULTIPLY', r, 7.0)), 1.2, 3, 0.5)
    col = mixc(nt, ramp(nt, streak.outputs[0], [(0.35, (0, 0, 0)), (0.7, (1, 1, 1))]), c_base, c_dark)
    col = mixc(nt, math_node(nt, 'MULTIPLY', ramp(nt, blot.outputs[0], [(0.45, (0, 0, 0)), (0.75, (1, 1, 1))]), 0.55), col, (0.17, 0.16, 0.12))
    col = mixc(nt, ring, col, (0.14, 0.10, 0.05))
    L(nt, col, b.inputs['Base Color'])
    rough = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', streak.outputs[0], 0.35), 0.32)
    L(nt, rough, b.inputs['Roughness'])
    h = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', ring, 0.6), math_node(nt, 'MULTIPLY', streak.outputs[0], 0.15))
    L(nt, bump(nt, h, 0.35, 0.01), b.inputs['Normal'])
    M[name] = m
    return m

def m_wood(name="Go", c1=(0.22, 0.13, 0.065), c2=(0.36, 0.23, 0.12), scale=1.0):
    m, nt, b, o = mat_new(name)
    uv, s = uvsep(nt)
    r = objinfo_rand(nt)
    vec = comb(nt, s.outputs[0], math_node(nt, 'MULTIPLY', s.outputs[1], 6.0), r)
    dn = noise_tex(nt, vec, 1.5 * scale, 4, 0.5)
    w = N(nt, 'ShaderNodeTexWave'); w.wave_type = 'BANDS'; w.bands_direction = 'Y'
    w.inputs['Scale'].default_value = 1.6 * scale; w.inputs['Distortion'].default_value = 9.0
    w.inputs['Detail'].default_value = 3.0
    L(nt, vec, w.inputs['Vector'])
    fib = noise_tex(nt, comb(nt, math_node(nt, 'MULTIPLY', s.outputs[0], 2.0), math_node(nt, 'MULTIPLY', s.outputs[1], 90.0), r), 2.0, 8, 0.7)
    g = mixc(nt, 0.35, w.outputs['Fac'], fib.outputs[0])
    col = mixc(nt, ramp(nt, g, [(0.25, (0, 0, 0)), (0.8, (1, 1, 1))]), c1, c2)
    weather = noise_tex(nt, vec, 0.6, 3, 0.5)
    col = mixc(nt, math_node(nt, 'MULTIPLY', ramp(nt, weather.outputs[0], [(0.5, (0, 0, 0)), (0.75, (1, 1, 1))]), 0.5), col, (0.20, 0.19, 0.17))
    L(nt, col, b.inputs['Base Color'])
    L(nt, math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', fib.outputs[0], 0.25), 0.6), b.inputs['Roughness'])
    L(nt, bump(nt, g, 0.4, 0.01), b.inputs['Normal'])
    M[name] = m
    return m

def m_thatch(name="MaiLa", c1=(0.25, 0.18, 0.09), c2=(0.46, 0.35, 0.18)):
    m, nt, b, o = mat_new(name)
    uv, s = uvsep(nt)
    r = objinfo_rand(nt)
    # sợi rơm chạy theo chiều dốc mái (UV.y)
    straw = noise_tex(nt, comb(nt, math_node(nt, 'MULTIPLY', s.outputs[0], 45.0), math_node(nt, 'MULTIPLY', s.outputs[1], 2.5), r), 1.0, 8, 0.65)
    straw2 = noise_tex(nt, comb(nt, math_node(nt, 'MULTIPLY', s.outputs[0], 140.0), math_node(nt, 'MULTIPLY', s.outputs[1], 6.0), r), 1.0, 4, 0.5)
    # hàng lợp (bậc) theo UV.y
    row = math_node(nt, 'FRACT', math_node(nt, 'DIVIDE', s.outputs[1], 0.28))
    rowd = math_node(nt, 'POWER', row, 3.0)
    patch = noise_tex(nt, comb(nt, s.outputs[0], s.outputs[1], math_node(nt, 'MULTIPLY', r, 5.0)), 0.5, 3, 0.5)
    g = mixc(nt, 0.4, straw.outputs[0], straw2.outputs[0])
    col = mixc(nt, ramp(nt, g, [(0.3, (0, 0, 0)), (0.75, (1, 1, 1))]), c1, c2)
    col = mixc(nt, math_node(nt, 'MULTIPLY', ramp(nt, patch.outputs[0], [(0.45, (0, 0, 0)), (0.7, (1, 1, 1))]), 0.6), col, (0.17, 0.17, 0.12))
    col = mixc(nt, math_node(nt, 'MULTIPLY', rowd, 0.55), col, (0.08, 0.06, 0.035))
    L(nt, col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.88
    h = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', g, 0.7), math_node(nt, 'MULTIPLY', rowd, -0.6))
    L(nt, bump(nt, h, 0.75, 0.03), b.inputs['Normal'])
    M[name] = m
    return m

def m_plaster(name="VachDat", c1=(0.36, 0.25, 0.15), c2=(0.50, 0.38, 0.24)):
    m, nt, b, o = mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    n1 = noise_tex(nt, tc.outputs['Object'], 2.5, 6, 0.6)
    vor = N(nt, 'ShaderNodeTexVoronoi'); vor.feature = 'DISTANCE_TO_EDGE'
    vor.inputs['Scale'].default_value = 3.0
    L(nt, tc.outputs['Object'], vor.inputs['Vector'])
    crack = ramp(nt, vor.outputs['Distance'], [(0.0, (0, 0, 0)), (0.035, (1, 1, 1))])
    col = mixc(nt, ramp(nt, n1.outputs[0], [(0.3, (0, 0, 0)), (0.75, (1, 1, 1))]), c1, c2)
    col = mixc(nt, crack, (0.12, 0.08, 0.05), col)
    straw = noise_tex(nt, tc.outputs['Object'], 40.0, 2, 0.5)
    col = mixc(nt, math_node(nt, 'MULTIPLY', ramp(nt, straw.outputs[0], [(0.62, (0, 0, 0)), (0.7, (1, 1, 1))]), 0.4), col, (0.55, 0.45, 0.25))
    L(nt, col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.92
    L(nt, bump(nt, mixc(nt, 0.5, n1.outputs[0], crack), 0.5, 0.02), b.inputs['Normal'])
    M[name] = m
    return m

def m_weave(name="PhenTre", c1=(0.31, 0.24, 0.12), c2=(0.44, 0.35, 0.18)):
    m, nt, b, o = mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    k = 14.0
    # dùng (x+y) cho mặt hướng X và Y đều có vân
    a = math_node(nt, 'ADD', sep.outputs[0], sep.outputs[1])
    fa = math_node(nt, 'FRACT', math_node(nt, 'MULTIPLY', a, k))
    fz = math_node(nt, 'FRACT', math_node(nt, 'MULTIPLY', sep.outputs[2], k))
    ca = math_node(nt, 'FLOOR', math_node(nt, 'MULTIPLY', a, k))
    cz = math_node(nt, 'FLOOR', math_node(nt, 'MULTIPLY', sep.outputs[2], k))
    chk = math_node(nt, 'MODULO', math_node(nt, 'ADD', ca, cz), 2.0)
    band_a = math_node(nt, 'SINE', math_node(nt, 'MULTIPLY', fa, math.pi))
    band_z = math_node(nt, 'SINE', math_node(nt, 'MULTIPLY', fz, math.pi))
    mixn = nt.nodes.new('ShaderNodeMix'); mixn.data_type = 'FLOAT'
    L(nt, chk, mixn.inputs[0]); L(nt, band_z, mixn.inputs[2]); L(nt, band_a, mixn.inputs[3])
    h = mixn.outputs[0]
    nn = noise_tex(nt, tc.outputs['Object'], 6.0, 4, 0.6)
    col = mixc(nt, ramp(nt, h, [(0.0, (0, 0, 0)), (1.0, (1, 1, 1))]), c1, c2)
    col = mixc(nt, math_node(nt, 'MULTIPLY', nn.outputs[0], 0.4), col, (0.18, 0.15, 0.10))
    L(nt, col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.8
    L(nt, bump(nt, h, 0.6, 0.015), b.inputs['Normal'])
    M[name] = m
    return m

def m_brass(name="DongThau", emit=0.0, rough=0.3):
    m, nt, b, o = mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    n1 = noise_tex(nt, tc.outputs['Object'], 6.0, 6, 0.6)
    n2 = noise_tex(nt, tc.outputs['Object'], 1.5, 3, 0.5)
    tarn = ramp(nt, n2.outputs[0], [(0.45, (0, 0, 0)), (0.7, (1, 1, 1))])
    col = mixc(nt, math_node(nt, 'MULTIPLY', tarn, 0.6), (0.86, 0.60, 0.26), (0.42, 0.28, 0.12))
    L(nt, col, b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 1.0
    L(nt, math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', n1.outputs[0], 0.25), rough - 0.1), b.inputs['Roughness'])
    L(nt, bump(nt, n1.outputs[0], 0.08, 0.005), b.inputs['Normal'])
    if emit > 0:
        b.inputs['Emission Color'].default_value = (1.0, 0.66, 0.28, 1)
        b.inputs['Emission Strength'].default_value = emit
    M[name] = m
    return m

def m_simple(name, col, rough=0.6, metal=0.0, emit=None, estr=0.0, noise_amt=0.15, nscale=8.0):
    m, nt, b, o = mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    n1 = noise_tex(nt, tc.outputs['Object'], nscale, 5, 0.6)
    c2 = tuple(max(0.0, c * (1 - noise_amt * 2)) for c in col)
    L(nt, mixc(nt, n1.outputs[0], c2, col), b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    L(nt, bump(nt, n1.outputs[0], 0.15, 0.01), b.inputs['Normal'])
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = estr
    M[name] = m
    return m

def m_emit(name, col, strength, flicker=0.0):
    m, nt, b, o = mat_new(name)
    nt.nodes.remove(b)
    em = N(nt, 'ShaderNodeEmission')
    em.inputs['Color'].default_value = (*col, 1)
    if flicker > 0:
        r = objinfo_rand(nt)
        st = math_node(nt, 'MULTIPLY', math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', r, flicker), 1.0 - flicker * 0.5), strength)
        L(nt, st, em.inputs['Strength'])
    else:
        em.inputs['Strength'].default_value = strength
    L(nt, em.outputs[0], o.inputs['Surface'])
    M[name] = m
    return m

def m_glass_lamp(name="KinhDen", col=(1.0, 0.62, 0.28), strength=14.0):
    m, nt, b, o = mat_new(name)
    b.inputs['Base Color'].default_value = (1.0, 0.8, 0.5, 1)
    b.inputs['Roughness'].default_value = 0.15
    b.inputs['Emission Color'].default_value = (*col, 1)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    # sáng nhất ở giữa bóng đèn (ngọn lửa), tối dần lên trên
    g = math_node(nt, 'SUBTRACT', 1.0, math_node(nt, 'ABSOLUTE', math_node(nt, 'MULTIPLY', sep.outputs[2], 9.0)), clamp=True)
    L(nt, math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', g, strength), strength * 0.25), b.inputs['Emission Strength'])
    M[name] = m
    return m

def m_fabric(name, col, rough=0.85):
    m, nt, b, o = mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    n1 = noise_tex(nt, tc.outputs['Object'], 18.0, 6, 0.55)
    n2 = noise_tex(nt, tc.outputs['Object'], 2.0, 3, 0.5)
    c2 = tuple(c * 0.72 for c in col)
    col_out = mixc(nt, ramp(nt, n2.outputs[0], [(0.35, (0, 0, 0)), (0.7, (1, 1, 1))]), col, c2)
    L(nt, col_out, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = 0.4
    b.inputs['Sheen Tint'].default_value = (0.8, 0.85, 1.0, 1)
    L(nt, bump(nt, n1.outputs[0], 0.08, 0.004), b.inputs['Normal'])
    M[name] = m
    return m

def build_materials():
    m_bamboo("Tre")
    m_bamboo("TreGia", (0.30, 0.26, 0.15), (0.16, 0.13, 0.08))      # tre cũ ngâm nước
    m_bamboo("TreXanh", (0.20, 0.30, 0.10), (0.11, 0.17, 0.06))     # thân bụi tre sống
    m_wood("Go")
    m_wood("GoBang", (0.16, 0.09, 0.05), (0.27, 0.16, 0.08), 0.8)  # gỗ bảng hiệu sẫm
    m_wood("GoSang", (0.33, 0.21, 0.11), (0.50, 0.34, 0.18))
    m_thatch("MaiLa")
    m_thatch("MaiLaCu", (0.20, 0.15, 0.08), (0.36, 0.28, 0.15))
    m_plaster("VachDat")
    m_weave("PhenTre")
    m_brass("DongThau", emit=0.0, rough=0.32)
    m_brass("DongThauSang", emit=0.6, rough=0.3)
    m_brass("DongThauCu", emit=0.0, rough=0.62)
    m_simple("Day", (0.30, 0.22, 0.12), 0.9, nscale=60)                      # dây buộc
    m_simple("SatDen", (0.06, 0.05, 0.045), 0.45, 0.8)                       # sắt đèn bão
    m_simple("SatDo", (0.38, 0.07, 0.04), 0.5, 0.3)                          # sơn đỏ đèn bão
    m_simple("Da", (0.20, 0.19, 0.18), 0.85, nscale=3)                       # đá
    m_simple("DaReu", (0.07, 0.08, 0.06), 0.8, noise_amt=0.3, nscale=9)       # đá rêu sẫm
    m_simple("Gom", (0.42, 0.24, 0.12), 0.55, nscale=4)                      # lu gốm
    m_simple("MatCanKem", (0.86, 0.80, 0.64), 0.45, emit=(0.9, 0.82, 0.62), estr=0.06, noise_amt=0.08, nscale=3)
    m_simple("SonDen", (0.015, 0.012, 0.01), 0.5)
    m_simple("SanhNau", (0.16, 0.075, 0.035), 0.22, noise_amt=0.25, nscale=9)
    m_simple("SonDo", (0.60, 0.04, 0.03), 0.45, emit=(0.8, 0.05, 0.02), estr=0.15)
    m_simple("BangPhan", (0.035, 0.05, 0.045), 0.95, noise_amt=0.3, nscale=5)
    m_simple("ChuSon", (0.95, 0.84, 0.55), 0.6, emit=(1.0, 0.86, 0.55), estr=0.55, noise_amt=0.1, nscale=30)
    m_simple("ChuPhan", (0.92, 0.92, 0.88), 0.95, emit=(0.9, 0.93, 0.95), estr=0.35, noise_amt=0.25, nscale=60)
    m_simple("ChuKhacSang", (1.0, 0.8, 0.45), 0.4, emit=(1.0, 0.72, 0.32), estr=6.0)
    m_simple("SoGiay", (0.75, 0.68, 0.52), 0.9, nscale=20)
    m_simple("VaiBia", (0.30, 0.20, 0.13), 0.9, nscale=30)
    m_simple("VungNuoc", (0.01, 0.012, 0.015), 0.04, noise_amt=0.05, nscale=2)
    m_emit("CuaSoAm", (1.0, 0.52, 0.18), 3.2, flicker=0.6)
    m_emit("CuaSoMe", (1.0, 0.50, 0.16), 2.4, flicker=0.4)
    m_glass_lamp("KinhDen")
    m_emit("Trang", (0.75, 0.85, 1.0), 3.2)
    m_emit("DomDom", (1.0, 0.85, 0.35), 18.0, flicker=0.9)

# =====================================================================
# Mesh builder (gộp nhiều chi tiết vào 1 mesh, UV tính bằng mét)
# =====================================================================
class MB:
    def __init__(self, name):
        self.name = name
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.mats = []

    def mi(self, mat):
        if mat not in self.mats: self.mats.append(mat)
        return self.mats.index(mat)

    def box(self, c, s, mat, R=None, jitter_uv=True):
        R = R if R is not None else Matrix.Identity(3)
        c = Vector(c)
        h = [s[0] / 2, s[1] / 2, s[2] / 2]
        vs = {}
        for ix in (0, 1):
            for iy in (0, 1):
                for iz in (0, 1):
                    p = Vector(((ix * 2 - 1) * h[0], (iy * 2 - 1) * h[1], (iz * 2 - 1) * h[2]))
                    vs[(ix, iy, iz)] = self.bm.verts.new(c + R @ p)
        idx = self.mi(mat)
        ou, ov = (random.random() * 10, random.random() * 10) if jitter_uv else (0, 0)
        for axis in range(3):
            others = [a for a in range(3) if a != axis]
            # u theo cạnh dài hơn
            if s[others[0]] < s[others[1]]: others = [others[1], others[0]]
            for side in (0, 1):
                corners = []
                for (a0, a1) in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    key = [0, 0, 0]
                    key[axis] = side; key[others[0]] = a0; key[others[1]] = a1
                    corners.append((tuple(key), a0, a1))
                if side == 0: corners.reverse()
                try:
                    f = self.bm.faces.new([vs[k] for k, _, _ in corners])
                except ValueError:
                    continue
                f.material_index = idx
                for loop, (_, a0, a1) in zip(f.loops, corners):
                    loop[self.uv].uv = (ou + a0 * s[others[0]], ov + a1 * s[others[1]])
        return self

    def tube(self, pts, radii, mat, segs=10, cap=True, smooth=True, v0=None):
        pts = [Vector(p) for p in pts]
        if isinstance(radii, (int, float)): radii = [radii] * len(pts)
        idx = self.mi(mat)
        rings = []
        t_prev = (pts[1] - pts[0]).normalized()
        nrm = t_prev.orthogonal().normalized()
        vlen = 0.0 if v0 is None else v0
        if v0 is None: vlen = random.random() * 5
        lens = [vlen]
        for i in range(1, len(pts)):
            lens.append(lens[-1] + (pts[i] - pts[i - 1]).length)
        for i, p in enumerate(pts):
            if i == 0: t = (pts[1] - pts[0]).normalized()
            elif i == len(pts) - 1: t = (pts[-1] - pts[-2]).normalized()
            else: t = (pts[i + 1] - pts[i - 1]).normalized()
            # parallel transport
            axis = t_prev.cross(t)
            if axis.length > 1e-6:
                ang = t_prev.angle(t)
                nrm = Matrix.Rotation(ang, 3, axis.normalized()) @ nrm
            t_prev = t
            bnm = t.cross(nrm).normalized()
            ring = []
            for j in range(segs):
                a = 2 * math.pi * j / segs
                ring.append(self.bm.verts.new(p + radii[i] * (math.cos(a) * nrm + math.sin(a) * bnm)))
            rings.append(ring)
        for i in range(len(rings) - 1):
            for j in range(segs):
                j2 = (j + 1) % segs
                f = self.bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                f.material_index = idx; f.smooth = smooth
                circ = 2 * math.pi * max(radii[i], 0.01)
                uvs = ((j / segs * circ, lens[i]), ((j + 1) / segs * circ, lens[i]),
                       ((j + 1) / segs * circ, lens[i + 1]), (j / segs * circ, lens[i + 1]))
                for loop, uv in zip(f.loops, uvs): loop[self.uv].uv = uv
        if cap:
            for ring in (rings[0], rings[-1]):
                if len(ring) >= 3:
                    try:
                        f = self.bm.faces.new(ring); f.material_index = idx
                    except ValueError:
                        pass
        return self

    def cyl(self, p1, p2, r, mat, segs=10, cap=True):
        return self.tube([p1, p2], r, mat, segs, cap)

    def lathe(self, profile, center, mat, segs=20, R=None, smooth=True):
        R = R if R is not None else Matrix.Identity(3)
        c = Vector(center)
        idx = self.mi(mat)
        rings = []
        for (r, z) in profile:
            ring = []
            for j in range(segs):
                a = 2 * math.pi * j / segs
                ring.append(self.bm.verts.new(c + R @ Vector((r * math.cos(a), r * math.sin(a), z))))
            rings.append(ring)
        vacc = 0.0
        for i in range(len(rings) - 1):
            dl = math.hypot(profile[i + 1][0] - profile[i][0], profile[i + 1][1] - profile[i][1])
            for j in range(segs):
                j2 = (j + 1) % segs
                f = self.bm.faces.new((rings[i][j], rings[i][j2], rings[i + 1][j2], rings[i + 1][j]))
                f.material_index = idx; f.smooth = smooth
                uvs = ((j / segs, vacc), ((j + 1) / segs, vacc), ((j + 1) / segs, vacc + dl), (j / segs, vacc + dl))
                for loop, uv in zip(f.loops, uvs): loop[self.uv].uv = uv
            vacc += dl
        return self

    def quad(self, a, b, c, d, mat, uvs=((0, 0), (1, 0), (1, 1), (0, 1)), smooth=True):
        vs = [self.bm.verts.new(Vector(p)) for p in (a, b, c, d)]
        f = self.bm.faces.new(vs); f.material_index = self.mi(mat); f.smooth = smooth
        for loop, uv in zip(f.loops, uvs): loop[self.uv].uv = uv
        return f

    def strip(self, pts, widths, side, mat):
        """dải phẳng (lá, cỏ): pts dọc gân, side = vector ngang"""
        idx = self.mi(mat)
        prev = None
        n = len(pts)
        for i, p in enumerate(pts):
            p = Vector(p); w = widths[i]
            a = self.bm.verts.new(p - side * w / 2); b = self.bm.verts.new(p + side * w / 2)
            if prev:
                f = self.bm.faces.new((prev[0], prev[1], b, a)); f.material_index = idx; f.smooth = True
                v0, v1 = (i - 1) / (n - 1), i / (n - 1)
                for loop, uv in zip(f.loops, ((0, v0), (1, v0), (1, v1), (0, v1))): loop[self.uv].uv = uv
            prev = (a, b)
        return self

    def done(self, coll_, bevel=0.0, recalc=True, loc=(0, 0, 0)):
        if recalc:
            bmesh.ops.recalc_face_normals(self.bm, faces=self.bm.faces[:])
        me = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(me); self.bm.free()
        for m in self.mats: me.materials.append(m)
        ob = bpy.data.objects.new(self.name, me)
        ob.location = loc
        coll_.objects.link(ob)
        if bevel > 0:
            bv = ob.modifiers.new("Bevel", 'BEVEL'); bv.width = bevel; bv.segments = 2
            bv.limit_method = 'ANGLE'; bv.angle_limit = math.radians(40)
            bv.harden_normals = False
        return ob

def rotz(a): return Matrix.Rotation(a, 3, 'Z')
def rotx(a): return Matrix.Rotation(a, 3, 'X')
def roty(a): return Matrix.Rotation(a, 3, 'Y')
def jit(a): return (random.random() * 2 - 1) * a

# =====================================================================
# Địa hình
# =====================================================================
def ss(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def H(x, y):
    yy = y - 1.8 * math.sin(x / 23.0)
    if yy <= -1: base = 1.2 + max(0.0, (-1 - yy)) * 0.012
    elif yy < 5: base = 1.2 - 3.8 * ss((yy + 1) / 6)
    elif yy <= 41: base = -2.6
    elif yy < 47: base = -2.6 + 3.8 * ss((yy - 41) / 6)
    else: base = 1.2 + (yy - 47) * 0.015
    n = noise.noise(Vector((x * 0.11, y * 0.11, 0.5)))
    n2 = noise.noise(Vector((x * 0.45, y * 0.45, 3.1)))
    amp = 0.22 if base < -1 else 0.16
    # đường đất phẳng ra tới đầu cầu
    if abs(x) < 2.2 and (y < -0.5 or y > 47.5):
        amp *= 0.25
    return base + amp * n + 0.06 * n2

def build_terrain():
    xs = np.arange(-70, 70.01, 0.6)
    ys = np.arange(-45, 85.01, 0.6)
    verts = []
    for y in ys:
        for x in xs:
            verts.append((x, y, H(x, y)))
    nx, ny = len(xs), len(ys)
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + 1 + nx, a + nx))
    me = bpy.data.meshes.new("DiaHinh")
    me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("DiaHinh", me)
    link(ob, C_NEN)
    # vật liệu đất / bùn ướt / cát đáy sông / cỏ theo độ cao + đường đất
    m, nt, b, o = mat_new("DatBoSong")
    geo = N(nt, 'ShaderNodeNewGeometry')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, geo.outputs['Position'], sep.inputs[0])
    z = sep.outputs[2]
    n1 = noise_tex(nt, geo.outputs['Position'], 0.35, 5, 0.6)
    n2 = noise_tex(nt, geo.outputs['Position'], 3.0, 6, 0.6)
    vor = N(nt, 'ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 7.0
    L(nt, geo.outputs['Position'], vor.inputs['Vector'])
    peb = ramp(nt, vor.outputs['Distance'], [(0.0, (1, 1, 1)), (0.35, (0, 0, 0))])
    c_bed = mixc(nt, ramp(nt, n1.outputs[0], [(0.3, (0, 0, 0)), (0.7, (1, 1, 1))]), (0.06, 0.13, 0.12), (0.14, 0.20, 0.17))
    c_bed = mixc(nt, math_node(nt, 'MULTIPLY', peb, 0.7), c_bed, (0.24, 0.26, 0.21))
    c_mud = mixc(nt, n2.outputs[0], (0.09, 0.065, 0.045), (0.17, 0.12, 0.08))
    c_dirt = mixc(nt, n2.outputs[0], (0.10, 0.072, 0.05), (0.19, 0.13, 0.085))
    c_dirt = mixc(nt, math_node(nt, 'MULTIPLY', peb, 0.55), c_dirt, (0.23, 0.2, 0.16))
    c_dirt = mixc(nt, math_node(nt, 'MULTIPLY', ramp(nt, n1.outputs[0], [(0.55, (0, 0, 0)), (0.8, (1, 1, 1))]), 0.7), c_dirt, (0.06, 0.045, 0.035))
    c_grass = mixc(nt, ramp(nt, n1.outputs[0], [(0.35, (0, 0, 0)), (0.65, (1, 1, 1))]), (0.045, 0.085, 0.03), (0.10, 0.13, 0.05))
    # cỏ chỉ trên bờ cao, đường đất giữa (|x|<1.8)
    absx = math_node(nt, 'ABSOLUTE', sep.outputs[0])
    path = math_node(nt, 'MINIMUM', math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', absx, 2.4), -1.0), 1.0)
    path = math_node(nt, 'MAXIMUM', path, 0.0)
    grass_amt = math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', z, 0.75), 4.0), 1.0, clamp=False)
    grass_amt = math_node(nt, 'MINIMUM', math_node(nt, 'MAXIMUM', grass_amt, 0.0), 1.0)
    grass_amt = math_node(nt, 'MULTIPLY', grass_amt, math_node(nt, 'SUBTRACT', 1.0, path))
    grass_amt = math_node(nt, 'MULTIPLY', grass_amt, ramp(nt, n1.outputs[0], [(0.25, (0.35, 0.35, 0.35)), (0.6, (1, 1, 1))]))
    c_land = mixc(nt, grass_amt, c_dirt, c_grass)
    mud_amt = math_node(nt, 'MINIMUM', math_node(nt, 'MAXIMUM', math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', 0.7, z), 1.6), 0.0), 1.0)
    c_top = mixc(nt, mud_amt, c_land, c_mud)
    bed_amt = math_node(nt, 'MINIMUM', math_node(nt, 'MAXIMUM', math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', -0.4, z), 1.5), 0.0), 1.0)
    col = mixc(nt, bed_amt, c_top, c_bed)
    cv = N(nt, 'ShaderNodeTexVoronoi'); cv.feature = 'DISTANCE_TO_EDGE'; cv.inputs['Scale'].default_value = 3.4
    cn = noise_tex(nt, geo.outputs['Position'], 1.1, 3, 0.55)
    L(nt, mixc(nt, 0.85, geo.outputs['Position'], cn.outputs['Color']), cv.inputs['Vector'])
    caus = ramp(nt, cv.outputs['Distance'], [(0.0, (1, 1, 1)), (0.03, (0, 0, 0))])
    cm = noise_tex(nt, geo.outputs['Position'], 0.18, 2, 0.5)
    caus = math_node(nt, 'MULTIPLY', caus, ramp(nt, cm.outputs[0], [(0.42, (0, 0, 0)), (0.62, (1, 1, 1))]))
    caus = math_node(nt, 'MULTIPLY', caus, bed_amt)
    b.inputs['Emission Color'].default_value = (0.25, 0.95, 0.8, 1)
    L(nt, math_node(nt, 'MULTIPLY', caus, 0.045), b.inputs['Emission Strength'])
    L(nt, col, b.inputs['Base Color'])
    rough = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', mud_amt, -0.5), 0.92)
    L(nt, rough, b.inputs['Roughness'])
    h = mixc(nt, 0.5, n2.outputs[0], peb)
    L(nt, bump(nt, h, 0.45, 0.05), b.inputs['Normal'])
    me.materials.append(m)
    return ob

def build_water():
    me = bpy.data.meshes.new("MatNuoc")
    me.from_pydata([(-90, -12, 0), (90, -12, 0), (90, 62, 0), (-90, 62, 0)], [], [(0, 1, 2, 3)])
    ob = bpy.data.objects.new("MatNuoc", me); link(ob, C_NEN)
    m, nt, b, o = mat_new("NuocXanhNgoc")
    b.inputs['Base Color'].default_value = (0.004, 0.07, 0.065, 1)
    b.inputs['Roughness'].default_value = 0.04
    b.inputs['IOR'].default_value = 1.333
    geo = N(nt, 'ShaderNodeNewGeometry')
    w1 = noise_tex(nt, geo.outputs['Position'], 0.35, 3, 0.5)
    L(nt, bump(nt, w1.outputs[0], 0.09, 0.06), b.inputs['Normal'])
    lw = N(nt, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    # nhìn thẳng xuống: trong vắt; nhìn xiên: phản chiếu trời
    fac = math_node(nt, 'POWER', lw.outputs['Facing'], 2.2)
    alpha = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', fac, 0.72), 0.22, clamp=True)
    L(nt, alpha, b.inputs['Alpha'])
    m.surface_render_method = 'BLENDED'
    m.use_backface_culling = False
    me.materials.append(m)
    ob.visible_shadow = False
    return ob

# =====================================================================
# Cầu tre
# =====================================================================
Y0, Y1 = -2.0, 48.0
PILES = []   # (chân cọc, đỉnh cọc) — quả cân kê sát quanh chân cọc
def deck_z(y):
    t = max(0.0, min(1.0, (y - Y0) / (Y1 - Y0)))
    return 1.55 - 0.62 * math.sin(math.pi * t)
def deck_x(y):
    t = (y - Y0) / (Y1 - Y0)
    return 0.22 * math.sin(t * math.pi * 2.2) * math.sin(t * math.pi)

def build_bridge():
    mb = MB("CauTre")
    tre, gia, day = M["Tre"], M["TreGia"], M["Day"]
    W = 1.35
    # nan tre mặt cầu
    y = Y0
    while y < Y1:
        if random.random() < 0.035:   # vài nan gãy/thiếu
            y += 0.11; continue
        z = deck_z(y); x = deck_x(y)
        a = jit(0.03)
        half = W / 2 + 0.08 + jit(0.04)
        p1 = Vector((x - half, y + a, z + jit(0.008))); p2 = Vector((x + half, y - a, z + jit(0.008)))
        mb.cyl(p1, p2, 0.034 + jit(0.006), tre if random.random() > 0.25 else gia, segs=8)
        y += 0.086 + random.random() * 0.012
    # 3 cây dọc đỡ nan
    for xo in (-0.52, 0.0, 0.52):
        pts = [Vector((deck_x(yy) + xo, yy, deck_z(yy) - 0.075)) for yy in np.linspace(Y0 - 0.3, Y1 + 0.3, 70)]
        mb.tube(pts, 0.055, gia, segs=10)
    # các vì cột
    ys = np.arange(Y0 + 0.6, Y1, 3.3)
    for yb in ys:
        z = deck_z(yb); x = deck_x(yb)
        tops = []
        for side in (-1, 1):
            xb = x + side * (W / 2 + 0.06)
            base = Vector((xb + side * 0.25 + jit(0.08), yb + jit(0.1), min(H(xb, yb), 0.6) - 0.4))
            top = Vector((xb + jit(0.03), yb + jit(0.05), z + 1.02 + jit(0.04)))
            mb.cyl(base, top, 0.07 + jit(0.008), gia, segs=10)
            tops.append((base, top))
            PILES.append((base.copy(), top.copy()))
            # dây buộc ở mối nối
            for hz in (z - 0.1, z + 0.45, z + 0.88):
                t = (hz - base.z) / (top.z - base.z)
                c = base.lerp(top, t)
                mb.lathe([(0.083, -0.04), (0.09, -0.02), (0.09, 0.02), (0.083, 0.04)], c, day, segs=10)
        # xà ngang dưới mặt cầu
        (b0, t0), (b1, t1) = tops
        def at(base, top, zz):
            t = (zz - base.z) / (top.z - base.z); return base.lerp(top, t)
        mb.cyl(at(b0, t0, z - 0.13) + Vector((-0.12, 0, 0)), at(b1, t1, z - 0.13) + Vector((0.12, 0, 0)), 0.06, gia)
        # giằng chéo X dưới nước
        lo = -0.9
        if z - 0.3 > lo:
            mb.cyl(at(b0, t0, z - 0.3), at(b1, t1, lo), 0.045, gia, segs=8)
            mb.cyl(at(b1, t1, z - 0.3), at(b0, t0, lo), 0.045, gia, segs=8)
    # lan can: 2 tầng mỗi bên, võng nhẹ giữa các vì
    for side in (-1, 1):
        for hrel, r in ((0.88, 0.05), (0.46, 0.04)):
            pts = []
            for yy in np.linspace(Y0 + 0.6, ys[-1], int((ys[-1] - Y0) / 0.5)):
                k = ((yy - (Y0 + 0.6)) % 3.3) / 3.3
                sag = 0.05 * math.sin(math.pi * k)
                pts.append(Vector((deck_x(yy) + side * (W / 2 + 0.1), yy, deck_z(yy) + hrel - sag)))
            mb.tube(pts, r, tre, segs=10)
    ob = mb.done(C_SET, bevel=0.0)
    return ob

def bridge_mid_lantern():
    # ông Sáu treo một đèn bão ở cột lan can giữa cầu
    pb_, pt_ = min(PILES, key=lambda p: abs(p[0].y - 21.7) + (0 if p[0].x < 0 else 5))
    g = MB("DenGiuaCau")
    arm0 = pt_ + Vector((0.0, 0.0, -0.05))
    arm1 = arm0 + Vector((-0.42, 0.0, 0.04))
    g.cyl(arm0, arm1, 0.022, M["TreGia"], segs=6)
    g.done(C_SET)
    lantern(None, arm1 + Vector((0.0, 0.0, -0.36)), energy=120, name="Den_GiuaCau")

# =====================================================================
# Đèn bão (storm lantern) + đèn point
# =====================================================================
LIGHTS = []
def point_light(name, loc, energy, col=(1.0, 0.6, 0.28), radius=0.06, coll_=None, shadow=True):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = energy; ld.color = col; ld.shadow_soft_size = radius
    ld.use_shadow = shadow
    ob = bpy.data.objects.new(name, ld); ob.location = loc
    (coll_ or C_DEN).objects.link(ob)
    LIGHTS.append(ob)
    return ob

LANTERN_MB = None
def lantern(mb, c, red=False, energy=60, name="DenBao", lit=True):
    # mọi đèn bão gom vào 1 object không đổ bóng (để vỏ đèn không chặn point light)
    global LANTERN_MB
    if LANTERN_MB is None: LANTERN_MB = MB("DenBao_TatCa")
    mb = LANTERN_MB
    c = Vector(c)
    body = M["SatDo"] if red else M["SatDen"]
    mb.lathe([(0.0, 0.0), (0.09, 0.0), (0.095, 0.03), (0.085, 0.06), (0.05, 0.07), (0.0, 0.07)], c, body, segs=16)
    mb.lathe([(0.035, 0.07), (0.07, 0.11), (0.078, 0.16), (0.065, 0.21), (0.035, 0.24)], c, M["KinhDen"] if lit else M["SatDen"], segs=16)
    mb.lathe([(0.0, 0.29), (0.05, 0.27), (0.075, 0.25), (0.07, 0.24), (0.03, 0.24)], c, body, segs=16)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p = Vector((math.cos(a) * 0.088, math.sin(a) * 0.088, 0))
        mb.cyl(c + p + Vector((0, 0, 0.06)), c + p * 0.7 + Vector((0, 0, 0.26)), 0.006, body, segs=6)
    hp = [c + Vector((0.07 * math.cos(t), 0, 0.29 + 0.09 * math.sin(t))) for t in np.linspace(0, math.pi, 9)]
    mb.tube(hp, 0.006, body, segs=6, cap=False)
    if lit:
        point_light(name, c + Vector((0, 0, 0.15)), energy)

# =====================================================================
# Đầu cầu bờ làng: cổng + bảng gỗ + cân đồng + chòi gác + bảng phấn
# =====================================================================
def text_obj(name, body, font, size, loc, rot, mat, extrude=0.004, align='CENTER', coll_=None, spacing=1.0, yalign='CENTER'):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.font = bpy.data.fonts.load(font, check_existing=True)
    cu.size = size; cu.extrude = extrude
    cu.align_x = align; cu.align_y = yalign
    cu.space_character = spacing
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    ob.location = loc; ob.rotation_euler = rot
    (coll_ or C_SET).objects.link(ob)
    return ob

GROUND_V = 1.2  # cao độ bờ quanh đầu cầu (x≈0)

def build_bridgehead():
    g = MB("DauCau_Lang")
    go, gob, tre, day = M["Go"], M["GoBang"], M["Tre"], M["Day"]
    gz = H(0, -2.0)
    # ----- cổng đầu cầu: 2 cột gỗ + xà + bảng -----
    gy = -1.75
    GH = 4.75  # cổng cao để bảng nằm trên đầu người
    for sx in (-1, 1):
        g.box((sx * 1.36, gy, gz + GH / 2), (0.22, 0.22, GH), go, rotz(jit(0.05)))
        g.box((sx * 1.36, gy, gz + 0.08), (0.36, 0.36, 0.16), M["Da"])   # chân đá
        g.box((sx * 1.36, gy, gz + GH + 0.04), (0.3, 0.3, 0.08), go)
    g.box((0, gy, gz + GH - 0.25), (3.3, 0.22, 0.2), go)                 # xà trên
    g.box((0, gy, gz + GH - 0.06), (3.7, 0.28, 0.12), go)
    for sx in (-1, 1):                                                  # thanh chống góc
        g.box((sx * 1.05, gy, gz + GH - 0.62), (0.09, 0.09, 0.7), go, roty(sx * math.radians(42)))
    # bảng gỗ ghép ván
    by, bzc = gy - 0.14, gz + 3.42
    for k in range(5):
        g.box((0, by, bzc - 0.48 + k * 0.24), (2.52, 0.06, 0.235), gob, rotx(jit(0.01)))
    g.box((0, by - 0.035, bzc + 0.62), (2.7, 0.09, 0.09), go)
    g.box((0, by - 0.035, bzc - 0.62), (2.7, 0.09, 0.09), go)
    for sx in (-1, 1):
        g.box((sx * 1.31, by - 0.035, bzc), (0.09, 0.09, 1.32), go)
        g.cyl((sx * 1.0, by, bzc + 0.62), (sx * 1.0, gy, gz + GH - 0.34), 0.015, day, segs=6)
    # chữ bảng gỗ (Segoe UI Black, sơn kem phát sáng nhẹ)
    rot = (math.radians(90), 0, 0)
    text_obj("Chu_BangGo_1", "CẦU CHỊU 40 CÂN", FONT_SIGN, 0.37, (0, by - 0.04, bzc + 0.16), rot, M["ChuSon"], 0.006)
    text_obj("Chu_BangGo_2", "AI NÓI DỐI, TỰ CHỊU", FONT_SIGN, 0.245, (0, by - 0.04, bzc - 0.31), rot, M["ChuSon"], 0.006)
    # BẢNG PHẤN treo ngay dưới bảng gỗ: luật đêm nay
    pb = Vector((0.22, by - 0.02, bzc - 0.98))
    g.box(pb, (0.98, 0.035, 0.56), M["BangPhan"], jitter_uv=False)
    for (dx, dz, sx_, sz_) in ((0, 0.3, 1.08, 0.06), (0, -0.3, 1.08, 0.06), (0.51, 0, 0.06, 0.66), (-0.51, 0, 0.06, 0.66)):
        g.box(pb + Vector((dx, -0.01, dz)), (sx_, 0.05, sz_), go)
    for sx in (-1, 1):
        g.cyl(pb + Vector((sx * 0.38, 0, 0.3)), Vector((pb.x + sx * 0.38, by, bzc - 0.62)), 0.01, day, segs=5)
    # bảng phấn đổi số theo cảnh (bản 2): 40 / 41 / ĐÊM NAY: 38 / 252 / 301 CÂN
    # mỗi biến thể là object riêng có thuộc tính "phan"; render_mau.py --phan 38|40|41|252|301 bật đúng một bộ
    def chalk(key, objs):
        for ob in objs:
            ob["phan"] = key
            if key != "38":
                ob.hide_render = True; ob.hide_viewport = True
    chalk("38", [text_obj("Chu_BangPhan_38a", "ĐÊM NAY:", FONT_CHALK, 0.135, (pb.x, pb.y - 0.02, pb.z + 0.11), rot, M["ChuPhan"], 0.001),
                 text_obj("Chu_BangPhan_38b", "38 CÂN", FONT_CHALK, 0.22, (pb.x, pb.y - 0.02, pb.z - 0.11), rot, M["ChuPhan"], 0.001)])
    for key in ("40", "41", "252", "301"):
        chalk(key, [text_obj(f"Chu_BangPhan_{key}", f"{key} CÂN", FONT_CHALK, 0.25 if len(key) == 2 else 0.22, (pb.x, pb.y - 0.02, pb.z - 0.02), rot, M["ChuPhan"], 0.001)])
    # đèn bão treo 2 cột cổng (dưới bảng, hắt sáng lên chữ)
    lantern(g, (-1.2, gy - 0.24, gz + 2.25), red=True, energy=160, name="Den_Cong_T")
    lantern(g, (1.2, gy - 0.24, gz + 2.25), red=False, energy=160, name="Den_Cong_P")
    for sx in (-1, 1):
        g.box((sx * 1.27, gy - 0.13, gz + 2.58), (0.18, 0.04, 0.04), M["SatDen"])
    # bậc lên cầu
    for k in range(3):
        g.box((0, -1.2 + k * 0.32, gz + 0.06 + k * 0.1), (1.7, 0.34, 0.12 + k * 0.2), go)

    # ----- CÁI CÂN ĐỒNG to bằng cái chõng -----
    cy = -4.3
    cz = H(0, cy)
    g.box((0, cy, cz + 0.11), (2.05, 1.22, 0.22), gob)                        # đế gỗ
    for sx in (-1, 1):
        for sy in (-1, 1):
            g.box((sx * 0.98, cy + sy * 0.57, cz + 0.12), (0.12, 0.12, 0.25), M["DongThau"])  # ốp góc
    g.box((0, cy, cz + 0.245), (1.86, 1.06, 0.05), M["DongThau"])             # mặt bàn cân đồng
    g.box((0, cy, cz + 0.285), (1.70, 0.90, 0.03), M["DongThauCu"])
    for k in range(18):  # đinh tán viền
        t = k / 17
        for sy in (-1, 1):
            g.lathe([(0, 0), (0.018, 0), (0.014, 0.012), (0, 0.016)], (-0.88 + 1.76 * t, cy + sy * 0.49, cz + 0.27), M["DongThau"], segs=8)
    # cột đồng + mặt cân tròn (đặt bên phải, quay về phía làng -Y)
    px, py = 1.02, cy + 0.3
    DS = 0.74   # cỡ mặt cân (bán kính vành ~0.43m)
    g.box((px, py, cz + 0.25), (0.3, 0.3, 0.3), gob)
    g.lathe([(0.11, 0.0), (0.11, 0.1), (0.075, 0.16), (0.07, 0.62), (0.09, 0.66), (0.09, 0.72), (0.06, 0.76)], (px, py, cz + 0.4), M["DongThau"], segs=16)
    dial_c = Vector((px, py - 0.02, cz + 1.5))
    Rd = rotx(math.radians(90))
    # vành đồng dày
    g.lathe([(0.0, -0.07 * DS), (0.50 * DS, -0.07 * DS), (0.56 * DS, -0.04 * DS), (0.575 * DS, 0.0), (0.56 * DS, 0.05 * DS), (0.53 * DS, 0.075 * DS), (0.49 * DS, 0.06 * DS)], dial_c, M["DongThau"], segs=48, R=Rd)
    g.lathe([(0.49 * DS, 0.06 * DS), (0.49 * DS, 0.05 * DS), (0.0, 0.05 * DS)], dial_c, M["MatCanKem"], segs=48, R=Rd)
    # vạch chia 0–50, vùng đỏ 40–50
    face_y = dial_c.y - 0.05 * DS - 0.004
    def dial_pt(v, rr):
        ang = math.radians(-135 + 270 * v / 50.0)
        return Vector((dial_c.x + rr * DS * math.sin(ang), face_y, dial_c.z + rr * DS * math.cos(ang)))
    for v in range(0, 51):
        long_ = (v % 5 == 0)
        a = math.radians(-135 + 270 * v / 50.0)
        R = roty(a)
        p = dial_pt(v, 0.43 if long_ else 0.445)
        g.box(p, ((0.014 if long_ else 0.008) * DS, 0.006, (0.07 if long_ else 0.035) * DS), M["SonDo"] if v >= 40 else M["SonDen"], R, jitter_uv=False)
    for v in np.arange(40.0, 50.01, 0.5):
        a = math.radians(-135 + 270 * v / 50.0)
        g.box(dial_pt(v, 0.475), (0.035 * DS, 0.005, 0.035 * DS), M["SonDo"], roty(a), jitter_uv=False)
    for v in range(0, 51, 10):
        p = dial_pt(v, 0.325)
        text_obj(f"So_Can_{v}", str(v), FONT_SIGN, 0.115 * DS, (p.x, face_y - 0.004, p.z), (math.radians(90), 0, 0), M["SonDo"] if v >= 40 else M["SonDen"], 0.002)
    text_obj("Chu_Can", "CÂN", FONT_SIGN, 0.075 * DS, (dial_c.x, face_y - 0.004, dial_c.z - 0.2 * DS), (math.radians(90), 0, 0), M["SonDen"], 0.002)
    # kim cân chỉ 38
    a38 = math.radians(-135 + 270 * 38 / 50.0)
    tip = dial_pt(38, 0.41); tail = dial_pt(38, -0.1)
    mid = (tip + tail) / 2
    L_ = (tip - tail).length
    g.box(mid + Vector((0, -0.016, 0)), (0.03 * DS, 0.008, L_), M["SonDo"], roty(a38), jitter_uv=False)
    g.lathe([(0, 0), (0.05 * DS, 0), (0.05 * DS, 0.02), (0.02 * DS, 0.035), (0, 0.04)], (dial_c.x, face_y - 0.016, dial_c.z), M["DongThau"], segs=16, R=rotx(math.radians(90)))
    # chóp trang trí trên mặt cân
    g.lathe([(0, 0), (0.08, 0), (0.06, 0.08), (0.03, 0.12), (0.045, 0.16), (0, 0.22)], (dial_c.x, dial_c.y, dial_c.z + 0.575 * DS - 0.01), M["DongThau"], segs=16)

    # ----- CHÒI GÁC CẦU (bên phải cổng) -----
    hx, hy = 3.75, -3.0
    hz = H(hx, hy)
    floor_z = hz + 0.85
    posts = [(-1.0, -0.9), (1.0, -0.9), (-1.0, 0.9), (1.0, 0.9)]
    for (dx, dy) in posts:
        g.cyl((hx + dx, hy + dy, hz - 0.3), (hx + dx + jit(0.03), hy + dy, floor_z + 2.05), 0.075, tre, segs=10)
    g.box((hx, hy, floor_z - 0.05), (2.2, 2.0, 0.1), go)
    for k in range(9):  # sàn nan
        g.box((hx, hy - 0.9 + k * 0.225, floor_z + 0.015), (2.15, 0.2, 0.03), M["GoSang"])
    # vách phên 3 mặt (hở mặt trước nhìn ra đường -X)
    g.box((hx + 1.02, hy, floor_z + 0.55), (0.05, 1.9, 1.0), M["PhenTre"])
    g.box((hx, hy + 0.97, floor_z + 0.55), (2.0, 0.05, 1.0), M["PhenTre"])
    g.box((hx, hy - 0.97, floor_z + 0.4), (2.0, 0.05, 0.7), M["PhenTre"])
    # lan can mặt trước
    g.cyl((hx - 1.0, hy - 0.9, floor_z + 0.55), (hx - 1.0, hy + 0.9, floor_z + 0.55), 0.035, tre)
    # mái lá 2 lớp, dốc về trước/sau, chùm rơm viền mái
    def roof(cx, cy_, top_z, w, d, pitch, overhang, mat, ridge_axis='Y', rows=3):
        # ridge_axis: trục nóc. Hai mái dốc vuông góc trục nóc
        for side in (-1, 1):
            for r in range(rows):
                run = d / 2 + overhang - r * 0.05
                slope_len = run / math.cos(pitch)
                th = 0.12
                if ridge_axis == 'Y':
                    R = roty(side * pitch)
                    c = Vector((cx + side * run / 2, cy_, top_z - math.tan(pitch) * run / 2 + r * 0.06))
                    g.box(c, (slope_len, w + overhang * 2 - r * 0.02, th), mat, R)
                else:
                    R = rotx(-side * pitch)
                    c = Vector((cx, cy_ + side * run / 2, top_z - math.tan(pitch) * run / 2 + r * 0.06))
                    g.box(c, (w + overhang * 2 - r * 0.02, slope_len, th), mat, R)
            # rơm lòa xòa ở mép mái
            run = d / 2 + overhang
            for k in range(int((w + overhang * 2) / 0.035)):
                t = -(w / 2 + overhang) + k * 0.035 + jit(0.01)
                ln = 0.12 + random.random() * 0.14
                edge_z = top_z - math.tan(pitch) * run + 0.01
                if ridge_axis == 'Y':
                    p0 = Vector((cx + side * (run - 0.02), cy_ + t, edge_z))
                    p1 = p0 + Vector((side * ln * 0.45, jit(0.02), -ln))
                else:
                    p0 = Vector((cx + t, cy_ + side * (run - 0.02), edge_z))
                    p1 = p0 + Vector((jit(0.02), side * ln * 0.45, -ln))
                g.cyl(p0, p1, 0.011, mat, segs=4, cap=False)
        # bó nóc
        if ridge_axis == 'Y':
            g.tube([Vector((cx, cy_ - w / 2 - overhang, top_z + 0.08)), Vector((cx, cy_ + w / 2 + overhang, top_z + 0.08))], 0.12, mat, segs=10)
        else:
            g.tube([Vector((cx - w / 2 - overhang, cy_, top_z + 0.08)), Vector((cx + w / 2 + overhang, cy_, top_z + 0.08))], 0.12, mat, segs=10)
    roof(hx, hy, floor_z + 2.55, 2.0, 2.0, math.radians(38), 0.45, M["MaiLa"], 'Y')
    # bàn nhỏ + sổ dày + phấn trong chòi
    g.box((hx - 0.3, hy - 0.2, floor_z + 0.4), (0.7, 0.5, 0.05), go)
    for (dx, dy) in ((-0.3, -0.2), (0.3, -0.2), (-0.3, 0.2), (0.3, 0.2)):
        g.box((hx - 0.3 + dx * 0.9, hy - 0.2 + dy * 0.9, floor_z + 0.2), (0.05, 0.05, 0.4), go)
    g.box((hx - 0.3, hy - 0.2, floor_z + 0.47), (0.34, 0.26, 0.09), M["SoGiay"])
    g.box((hx - 0.3, hy - 0.2, floor_z + 0.517), (0.35, 0.27, 0.01), M["VaiBia"])
    lantern(g, (hx - 1.05, hy - 0.95, floor_z + 1.55), energy=130, name="Den_ChoiGac")
    g.cyl((hx - 1.05, hy - 0.95, floor_z + 1.84), (hx - 1.0, hy - 0.9, floor_z + 2.1), 0.008, M["SatDen"], segs=6)
    # thang tre lên chòi
    for sx in (-1, 1):
        g.cyl((hx - 1.55, hy + sx * 0.25, hz), (hx - 1.1, hy + sx * 0.25, floor_z + 0.05), 0.035, tre, segs=8)
    for k in range(4):
        t = (k + 0.5) / 4
        p = Vector((hx - 1.55 + 0.45 * t, hy, hz + (floor_z - hz) * t))
        g.cyl(p - Vector((0, 0.27, 0)), p + Vector((0, 0.27, 0)), 0.025, tre, segs=6)

    # ----- cột đèn dầu dọc đường làng -----
    for (lx, ly) in ((-1.75, -6.4), (1.9, -12.5), (-1.8, -19.0)):
        lz = H(lx, ly)
        g.cyl((lx, ly, lz - 0.2), (lx + jit(0.03), ly, lz + 2.35), 0.05, tre, segs=8)
        g.cyl((lx, ly, lz + 2.25), (lx + 0.35 * (1 if lx < 0 else -1), ly, lz + 2.3), 0.025, tre, segs=6)
        lantern(g, (lx + 0.33 * (1 if lx < 0 else -1), ly, lz + 1.86), energy=120, name=f"Den_Duong_{ly:.0f}")
        g.cyl((lx + 0.33 * (1 if lx < 0 else -1), ly, lz + 2.15), (lx + 0.35 * (1 if lx < 0 else -1), ly, lz + 2.3), 0.006, M["SatDen"], segs=5)
    # cọc buộc thuyền + cuộn dây
    for (lx, ly) in ((-2.6, -0.6), (2.5, -0.4)):
        lz = H(lx, ly)
        g.cyl((lx, ly, lz - 0.3), (lx, ly, lz + 0.75), 0.09, M["GoSang"], segs=10)
        for k in range(5):
            g.lathe([(0.10, -0.02), (0.12, 0), (0.10, 0.02)], (lx, ly, lz + 0.3 + k * 0.045), day, segs=12)
    # vũng nước phản chiếu đèn + đá/ván lát trước cân (tiền cảnh)
    for (vx, vy, rx, ry) in ((-0.95, -6.5, 0.62, 0.34), (-1.3, -7.8, 0.45, 0.25), (1.35, -7.4, 0.5, 0.28)):
        vz = H(vx, vy) + 0.035
        prof = [(0.0, 0.0)] + [(1.0, 0.0)]
        g.lathe([(0.0, 0.0), (1.0, 0.0)], (vx, vy, vz), M['VungNuoc'], segs=24, R=Matrix.Diagonal((rx, ry, 1.0)) @ rotz(jit(1.0)))
    for k in range(26):
        sx_, sy_ = jit(1.6), -5.2 - random.random() * 4.8
        rr = 0.04 + random.random() ** 2 * 0.1
        g.lathe([(0.0, -0.01), (rr, 0.0), (rr * 0.8, rr * 0.45), (0.0, rr * 0.55)], (sx_, sy_, H(sx_, sy_) - 0.01), M['DaReu'], segs=7, R=rotz(jit(3)) @ Matrix.Diagonal((1.0, 0.6 + random.random() * 0.5, 1.0)))
    # BAO CÁT (bản 2): ông Sáu thử cầu mỗi sáng -> đống bao cạnh cân + 3 bao trên mặt cầu + hàng chắn lũ
    m_fabric("VaiBao", (0.40, 0.31, 0.19), 0.95)
    sphere = [(math.sin(t), -math.cos(t)) for t in np.linspace(0, math.pi, 9)]
    def bao(c, rz, tilt=0.0):
        g.lathe(sphere, c, M["VaiBao"], segs=14, R=rotz(rz) @ rotx(tilt) @ Matrix.Diagonal((0.25, 0.16, 0.095)))
        # túm buộc đầu bao
        e = Vector(c) + rotz(rz) @ Vector((0.25, 0, 0.01))
        g.lathe([(0.0, -0.05), (0.035, -0.03), (0.028, 0.03), (0.0, 0.05)], e, M["Day"], segs=8, R=rotz(rz) @ roty(math.radians(90)))
    # đống bao cạnh cân (trái, phía trước)
    bx0, by0 = -1.62, -3.55
    bz0 = H(bx0, by0)
    lay = [(0, 0, 0), (0.0, 0.36, 0), (0.0, 0.72, 0), (0.0, 0.18, 1), (0.0, 0.54, 1), (0.0, 0.36, 2)]
    for (dx, dy, lv) in lay:
        bao((bx0 + dx + jit(0.04), by0 + dy, bz0 + 0.085 + lv * 0.17), math.radians(90) + jit(0.15))
    bao((bx0 + 0.45, by0 - 0.35, bz0 + 0.07), jit(0.5), tilt=0.12)
    # 3 bao thử tải nằm trên mặt cầu ngay sau cổng
    for k, yy in enumerate((0.25, 0.75, 1.3)):
        bao((deck_x(yy) + jit(0.2), yy, deck_z(yy) + 0.12), jit(0.4))
    # hàng chắn lũ hai bên chân cổng
    for k in range(8):
        sx = -1 if k < 4 else 1
        bao((sx * (1.85 + (k % 4) * 0.48), -1.0 + jit(0.05), gz + 0.09), jit(0.15))
    return g.done(C_SET, bevel=0.012)

# =====================================================================
# Nhà lá (làng + nhà mẹ)
# =====================================================================
def house(name, cx, cy, ang, w=6.0, d=4.2, wall_h=2.3, wall_mat="VachDat", poor=False, coll_=None, door_light=110,
          stilt_floor=None, interior=False, porch=1.3, pitch_deg=40, porch_lamp=None):
    g = MB(name)
    R = rotz(ang)
    gz = min(H(cx + dx, cy + dy) for dx in (-w / 2, w / 2) for dy in (-d / 2, d / 2))
    if stilt_floor is not None:
        gz = stilt_floor - 0.3          # P(.., 0.3) = mặt sàn
    base = Vector((cx, cy, gz))
    def P(x, y, z): return base + R @ Vector((x, y, z))
    wm = M[wall_mat]
    fy = -d / 2
    if stilt_floor is None:
        # nền đất nện
        g.box(P(0, 0, 0.12), (w + 0.6, d + 0.6, 0.4), M["Da"] if not poor else M["VachDat"], R)
    else:
        # NHÀ SÀN VEN SÔNG: sàn tre nguyên cây, có khe hở nhìn xuống nước
        xl, xr = -w / 2 - 0.95, w / 2 + 0.35          # bên trái rộng = lối đi từ bờ ra hiên
        y0, y1 = fy - porch - 0.3, d / 2 + 0.25
        yy = y0
        while yy < y1:
            g.cyl(P(xl, yy, 0.27), P(xr, yy + jit(0.01), 0.27), 0.032 + jit(0.004), M["Tre"] if random.random() > 0.3 else M["TreGia"], segs=7)
            yy += 0.105 + random.random() * 0.012      # khe ~4–5 cm: nhìn thấy nước dưới sàn
        for xx in (xl + 0.1, -w / 2, 0.0, w / 2, xr - 0.1):   # dầm đỡ sàn
            g.cyl(P(xx, y0 - 0.1, 0.19), P(xx, y1 + 0.1, 0.19), 0.06, M["TreGia"], segs=8)
        # cọc sàn xuống tận đáy
        for xx in (xl + 0.1, -w / 2, -w / 6, w / 6, w / 2, xr - 0.1):
            for yy in (y0 + 0.1, fy, 0.25, y1 - 0.1):
                top = P(xx, yy, 0.16)
                gb = H(top.x, top.y)
                g.cyl(Vector((top.x + jit(0.04), top.y + jit(0.04), gb - 0.4)), top, 0.065 + jit(0.008), M["TreGia"], segs=8)
        # giằng chéo hàng cọc trước
        for (xa, xb) in ((-w / 2, -w / 6), (w / 6, w / 2)):
            a, b_ = P(xa, y0 + 0.1, 0.1), P(xb, y0 + 0.1, -1.4)
            g.cyl(a, b_, 0.04, M["TreGia"], segs=6)
        # thang tre từ hiên xuống nước (rửa ráy, buộc thúng)
        lx = w / 2 - 0.9
        top_y = y0 + 0.05
        for sx in (-0.22, 0.22):
            g.cyl(P(lx + sx, top_y, 0.27), P(lx + sx, top_y - 0.55, 0.27 - (stilt_floor + 0.35)), 0.03, M["TreGia"], segs=6)
        lantern(None, P(lx + 0.26, top_y - 0.25, -0.75 - (stilt_floor - 1.5)), energy=70, name=f"Den_ChanThang_{name}")
        for k in range(5):
            t = (k + 0.6) / 5.5
            g.cyl(P(lx - 0.22, top_y - 0.55 * t, 0.27 - (stilt_floor + 0.35) * t), P(lx + 0.22, top_y - 0.55 * t, 0.27 - (stilt_floor + 0.35) * t), 0.022, M["Tre"], segs=6)
        # bậc gỗ từ đất lên lối đi bên trái
        bk = P(xl + 0.45, y1 - 0.2, 0.0)
        gb = H(bk.x, bk.y)
        for k in range(2):
            g.box(Vector((bk.x, bk.y + 0.35 + k * 0.3, gb + 0.06 + k * 0.14)), (0.8, 0.3, 0.12 + k * 0.28), M["GoSang"], R)
    # tường: mặt trước (-y) có cửa + 2 cửa sổ
    door_w, door_h = 1.0, 1.85
    win_w, win_h, win_z = 0.8, 0.7, 1.25
    # khoét bằng các mảng
    segs_x = [(-w / 2, -w / 2 + 0.6), (-w / 2 + 0.6 + win_w, -door_w / 2), (door_w / 2, w / 2 - 0.6 - win_w), (w / 2 - 0.6, w / 2)]
    for (x0, x1) in segs_x:
        g.box(P((x0 + x1) / 2, fy, 0.3 + wall_h / 2), (x1 - x0, 0.14, wall_h), wm, R)
    for xc in (-w / 2 + 0.6 + win_w / 2, w / 2 - 0.6 - win_w / 2):
        g.box(P(xc, fy, 0.3 + (win_z - win_h / 2) / 2), (win_w, 0.14, win_z - win_h / 2), wm, R)
        top0 = win_z + win_h / 2
        g.box(P(xc, fy, 0.3 + (top0 + wall_h) / 2), (win_w, 0.14, wall_h - top0), wm, R)
        # ô cửa sổ sáng + chấn song tre
        g.box(P(xc, fy + 0.05, 0.3 + win_z), (win_w, 0.02, win_h), M["CuaSoAm"] if not poor else M["CuaSoMe"], R, jitter_uv=False)
        for k in range(5):
            xx = xc - win_w / 2 + (k + 0.5) * win_w / 5
            g.cyl(P(xx, fy - 0.03, 0.3 + win_z - win_h / 2), P(xx, fy - 0.03, 0.3 + win_z + win_h / 2), 0.02, M["Tre"], segs=6)
        g.box(P(xc, fy - 0.05, 0.3 + win_z - win_h / 2 - 0.04), (win_w + 0.2, 0.1, 0.07), M["Go"], R)
        g.box(P(xc, fy - 0.05, 0.3 + win_z + win_h / 2 + 0.04), (win_w + 0.2, 0.1, 0.07), M["Go"], R)
    g.box(P(0, fy, 0.3 + (door_h + wall_h) / 2), (door_w, 0.14, wall_h - door_h), wm, R)
    # lòng cửa sáng ấm (nhà có nội thất thì để cửa mở, thấy trong nhà)
    if not interior:
        g.box(P(0, fy + 0.25, 0.3 + door_h / 2), (door_w, 0.02, door_h), M["CuaSoAm"] if not poor else M["CuaSoMe"], R, jitter_uv=False)
    else:
        # cánh cửa phên mở hé
        hinge = P(-door_w / 2, fy - 0.02, 0.3)
        Rd = R @ rotz(math.radians(-70))
        g.box(hinge + Rd @ Vector((door_w * 0.48, 0, door_h / 2)), (door_w * 0.95, 0.04, door_h - 0.05), M["PhenTre"], Rd)
        # sàn trong nhà phủ chiếu cũ chỗ giường; CHÕNG TRE GÃY MỘT CHÂN
        bc = Vector((0.75, d / 2 - 0.62, 0.0))
        bw, bd, bh = 1.85, 0.85, 0.45
        tilt = math.radians(4)
        Rb = R @ roty(tilt)
        top_c = P(bc.x, bc.y, 0.3 + bh)
        for k in range(12):                              # nan mặt chõng
            yy_ = -bd / 2 + (k + 0.5) * bd / 12
            g.cyl(top_c + Rb @ Vector((-bw / 2, yy_, 0)), top_c + Rb @ Vector((bw / 2, yy_, 0)), 0.024, M["Tre"], segs=6)
        for sy in (-1, 1):                               # khung dọc
            g.cyl(top_c + Rb @ Vector((-bw / 2 - 0.05, sy * bd / 2, -0.04)), top_c + Rb @ Vector((bw / 2 + 0.05, sy * bd / 2, -0.04)), 0.035, M["TreGia"], segs=8)
        for (sx, sy) in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
            top_leg = top_c + Rb @ Vector((sx * (bw / 2 - 0.08), sy * (bd / 2 - 0.02), -0.05))
            if (sx, sy) == (1, -1):
                # chân gãy: cụt, cạnh đó kê 2 viên gạch
                g.cyl(top_leg, top_leg - Vector((0, 0, 0.17)), 0.032, M["TreGia"], segs=8)
                stub = P(bc.x + sx * (bw / 2 - 0.08), bc.y + sy * (bd / 2 - 0.02), 0.3)
                g.cyl(stub, stub + Vector((jit(0.03), 0.02, 0.13)), 0.032, M["TreGia"], segs=8)
                for k in range(2):
                    g.box(stub + R @ Vector((0.18, 0.0, 0.04 + k * 0.075)), (0.2, 0.1, 0.07), M["Gom"], R @ rotz(jit(0.3)))
            else:
                g.cyl(top_leg, Vector((top_leg.x, top_leg.y, base.z + 0.3)), 0.032, M["TreGia"], segs=8)
        # chiếu cói + gối
        g.box(top_c + Rb @ Vector((0.05, 0, 0.03)), (bw - 0.2, bd - 0.1, 0.012), M["PhenTre"], Rb)
        g.box(top_c + Rb @ Vector((-bw / 2 + 0.3, 0, 0.08)), (0.38, 0.5, 0.1), M["VaiBia"], Rb)
        # bàn con + ĐÈN DẦU + HŨ TIỀN TIẾT KIỆM ở đầu giường
        tc = P(-0.55, d / 2 - 0.45, 0.0)
        g.box(tc + Vector((0, 0, 0.3 + 0.52)), (0.5, 0.4, 0.04), M["Go"], R)
        for (sx, sy) in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
            g.box(tc + R @ Vector((sx * 0.2, sy * 0.15, 0.3 + 0.26)), (0.04, 0.04, 0.52), M["Go"], R)
        lamp = tc + R @ Vector((0.08, 0.0, 0.3 + 0.54))
        g.lathe([(0.0, 0.0), (0.07, 0.0), (0.075, 0.03), (0.05, 0.08), (0.02, 0.1), (0.0, 0.1)], lamp, M["KinhDen"], segs=14)
        g.lathe([(0.02, 0.1), (0.035, 0.14), (0.04, 0.2), (0.025, 0.25), (0.022, 0.27)], lamp, M["KinhDen"], segs=12)
        point_light(f"Den_Dau_{name}", lamp + Vector((0, 0, 0.36)), 38, (1.0, 0.55, 0.2), 0.04)
        # hũ sành nâu, nắp gỗ có khe bỏ tiền, buộc lạt đỏ
        jar = tc + R @ Vector((-0.55, 0.05, 0.3))
        g.lathe([(0.0, 0.0), (0.12, 0.0), (0.16, 0.06), (0.17, 0.14), (0.15, 0.22), (0.1, 0.27), (0.09, 0.29), (0.1, 0.3), (0.0, 0.3)], jar, M["SanhNau"], segs=20)
        g.lathe([(0.0, 0.3), (0.105, 0.3), (0.105, 0.33), (0.0, 0.335)], jar, M["Go"], segs=16)
        g.box(jar + Vector((0, 0, 0.336)), (0.07, 0.012, 0.004), M["SonDen"], R)
        g.lathe([(0.093, 0.255), (0.098, 0.27), (0.093, 0.285)], jar, M["SonDo"], segs=16)
        for k in range(3):                               # vài đồng hào rơi cạnh hũ
            cpos = jar + R @ Vector((0.22 + k * 0.05, -0.12 + jit(0.04), 0.002 + k * 0.004))
            g.lathe([(0.0, 0.0), (0.022, 0.0), (0.022, 0.004), (0.0, 0.004)], cpos, M["DongThau"], segs=12)
    for sx in (-1, 1):
        g.box(P(sx * (door_w / 2 + 0.05), fy - 0.04, 0.3 + door_h / 2), (0.1, 0.12, door_h), M["Go"], R)
    g.box(P(0, fy - 0.04, 0.3 + door_h + 0.05), (door_w + 0.3, 0.12, 0.1), M["Go"], R)
    # tường sau + hai hồi
    g.box(P(0, d / 2, 0.3 + wall_h / 2), (w, 0.14, wall_h), wm, R)
    for sx in (-1, 1):
        g.box(P(sx * w / 2, 0, 0.3 + wall_h / 2), (0.14, d, wall_h), wm, R)
        # hồi tam giác
        for k in range(6):
            hh = (1.0 - k / 6) * 1.6
            g.box(P(sx * w / 2, 0, 0.3 + wall_h + (k + 0.5) * 1.6 / 6), (0.13, d * (1.0 - (k + 0.5) / 6) , 1.6 / 6), wm, R)
    # cột hiên trước
    for k in range(4):
        xx = -w / 2 + 0.2 + k * (w - 0.4) / 3
        g.cyl(P(xx, fy - porch, 0.25), P(xx + jit(0.03), fy - porch, 0.3 + wall_h - 0.25), 0.08, M["Tre"] if poor else M["Go"], segs=8)
        if stilt_floor is None:
            g.box(P(xx, fy - porch, 0.08), (0.25, 0.25, 0.16), M["Da"], R)
    g.box(P(0, fy - porch, 0.3 + wall_h - 0.2), (w + 0.4, 0.14, 0.14), M["Go"], R)
    # mái lá: nóc dọc trục x (dài), dốc trước rất dài che hiên
    ridge_z = 0.3 + wall_h + 1.6
    pitch = math.radians(pitch_deg)
    for side in (-1, 1):
        run = d / 2 + (porch + 0.5 if side < 0 else 0.6)
        slope_len = run / math.cos(pitch)
        for r in range(3):
            c = P(0, side * run / 2, ridge_z - math.tan(pitch) * run / 2 + 0.07 + r * 0.06)
            g.box(c, (w + 1.0 - r * 0.05, slope_len - r * 0.08, 0.14), M["MaiLaCu"] if poor else M["MaiLa"], R @ rotx(-side * pitch))
        edge_z = ridge_z - math.tan(pitch) * run + 0.05
        for k in range(int((w + 1.0) / 0.04)):
            t = -(w + 1.0) / 2 + k * 0.04 + jit(0.012)
            ln = 0.14 + random.random() * 0.18
            p0 = P(t, side * (run - 0.02), edge_z)
            p1 = p0 + R @ Vector((jit(0.02), side * ln * 0.5, -ln))
            g.cyl(p0, p1, 0.012, M["MaiLaCu"] if poor else M["MaiLa"], segs=4, cap=False)
    g.tube([P(-(w + 1.0) / 2, 0, ridge_z + 0.12), P((w + 1.0) / 2, 0, ridge_z + 0.12)], 0.14, M["MaiLaCu"] if poor else M["MaiLa"], segs=10)
    # đồ hiên: lu nước, nong tre dựng, bó củi
    g.lathe([(0, 0), (0.22, 0.02), (0.33, 0.25), (0.33, 0.45), (0.22, 0.68), (0.2, 0.72), (0.23, 0.75), (0.0, 0.73)], P(w / 2 - 0.4, fy - 0.6, 0.3), M["Gom"], segs=18)
    if stilt_floor is None:
        g.lathe([(0, 0), (0.6, 0.0), (0.62, 0.05), (0.0, 0.05)], P(-w / 2 + 0.6, fy - 0.25, 0.95), M["PhenTre"], segs=24, R=R @ rotx(math.radians(80)))
    for k in range(10):
        g.cyl(P(-w / 2 - 0.25, -0.8 + k * 0.07 + jit(0.02), 0.35 + (k % 3) * 0.12), P(-w / 2 - 0.25 + jit(0.1), 0.6 + k * 0.07, 0.35 + (k % 3) * 0.12), 0.04, M["GoSang"], segs=6)
    # đèn treo hiên
    if not poor:
        lantern(g, P(0.9, fy - porch + 0.1, 0.3 + wall_h - 0.65), energy=90, name=f"Den_{name}")
    elif porch_lamp:
        lantern(g, P(w / 2 - 0.55, fy - porch + 0.12, 0.3 + wall_h - 0.75), energy=porch_lamp, name=f"Den_Hien_{name}")
    ob = g.done(coll_ or C_TT, bevel=0.01)
    # đèn trong nhà hắt ra cửa
    point_light(f"Den_Trong_{name}", P(0, fy - 0.5, 1.55), door_light, (1.0, 0.55, 0.2), 0.25)
    if stilt_floor is not None:
        # ánh đèn dầu lọt qua khe sàn tre, kẻ vạch sáng xuống mặt nước/đáy sông
        ld = bpy.data.lights.new(f"Den_KheSan_{name}", 'SPOT')
        ld.energy = 260; ld.color = (1.0, 0.58, 0.24); ld.shadow_soft_size = 0.015
        ld.spot_size = math.radians(150); ld.spot_blend = 0.35
        lo = bpy.data.objects.new(f"Den_KheSan_{name}", ld)
        lo.location = P(0.2, fy - 0.45, 0.62)
        lo.rotation_euler = (0, 0, 0)          # spot mặc định chiếu xuống -Z
        C_DEN.objects.link(lo); LIGHTS.append(lo)
    return ob

# =====================================================================
# Cây: bụi tre, chuối, cỏ sậy
# =====================================================================
def m_leaf(name, c1, c2):
    m, nt, b, o = mat_new(name)
    uv, s = uvsep(nt)
    r = objinfo_rand(nt)
    n = noise_tex(nt, comb(nt, s.outputs[0], s.outputs[1], r), 6.0, 3, 0.5)
    col = mixc(nt, n.outputs[0], c1, c2)
    L(nt, col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.55
    b.inputs['Subsurface Weight'].default_value = 0.0
    tr = N(nt, 'ShaderNodeBsdfTranslucent'); tr.inputs['Color'].default_value = (0.15, 0.25, 0.06, 1)
    mix = N(nt, 'ShaderNodeMixShader'); mix.inputs[0].default_value = 0.3
    L(nt, b.outputs[0], mix.inputs[1]); L(nt, tr.outputs[0], mix.inputs[2]); L(nt, mix.outputs[0], o.inputs['Surface'])
    M[name] = m
    return m

def bamboo_clump(g, cx, cy, n=16, hmin=7.0, hmax=11.0, spread=1.2):
    gz = H(cx, cy)
    for i in range(n):
        a = random.random() * math.tau
        rr = random.random() * spread
        bx, by = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        ht = hmin + random.random() * (hmax - hmin)
        lean = 0.08 + 0.25 * rr / spread + random.random() * 0.1
        dirx, diry = math.cos(a), math.sin(a)
        pts = []
        for k in range(10):
            t = k / 9
            bend = lean * t + 0.35 * t ** 2.2
            pts.append(Vector((bx + dirx * bend * ht * 0.45, by + diry * bend * ht * 0.45, gz - 0.2 + ht * t * (1 - 0.18 * t ** 2))))
        radii = [0.06 * (1 - 0.6 * k / 9) for k in range(10)]
        g.tube(pts, radii, M["TreXanh"], segs=7)
        # cành lá ở 55% trên
        for k in range(5, 10):
            p = pts[k] if k < 10 else pts[-1]
            for c in range(4):
                ca = random.random() * math.tau
                cdir = Vector((math.cos(ca) * 0.8 + dirx * 0.4, math.sin(ca) * 0.8 + diry * 0.4, 0.15 + random.random() * 0.2)).normalized()
                for lf in range(7):
                    base = p + cdir * (0.15 + lf * 0.12)
                    ld = (cdir + Vector((jit(0.6), jit(0.6), -0.9 - random.random() * 0.6))).normalized()
                    side = ld.cross(Vector((0, 0, 1)))
                    if side.length < 1e-3: side = Vector((1, 0, 0))
                    side.normalize()
                    ln = 0.24 + random.random() * 0.12
                    g.strip([base, base + ld * ln * 0.5, base + ld * ln], [0.01, 0.05, 0.004], side, M["LaTre"])

def banana(g, cx, cy, ht=2.6):
    gz = H(cx, cy)
    pts = [Vector((cx + jit(0.05) * k, cy + jit(0.05) * k, gz - 0.1 + ht * k / 6)) for k in range(7)]
    g.tube(pts, [0.16 - 0.06 * k / 6 for k in range(7)], M["ThanChuoi"], segs=10)
    top = pts[-1]
    for i in range(8):
        a = i / 8 * math.tau + jit(0.3)
        d = Vector((math.cos(a), math.sin(a), 0))
        up = 0.9 - random.random() * 0.5
        ln = 1.6 + random.random() * 0.6
        rib = []
        for k in range(8):
            t = k / 7
            rib.append(top + d * ln * t + Vector((0, 0, up * t * 1.2 - 1.5 * t * t * (1 if up < 0.6 else 0.6))))
        side = d.cross(Vector((0, 0, 1))).normalized()
        wds = [0.05, 0.4, 0.55, 0.6, 0.58, 0.5, 0.35, 0.05]
        g.strip(rib, wds, side, M["LaChuoi"])
        g.tube(rib, 0.018, M["ThanChuoi"], segs=5, cap=False)

def reeds(g, x, y, n=10, hmin=0.7, hmax=1.6):
    z = H(x, y)
    for i in range(n):
        bx, by = x + jit(0.25), y + jit(0.25)
        ht = hmin + random.random() * (hmax - hmin)
        d = Vector((jit(1), jit(1), 0)).normalized() if True else None
        lean = 0.15 + random.random() * 0.35
        pts = [Vector((bx, by, z - 0.05)) + d * (lean * ht * (k / 3) ** 2) + Vector((0, 0, ht * k / 3)) for k in range(4)]
        side = d.cross(Vector((0, 0, 1))).normalized()
        if side.length < 1e-3: side = Vector((1, 0, 0))
        g.strip(pts, [0.03, 0.025, 0.015, 0.002], side, M["Say"])
        if random.random() < 0.35:   # bông sậy
            tip = pts[-1]
            g.strip([tip, tip + d * 0.05 + Vector((0, 0, 0.18))], [0.05, 0.01], side, M["BongSay"])

def grass_tuft(g, x, y, n=6):
    z = H(x, y)
    for i in range(n):
        bx, by = x + jit(0.12), y + jit(0.12)
        ht = 0.18 + random.random() * 0.3
        d = Vector((jit(1), jit(1), 0)).normalized()
        pts = [Vector((bx, by, z - 0.02)), Vector((bx, by, z)) + d * 0.04 + Vector((0, 0, ht * 0.55)), Vector((bx, by, z)) + d * 0.14 + Vector((0, 0, ht))]
        side = d.cross(Vector((0, 0, 1))).normalized()
        if side.length < 1e-3: side = Vector((1, 0, 0))
        g.strip(pts, [0.025, 0.018, 0.002], side, M["Co"])

def build_vegetation():
    m_leaf("LaTre", (0.07, 0.14, 0.04), (0.13, 0.22, 0.06))
    m_leaf("LaChuoi", (0.08, 0.17, 0.05), (0.16, 0.26, 0.08))
    m_simple("ThanChuoi", (0.22, 0.25, 0.12), 0.6, nscale=12)
    m_leaf("Say", (0.12, 0.16, 0.06), (0.30, 0.28, 0.12))
    m_leaf("Co", (0.05, 0.10, 0.03), (0.12, 0.17, 0.05))
    m_simple("BongSay", (0.55, 0.50, 0.40), 0.9, emit=(0.6, 0.6, 0.65), estr=0.03, nscale=50)
    g = MB("BuiTre")
    for (cx, cy, n) in ((-6.8, -1.6, 16), (-21, -5, 16), (-11, -22, 14), (8.2, -1.2, 14), (23, -6, 16), (13, -23, 12),
                        (-7.5, 58, 18), (12.5, 59, 18), (3.0, 65, 16), (-17, 56, 16), (22, 57, 16), (-28, 62, 14), (30, 64, 14),
                        (-30, -12, 14), (31, -9, 14), (11.2, 48.4, 14)):
        bamboo_clump(g, cx, cy, n)
    g.done(C_TT, recalc=False)
    g = MB("CayChuoi")
    for (cx, cy) in ((-4.4, -9.4), (6.0, -4.2), (-11.0, -3.6), (7.5, 53.0), (-1.8, 55.8), (10.6, 58.2)):
        banana(g, cx, cy, 2.4 + random.random() * 0.8)
    g.done(C_TT, recalc=False)
    g = MB("CoSay")
    cnt = 0
    for i in range(9000):
        x = random.uniform(-55, 55); y = random.uniform(-14, 60)
        h = H(x, y)
        if -0.35 < h < 0.9 and not (abs(x - deck_x(y)) < 1.6 and -3 < y < 49) \
                and not (-8.2 < x < -1.5 and -2.2 < y < 7.0) and not (2.6 < x < 9.6 and 40.5 < y < 48.6):
            reeds(g, x, y, n=random.randint(5, 11))
            cnt += 1
        if cnt > 900: break
    for i in range(30000):
        x = random.uniform(-40, 40); y = random.uniform(-30, 70)
        h = H(x, y)
        if h > 1.0 and abs(x) > 1.35 and not (-5.2 < y < -3.4 and abs(x) < 1.2) \
                and not (-8.2 < x < -1.5 and -2.2 < y < 7.0) and not (2.6 < x < 9.6 and 40.5 < y < 48.6) \
                and not (-2.4 < x < -0.9 and -4.2 < y < -2.6) \
                and not (-4.6 < x < -1.9 and -4.9 < y < -1.8 and abs((x + 2.35) * 2.6 + (y + 4.55) * 1.9) < 99):
            grass_tuft(g, x, y, n=5)
    g.done(C_TT, recalc=False)

# =====================================================================
# Lòng sông: hàng nghìn quả cân đồng phát sáng (instancing GN)
# =====================================================================
def build_weights():
    # quả cân gốc (r≈0.1m)
    g = MB("QuaCan_Goc")
    prof = [(0.0, 0.0), (0.10, 0.0), (0.106, 0.012), (0.106, 0.095), (0.096, 0.118), (0.05, 0.13), (0.036, 0.15),
            (0.055, 0.172), (0.058, 0.195), (0.04, 0.218), (0.0, 0.226)]
    g.lathe(prof, (0, 0, 0), M["DongThauSang"], segs=20)
    src = g.done(C_SET, bevel=0.0, recalc=True)
    # vật liệu riêng: phát sáng theo thuộc tính "glow" của từng instance
    m, nt, b, o = mat_new("QuaCanPhatSang")
    tc = N(nt, 'ShaderNodeTexCoord')
    n1 = noise_tex(nt, tc.outputs['Object'], 30.0, 4, 0.6)
    b.inputs['Base Color'].default_value = (0.80, 0.50, 0.16, 1)
    b.inputs['Metallic'].default_value = 0.95
    L(nt, math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', n1.outputs[0], 0.25), 0.18), b.inputs['Roughness'])
    b.inputs['Emission Color'].default_value = (1.0, 0.47, 0.1, 1)
    at = N(nt, 'ShaderNodeAttribute'); at.attribute_type = 'INSTANCER'; at.attribute_name = 'glow'
    sepo = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sepo.inputs[0])
    topk = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', sepo.outputs[2], 3.2), 0.12, clamp=True)
    lw = N(nt, 'ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
    rim = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', lw.outputs['Facing'], 0.8), 0.45)
    L(nt, math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', at.outputs['Fac'], topk), rim), b.inputs['Emission Strength'])
    src.data.materials.clear(); src.data.materials.append(m)
    src.hide_render = True; src.hide_viewport = True
    # điểm rải
    co, rot, scl, glow = [], [], [], []
    random.seed(214)
    def add_pt(x, y):
        z = H(x, y)
        if z > -1.15: return False
        tip = random.random() < 0.28
        rx = (math.radians(85 + jit(10)) if tip else jit(0.15))
        co.append((x, y, z + (0.08 if tip else -0.015)))
        rot.append((rx, jit(0.1), random.random() * math.tau))
        s = 1.25 + random.random() ** 2 * 1.4
        scl.append(s)
        gl = 0.06 + (random.random() ** 4) * 1.4
        glow.append(gl)
        return True
    # (bản 2) quả cân KÊ SÁT QUANH CHÂN CỌC CẦU: manh mối gài cho twist
    n_pile = 0
    for (pb_, pt_) in PILES:
        gzp = H(pb_.x, pb_.y)
        if gzp > -1.15: continue
        n_pile += 1
        for i in range(120):
            a = random.random() * math.tau
            r = 0.13 + abs(random.gauss(0.0, 0.5))
            x, y = pb_.x + math.cos(a) * r, pb_.y + math.sin(a) * r
            if not add_pt(x, y): continue
            # chồng lên nhau, tì vào cọc: càng sát cọc càng chất cao
            stack = max(0.0, 0.45 - r) * (0.3 + random.random() * 0.7)
            cx_, cy_, cz_ = co[-1]
            co[-1] = (cx_, cy_, cz_ + stack)
            glow[-1] = 0.06 + random.random() ** 4 * 0.8
    # vài quả lăn lẻ ngoài lòng sông (thưa, mờ)
    for i in range(700):
        if add_pt(random.uniform(-30, 30), random.uniform(3, 45)):
            glow[-1] *= 0.6
    print("cọc có quả cân:", n_pile)
    me = bpy.data.meshes.new("QuaCan_Diem")
    me.from_pydata(co, [], [])
    a1 = me.attributes.new("rot", 'FLOAT_VECTOR', 'POINT'); a1.data.foreach_set('vector', np.array(rot, dtype=np.float32).ravel())
    a2 = me.attributes.new("scl", 'FLOAT', 'POINT'); a2.data.foreach_set('value', np.array(scl, dtype=np.float32))
    a3 = me.attributes.new("glow", 'FLOAT', 'POINT'); a3.data.foreach_set('value', np.array(glow, dtype=np.float32))
    ob = bpy.data.objects.new("QuaCan_DaySong", me); link(ob, C_SET)
    instancer(ob, src, "RaiQuaCan")
    # 3 quả cân lớn khắc chữ (cận dưới cầu)
    m_brass("DongThauKhac", emit=0.12, rough=0.26)
    hero = MB("QuaCan_KhacChu")
    texts = ["Anh đẹp trai quá", "Con học giỏi lắm", "Nhà mình không nghèo", "Bố sắp về"]
    hp = min(PILES, key=lambda p: abs(p[0].y - 24.6) + (0 if p[0].x < 0 else 5))[0]
    spots = [(hp.x - 0.55, hp.y - 0.5), (hp.x - 0.7, hp.y + 0.4), (hp.x + 0.15, hp.y + 0.75), (hp.x - 1.3, hp.y - 0.05)]
    for (x, y), t in zip(spots, texts):
        z = H(x, y)
        sc_ = 4.2
        hero.lathe([(px * sc_, pz * sc_ * 0.55) for (px, pz) in prof], (x, y, z - 0.02), M["DongThauKhac"], segs=36)
        text_obj("Chu_" + t, t, FONT_BOLD, 0.085, (x, y, z - 0.02 + 0.095 * sc_ * 0.55 + 0.002), (0, 0, math.radians(-90 + jit(15))), M["ChuKhacSang"], 0.002, coll_=C_SET)
    hero.done(C_SET)
    print("quả cân:", len(co))
    return ob

def instancer(ob, src, gname):
    ng = bpy.data.node_groups.new(gname, 'GeometryNodeTree')
    ng.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
    gi = ng.nodes.new('NodeGroupInput'); go_ = ng.nodes.new('NodeGroupOutput')
    oi = ng.nodes.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = src
    iop = ng.nodes.new('GeometryNodeInstanceOnPoints')
    nr = ng.nodes.new('GeometryNodeInputNamedAttribute'); nr.data_type = 'FLOAT_VECTOR'; nr.inputs['Name'].default_value = 'rot'
    ns = ng.nodes.new('GeometryNodeInputNamedAttribute'); ns.data_type = 'FLOAT'; ns.inputs['Name'].default_value = 'scl'
    ng.links.new(gi.outputs[0], iop.inputs['Points'])
    ng.links.new(oi.outputs['Geometry'], iop.inputs['Instance'])
    ng.links.new(nr.outputs['Attribute'], iop.inputs['Rotation'])
    ng.links.new(ns.outputs['Attribute'], iop.inputs['Scale'])
    ng.links.new(iop.outputs['Instances'], go_.inputs[0])
    mod = ob.modifiers.new("GN", 'NODES'); mod.node_group = ng

def build_hyacinth():
    # (đẹp hơn) LỤC BÌNH trôi ven bờ, mắc vào chân cọc cầu, quanh nhà sàn mẹ và bến đò
    m_simple("LaLucBinh", (0.05, 0.16, 0.035), 0.28, noise_amt=0.3, nscale=7)
    m_simple("CuongLucBinh", (0.12, 0.22, 0.07), 0.4, noise_amt=0.2, nscale=12)
    m_simple("HoaLucBinh", (0.52, 0.42, 0.82), 0.5, emit=(0.5, 0.42, 0.85), estr=0.05, noise_amt=0.15, nscale=25)
    sphere = [(math.sin(t), -math.cos(t)) for t in np.linspace(0, math.pi, 7)]
    srcs = []
    for variant in (0, 1):
        g = MB(f"LucBinh_Goc_{variant}")
        n = 7
        for k in range(n):
            a = k * math.tau / n + jit(0.25)
            Rz = rotz(a)
            g.lathe(sphere, Rz @ Vector((0.055, 0, 0.03)), M["CuongLucBinh"], segs=8, R=Rz @ Matrix.Diagonal((0.05, 0.028, 0.028)))
            tilt = math.radians(48 + jit(14))
            g.lathe(sphere, Rz @ Vector((0.115, 0, 0.1)), M["LaLucBinh"], segs=10, R=Rz @ roty(-tilt) @ Matrix.Diagonal((0.075, 0.065, 0.009)))
        if variant == 1:
            g.cyl((0, 0, 0.04), (0.01, 0, 0.34), 0.008, M["CuongLucBinh"], segs=5)
            for k in range(8):
                a = k * 2.4
                g.lathe(sphere, (0.028 * math.cos(a), 0.028 * math.sin(a), 0.2 + k * 0.018), M["HoaLucBinh"], segs=6, R=Matrix.Diagonal((0.024, 0.024, 0.014)))
        src = g.done(C_TT, recalc=True); src.hide_render = True; src.hide_viewport = True
        srcs.append(src)
    pts = [[], []]
    def add(x, y):
        v = 1 if random.random() < 0.3 else 0
        pts[v].append(((x, y, 0.01), (jit(0.06), jit(0.06), random.random() * math.tau), 0.8 + random.random() * 0.8))
    random.seed(77)
    # bè ven bờ (theo mảng noise)
    tries = 0
    while len(pts[0]) + len(pts[1]) < 1300 and tries < 60000:
        tries += 1
        x = random.uniform(-45, 45); y = random.uniform(2, 47)
        h = H(x, y)
        if not (-1.4 < h < -0.05): continue
        if noise.noise(Vector((x * 0.09, y * 0.09, 7.0))) < 0.05: continue
        if abs(x - deck_x(y)) < 1.3: continue
        add(x, y)
    # mắc vào chân cọc (bên thượng nguồn)
    for (pb_, pt_) in PILES:
        if H(pb_.x, pb_.y) > 0.0 or random.random() < 0.45: continue
        for k in range(random.randint(3, 8)):
            a = random.uniform(-0.6, 0.6) + (math.pi if pb_.x < 0 else 0.0)
            r = 0.25 + random.random() * 0.6
            add(pb_.x + math.cos(a) * r, pb_.y + math.sin(a) * r)
    # quanh chân nhà sàn của mẹ và bến đò
    for k in range(40):
        add(random.uniform(3.2, 9.0), random.uniform(40.6, 42.8))
    for k in range(18):
        add(random.uniform(-6.5, -2.6), random.uniform(3.0, 6.5))
    for v in (0, 1):
        co = [p[0] for p in pts[v]]
        me = bpy.data.meshes.new(f"LucBinh_Diem_{v}"); me.from_pydata(co, [], [])
        a1 = me.attributes.new("rot", 'FLOAT_VECTOR', 'POINT'); a1.data.foreach_set('vector', np.array([p[1] for p in pts[v]], dtype=np.float32).ravel())
        a2 = me.attributes.new("scl", 'FLOAT', 'POINT'); a2.data.foreach_set('value', np.array([p[2] for p in pts[v]], dtype=np.float32))
        ob = bpy.data.objects.new(f"LucBinh_{v}", me); link(ob, C_TT)
        instancer(ob, srcs[v], f"RaiLucBinh_{v}")
    print("lục bình:", len(pts[0]) + len(pts[1]))

def build_fireflies():
    g = MB("DomDom_Goc")
    bm = g.bm
    bmesh.ops.create_icosphere(bm, subdivisions=1, radius=0.018)
    for f in bm.faces: f.material_index = 0
    g.mats.append(M["DomDom"])
    src = g.done(C_TT, recalc=False); src.hide_render = True; src.hide_viewport = True
    co, rot, scl, glow = [], [], [], []
    for i in range(6000):
        x = random.uniform(-30, 30); y = random.uniform(-14, 62)
        h = H(x, y)
        if -0.4 < h < 1.6 and len(co) < 420:
            co.append((x, y, max(h, 0.05) + 0.3 + random.random() * 1.8))
            rot.append((0, 0, 0)); scl.append(0.6 + random.random() * 1.2)
    me = bpy.data.meshes.new("DomDom_Diem"); me.from_pydata(co, [], [])
    a1 = me.attributes.new("rot", 'FLOAT_VECTOR', 'POINT'); a1.data.foreach_set('vector', np.array(rot, dtype=np.float32).ravel())
    a2 = me.attributes.new("scl", 'FLOAT', 'POINT'); a2.data.foreach_set('value', np.array(scl, dtype=np.float32))
    ob = bpy.data.objects.new("DomDom", me); link(ob, C_TT)
    instancer(ob, src, "RaiDomDom")

# =====================================================================
# Bờ bên kia: nhà mẹ + bến
# =====================================================================
MOM = dict(cx=6.0, cy=45.4, ang=math.radians(-10), floor=1.5)

def build_far_bank():
    # (bản 2) nhà mẹ là NHÀ SÀN ven sông: nửa trước + hiên chìa ra trên mặt nước, sàn tre có khe
    house("NhaMe", MOM["cx"], MOM["cy"], MOM["ang"], w=4.0, d=3.0, wall_h=2.1, wall_mat="PhenTre", poor=True,
          coll_=C_SET, door_light=30, stilt_floor=MOM["floor"], interior=True, porch=1.0, pitch_deg=33, porch_lamp=55)
    g = MB("BenBoMe")
    gz = H(0, 48.2)
    for k in range(3):
        g.box((0, 48.6 - k * 0.32, gz + 0.06 + k * 0.1), (1.7, 0.34, 0.12 + k * 0.2), M["Go"])
    # cột đầu cầu bên kia + đèn bão
    for sx in (-1, 1):
        g.cyl((sx * 1.05, 47.9, gz - 0.3), (sx * 1.05, 47.9, gz + (2.4 if sx < 0 else 1.15)), 0.09, M["TreGia"], segs=10)
    g.cyl((-1.05, 47.9, gz + 2.3), (-0.6, 47.9, gz + 2.35), 0.03, M["TreGia"], segs=6)
    lantern(g, (-0.62, 47.9, gz + 1.92), energy=120, name="Den_BoMe")
    g.cyl((-0.62, 47.9, gz + 2.21), (-0.6, 47.9, gz + 2.35), 0.006, M["SatDen"], segs=5)
    # lối đá từ đầu cầu rẽ phải tới bậc lên sàn nhà mẹ
    for k in range(9):
        t = k / 8
        x = 0.7 + 2.5 * t + jit(0.1); y = 49.1 - 0.2 * t + 0.35 * math.sin(t * math.pi) + jit(0.06)
        rr = 0.17 + random.random() * 0.07
        g.lathe([(0.0, -0.02), (rr, 0.0), (rr * 0.9, 0.05), (0.0, 0.06)], (x, y, H(x, y) - 0.01), M['DaReu'], segs=9, R=rotz(jit(3)) @ Matrix.Diagonal((1.0, 0.75, 1.0)))
    # cột đèn dầu ở chỗ rẽ vào nhà
    lpx, lpy = 2.75, 48.25
    lz = H(lpx, lpy)
    g.cyl((lpx, lpy, lz - 0.2), (lpx, lpy, lz + 1.75), 0.05, M['TreGia'], segs=8)
    g.cyl((lpx, lpy, lz + 1.7), (lpx - 0.33, lpy, lz + 1.72), 0.022, M['TreGia'], segs=6)
    lantern(g, (lpx - 0.31, lpy, lz + 1.33), energy=80, name='Den_CongMe')
    # hàng rào tre thấp sau nhà
    for k in range(13):
        x = 4.4 + k * 0.42
        g.cyl((x, 48.7 + jit(0.05), H(x, 48.7) - 0.1), (x + jit(0.04), 48.7, H(x, 48.7) + 0.85 + jit(0.12)), 0.03, M["TreGia"], segs=6)
    for hrel in (0.35, 0.7):
        g.cyl((4.3, 48.7, H(4.3, 48.7) + hrel), (9.5, 48.7, H(9.5, 48.7) + hrel), 0.022, M["TreGia"], segs=6)
    # dây phơi + áo bà ba hồng phấn bạc màu của mẹ (gợi ý, chưa dựng nhân vật)
    p1 = Vector((5.0, 50.0, H(5.0, 50.0) + 1.9)); p2 = Vector((8.6, 51.2, H(8.6, 51.2) + 1.9))
    for p in (p1, p2):
        g.cyl(Vector((p.x, p.y, p.z - 2.1)), p + Vector((0, 0, 0.1)), 0.035, M["TreGia"], segs=6)
    sag = [p1.lerp(p2, t) - Vector((0, 0, 0.18 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 10)]
    g.tube(sag, 0.006, M["Day"], segs=5, cap=False)
    m_fabric("AoHongPhanBac", (0.62, 0.40, 0.42))
    c = p1.lerp(p2, 0.45) - Vector((0, 0, 0.17))
    dirv = (p2 - p1).normalized()
    Rr = Matrix((dirv, Vector((0, 0, 1)).cross(dirv).normalized(), Vector((0, 0, 1)))).transposed()
    g.box(c - Vector((0, 0, 0.3)), (0.55, 0.03, 0.6), M["AoHongPhanBac"], Rr)
    g.box(c - Vector((0, 0, 0.1)) + dirv * 0.4, (0.25, 0.03, 0.2), M["AoHongPhanBac"], Rr @ roty(0.5))
    g.box(c - Vector((0, 0, 0.1)) - dirv * 0.4, (0.25, 0.03, 0.2), M["AoHongPhanBac"], Rr @ roty(-0.5))
    # thúng chai buộc ở chân thang, nổi trên nước
    R = rotz(MOM["ang"])
    tb = Vector((MOM["cx"], MOM["cy"], 0)) + R @ Vector((2.0 - 0.9, -1.5 - 1.0 - 1.25, 0))
    g.lathe([(0.0, -0.24), (0.45, -0.22), (0.72, -0.12), (0.8, 0.04), (0.82, 0.1), (0.78, 0.1), (0.7, -0.07), (0.42, -0.17), (0.0, -0.19)],
            (tb.x, tb.y, -0.02), M["PhenTre"], segs=30)
    g.tube([Vector((tb.x + 0.1, tb.y + 0.75, 0.1)), Vector((tb.x + 0.05, tb.y + 1.0, 0.5)), Vector((tb.x, tb.y + 1.2, 1.2))], 0.006, M["Day"], segs=5, cap=False)
    g.done(C_SET, bevel=0.01)

def build_ferry():
    # (bản 2) BẾN ĐÒ bờ làng, sát bên trái cầu: ai quá 40 cân thì qua sông bằng đò, trả tiền theo cân
    g = MB("BenDo")
    jx, jw = -4.6, 1.3
    jy0, jy1 = -1.4, 4.8
    dz = H(jx, jy0) + 0.06
    # cọc đỡ cầu tàu
    for yy in np.arange(jy0 + 0.4, jy1 + 0.01, 1.55):
        for sx in (-1, 1):
            x = jx + sx * (jw / 2 + 0.05)
            g.cyl((x + jit(0.04), yy + jit(0.04), H(x, yy) - 0.4), (x, yy, dz + (0.95 if yy > jy1 - 0.3 else -0.02)), 0.075, M["GoSang"], segs=9)
    for sx in (-1, 1):
        g.box((jx + sx * (jw / 2 - 0.05), (jy0 + jy1) / 2, dz - 0.09), (0.12, jy1 - jy0, 0.12), M["Go"])
    # ván mặt cầu tàu, có ván cong vênh, ván thiếu
    yy = jy0
    while yy < jy1:
        if random.random() > 0.05:
            g.box((jx + jit(0.03), yy, dz + jit(0.01)), (jw + jit(0.08), 0.2, 0.045), M["GoBang"] if random.random() > 0.4 else M["GoSang"], rotz(jit(0.03)) @ rotx(jit(0.03)))
        yy += 0.225
    # bảng giá dựng ở đầu bến, quay về phía làng
    sy_ = jy0 - 0.25
    gz2 = H(jx, sy_)
    for sx in (-1, 1):
        g.box((jx + sx * 0.88, sy_, gz2 + 1.1), (0.13, 0.13, 2.3), M["Go"], rotz(jit(0.05)))
    bzc = gz2 + 1.72
    for k in range(4):
        g.box((jx, sy_ - 0.09, bzc - 0.33 + k * 0.22), (1.9, 0.05, 0.215), M["GoBang"], rotx(jit(0.01)))
    g.box((jx, sy_ - 0.12, bzc + 0.46), (2.02, 0.07, 0.07), M["Go"])
    g.box((jx, sy_ - 0.12, bzc - 0.46), (2.02, 0.07, 0.07), M["Go"])
    rot = (math.radians(90), 0, 0)
    text_obj("Chu_BenDo_1", "BẾN ĐÒ", FONT_SIGN, 0.27, (jx, sy_ - 0.13, bzc + 0.17), rot, M["ChuSon"], 0.006)
    text_obj("Chu_BenDo_2", "1 CÂN = 1 HÀO", FONT_SIGN, 0.23, (jx, sy_ - 0.13, bzc - 0.2), rot, M["ChuSon"], 0.006)
    lantern(g, (jx - 0.88, sy_ - 0.26, gz2 + 1.08), energy=110, name="Den_BenDo")
    g.box((jx - 0.88, sy_ - 0.16, gz2 + 1.4), (0.04, 0.22, 0.04), M["SatDen"])
    # cân treo (cân đòn) của lái đò + hòm tiền trên ghế đẩu
    hook = Vector((jx + 0.88, sy_ - 0.35, gz2 + 1.95))
    g.box((jx + 0.88, sy_ - 0.2, gz2 + 1.95), (0.05, 0.35, 0.05), M["Go"])
    g.cyl(hook, hook - Vector((0, 0, 0.35)), 0.006, M["Day"], segs=5)
    beam_c = hook - Vector((0, 0, 0.35))
    g.cyl(beam_c - Vector((0.45, 0, 0)), beam_c + Vector((0.35, 0, 0)), 0.014, M["GoSang"], segs=6)
    g.lathe([(0.0, 0.0), (0.05, 0.0), (0.055, 0.05), (0.035, 0.07), (0.0, 0.07)], beam_c + Vector((0.3, 0, -0.1)), M["DongThau"], segs=12)
    g.lathe([(0.0, 0.0), (0.2, 0.0), (0.21, 0.04), (0.0, 0.04)], beam_c + Vector((-0.4, 0, -0.55)), M["DongThau"], segs=18)
    for k in range(3):
        a_ = k * math.tau / 3
        g.cyl(beam_c + Vector((-0.4, 0, 0)), beam_c + Vector((-0.4 + 0.19 * math.cos(a_), 0.19 * math.sin(a_), -0.53)), 0.003, M["Day"], segs=4)
    st = Vector((jx + 1.35, sy_ + 0.15, H(jx + 1.35, sy_ + 0.15)))
    for (sx, sy) in ((-1, -1), (-1, 1), (1, 1), (1, -1)):
        g.cyl(st + Vector((sx * 0.15, sy * 0.15, 0)), st + Vector((sx * 0.13, sy * 0.13, 0.42)), 0.022, M["Go"], segs=6)
    g.box(st + Vector((0, 0, 0.44)), (0.38, 0.38, 0.04), M["Go"])
    g.box(st + Vector((0, 0, 0.55)), (0.3, 0.2, 0.18), M["Go"])
    g.box(st + Vector((0, -0.1, 0.57)), (0.05, 0.01, 0.06), M["DongThau"])
    # con đò buộc cạnh cầu tàu (ghe tam bản có mui phên)
    bx, by = jx + 1.5, 3.2
    hull = [(0.0, -0.36), (0.32, -0.33), (0.6, -0.24), (0.8, -0.1), (0.86, 0.06), (0.86, 0.1)]
    Rh = Matrix.Diagonal((0.95, 3.4, 1.0))
    g.lathe([(r_, z_) for (r_, z_) in hull], (bx, by, 0.0), M["Go"], segs=26, R=Rh)
    g.lathe([(0.0, -0.22), (0.62, -0.2), (0.8, -0.05), (0.0, -0.05)], (bx, by, 0.0), M["GoSang"], segs=26, R=Rh)   # sàn ghe
    ring = [Vector((bx + 0.9 * 0.95 * math.cos(t), by + 0.9 * 3.4 * math.sin(t), 0.11)) for t in np.linspace(0, math.tau, 49)]
    g.tube(ring, 0.04, M["Go"], segs=8, cap=False)
    # mui phên cong
    n_ = 10
    for k in range(n_):
        t0, t1 = math.pi * k / n_, math.pi * (k + 1) / n_
        r_ = 0.72
        def mp(t, yy_): return Vector((bx + r_ * math.cos(t), yy_, 0.15 + r_ * 0.95 * math.sin(t)))
        g.quad(mp(t0, by - 0.9), mp(t1, by - 0.9), mp(t1, by + 0.7), mp(t0, by + 0.7), M["PhenTre"])
    for yy_ in (by - 0.9, by - 0.1, by + 0.7):
        g.tube([Vector((bx + 0.72 * math.cos(t), yy_, 0.15 + 0.68 * math.sin(t))) for t in np.linspace(0, math.pi, 12)], 0.02, M["TreGia"], segs=6, cap=False)
    g.cyl((bx - 0.2, by - 2.0, 0.2), (bx - 0.5, by + 1.6, 0.9), 0.025, M["GoSang"], segs=6)       # sào
    g.tube([Vector((bx - 0.3, by - 2.7, 0.15)), Vector((bx - 0.75, by - 2.5, 0.6)), Vector((jx + jw / 2 + 0.05, by - 2.0, dz + 0.3))], 0.008, M["Day"], segs=5, cap=False)
    lantern(g, (bx, by + 0.75, 0.88), energy=45, name="Den_Do")
    # lối ván lát trên bùn dẫn ra bến
    p0, p1 = Vector((-2.35, -4.55, 0)), Vector((-4.25, -1.95, 0))
    dv = (p1 - p0); L_ = dv.length; dv.normalize()
    ang = math.atan2(dv.y, dv.x)
    for k in range(int(L_ / 0.36)):
        c = p0 + dv * (0.2 + k * 0.36) + Vector((jit(0.05), jit(0.05), 0))
        g.box((c.x, c.y, H(c.x, c.y) + 0.03), (0.3, 0.95 + jit(0.1), 0.05), M["GoBang"] if k % 3 else M["GoSang"], rotz(ang + jit(0.08)) @ rotx(jit(0.03)))
    # lờ tre bắt cá nằm nghiêng
    lc = Vector((-2.2, -3.55, H(-2.2, -3.55) + 0.17))
    Rl = rotz(math.radians(35)) @ roty(math.radians(90))
    for k in range(16):
        a = k * math.tau / 16
        q0 = lc + Rl @ Vector((0.17 * math.cos(a), 0.17 * math.sin(a), -0.42))
        q1 = lc + Rl @ Vector((0.05 * math.cos(a), 0.05 * math.sin(a), 0.45))
        g.cyl(q0, q1, 0.007, M["Tre"], segs=4)
    for t, rr in ((-0.42, 0.17), (-0.1, 0.13), (0.2, 0.09)):
        g.tube([lc + Rl @ Vector((rr * math.cos(a), rr * math.sin(a), t)) for a in np.linspace(0, math.tau, 17)], 0.01, M["Day"], segs=5, cap=False)
    # cuộn dây thừng
    rc = Vector((-3.35, -3.85, H(-3.35, -3.85)))
    for k in range(4):
        R0 = 0.2 - k * 0.025
        g.lathe([(R0 + 0.028 * math.cos(t), 0.028 * math.sin(t)) for t in np.linspace(0, math.tau, 9)], rc + Vector((0, 0, 0.03 + k * 0.045)), M["Day"], segs=18)
    # hai cái thúng chồng + đèn bão đặt dưới đất soi lối
    tc = Vector((-3.95, -2.95, H(-3.95, -2.95)))
    for k in range(2):
        g.lathe([(0.0, 0.0), (0.26, 0.01), (0.33, 0.1), (0.35, 0.2), (0.33, 0.21), (0.3, 0.12), (0.22, 0.04), (0.0, 0.04)], tc + Vector((0.06 * k, 0.04 * k, 0.02 + k * 0.17)), M["PhenTre"], segs=24, R=roty(jit(0.08)))
    lantern(g, (-2.9, -2.85, H(-2.9, -2.85) + 0.02), energy=55, name="Den_BenDo_Dat")
    g.done(C_SET, bevel=0.008)

# =====================================================================
# Hậu cảnh: rặng tre xa + núi
# =====================================================================
def build_backdrop():
    m_simple("RangXa", (0.025, 0.045, 0.04), 0.9, nscale=0.3)
    m_simple("NuiXa", (0.04, 0.06, 0.10), 0.95, nscale=0.05)
    g = MB("RangTreXa")
    for (y0, zb, hmax, xr) in ((74, 1.6, 13, 90), (88, 2.0, 18, 120), (-40, 1.4, 12, 90), (-55, 1.8, 16, 120)):
        xs = np.arange(-xr, xr, 1.2)
        prev = None
        for x in xs:
            top = zb + hmax * (0.55 + 0.45 * noise.noise(Vector((x * 0.06, y0, 1))) + 0.15 * noise.noise(Vector((x * 0.4, y0, 2))))
            a = Vector((x, y0 + jit(1.5), zb - 2)); b = Vector((x, a.y, top))
            if prev:
                g.quad(prev[0], a, b, prev[1], M["RangXa"])
            prev = (a, b)
    g.done(C_TT, recalc=False)
    g = MB("NuiXa")
    for (y0, base_h, xr) in ((230, 55, 380), (-200, 45, 380)):
        prev = None
        for x in np.arange(-xr, xr, 6.0):
            top = base_h * (0.45 + 0.55 * abs(noise.noise(Vector((x * 0.008, y0 * 0.01, 7))))) + 10 * noise.noise(Vector((x * 0.05, 1, 1)))
            a = Vector((x, y0, -5)); b = Vector((x, y0 + jit(10), top))
            if prev: g.quad(prev[0], a, b, prev[1], M["NuiXa"])
            prev = (a, b)
    g.done(C_TT, recalc=False)

# =====================================================================
# Nhân vật chính (chỉ để thấy tỉ lệ) — cậu bé áo xanh rêu, túi đeo chéo hông phải
# =====================================================================
def make_face_png(path):
    S = 512
    yy, xx = np.mgrid[0:S, 0:S].astype(np.float32) / S
    img = np.zeros((S, S, 4), np.float32)
    def put(mask, col):
        for k in range(3): img[..., k] = np.where(mask, col[k], img[..., k])
        img[..., 3] = np.where(mask, 1.0, img[..., 3])
    # mắt oval đen + điểm sáng (không khung trắng)
    for ex in (0.355, 0.645):
        eye = ((xx - ex) / 0.052) ** 2 + ((yy - 0.56) / 0.085) ** 2 < 1.0
        put(eye, (0.02, 0.018, 0.02))
        hl = ((xx - (ex - 0.016)) / 0.019) ** 2 + ((yy - 0.595) / 0.022) ** 2 < 1.0
        put(hl, (1, 1, 1))
        hl2 = ((xx - (ex + 0.016)) / 0.008) ** 2 + ((yy - 0.525) / 0.009) ** 2 < 1.0
        put(hl2, (1, 1, 1))
    # miệng cười nhỏ
    r = np.sqrt((xx - 0.5) ** 2 + ((yy - 0.40) * 1.0) ** 2)
    mouth = (np.abs(r - 0.075) < 0.011) & (yy < 0.37) & (np.abs(xx - 0.5) < 0.06)
    put(mouth, (0.18, 0.06, 0.05))
    im = bpy.data.images.new("face_normal_cay", S, S, alpha=True)
    im.pixels.foreach_set(img.ravel())
    im.filepath_raw = path; im.file_format = 'PNG'
    im.save()
    im.pack()
    return im

def build_boy():
    face_img = make_face_png(os.path.join(TEX, "face_normal_cay.png"))
    m_fabric("AoXanhReu", (0.17, 0.25, 0.085))
    m_fabric("QuanNauDat", (0.25, 0.15, 0.08))
    m_fabric("TuiVai", (0.42, 0.33, 0.20))
    m_simple("Da_Nguoi", (0.78, 0.55, 0.40), 0.55, noise_amt=0.04, nscale=4)
    m_simple("TocDen", (0.025, 0.02, 0.018), 0.45, noise_amt=0.2, nscale=40)
    m, nt, b, o = mat_new("Mat_Cay")
    tex = N(nt, 'ShaderNodeTexImage'); tex.image = face_img; tex.interpolation = 'Cubic'
    L(nt, tex.outputs['Color'], b.inputs['Base Color'])
    L(nt, tex.outputs['Alpha'], b.inputs['Alpha'])
    b.inputs['Roughness'].default_value = 0.4
    m.surface_render_method = 'DITHERED'
    M["Mat_Cay"] = m

    root = bpy.data.objects.new("NV_Cay", None); link(root, C_NV)
    def part(name, builder):
        ob = builder.done(C_NV, bevel=0.018)
        ob.parent = root
        return ob
    # chân (xoay từ hông)
    for sx, nm in ((-1, "Chan_T"), (1, "Chan_P")):
        g = MB(nm)
        g.box((sx * 0.105, 0, 0.33), (0.19, 0.21, 0.66), M["QuanNauDat"])
        g.box((sx * 0.105, -0.02, 0.04), (0.2, 0.25, 0.08), M["SonDen"])
        part(nm, g)
    g = MB("Than")
    g.box((0, 0, 0.66 + 0.27), (0.46, 0.25, 0.54), M["AoXanhReu"])
    g.box((0, 0, 0.66 + 0.05), (0.47, 0.26, 0.1), M["QuanNauDat"])
    # dây đeo chéo: vai trái → hông phải
    p0 = Vector((-0.17, 0, 1.2)); p1 = Vector((0.2, 0, 0.74))
    for sy in (-1, 1):
        a = p0 + Vector((0, sy * 0.135, 0)); b_ = p1 + Vector((0, sy * 0.135, 0))
        mid = (a + b_) / 2; ln = (b_ - a).length
        ang = math.atan2(b_.x - a.x, b_.z - a.z)
        g.box(mid, (0.05, 0.012, ln), M["TuiVai"], roty(ang))
    g.box((0.255, 0.0, 0.72), (0.08, 0.24, 0.22), M["TuiVai"])           # túi vải hông phải
    g.box((0.29, 0.0, 0.79), (0.03, 0.25, 0.1), M["TuiVai"], roty(0.1))  # nắp túi
    part("Than", g)
    for sx, nm in ((-1, "Tay_T"), (1, "Tay_P")):
        g = MB(nm)
        g.box((sx * 0.31, 0, 1.0), (0.15, 0.18, 0.32), M["AoXanhReu"])
        g.box((sx * 0.31, 0, 0.73), (0.135, 0.165, 0.24), M["Da_Nguoi"])
        part(nm, g)
    g = MB("Dau")
    hz = 1.2 + 0.18
    g.box((0, 0, hz), (0.36, 0.34, 0.34), M["Da_Nguoi"])
    # tóc: chỏm phủ đầu + mái chỏm dựng nhẹ phía trước
    g.box((0, 0.02, hz + 0.155), (0.39, 0.38, 0.09), M["TocDen"])
    g.box((0, 0.11, hz + 0.05), (0.39, 0.17, 0.24), M["TocDen"])
    for sx in (-1, 1):
        g.box((sx * 0.188, 0.04, hz + 0.08), (0.03, 0.28, 0.2), M["TocDen"])
    for k, (x, rz, tilt) in enumerate(((-0.1, 0.12, 0.5), (0.0, 0.16, 0.7), (0.1, 0.11, 0.45), (0.05, 0.13, 0.9))):
        g.box((x, -0.13, hz + 0.21 + rz * 0.3), (0.12, 0.08, 0.16), M["TocDen"], rotx(-tilt) @ rotz(jit(0.3)))
    dau = part("Dau", g)
    # mặt decal
    fm = bpy.data.meshes.new("MatDecal")
    fm.from_pydata([(-0.17, -0.172, hz - 0.15), (0.17, -0.172, hz - 0.15), (0.17, -0.172, hz + 0.13), (-0.17, -0.172, hz + 0.13)], [], [(0, 1, 2, 3)])
    uvl = fm.uv_layers.new(name="UVMap")
    for i, uv in enumerate(((0, 0), (1, 0), (1, 0.82), (0, 0.82))): uvl.data[i].uv = uv
    fm.materials.append(M["Mat_Cay"])
    fo = bpy.data.objects.new("Mat_Cay_Decal", fm); link(fo, C_NV); fo.parent = dau
    return root

# =====================================================================
# Sương nhiều lớp + trời đêm + trăng
# =====================================================================
def build_fog():
    me = bpy.data.meshes.new("SuongKhoi")
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new("SuongKhoi", me); link(ob, C_NEN)
    ob.location = (0, 20, 14.95); ob.scale = (190, 170, 30)
    m = bpy.data.materials.new("Suong")
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type == 'BSDF_PRINCIPLED': nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    pv = N(nt, 'ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (0.50, 0.66, 1.0, 1)
    pv.inputs['Anisotropy'].default_value = 0.3
    geo = N(nt, 'ShaderNodeNewGeometry')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, geo.outputs['Position'], sep.inputs[0])
    z = sep.outputs[2]
    # lớp sương sát mặt nước (tan theo độ cao) + mảng sương trôi (noise)
    ground = math_node(nt, 'EXPONENT', math_node(nt, 'MULTIPLY', math_node(nt, 'MAXIMUM', z, 0.0), -1.1))
    n1 = noise_tex(nt, comb(nt, math_node(nt, 'MULTIPLY', sep.outputs[0], 0.6), sep.outputs[1], math_node(nt, 'MULTIPLY', z, 2.0)), 0.09, 3, 0.5)
    patch = ramp(nt, n1.outputs[0], [(0.38, (0.1, 0.1, 0.1)), (0.68, (1, 1, 1))])
    dens = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', ground, patch), 0.2), 0.0055)
    # lớp sương cao (dải ngang) ở 3–5m
    band = math_node(nt, 'EXPONENT', math_node(nt, 'MULTIPLY', math_node(nt, 'POWER', math_node(nt, 'SUBTRACT', z, 4.0), 2.0), -0.35))
    n2 = noise_tex(nt, geo.outputs['Position'], 0.05, 2, 0.5)
    band = math_node(nt, 'MULTIPLY', band, ramp(nt, n2.outputs[0], [(0.45, (0, 0, 0)), (0.7, (1, 1, 1))]))
    dens = math_node(nt, 'ADD', dens, math_node(nt, 'MULTIPLY', band, 0.022))
    # (đẹp hơn) sương dày là là mặt sông, thành dải trôi
    yv = sep.outputs[1]
    river = math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', yv, 2.0), 1 / 6.0, clamp=True),
                      math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', 46.0, yv), 1 / 6.0, clamp=True))
    low = math_node(nt, 'EXPONENT', math_node(nt, 'MULTIPLY', math_node(nt, 'MAXIMUM', math_node(nt, 'SUBTRACT', z, 0.2), 0.0), -1.5))
    n3 = noise_tex(nt, comb(nt, math_node(nt, 'MULTIPLY', sep.outputs[0], 0.12), math_node(nt, 'MULTIPLY', yv, 0.35), z), 1.0, 3, 0.55)
    wisp = ramp(nt, n3.outputs[0], [(0.4, (0.15, 0.15, 0.15)), (0.66, (1, 1, 1))])
    dens = math_node(nt, 'ADD', dens, math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', math_node(nt, 'MULTIPLY', river, low), wisp), 0.07))
    L(nt, dens, pv.inputs['Density'])
    L(nt, pv.outputs[0], out.inputs['Volume'])
    me.materials.append(m)
    ob.visible_shadow = False
    return ob

def build_world():
    w = bpy.data.worlds.new("DemXanh"); sc.world = w
    nt = w.node_tree
    bg = next(n for n in nt.nodes if n.type == 'BACKGROUND')
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Generated'], sep.inputs[0])
    zt = math_node(nt, 'POWER', math_node(nt, 'MAXIMUM', sep.outputs[2], 0.0), 0.55)
    sky = mixc(nt, zt, (0.050, 0.095, 0.20), (0.004, 0.010, 0.035))
    # sao
    vor = N(nt, 'ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 260.0
    L(nt, tc.outputs['Generated'], vor.inputs['Vector'])
    star = ramp(nt, vor.outputs['Distance'], [(0.0, (1, 1, 1)), (0.035, (0, 0, 0))])
    nn = noise_tex(nt, tc.outputs['Generated'], 40.0, 2, 0.5)
    star = math_node(nt, 'MULTIPLY', star, ramp(nt, nn.outputs[0], [(0.55, (0, 0, 0)), (0.6, (1, 1, 1))]))
    star = math_node(nt, 'MULTIPLY', star, math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', sep.outputs[2], 0.12), 6.0, clamp=True))
    col = mixc(nt, math_node(nt, 'MULTIPLY', star, 0.9), sky, (0.85, 0.9, 1.0))
    L(nt, col, bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0

def build_moon_and_sun():
    sd = bpy.data.lights.new("TrangLanh", 'SUN')
    sd.energy = 1.0; sd.color = (0.58, 0.72, 1.0); sd.angle = math.radians(1.5); sd.volume_factor = 0.35
    so = bpy.data.objects.new("TrangLanh", sd); link(so, C_DEN)
    md = Vector((math.sin(math.radians(6)) * math.cos(math.radians(16)), math.cos(math.radians(6)) * math.cos(math.radians(16)), math.sin(math.radians(16))))
    so.rotation_euler = md.to_track_quat('Z', 'Y').to_euler()
    # đĩa trăng
    g = MB("DiaTrang")
    bmesh.ops.create_uvsphere(g.bm, u_segments=24, v_segments=12, radius=14)
    g.mats.append(M["Trang"])
    mo = g.done(C_NEN, recalc=False)
    d = md
    mo.location = d.normalized() * 650
    mo.visible_shadow = False
    # đèn nền xanh nhẹ (fill) để bóng không đen kịt
    ad = bpy.data.lights.new("FillXanh", 'SUN'); ad.energy = 0.25; ad.color = (0.45, 0.6, 1.0)
    ao = bpy.data.objects.new("FillXanh", ad); link(ao, C_DEN)
    ao.rotation_euler = (math.radians(35), 0, math.radians(200)); ad.use_shadow = False
    # ánh vàng từ lòng sông hắt lên (quả cân phát sáng)
    for (x, y) in ((0, 12), (2, 19), (2, 24), (1, 30), (-1, 37), (-8, 22), (9, 26), (-14, 15), (15, 33)):
        point_light(f"Den_DaySongVang_{x}_{y}", (x + 1.5, y + 1.0, -2.0), 28, (1.0, 0.5, 0.12), 1.0, shadow=False)
    ld = bpy.data.lights.new("HatLenCau", 'AREA'); ld.energy = 350; ld.color = (1.0, 0.62, 0.25)
    ld.shape = 'RECTANGLE'; ld.size = 8; ld.size_y = 40
    lo = bpy.data.objects.new("HatLenCau", ld); link(lo, C_DEN)
    lo.location = (1, 23, -0.5); lo.rotation_euler = (math.radians(180), 0, 0)

# =====================================================================
# Render + hậu kỳ (compositor 5.3)
# =====================================================================
def setup_render():
    sc.render.engine = 'BLENDER_EEVEE'
    sc.render.resolution_x, sc.render.resolution_y = 540, 960
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    e = sc.eevee
    e.taa_render_samples = 64
    e.use_raytracing = True
    try: e.ray_tracing_method = 'SCREEN'
    except Exception: pass
    e.use_shadows = True
    for v in ('2048', '1024', '512'):
        try: e.shadow_pool_size = v; break
        except Exception: pass
    e.volumetric_tile_size = '4'
    e.volumetric_samples = 64
    e.volumetric_start = 0.2; e.volumetric_end = 180.0
    e.use_volumetric_shadows = True
    e.volumetric_light_clamp = 0.0
    e.use_fast_gi = True
    sc.view_settings.view_transform = 'AgX'
    for lk in ('AgX - Punchy', 'Punchy', 'AgX - Medium High Contrast', 'Medium High Contrast'):
        try: sc.view_settings.look = lk; break
        except TypeError: pass
    sc.view_settings.exposure = 0.75
    sc.render.image_settings.file_format = 'PNG'
    # compositor: bloom + teal/cam + vignette
    ng = bpy.data.node_groups.new("HauKy", 'CompositorNodeTree')
    ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
    rl = ng.nodes.new('CompositorNodeRLayers')
    gl = ng.nodes.new('CompositorNodeGlare')
    for t in ('BLOOM', 'Bloom'):
        try: gl.inputs['Type'].default_value = t; break
        except Exception: pass
    gl.inputs['Threshold'].default_value = 0.9
    gl.inputs['Strength'].default_value = 0.5
    gl.inputs['Size'].default_value = 0.45
    ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
    cb = ng.nodes.new('CompositorNodeColorBalance')
    for t in ('LIFT_GAMMA_GAIN', 'Lift/Gamma/Gain'):
        try: cb.inputs['Type'].default_value = t; break
        except Exception: pass
    lifts = [s for s in cb.inputs if s.name == 'Lift' and s.type == 'RGBA']
    gains = [s for s in cb.inputs if s.name == 'Gain' and s.type == 'RGBA']
    if lifts: lifts[0].default_value = (0.97, 1.0, 1.05, 1)
    if gains: gains[0].default_value = (1.06, 1.0, 0.93, 1)
    ng.links.new(gl.outputs['Image'], cb.inputs['Image'])
    em = ng.nodes.new('CompositorNodeEllipseMask')
    try:
        em.inputs['Size'].default_value = (0.9, 0.95)
        em.inputs['Position'].default_value = (0.5, 0.52)
    except Exception as ex:
        print("ellipse", ex)
    bl = ng.nodes.new('CompositorNodeBlur')
    bl.inputs['Size'].default_value = (180, 180)
    ng.links.new(em.outputs['Mask'], bl.inputs['Image'])
    mx = ng.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    vg = ng.nodes.new('ShaderNodeMapRange')
    vg.inputs['To Min'].default_value = 0.55; vg.inputs['To Max'].default_value = 1.0
    ng.links.new(bl.outputs['Image'], vg.inputs['Value'])
    mx.inputs[0].default_value = 1.0
    hs = ng.nodes.new('CompositorNodeHueSat')
    hs.inputs['Saturation'].default_value = 1.22
    ng.links.new(cb.outputs['Image'], hs.inputs['Image'])
    ng.links.new(hs.outputs['Image'], mx.inputs[6])
    ng.links.new(vg.outputs['Result'], mx.inputs[7])
    go_ = ng.nodes.new('NodeGroupOutput')
    ng.links.new(mx.outputs[2], go_.inputs[0])
    sc.compositing_node_group = ng
    sc.render.use_compositing = True

# =====================================================================
# Camera 4 góc mẫu
# =====================================================================
def camera(name, loc, target, lens, fstop=2.8, roll=0.0):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36
    cd.clip_start = 0.05; cd.clip_end = 1500
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop
    ob = bpy.data.objects.new(name, cd); link(ob, C_CAM)
    ob.location = loc
    tgt = bpy.data.objects.new(name + "_Nhin", None); link(tgt, C_CAM); tgt.location = target
    d = Vector(target) - Vector(loc)
    q = d.to_track_quat('-Z', 'Y')
    ob.rotation_euler = q.to_euler()
    ob.rotation_euler.rotate_axis('Z', roll) if roll else None
    cd.dof.focus_object = tgt
    return ob

def build_cameras():
    gz = H(0, -4.3)
    cams = {}
    cams["A_DauCau"] = camera("CAM_A_DauCau", (0.25, -9.55, gz + 1.0), (0.25, -2.0, gz + 1.62), 38, 4.0)
    cams["A_DauCau"].data.dof.focus_object = None; cams["A_DauCau"].data.dof.focus_distance = 5.2
    yb = 22.9; dzb = deck_z(yb)
    cams["B_GiuaCau"] = camera("CAM_B_GiuaCau", (-3.0, 20.1, dzb + 1.0), (-0.15, 24.0, dzb - 0.75), 22, 5.6)
    cams["B_GiuaCau"]["boy_loc"] = (deck_x(yb) - 0.42, yb, dzb + 0.03)
    cams["B_GiuaCau"]["boy_rot"] = math.radians(-36)
    cams["B_GiuaCau"]["exposure_add"] = 0.15
    cams["C_NhaMe"] = camera("CAM_C_NhaMe", (4.6, 39.2, 1.2), (6.0, 44.0, 1.9), 24, 5.6)
    cams["C_NhaMe"]["exposure_add"] = 0.35
    cams["E_BenDo"] = camera("CAM_E_BenDo", (-1.55, -5.4, H(-1.55, -5.4) + 1.15), (-5.0, -0.7, H(-4.6, -1.65) + 1.45), 28, 4.0)
    cams["D_ToanCau"] = camera("CAM_D_ToanCau", (-5.5, -11.0, 9.5), (0.8, 20.0, 0.0), 24, 8.0)
    return cams

def place_boy(root, shot):
    gz = H(0, -4.3)
    if shot == "A":
        root.location = (-0.55, -4.35, gz + 0.30); root.rotation_euler = (0, 0, math.radians(10))
    elif shot == "B":
        yb = 22.9
        root.location = (deck_x(yb) - 0.42, yb, deck_z(yb) + 0.03); root.rotation_euler = (0, 0, math.radians(-36))

# =====================================================================
def main():
    build_materials()
    build_world()
    build_terrain()
    build_water()
    build_bridge()
    bridge_mid_lantern()
    build_bridgehead()
    house("Nha_Lang_1", -8.6, -7.4, math.radians(192), w=6.0, d=4.0)
    house("Nha_Lang_2", -16.5, -11.5, math.radians(165))
    house("Nha_Lang_3", 9.8, -8.6, math.radians(162), w=5.4)
    house("Nha_Lang_4", 17.5, -13.5, math.radians(188))
    house("Nha_Lang_5", -5.5, -17.5, math.radians(175), w=5.0)
    house("Nha_Lang_6", 6.0, -20.0, math.radians(195), w=5.6)
    build_far_bank()
    build_ferry()
    build_vegetation()
    build_weights()
    build_hyacinth()
    build_fireflies()
    build_backdrop()
    boy = build_boy()
    place_boy(boy, "A")
    build_fog()
    build_moon_and_sun()
    setup_render()
    cams = build_cameras()
    sc.camera = cams["A_DauCau"]
    if LANTERN_MB is not None:
        lo = LANTERN_MB.done(C_DEN, recalc=True)
        lo.visible_shadow = False
    # thống kê
    deps = bpy.context.evaluated_depsgraph_get()
    tris = 0
    for ob in sc.objects:
        if ob.type == 'MESH':
            tris += sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print(f"@@STATS objects={len(sc.objects)} lights={sum(1 for o in sc.objects if o.type=='LIGHT')} mats={len(bpy.data.materials)} base_tris~{tris}")
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
    print("@@SAVED", OUT_BLEND)

if BUILD:
    main()
else:
    M.update({m.name: m for m in bpy.data.materials})
