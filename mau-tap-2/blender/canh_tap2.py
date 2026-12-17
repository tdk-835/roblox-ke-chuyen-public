# -*- coding: utf-8 -*-
"""
Các nơi và đạo cụ còn lại của tập 2 (dựng sau dung_set_tap2.dung()):
  N7  nhà Kay trong + ngoài (vỏ nhà mới có cửa mở được, thay khối trệt đặc), mái cam, cửa sổ 268 trên tháp
  N3  sảnh thang máy (trong trệt tháp thị trưởng)      N8  lớp 6A (trường phía nam quảng trường)
  N10 sân thượng tháp (tiệc lớp 6A)                     N11 kho pháo hoa tầng 150
  N13 cầu thang tầng cao                                xe cứu hỏa thang TỐI ĐA 30 TẦNG, cột khói, lửa
  đạo cụ: tấm bìa phép tính, tờ truy nã, điện thoại, vở Kay, bó hoa, ấm nước cô Ba, thùng pháo, bóng bay
Gọi: import canh_tap2 as C; C.dung_them()  (sau D.dung(luu=False)). Thông tin trả về ở C.CANH.
"""
import bpy, math, os, sys, random
import bmesh
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import the_gioi_tap2 as W
import nhan_vat_tap2 as T
S, M, MB = W.S, W.M, W.MB
R_ = math.radians
rotx, roty, rotz = S.rotx, S.roty, S.rotz
H_TRET, FH = W.H_TRET, W.FH
CANH = {}


# =====================================================================
# Vật liệu thêm
# =====================================================================
def m_san_go(nm, col=(0.5, 0.29, 0.13)):
    """sàn ván gỗ: tấm dài 1,2 m x 0,15 m theo UV mét"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    tc = S.N(nt, 'ShaderNodeTexCoord')
    br = S.N(nt, 'ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = 1.2
    br.inputs['Row Height'].default_value = 0.15
    br.inputs['Mortar Size'].default_value = 0.006
    br.inputs['Color1'].default_value = col + (1,)
    br.inputs['Color2'].default_value = tuple(c * 0.82 for c in col) + (1,)
    br.inputs['Mortar'].default_value = tuple(c * 0.35 for c in col) + (1,)
    br.offset = 0.37
    S.L(nt, tc.outputs['UV'], br.inputs['Vector'])
    S.L(nt, br.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45
    b.inputs['Coat Weight'].default_value = 0.3; b.inputs['Coat Roughness'].default_value = 0.2
    M[nm] = m
    return m


def m_bong(nm, col):
    """nhựa bóng (bóng bay, thùng pháo)"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    b.inputs['Base Color'].default_value = col + (1,)
    b.inputs['Roughness'].default_value = 0.25
    b.inputs['Coat Weight'].default_value = 0.8; b.inputs['Coat Roughness'].default_value = 0.05
    M[nm] = m
    return m


def _vec_the_gioi(nt, tuong=True):
    """toạ độ thế giới (mét): tường -> (x + y, z) để vân đứng đúng trên cả tường dọc X lẫn dọc Y; mặt ngang -> (x, y, z)"""
    geo = W.N(nt, 'ShaderNodeNewGeometry')
    if not tuong: return geo.outputs['Position']
    sep = W.N(nt, 'ShaderNodeSeparateXYZ'); W.L(nt, geo.outputs['Position'], sep.inputs[0])
    cb = W.N(nt, 'ShaderNodeCombineXYZ')
    W.L(nt, W.math_node(nt, 'ADD', sep.outputs[0], sep.outputs[1]), cb.inputs[0])
    W.L(nt, sep.outputs[2], cb.inputs[1])
    return cb.outputs[0]


def m_giay_dan(nm, col, col2, chu_ky=0.32, ti=0.55):
    """giấy dán tường sọc đứng (sọc theo x + y thế giới)"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    sep = W.N(nt, 'ShaderNodeSeparateXYZ'); W.L(nt, _vec_the_gioi(nt), sep.inputs[0])
    f = W.math_node(nt, 'FRACT', W.math_node(nt, 'DIVIDE', sep.outputs[0], chu_ky))
    rp = W.N(nt, 'ShaderNodeValToRGB'); cr = rp.color_ramp; cr.interpolation = 'CONSTANT'
    cr.elements[0].position = 0.0; cr.elements[0].color = col + (1,)
    cr.elements[1].position = ti; cr.elements[1].color = col2 + (1,)
    W.L(nt, f, rp.inputs['Fac']); W.L(nt, rp.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.75
    M[nm] = m
    return m


def m_o(nm, col, vua, w=0.6, h=0.6, lech=0.0, tuong=False, vua_day=0.012, bien=0.9):
    """mặt chia ô (trần ô vuông, tường ốp tấm, tường block): vân Brick theo toạ độ thế giới, có gờ nổi nhẹ"""
    if nm in M: return M[nm]
    m, nt, b, o = S.mat_new(nm)
    br = W.N(nt, 'ShaderNodeTexBrick')
    br.inputs['Scale'].default_value = 1.0
    br.inputs['Brick Width'].default_value = w
    br.inputs['Row Height'].default_value = h
    br.inputs['Mortar Size'].default_value = vua_day
    br.inputs['Color1'].default_value = col + (1,)
    br.inputs['Color2'].default_value = tuple(c * bien for c in col) + (1,)
    br.inputs['Mortar'].default_value = vua + (1,)
    br.offset = lech; br.squash = 1.0
    W.L(nt, _vec_the_gioi(nt, tuong), br.inputs['Vector'])
    W.L(nt, br.outputs['Color'], b.inputs['Base Color'])
    bp = S.bump(nt, W.math_node(nt, 'SUBTRACT', 1.0, br.outputs['Fac']), 0.3, 0.01)
    W.L(nt, bp, b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.6
    M[nm] = m
    return m


def vat_lieu_them():
    W.m_gach("T2_Mai_Cam", (0.85, 0.33, 0.08), (0.5, 0.18, 0.05), sc_=4.5)
    m_san_go("T2_San_Go", (0.36, 0.18, 0.07))                                          # gỗ trầm: tương phản với tường sáng
    m_san_go("T2_San_Lop", (0.62, 0.42, 0.22))
    m_giay_dan("T2_Tuong_Trong", (0.93, 0.83, 0.6), (0.85, 0.66, 0.42))                 # giấy dán sọc kem / vàng đất
    m_giay_dan("T2_Tuong_Lop", (0.94, 0.88, 0.6), (0.9, 0.8, 0.5), chu_ky=0.5, ti=0.8)
    W.m_mau("T2_Tuong_LopDuoi", (0.1, 0.36, 0.26), 0.6, 0.1, 0.03)
    m_o("T2_TranTrang", (0.95, 0.95, 0.93), (0.62, 0.62, 0.64), 0.6, 0.6, vua_day=0.02, bien=0.96)   # trần ô vuông 60 cm
    m_san_go("T2_Tran_Go", (0.5, 0.3, 0.15))                                           # trần ván gỗ nhà Kay
    m_o("T2_Tran_Sanh", (0.22, 0.1, 0.05), (0.85, 0.62, 0.2), 1.2, 1.2, vua_day=0.03, bien=0.85)   # trần ô gỗ trầm viền vàng (sảnh tháp)
    m_o("T2_San_Mai", (0.8, 0.36, 0.14), (0.93, 0.88, 0.78), 0.6, 0.6, vua_day=0.03, bien=0.84)   # gạch lát sân thượng
    W.m_mau("T2_Bang_Phan", (0.03, 0.15, 0.09), 0.85, 0.0, 0.08)
    W.m_mau("T2_Phan_Trang", (0.92, 0.92, 0.88), 0.9, 0.0, 0.05)
    m_o("T2_DaHoa", (0.3, 0.52, 0.5), (0.92, 0.84, 0.6), 0.5, 0.5, vua_day=0.03, bien=0.72)   # đá lát xanh ngọc, ron vàng
    m_o("T2_San_Kho", (0.55, 0.58, 0.6), (0.3, 0.31, 0.33), 0.6, 0.6, vua_day=0.02, bien=0.86)   # sàn kho lát gạch xám
    W.m_mau("T2_Vach_Vang", (0.95, 0.72, 0.02), 0.5, 0.1, 0.02)
    m_o("T2_Tuong_Sanh", (0.84, 0.72, 0.52), (0.45, 0.32, 0.18), 1.2, 0.9, 0.5, tuong=True, vua_day=0.02, bien=0.88)   # ốp tấm đá
    W.m_mau("T2_Dong", (0.85, 0.58, 0.22), 0.25, 0.3, 0.02, metal=1.0)
    W.m_phat("T2_Den_Do", (1.0, 0.04, 0.02), 9.0)
    W.m_phat("T2_Den_XanhLa", (0.08, 1.0, 0.3), 5.0)
    W.m_phat("T2_ManHinh", (0.55, 0.78, 1.0), 1.6)
    W.m_phat("T2_DenTran", (1.0, 0.95, 0.85), 6.0)
    W.m_phat("T2_DenDay", (1.0, 0.75, 0.3), 12.0)
    W.m_mau("T2_Khoi", (0.1, 0.1, 0.11), 1.0, 0.0, 0.12)
    W.m_mau("T2_Khoi2", (0.26, 0.26, 0.28), 1.0, 0.0, 0.12)
    W.m_phat("T2_Lua", (1.0, 0.34, 0.03), 14.0)
    W.m_phat("T2_Lua_Vang", (1.0, 0.75, 0.12), 18.0)
    W.m_mau("T2_Vai_Trang", (0.92, 0.92, 0.9), 0.85, 0.0, 0.02)
    W.m_mau("T2_Vai_Do", (0.75, 0.06, 0.05), 0.8, 0.0, 0.04)
    W.m_mau("T2_Tham", (0.62, 0.1, 0.07), 0.9, 0.0, 0.06)
    W.m_mau("T2_Rem", (0.92, 0.72, 0.3), 0.85, 0.0, 0.04)
    m_o("T2_BeTong_Son", (0.92, 0.8, 0.5), (0.6, 0.5, 0.32), 0.8, 0.4, 0.5, tuong=True, vua_day=0.015, bien=0.9)   # tường block sơn
    W.m_mau("T2_BeTong_SonDuoi", (0.2, 0.38, 0.62), 0.6, 0.05, 0.04)
    W.m_mau("T2_Lop", (0.03, 0.03, 0.035), 0.8, 0.0, 0.05)
    W.m_mau("T2_Giay", (0.96, 0.94, 0.86), 0.85, 0.0, 0.02)
    W.m_mau("T2_Bia", (0.62, 0.45, 0.24), 0.9, 0.0, 0.08)
    W.m_mau("T2_Vo_Xanh", (0.12, 0.35, 0.75), 0.5, 0.2, 0.02)
    W.m_mau("T2_DienThoai", (0.03, 0.03, 0.04), 0.25, 0.6, 0.01)
    W.m_mau("T2_Bot_Banh", (0.95, 0.85, 0.65), 0.6, 0.1)
    for nm, col in (("T2_Bong_Do", (0.85, 0.04, 0.04)), ("T2_Bong_Vang", (0.95, 0.72, 0.05)), ("T2_Bong_Lam", (0.08, 0.3, 0.9)),
                    ("T2_Bong_Trang", (0.92, 0.92, 0.92)), ("T2_Bong_Hong", (0.95, 0.35, 0.55)), ("T2_Bong_XanhLa", (0.1, 0.7, 0.25)),
                    ("T2_Thung_Phao", (0.72, 0.06, 0.04))):
        m_bong(nm, col)


# =====================================================================
# Tiện ích dựng
# =====================================================================
def tuong_x(g, y, x0, x1, z0, z1, day, mat, lo=()):
    """tường song song trục X tại y, dày 'day', khoét lỗ (xa, xb, za, zb)"""
    xs = sorted({x0, x1} | {min(max(v, x0), x1) for h in lo for v in (h[0], h[1])})
    for a, b in zip(xs, xs[1:]):
        if b - a < 1e-4: continue
        mid = (a + b) / 2
        cur = z0
        for za, zb in sorted((h[2], h[3]) for h in lo if h[0] <= mid <= h[1]):
            if za > cur + 1e-4: g.box((mid, y, (cur + za) / 2), (b - a, day, za - cur), mat)
            cur = max(cur, zb)
        if z1 > cur + 1e-4: g.box((mid, y, (cur + z1) / 2), (b - a, day, z1 - cur), mat)


def tuong_y(g, x, y0, y1, z0, z1, day, mat, lo=()):
    """tường song song trục Y tại x, khoét lỗ (ya, yb, za, zb)"""
    ys = sorted({y0, y1} | {min(max(v, y0), y1) for h in lo for v in (h[0], h[1])})
    for a, b in zip(ys, ys[1:]):
        if b - a < 1e-4: continue
        mid = (a + b) / 2
        cur = z0
        for za, zb in sorted((h[2], h[3]) for h in lo if h[0] <= mid <= h[1]):
            if za > cur + 1e-4: g.box((x, mid, (cur + za) / 2), (day, b - a, za - cur), mat)
            cur = max(cur, zb)
        if z1 > cur + 1e-4: g.box((x, mid, (cur + z1) / 2), (day, b - a, z1 - cur), mat)


def khung_cs(g, x, y, z, w, h, mat, truc='x', ra=-1, sau=0.12):
    """khung cửa sổ không kính (song chữ thập), trên tường song song trục X (truc='x') hoặc Y"""
    t = 0.08
    if truc == 'x':
        for (cx, cz, sx, sz) in ((x, z + h / 2 + t / 2, w + 2 * t, t), (x, z - h / 2 - t / 2, w + 2 * t, t),
                                 (x - w / 2 - t / 2, z, t, h), (x + w / 2 + t / 2, z, t, h)):
            g.box((cx, y + ra * 0.02, cz), (sx, sau, sz), M[mat])
        g.box((x, y, z), (0.05, 0.06, h), M[mat]); g.box((x, y, z + h * 0.1), (w, 0.06, 0.05), M[mat])
        g.box((x, y + ra * 0.1, z - h / 2 - 0.1), (w + 0.3, 0.2, 0.07), M[mat])
    else:
        for (cy, cz, sy, sz) in ((y, z + h / 2 + t / 2, w + 2 * t, t), (y, z - h / 2 - t / 2, w + 2 * t, t),
                                 (y - w / 2 - t / 2, z, t, h), (y + w / 2 + t / 2, z, t, h)):
            g.box((x + ra * 0.02, cy, cz), (sau, sy, sz), M[mat])
        g.box((x, y, z), (0.06, 0.05, h), M[mat]); g.box((x, y, z + h * 0.1), (0.06, w, 0.05), M[mat])
        g.box((x + ra * 0.1, y, z - h / 2 - 0.1), (0.2, w + 0.3, 0.07), M[mat])


def obj_rong(name, coll_, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); coll_.objects.link(e)
    e.location = loc
    if parent is not None: e.parent = parent
    return e


def cua_la(name, coll_, w, h, mat, num_mat="T2_Vang_Kim", sau=0.05):
    """lá cửa (gốc = bản lề trái, chân cửa), mở bằng rotation_euler.z"""
    g = MB(name)
    g.box((w / 2, 0, h / 2), (w, sau, h), M[mat])
    for k in range(2):
        g.box((w / 2, -sau / 2 - 0.008, 0.62 + k * 1.0), (w - 0.32, 0.02, 0.72), M[mat])
        g.box((w / 2, sau / 2 + 0.008, 0.62 + k * 1.0), (w - 0.32, 0.02, 0.72), M[mat])
    for sy in (-1, 1):
        g.cyl((w - 0.13, sy * (sau / 2), 1.05), (w - 0.13, sy * (sau / 2 + 0.07), 1.05), 0.04, M[num_mat], segs=10)
    return g.done(coll_, bevel=0.008)


def cua_mo(nha, coll_):
    """cho nhà tháp ở phố: ô cửa tối + lá cửa mở ra ngoài (đặt trước lá cửa liền khối), gắn vào gốc nhà"""
    info = W.NHA[nha]
    root, d = info["root"], info["d"]
    dw, dh = 1.3, 2.45
    g = MB(f"{nha}_OCuaToi")
    g.box((0, -d / 2 - 0.075, dh / 2), (dw - 0.02, 0.01, dh - 0.01), M["T2_Vien_Den"])
    g.box((0, -d / 2 - 0.07, 0.45), (dw - 0.02, 0.012, 0.9), M["T2_San_Go"])      # sàn nhà thấp thoáng
    oc = g.done(coll_); oc.parent = root
    cl = cua_la(f"{nha}_LaCua", coll_, dw - 0.06, dh - 0.03, W.KIEU[info["kieu"]][4])
    cl.parent = root; cl.location = (-dw / 2 + 0.03, -d / 2 - 0.115, 0.0)
    info["o_cua"] = oc; info["la_cua"] = cl
    return cl


# =====================================================================
# N6 + N7: nhà Kay (vỏ mới, trong nhà), mái cam, cửa sổ 268
# =====================================================================
def nha_kay_moi(c):
    info = W.NHA["Nha_Kay"]
    root, w, d = info["root"], info["w"], info["d"]
    info["tret"].hide_render = info["tret"].hide_viewport = True          # bỏ khối trệt đặc: dùng vỏ có trong nhà
    info["tret"]["bo"] = True
    HT = H_TRET
    dw, dh = 1.3, 2.45
    VO, TR = M["T2_Van_Cu"], M["T2_Tuong_Trong"]
    cs_truoc = [(-3.0, -2.1, 1.025, 2.275), (2.1, 3.0, 1.025, 2.275)]
    g = MB("KayNha_Vo")
    # tường trước (y = -d/2): da ngoài + da trong
    lo_t = [(-dw / 2, dw / 2, 0.0, dh)] + cs_truoc
    tuong_x(g, -d / 2 + 0.035, -w / 2, w / 2, 0, HT, 0.07, VO, lo_t)
    tuong_x(g, -d / 2 + 0.11, -w / 2 + 0.15, w / 2 - 0.15, 0.2, HT - 0.24, 0.08, TR, lo_t)
    lo_s = [(1.1, 2.1, 0.0, 2.2), (-2.1, -1.1, 1.1, 2.4)]
    tuong_x(g, d / 2 - 0.035, -w / 2, w / 2, 0, HT, 0.07, VO, lo_s)
    tuong_x(g, d / 2 - 0.11, -w / 2 + 0.15, w / 2 - 0.15, 0.2, HT - 0.24, 0.08, TR, lo_s)
    tuong_y(g, -w / 2 + 0.035, -d / 2 + 0.07, d / 2 - 0.07, 0, HT, 0.07, VO)
    tuong_y(g, -w / 2 + 0.11, -d / 2 + 0.15, d / 2 - 0.15, 0.2, HT - 0.24, 0.08, TR)
    lo_e = [(-2.1, -1.1, 1.1, 2.4), (1.1, 2.1, 1.1, 2.4)]
    tuong_y(g, w / 2 - 0.035, -d / 2 + 0.07, d / 2 - 0.07, 0, HT, 0.07, VO, lo_e)
    tuong_y(g, w / 2 - 0.11, -d / 2 + 0.15, d / 2 - 0.15, 0.2, HT - 0.24, 0.08, TR, lo_e)
    # chân tường trong (len gỗ) + sàn gỗ + gờ đầu trệt (vòng) + trần
    for (cx, cy, sx, sy) in ((0, -d / 2 + 0.16, w - 0.3, 0.02), (0, d / 2 - 0.16, w - 0.3, 0.02),
                             (-w / 2 + 0.16, 0, 0.02, d - 0.3), (w / 2 - 0.16, 0, 0.02, d - 0.3)):
        g.box((cx, cy, 0.27), (sx, sy, 0.14), M["T2_Go_Sam"])
    g.box((0, 0, 0.1), (w - 0.14, d - 0.14, 0.2), M["T2_San_Go"])
    for (cx, cy, sx, sy) in ((0, -d / 2, w + 0.24, 0.24), (0, d / 2, w + 0.24, 0.24), (-w / 2, 0, 0.24, d), (w / 2, 0, 0.24, d)):
        g.box((cx, cy, HT - 0.12), (sx, sy, 0.24), M["T2_Vien_Trang"])
    sx0, sy0, sr = -2.55, -0.55, 0.85                                         # lỗ trần cho cầu thang xoắn
    for (a, b, c_, d_) in ((-w / 2 + 0.1, sx0 - sr, -d / 2 + 0.1, d / 2 - 0.1), (sx0 + sr, w / 2 - 0.1, -d / 2 + 0.1, d / 2 - 0.1),
                           (sx0 - sr, sx0 + sr, -d / 2 + 0.1, sy0 - sr), (sx0 - sr, sx0 + sr, sy0 + sr, d / 2 - 0.1)):
        g.box(((a + b) / 2, (c_ + d_) / 2, HT - 0.18), (b - a, d_ - c_, 0.12), M["T2_Tran_Go"])
    # khung cửa trắng ngoài (bên phải rộng để dán thước), bậc thềm, khung cửa sổ, bồn hoa, đèn tường
    for (cx, cz, sx, sz) in ((-dw / 2 - 0.09, dh / 2, 0.18, dh + 0.1), (dw / 2 + 0.11, dh / 2, 0.22, dh + 0.1), (0, dh + 0.1, dw + 0.44, 0.2)):
        g.box((cx, -d / 2 - 0.05, cz), (sx, 0.14, sz), M["T2_Vien_Trang"])
        g.box((cx, -d / 2 + 0.17, cz), (sx, 0.06, sz), M["T2_Vien_Trang"])
    g.box((0, -d / 2 - 0.55, 0.08), (dw + 1.0, 1.1, 0.16), M["T2_BeTong"])
    g.box((0, -d / 2 - 0.3, 0.2), (dw + 0.6, 0.6, 0.12), M["T2_BeTong"])
    for (xa, xb, za, zb) in cs_truoc:
        khung_cs(g, (xa + xb) / 2, -d / 2, (za + zb) / 2, xb - xa, zb - za, "T2_Vien_Trang", 'x', -1)
        xw = (xa + xb) / 2
        g.box((xw, -d / 2 - 0.25, 0.82), (1.1, 0.4, 0.34), M["T2_Go_Sam"])
        for k in range(4):
            g.box((xw - 0.38 + k * 0.25, -d / 2 - 0.25, 1.05), (0.2, 0.2, 0.2), M["T2_La2"])
            g.box((xw - 0.34 + k * 0.25, -d / 2 - 0.27, 1.18), (0.1, 0.1, 0.1), M["T2_Hoa_Do" if k % 2 else "T2_Hoa_Vang"])
    khung_cs(g, -1.6, d / 2, 1.75, 1.0, 1.3, "T2_Vien_Trang", 'x', 1)
    for yy in (-1.6, 1.6):
        khung_cs(g, w / 2, yy, 1.75, 1.0, 1.3, "T2_Vien_Trang", 'y', 1)
    for (cx, cz, sx, sz) in ((1.03, 1.1, 0.14, 2.3), (2.17, 1.1, 0.14, 2.3), (1.6, 2.27, 1.28, 0.14)):
        g.box((cx, d / 2 + 0.03, cz), (sx, 0.12, sz), M["T2_Vien_Trang"])
    g.box((1.6, d / 2 + 0.35, 0.08), (1.6, 0.7, 0.16), M["T2_BeTong"])
    g.box((1.44, -d / 2 - 0.08, 2.15), (0.16, 0.16, 0.26), M["T2_SatDen"])
    g.box((1.44, -d / 2 - 0.17, 2.15), (0.12, 0.02, 0.2), M["T2_Den_Am"])
    vo = g.done(c, bevel=0.01); vo.parent = root
    # rèm cửa sổ (trong)
    g = MB("KayNha_Rem")
    for (xa, xb, za, zb) in cs_truoc:
        for sx in (xa - 0.12, xb + 0.12):
            g.box((sx, -d / 2 + 0.2, (za + zb) / 2 + 0.05), (0.22, 0.04, zb - za + 0.45), M["T2_Rem"])
        g.cyl((xa - 0.3, -d / 2 + 0.22, zb + 0.3), (xb + 0.3, -d / 2 + 0.22, zb + 0.3), 0.02, M["T2_Go_Sam"], segs=8)
    rem = g.done(c, bevel=0.01); rem.parent = root
    # lá cửa trước (mở vào trong: +100°) và cửa sau (mở ra ngoài)
    cl = cua_la("KayNha_Cua", c, dw - 0.04, dh - 0.02, "T2_Cua_XanhNgoc")
    cl.parent = root; cl.location = (-dw / 2 + 0.02, -d / 2 + 0.1, 0.0)
    cs = cua_la("KayNha_CuaSau", c, 0.98, 2.18, "T2_Cua_XanhNgoc")
    cs.parent = root; cs.location = (1.11, d / 2 - 0.1, 0.0)
    info["la_cua"] = cl; info["la_cua_sau"] = cs
    # ---- đồ trong nhà
    g = MB("KayTrong_Do")
    g.box((-0.4, 0.3, 0.205), (2.6, 1.9, 0.012), M["T2_Tham"])                   # thảm
    g.box((-0.4, 0.3, 0.207), (2.3, 1.6, 0.012), M["T2_Bang_Kem"])
    g.box((-0.4, 0.3, 0.209), (2.1, 1.4, 0.012), M["T2_Tham"])
    g.box((-0.4, 0.3, 0.465), (1.3, 0.8, 0.05), M["T2_Go"])                      # bàn thấp vừa tầm mẹ
    for sx in (-0.58, 0.58):
        for sy in (-0.33, 0.33):
            g.box((-0.4 + sx, 0.3 + sy, 0.33), (0.07, 0.07, 0.24), M["T2_Go_Sam"])
    g.box((-0.1, 0.3, 0.495), (0.62, 0.26, 0.012), M["T2_Go_Sam"])              # khay chén
    for (cx, cy) in ((-1.45, 0.3), (-0.4, 1.12)):                                  # nệm ngồi
        g.box((cx, cy, 0.27), (0.5, 0.5, 0.12), M["T2_Bong_Do"])
    g.box((-0.4, -0.55, 0.27), (0.5, 0.5, 0.12), M["T2_Bong_Vang"])
    # kệ tường sau (trái) + hũ + chậu cây + khung ảnh
    g.box((-2.0, d / 2 - 0.35, 1.3), (1.8, 0.35, 0.04), M["T2_Go"])
    g.box((-2.0, d / 2 - 0.35, 1.75), (1.8, 0.35, 0.04), M["T2_Go"])
    for k in range(5):
        x = -2.7 + k * 0.35
        g.lathe([(0.0, 0.0), (0.08, 0.0), (0.09, 0.12), (0.06, 0.2), (0.0, 0.2)], (x, d / 2 - 0.35, 1.32), M["T2_Su_XanhNgoc" if "T2_Su_XanhNgoc" in M else "T2_Cua_XanhNgoc"], segs=14)
    g.box((-1.5, d / 2 - 0.18, 2.4), (0.6, 0.03, 0.45), M["T2_Go_Sam"])          # khung ảnh mẹ + Kay
    g.box((-1.5, d / 2 - 0.2, 2.4), (0.5, 0.01, 0.35), M["T2_Bang_Kem"])
    g.box((-1.62, d / 2 - 0.205, 2.35), (0.1, 0.01, 0.12), M["T2_Son_Hong"])
    g.box((-1.42, d / 2 - 0.205, 2.4), (0.12, 0.01, 0.22), M["T2_Hoodie_Tim" if "T2_Hoodie_Tim" in M else "T2_Van_Tim"])
    # góc bếp phải sau: tủ + bếp + ấm đun
    g.box((2.72, d / 2 - 0.45, 0.65), (1.16, 0.6, 0.9), M["T2_Son_Kem"])        # tủ bếp chừa lối 0,9 m ra cửa sau
    g.box((2.72, d / 2 - 0.45, 1.12), (1.2, 0.65, 0.05), M["T2_Go"])
    g.box((2.5, d / 2 - 0.45, 1.16), (0.5, 0.4, 0.04), M["T2_SatDen"])
    g.box((2.72, d / 2 - 0.15, 1.9), (1.16, 0.3, 0.6), M["T2_Son_Kem"])          # tủ treo
    # sofa xanh ngọc sát tường tây (phía bắc lỗ cầu thang) + gối + tranh treo trên sofa
    sxw = -w / 2 + 0.55
    g.box((sxw, 1.75, 0.36), (0.8, 1.9, 0.32), M["T2_Cua_XanhNgoc"])
    g.box((sxw + 0.02, 1.75, 0.56), (0.74, 1.84, 0.1), M["T2_Vai_Trang"])
    g.box((sxw - 0.32, 1.75, 0.85), (0.18, 1.9, 0.68), M["T2_Cua_XanhNgoc"])
    for sy in (0.72, 2.78):
        g.box((sxw, sy, 0.62), (0.8, 0.16, 0.5), M["T2_Cua_XanhNgoc"])
    for k, (sy, mt) in enumerate(((1.25, "T2_Bong_Vang"), (2.2, "T2_Bong_Hong"))):
        g.box((sxw - 0.18, sy, 0.8), (0.14, 0.42, 0.38), M[mt], rotx(R_(8)))
    for k, (sy, sz, ww, hh, mt) in enumerate(((1.0, 2.05, 0.55, 0.42, "T2_Bong_Lam"), (1.75, 2.15, 0.6, 0.6, "T2_Bong_Do"),
                                              (2.5, 2.05, 0.5, 0.4, "T2_Bong_XanhLa"))):
        g.box((-w / 2 + 0.2, sy, sz), (0.03, ww + 0.08, hh + 0.08), M["T2_Go_Sam"])
        g.box((-w / 2 + 0.22, sy, sz), (0.01, ww, hh), M["T2_Bang_Kem"])
        g.box((-w / 2 + 0.225, sy, sz - 0.05), (0.01, ww * 0.7, hh * 0.45), M[mt])
    # tủ sách cao sát tường tây (phía nam), sách nhiều màu
    bx, by0, by1 = -w / 2 + 0.33, -3.05, -1.7
    g.box((bx, (by0 + by1) / 2, 1.2), (0.36, by1 - by0, 2.0), M["T2_Go"])
    mau_sach = ["T2_Bong_Do", "T2_Bong_Lam", "T2_Bong_Vang", "T2_Bong_XanhLa", "T2_Bong_Hong", "T2_Bong_Trang", "T2_Vo_Xanh"]
    rnd = random.Random(7)
    for k_ in range(4):
        zk = 0.42 + k_ * 0.47
        g.box((bx + 0.17, (by0 + by1) / 2, zk + 0.19), (0.03, by1 - by0 - 0.1, 0.4), M["T2_Go_Sam"])
        y = by0 + 0.08
        while y < by1 - 0.12:
            tw = rnd.uniform(0.05, 0.09); th = rnd.uniform(0.24, 0.36)
            g.box((bx + 0.17, y + tw / 2, zk + th / 2), (0.24, tw, th), M[rnd.choice(mau_sach)])
            y += tw + 0.008
    # đồng hồ tường (phải) + lịch
    g.cyl((w / 2 - 0.16, -0.5, 2.5), (w / 2 - 0.2, -0.5, 2.5), 0.22, M["T2_Bang_Kem"], segs=24)
    g.box((w / 2 - 0.2, -0.5, 2.55), (0.01, 0.02, 0.15), M["T2_Chu_Den"])
    g.box((w / 2 - 0.16, 0.6, 2.2), (0.02, 0.4, 0.55), M["T2_Giay"])
    g.box((w / 2 - 0.17, 0.6, 2.38), (0.02, 0.4, 0.14), M["T2_Chu_Do"])
    # chậu cây cạnh cửa trong
    g.lathe([(0.0, 0.0), (0.18, 0.0), (0.22, 0.4), (0.0, 0.4)], (-1.35, -d / 2 + 0.55, 0.2), M["T2_Gach_Kem"], segs=16)
    g.box((-1.35, -d / 2 + 0.55, 0.85), (0.45, 0.45, 0.6), M["T2_La1"])
    g.box((-1.35, -d / 2 + 0.55, 1.2), (0.3, 0.3, 0.3), M["T2_La2"])
    # đèn trần
    g.cyl((0, 0.3, HT - 0.24), (0, 0.3, HT - 0.75), 0.012, M["T2_SatDen"], segs=6)
    g.lathe([(0.0, 0.0), (0.28, -0.12), (0.3, -0.16), (0.0, -0.05)], (0, 0.3, HT - 0.72), M["T2_Son_Kem"], segs=24)
    g.box((0, 0.3, HT - 0.86), (0.12, 0.12, 0.12), M["T2_DenTran"])
    do = g.done(c, bevel=0.01); do.parent = root
    # biển đếm tầng trong nhà (tường sau, giữa)
    b, t = W.bien("KayTrong_BienTang", "NHÀ KAY: 1 TẦNG", 1.5, 0.42, (0.5, d / 2 - 0.2, 2.5), 0, nen="T2_Bang_Xanh",
                  mau_chu="T2_Chu_Trang", coll_=c, size=0.17, parent=root)
    info["bien_trong"] = t
    # ấm trà + chén trên bàn
    am = T.am_tra("AmTra_Ban", c)
    am.parent = root; am.location = (-0.8, 0.3, 0.49); am.rotation_euler = (0, 0, R_(-60))
    info["am_ban"] = am
    up, ngua = [], []
    for k in range(12):
        x = -0.35 + (k % 6) * 0.1; y = 0.3 + (-0.055 if k < 6 else 0.055)
        a = T.chen(f"ChenUp_{k}", c, up=False); a.parent = root; a.location = (x, y, 0.502)
        b_ = T.chen(f"ChenNgua_{k}", c, up=True); b_.parent = root
        rnd = random.Random(k)
        b_.location = (-0.5 + rnd.uniform(-0.45, 0.6), 0.3 + rnd.uniform(-0.3, 0.3), 0.49); b_.rotation_euler = (0, 0, rnd.uniform(0, 6))
        b_.hide_render = True
        up.append(a); ngua.append(b_)
    info["chen_up"] = up; info["chen_ngua"] = ngua
    # hơi nước bốc khỏi vòi ấm (4 cụm nhỏ, động trong quay)
    hoi = []
    for k in range(5):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.03)
        me = bpy.data.meshes.new(f"HoiAm_{k}"); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = True
        me.materials.append(M["T2_May"])
        ob = bpy.data.objects.new(f"HoiAm_{k}", me); c.objects.link(ob); ob.parent = root
        ob.visible_shadow = False
        ob.hide_render = True
        hoi.append(ob)
    info["hoi"] = hoi
    # cầu thang xoắn (ẩn tới khi nhà cao lên)
    g = MB("KayTrong_CauThang")
    g.cyl((sx0, sy0, 0.2), (sx0, sy0, HT), 0.07, M["T2_SatDen"], segs=12)
    n_b = 14
    for k in range(n_b):
        a = R_(-90 + k * 360 / n_b * 0.92)
        z = 0.2 + (k + 1) * (HT - 0.2) / (n_b + 0.5)
        cx, cy = sx0 + math.cos(a) * 0.45, sy0 + math.sin(a) * 0.45
        g.box((cx, cy, z), (0.75, 0.3, 0.05), M["T2_Go"], rotz(a))
        g.cyl((sx0 + math.cos(a) * 0.8, sy0 + math.sin(a) * 0.8, z), (sx0 + math.cos(a) * 0.8, sy0 + math.sin(a) * 0.8, z + 0.85), 0.015,
              M["T2_SatDen"], segs=6)
    ct = g.done(c, bevel=0.005); ct.parent = root; ct.hide_render = True
    g = MB("KayTrong_NapTran")
    g.box((sx0, sy0, HT - 0.18), (2 * sr, 2 * sr, 0.12), M["T2_Tran_Go"])
    nt_ = g.done(c); nt_.parent = root
    info["cau_thang"] = ct; info["nap_tran"] = nt_
    # đèn trong nhà (điểm ấm dưới chao + vùng sáng nhẹ trên trần)
    ld = bpy.data.lights.new("KayTrong_Den", 'POINT'); ld.energy = 60; ld.color = (1.0, 0.82, 0.6); ld.shadow_soft_size = 0.2
    lo = bpy.data.objects.new("KayTrong_Den", ld); c.objects.link(lo); lo.parent = root; lo.location = (0, 0.3, HT - 1.0)
    la = bpy.data.lights.new("KayTrong_Fill", 'AREA'); la.energy = 140; la.size = 4.0; la.color = (1.0, 0.95, 0.88)
    lf = bpy.data.objects.new("KayTrong_Fill", la); c.objects.link(lf); lf.parent = root; lf.location = (0, 0, HT - 0.3)
    info["den_trong"] = (lo, lf)
    # chân biển nóc: dựng lại đúng chỗ biển đã dời ra sau mái (z mái 0,3 -> đáy biển)
    for ob in list(bpy.data.objects):
        if ob.name.startswith("Nha_Kay_ChanBien"):
            bpy.data.objects.remove(ob)
    bn = info.get("bien_noc")
    if bn is not None:
        bb = bn.parent
        day_b = bb.location.z - 1.2 * bb.scale.z / 2
        g = MB("Nha_Kay_ChanBienMoi")
        for sx in (-1, 1):
            g.box((sx * 1.0, bb.location.y + 0.06, (0.3 + day_b) / 2 + 0.05), (0.08, 0.08, day_b - 0.3 + 0.1), M["T2_SatDen"])
        cb = g.done(c); cb.parent = info["mai"]
    return info


def mai_kay_cam(c):
    """mái nhà Kay: sàn ngói cam, lan can ba phía, phía tháp chỉ gờ thấp (bước sang cửa sổ tháp); chuồng gà dời góc"""
    info = W.NHA["Nha_Kay"]
    mai, w, d = info["mai"], info["w"], info["d"]
    g = MB("Nha_Kay_Mai_Moi")
    g.box((0, 0, 0.15), (w + 0.3, d + 0.3, 0.3), M["T2_Mai_Cam"])
    g.box((0, 0, 0.02), (w + 0.36, d + 0.36, 0.04), M["T2_Vien_Trang"])
    for (cx, cy, sx, sy) in ((0, -d / 2 - 0.09, w + 0.3, 0.12), (0, d / 2 + 0.09, w + 0.3, 0.12), (w / 2 + 0.09, 0, 0.12, d + 0.3)):
        g.box((cx, cy, 0.55), (sx, sy, 0.5), M["T2_Van_Cu"])
        g.box((cx, cy, 0.82), (sx + 0.06, sy + 0.06, 0.06), M["T2_Vien_Trang"])
    g.box((-w / 2 - 0.09, 0, 0.36), (0.12, d + 0.3, 0.12), M["T2_Vien_Trang"])
    tmp = g.done(c)
    old = mai.data
    mai.data = tmp.data
    for mod in list(mai.modifiers): mai.modifiers.remove(mod)
    bpy.data.objects.remove(tmp)
    if old.users == 0: bpy.data.meshes.remove(old)
    dm = bpy.data.objects.get("Kay_DoMai")
    if dm is not None:
        g = MB("Kay_DoMai2")
        g.box((1.2, 1.0, 0.42), (1.0, 1.0, 0.24), M["T2_Go_Sam"])                 # cửa mái (khung)
        g.box((1.2, 1.0, 0.545), (0.78, 0.78, 0.012), M["T2_Vien_Den"])          # lỗ tối (lộ ra khi mở nắp)
        g.box((2.4, 2.3, 0.9), (1.4, 1.1, 1.0), M["T2_Go"])                       # chuồng gà góc sau phải
        g.box((2.4, 2.3, 1.48), (1.6, 1.3, 0.16), M["T2_Mai_Do"])
        g.box((2.4, 1.73, 0.75), (0.45, 0.04, 0.55), M["T2_Bang_Den"])
        tmp = g.done(c, bevel=0.01)
        old = dm.data; dm.data = tmp.data; bpy.data.objects.remove(tmp)
    hatch = bpy.data.objects.get("Kay_DoMai")
    # nắp cửa mái tách riêng (mở được)
    g = MB("Kay_NapMai")
    g.box((0.45, 0, 0.02), (0.9, 0.9, 0.04), M["T2_Go"])
    g.box((0.45, 0, 0.05), (0.2, 0.06, 0.03), M["T2_SatDen"])
    nm_ = g.done(c, bevel=0.004); nm_.parent = mai; nm_.location = (0.75, 1.0, 0.56)
    info["nap_mai"] = nm_
    ga2 = bpy.data.objects.get("Kay_Ga2")
    if ga2 is not None: ga2.location = (0.2, 2.75, 0.32)
    ga = bpy.data.objects.get("Kay_Ga")
    if ga is not None: ga.location = (2.6, -1.5, 0.3); ga.rotation_euler = (0, 0, R_(70))
    # bậc gỗ dưới cửa sổ tháp + thước nhỏ ở cửa mái
    g = MB("Kay_BacMai")
    g.box((-w / 2 + 0.45, -0.5, 0.45), (0.5, 0.9, 0.3), M["T2_Go"])
    bm_ = g.done(c, bevel=0.01); bm_.parent = mai
    g = MB("Kay_ThuocMai")
    g.box((0, 0, 0.5), (0.04, 0.16, 1.0), M["T2_Thuoc"])
    th = g.done(c); th.parent = mai; th.location = (1.2 - 0.53, 1.0, 0.3)
    g = MB("Kay_VachMai")
    g.box((0, 0, 0), (0.05, 0.24, 0.024), M["T2_Chu_Do"])
    vm = g.done(c); vm.parent = mai; vm.location = (1.2 - 0.53, 1.0, 1.0)
    info["thuoc_mai"] = th; info["vach_mai"] = vm


def cua_so_268(c):
    """cửa sổ lồi trên mặt đông tháp thị trưởng, ngay trước mái nhà Kay khi nhà lên 268 tầng; hai cánh mở ra"""
    z0 = W.z_tang(269) + 0.85                       # bậu cửa (ngang sàn mái Kay + 0,5)
    x0, y0 = 8.0, 12.0                             # giữa hai cửa sổ hông tháp (y 10,64 và 13,32)
    root = obj_rong("CS268", c, (x0, y0, z0))
    g = MB("CS268_Khung")
    w, h, sau = 1.2, 1.8, 0.34
    g.box((sau / 2, 0, -0.2), (sau + 0.1, w + 0.3, 0.4), M["T2_Son_Trang"])          # bệ cửa lồi (che chân người đứng trong)
    g.box((sau / 2 + 0.01, 0, -0.02), (sau + 0.14, w + 0.34, 0.06), M["T2_Vang_Kim"])
    g.box((sau / 2, 0, h + 0.06), (sau + 0.1, w + 0.3, 0.12), M["T2_Vang_Kim"])
    for sy in (-1, 1):
        g.box((sau / 2, sy * (w / 2 + 0.07), h / 2), (sau + 0.1, 0.14, h + 0.12), M["T2_Vang_Kim"])
    g.box((0.03, 0, h / 2), (0.04, w, h), M["T2_Tuong_Trong"])                 # vách trong sáng ấm (nhô khỏi mặt tháp)
    g.box((0.08, 0, 0.02), (0.06, w, 0.04), M["T2_San_Go"])
    g.box((sau + 0.05, 0, h + 0.45), (0.06, 0.9, 0.45), M["T2_Bang_Do"])
    kh = g.done(c, bevel=0.01); kh.parent = root
    t = W.chu("CS268_So", "268", 0.34, (sau + 0.09, 0, h + 0.45), (R_(90), 0, R_(90)), "T2_Bang_Vang", c, extrude=0.01)
    t.parent = root; t.data.align_y = 'CENTER'
    canh = []
    for sy in (-1, 1):
        g = MB(f"CS268_Canh{sy}")
        g.box((0, sy * w / 4, h / 2), (0.05, w / 2, h), M["T2_Vang_Kim"])
        g.box((0.03, sy * w / 4, h / 2), (0.02, w / 2 - 0.16, h - 0.16), M["T2_Kinh"])
        cv = g.done(c, bevel=0.005); cv.parent = root
        cv.location = (sau + 0.03, sy * -w / 2, 0)                              # bản lề ở mép ngoài
        canh.append(cv)
    ld = bpy.data.lights.new("CS268_Den", 'POINT'); ld.energy = 25; ld.color = (1.0, 0.85, 0.6)
    lo = bpy.data.objects.new("CS268_Den", ld); c.objects.link(lo); lo.parent = root; lo.location = (0.1, 0, h * 0.8)
    CANH["cs268"] = dict(root=root, canh=canh, z0=z0, x0=x0, y0=y0, w=w, h=h)


def mo_cs268(k):
    """k 0..1: hai cánh cửa sổ 268 mở ra ngoài"""
    cs = CANH["cs268"]
    for cv, sy in zip(cs["canh"], (-1, 1)):
        cv.rotation_euler = (0, 0, R_(sy * 100 * k))


# =====================================================================
# N3: sảnh thang máy (trệt tháp thị trưởng)
# =====================================================================
def sanh_thang_may(c):
    info = W.NHA["ThapTT"]
    root, w, d = info["root"], info["w"], info["d"]
    g = MB("Sanh_Vo")
    g.box((0, 0, 0.1), (w - 0.1, d - 0.1, 0.2), M["T2_DaHoa"])
    g.box((0, 0, 3.3), (w, d, 0.2), M["T2_Tran_Sanh"])
    g.box((0, d / 2 - 0.1, 1.7), (w, 0.2, 3.4), M["T2_Tuong_Sanh"])
    for sx in (-1, 1):
        g.box((sx * (w / 2 - 0.1), 0, 1.7), (0.2, d, 3.4), M["T2_Tuong_Sanh"])
    tuong_x(g, -d / 2 + 0.1, -w / 2, w / 2, 0, 3.4, 0.2, M["T2_Tuong_Sanh"], [(-0.65, 0.65, 0, 2.45), (-6, -3, 0.8, 2.6), (3, 6, 0.8, 2.6)])
    g.box((0, d / 2 - 0.22, 0.6), (w - 0.4, 0.05, 1.2), M["T2_Go"])               # ốp gỗ chân tường
    yb = d / 2 - 0.2
    for sx in (-1.6, 1.6):                                                        # hai cửa thang máy
        g.box((sx, yb - 0.06, 1.3), (1.6, 0.1, 2.6), M["T2_Vang_Kim"])
        for k in (-1, 1):
            g.box((sx + k * 0.33, yb - 0.12, 1.25), (0.64, 0.04, 2.45), M["T2_Dong"])
        g.box((sx, yb - 0.08, 2.95), (1.0, 0.06, 0.4), M["T2_Vien_Den"])         # bảng số tầng
    g.box((0, yb - 0.08, 1.2), (0.22, 0.05, 0.38), M["T2_Dong"])                 # bảng nút gọi
    for k in (-1, 1):
        g.cyl((0, yb - 0.1, 1.2 + k * 0.08), (0, yb - 0.13, 1.2 + k * 0.08), 0.04, M["T2_Den_Do"], segs=12)
    for sx in (-4.5, 4.5):                                                        # chậu cây
        g.lathe([(0.0, 0.0), (0.35, 0.0), (0.42, 0.7), (0.0, 0.7)], (sx, yb - 0.6, 0.2), M["T2_Gach_Kem"], segs=18)
        g.box((sx, yb - 0.6, 1.4), (0.8, 0.8, 1.1), M["T2_La1"])
        g.box((sx, yb - 0.6, 2.1), (0.55, 0.55, 0.5), M["T2_La2"])
    g.box((-4.0, -1.0, 0.75), (2.6, 0.7, 1.1), M["T2_Go"])                       # quầy lễ tân
    g.box((-4.0, -1.0, 1.32), (2.7, 0.8, 0.05), M["T2_Vang_Kim"])
    g.box((0, -1.0, 0.205), (2.0, 9.0, 0.01), M["T2_DoTuoi"])                    # thảm đỏ vào sảnh
    for k in range(6):                                                            # đèn chùm
        a = R_(k * 60)
        g.box((math.cos(a) * 0.5, 0.5 + math.sin(a) * 0.5, 2.7), (0.1, 0.1, 0.25), M["T2_DenTran"])
    g.cyl((0, 0.5, 2.85), (0, 0.5, 3.2), 0.03, M["T2_Vang_Kim"], segs=8)
    g.lathe([(0.0, 0.0), (0.6, 0.0), (0.62, 0.06), (0.0, 0.06)], (0, 0.5, 2.8), M["T2_Vang_Kim"], segs=24)
    vo = g.done(c, bevel=0.01); vo.parent = root
    bien_ = []
    for k, sx in enumerate((-1.6, 1.6)):
        t = W.chu(f"Sanh_Ket{k}", "KẸT", 0.22, (sx, yb - 0.115, 2.95), (R_(90), 0, 0), "T2_Den_Do", c, extrude=0.004)
        t.parent = root; t.data.align_y = 'CENTER'
        bien_.append(t)
    b, t = W.bien("Sanh_BienTM", "THANG MÁY", 2.2, 0.36, (0, yb - 0.12, 3.0), 0, nen="T2_Vien_Den", mau_chu="T2_Bang_Vang", coll_=c,
                  size=0.2, vien="T2_Vang_Kim", parent=root)
    ld = bpy.data.lights.new("Sanh_Den", 'AREA'); ld.energy = 300; ld.size = 6.0; ld.color = (1.0, 0.92, 0.8)
    lo = bpy.data.objects.new("Sanh_Den", ld); c.objects.link(lo); lo.parent = root; lo.location = (0, 1.0, 3.1)
    CANH["sanh"] = dict(ket=bien_)


# =====================================================================
# N8: trường + lớp 6A (phía nam quảng trường, cửa sổ lớp nhìn ra phố tháp)
# =====================================================================
LOP = dict(x0=0.0, x1=10.0, y0=-37.0, y1=-30.0, z0=3.4, z1=6.6)


def truong_lop(c):
    x0, x1, y0, y1, z0, z1 = LOP["x0"], LOP["x1"], LOP["y0"], LOP["y1"], LOP["z0"], LOP["z1"]
    # dọn tháp xa lỡ đứng chỗ trường
    for ob in list(bpy.data.objects):
        if not ob.name.startswith("ThapXa_"): continue
        p = ob.matrix_world.translation
        if -16 < p.x < 26 and -60 < p.y < -26:
            bpy.data.objects.remove(ob)
    GD, TR = M["T2_Gach_Do"], M["T2_Tuong_Lop"]
    g = MB("Truong_Vo")
    XA, XB, YA, YB = -6.0, 16.0, -44.0, -30.0
    g.box(((XA + XB) / 2, (YA + YB) / 2, (z0 - 0.2) / 2), (XB - XA, YB - YA, z0 + 0.2), GD)      # trệt (chân lún xuống nền)
    g.box(((XA + XB) / 2, (YB - 23.0) / 2 + 0.0, -0.02), (XB - XA + 6, -23.0 - YB, 0.16), M["T2_Via"])   # sân trường
    g.box(((XA + XB) / 2, (YA + YB) / 2, (z1 + 9.8) / 2 + 0.0), (XB - XA, YB - YA, 9.8 - z1), GD)  # tầng 3
    g.box(((XA + x0) / 2, (YA + YB) / 2, (z0 + z1) / 2), (x0 - XA, YB - YA, z1 - z0), GD)         # khối tầng 2 hai bên lớp
    g.box(((x1 + XB) / 2, (YA + YB) / 2, (z0 + z1) / 2), (XB - x1, YB - YA, z1 - z0), GD)
    g.box(((x0 + x1) / 2, (YA + y0) / 2, (z0 + z1) / 2), (x1 - x0, y0 - YA, z1 - z0), GD)
    lo = [(1.0, 3.0, 4.3, 6.1), (4.0, 6.0, 4.3, 6.1), (7.0, 9.0, 4.3, 6.1)]
    tuong_x(g, y1 - 0.075, x0, x1, z0, z1, 0.15, GD, lo)
    for (xa, xb, za, zb) in lo:
        khung_cs(g, (xa + xb) / 2, y1, (za + zb) / 2, xb - xa, zb - za, "T2_Vien_Trang", 'x', 1)
    # mặt bắc: cửa sổ kính các tầng khác + cửa chính + gờ + lan can mái
    for zc in (1.8, 8.2):
        for k in range(8):
            x = XA + 1.4 + k * 2.75
            if zc < 3 and 3.0 < x < 7.0: continue
            W._cua_so(g, x, YB, zc, 1.6, 1.5, "T2_Vien_Trang", ra=1)
    for x in (XA + 1.4, XA + 1.4 + 2.75, 12.6, 15.0):
        if x < XB - 0.5: W._cua_so(g, x, YB, 5.2, 1.6, 1.5, "T2_Vien_Trang", ra=1)
    g.box((5.0, YB + 0.05, 1.3), (2.6, 0.1, 2.6), M["T2_Cua_Lam"])
    g.box((5.0, YB + 0.12, 2.75), (3.2, 0.2, 0.3), M["T2_Vien_Trang"])
    for zc in (z0, z1, 9.8):
        g.box(((XA + XB) / 2, YB + 0.08, zc), (XB - XA + 0.2, 0.16, 0.2), M["T2_Vien_Trang"])
    g.box(((XA + XB) / 2, (YA + YB) / 2, 10.1), (XB - XA + 0.2, YB - YA + 0.2, 0.6), M["T2_Vien_Trang"])
    for k in range(12):
        g.box((XA + 1 + k * 1.8, YB + 1.2, 0.08), (0.9, 2.4, 0.16), M["T2_BeTong"])
    vo = g.done(c, bevel=0.01)
    W.bien("Truong_Bien", "TRƯỜNG THCS THỊ TRẤN THÁP", 7.0, 0.8, (5.0, YB + 0.2, 3.05), R_(180), nen="T2_Bang_Xanh",
           mau_chu="T2_Chu_Trang", coll_=c, size=0.38)
    # ---- trong lớp
    g = MB("Lop_Trong")
    g.box(((x0 + x1) / 2, (y0 + y1) / 2, z0 + 0.03), (x1 - x0, y1 - y0, 0.06), M["T2_San_Lop"])
    g.box(((x0 + x1) / 2, (y0 + y1) / 2, z1 - 0.03), (x1 - x0, y1 - y0, 0.06), M["T2_TranTrang"])
    lo_in = [(a, b, za, zb) for (a, b, za, zb) in lo]
    tuong_x(g, y1 - 0.16, x0, x1, z0, z1, 0.02, TR, lo_in)
    tuong_x(g, y0 + 0.01, x0, x1, z0, z1, 0.02, TR, [(8.4, 9.4, z0, z0 + 2.3)])
    tuong_y(g, x0 + 0.01, y0, y1 - 0.15, z0, z1, 0.02, TR)
    tuong_y(g, x1 - 0.01, y0, y1 - 0.15, z0, z1, 0.02, TR)
    for (cx, cy, sx, sy) in ((x0 + 0.03, (y0 + y1) / 2, 0.02, y1 - y0), (x1 - 0.03, (y0 + y1) / 2, 0.02, y1 - y0),
                             ((x0 + x1) / 2, y0 + 0.03, x1 - x0, 0.02)):
        g.box((cx, cy, z0 + 0.5), (sx, sy, 0.9), M["T2_Tuong_LopDuoi"])               # ốp chân tường xanh
    g.box((8.9, y0 + 0.04, z0 + 1.15), (1.0, 0.04, 2.3), M["T2_Cua_Vang"])           # cửa lớp
    # bảng phấn (tường tây)
    g.box((x0 + 0.05, -33.5, z0 + 1.55), (0.06, 4.2, 1.4), M["T2_Go_Sam"])
    g.box((x0 + 0.08, -33.5, z0 + 1.55), (0.02, 4.0, 1.25), M["T2_Bang_Phan"])
    g.box((x0 + 0.14, -33.5, z0 + 0.88), (0.12, 4.0, 0.04), M["T2_Go_Sam"])
    g.box((1.2, -33.5, z0 + 0.4), (0.7, 1.3, 0.8), M["T2_Go"])                      # bàn giáo viên
    # bàn ghế học sinh (quay về bảng)
    for cx in (3.3, 5.4, 7.5):
        for cy in (-35.6, -33.6, -31.6):
            g.box((cx, cy, z0 + 0.7), (0.55, 1.2, 0.04), M["T2_Go"])
            for sy in (-0.5, 0.5):
                g.box((cx, cy + sy, z0 + 0.35), (0.45, 0.05, 0.7), M["T2_SatDen"])
                g.box((cx + 0.55, cy + sy * 0.6, z0 + 0.42), (0.38, 0.38, 0.04), M["T2_Go"])
                g.box((cx + 0.72, cy + sy * 0.6, z0 + 0.65), (0.04, 0.38, 0.45), M["T2_Go"])
                g.box((cx + 0.55, cy + sy * 0.6, z0 + 0.21), (0.04, 0.04, 0.42), M["T2_SatDen"])
    # bảng tin tường nam + đèn trần
    g.box((4.5, y0 + 0.05, z0 + 1.8), (2.4, 0.04, 1.1), M["T2_Go_Sam"])
    for k, mm in enumerate(("T2_Giay", "T2_Bong_Vang", "T2_Giay", "T2_Bong_Hong", "T2_Giay")):
        g.box((3.6 + k * 0.45, y0 + 0.08, z0 + 1.8 + (0.15 if k % 2 else -0.1)), (0.35, 0.01, 0.42), M[mm])
    for cx in (2.5, 7.0):
        for cy in (-35.0, -32.0):
            g.box((cx, cy, z1 - 0.08), (1.2, 0.3, 0.05), M["T2_DenTran"])
    # tường đông: tranh ảnh hai bên thước đo + dải ô màu chữ cái trên cao + đồng hồ
    for (cy, cz, ww, hh, mt) in ((-36.1, 1.75, 1.2, 0.85, "T2_Bong_Lam"), (-35.0, 1.6, 0.5, 0.65, "T2_Bong_Vang"),
                                 (-31.4, 1.85, 0.6, 0.75, "T2_Bong_XanhLa"), (-30.6, 1.55, 0.45, 0.55, "T2_Bong_Hong")):
        g.box((x1 - 0.025, cy, z0 + cz), (0.012, ww + 0.06, hh + 0.06), M["T2_Go_Sam"])
        g.box((x1 - 0.035, cy, z0 + cz), (0.01, ww, hh), M["T2_Giay"])
        g.box((x1 - 0.04, cy, z0 + cz - 0.06), (0.01, ww * 0.75, hh * 0.5), M[mt])
        g.box((x1 - 0.04, cy, z0 + cz + hh * 0.33), (0.01, ww * 0.6, 0.05), M["T2_Chu_Den"])
    mo = ["T2_Bong_Do", "T2_Bong_Vang", "T2_Bong_Lam", "T2_Bong_XanhLa", "T2_Bong_Hong"]
    for k in range(16):
        cy = y0 + 0.45 + k * (y1 - y0 - 0.9) / 15
        g.box((x1 - 0.03, cy, z0 + 2.75), (0.012, 0.32, 0.32), M[mo[k % 5]])
        g.box((x1 - 0.04, cy, z0 + 2.75), (0.01, 0.14, 0.16), M["T2_Giay"])
    g.cyl((x1 - 0.02, -34.4, z0 + 2.3), (x1 - 0.06, -34.4, z0 + 2.3), 0.18, M["T2_Bang_Kem"], segs=24)
    g.box((x1 - 0.065, -34.4, z0 + 2.35), (0.01, 0.02, 0.12), M["T2_Chu_Den"])
    lop = g.done(c, bevel=0.006)
    # chữ phấn trên bảng
    t = W.chu("Lop_ChuBang", "LỚP 6A\nThứ Sáu", 0.32, (x0 + 0.1, -33.5, z0 + 1.65), (R_(90), 0, R_(90)), "T2_Phan_Trang", c,
              font=W.FONT_PHAN, extrude=0.002)
    t.data.align_y = 'CENTER'
    W.bien("Lop_BienCua", "LỚP 6A", 0.9, 0.34, (8.9, y0 + 0.07, z0 + 2.55), R_(180), nen="T2_Bang_Xanh", mau_chu="T2_Chu_Trang",
           coll_=c, size=0.2)
    # thước đo chiều cao lớp (tường đông) + bảng tên
    g = MB("Lop_Thuoc")
    g.box((0, 0, 1.45), (0.012, 0.16, 0.9), M["T2_Thuoc"])
    th = g.done(c); th.location = (x1 - 0.04, -33.4, z0); th.rotation_euler = (0, 0, R_(90))
    g = MB("Lop_GiayThuoc")
    g.box((x1 - 0.03, -33.4, z0 + 1.45), (0.01, 0.9, 1.1), M["T2_Giay"])
    g.done(c)
    for so in (110, 130, 150, 170):
        t = W.chu(f"Lop_ThuocSo{so}", str(so), 0.05, (x1 - 0.05, -33.25, z0 + so / 100.0 + 0.01), (R_(90), 0, R_(-90)), "T2_Chu_Den", c,
                  font=W.FONT_B, extrude=0.002)
        t.data.align_x = 'LEFT'
    ten = (("KAY", 1.74, "T2_Chu_Do"), ("TIN", 1.62, "T2_Chu_Den"), ("MAI", 1.48, "T2_Chu_Den"), ("AN", 1.45, "T2_Chu_Den"),
           ("BÌNH", 1.41, "T2_Chu_Den"), ("HOA", 1.38, "T2_Chu_Den"))
    for k, (nm, h, mm) in enumerate(ten):
        y = -33.62 - (k % 2) * 0.0
        g = MB(f"Lop_Vach_{k}")
        g.box((x1 - 0.045, -33.4, z0 + h), (0.01, 0.42 if k == 0 else 0.3, 0.012), M[mm])
        g.done(c)
        t = W.chu(f"Lop_Ten_{k}", f"{nm} {int(h * 100)}", 0.065 if k == 0 else 0.045, (x1 - 0.05, -33.72, z0 + h + 0.005),
                  (R_(90), 0, R_(-90)), mm, c, font=W.FONT, extrude=0.002)
        t.data.align_x = 'RIGHT'
    # đèn lớp
    for (cx, cy) in ((2.5, -33.5), (7.0, -33.5)):
        la = bpy.data.lights.new(f"Lop_Den{cx}", 'AREA'); la.energy = 260; la.size = 3.0; la.color = (1.0, 0.97, 0.92)
        lo_ = bpy.data.objects.new(f"Lop_Den{cx}", la); c.objects.link(lo_); lo_.location = (cx, cy, z1 - 0.15)
    CANH["lop"] = LOP


# =====================================================================
# N10: sân thượng tháp thị trưởng (tiệc lớp 6A)
# =====================================================================
def bong_bay(g, x, y, z, n=5, seed=0, day=1.2):
    rnd = random.Random(seed)
    mau = ["T2_Bong_Do", "T2_Bong_Vang", "T2_Bong_Lam", "T2_Bong_Trang", "T2_Bong_Hong", "T2_Bong_XanhLa"]
    for k in range(n):
        bx, by, bz = x + rnd.uniform(-0.35, 0.35), y + rnd.uniform(-0.35, 0.35), z + day + rnd.uniform(0, 0.5)
        g.lathe([(0.0, -0.17), (0.12, -0.12), (0.16, 0.0), (0.13, 0.12), (0.0, 0.19)], (bx, by, bz), M[rnd.choice(mau)], segs=14)
        g.cyl((x, y, z), (bx, by, bz - 0.17), 0.004, M["T2_Bong_Trang"], segs=4)


def san_thuong(c):
    info = W.NHA["ThapTT"]
    mai = info["mai"]
    Z = 0.31
    g = MB("ST_Tiec")
    g.box((0, 0, Z + 0.006), (info["w"] - 0.7, info["d"] - 0.7, 0.012), M["T2_San_Mai"])   # lát gạch cam cho tiệc
    for (cx, cy) in ((-3.0, -0.6), (3.0, -0.6)):                                  # 2 bàn dài trải khăn
        g.box((cx, cy, Z + 0.72), (3.0, 0.95, 0.05), M["T2_Vai_Trang"])
        g.box((cx, cy - 0.47, Z + 0.6), (3.0, 0.02, 0.25), M["T2_Vai_Do"])
        for sx in (-1.4, 1.4):
            for sy in (-0.4, 0.4):
                g.box((cx + sx, cy + sy, Z + 0.36), (0.05, 0.05, 0.72), M["T2_SatDen"])
        g.cyl((cx - 0.8, cy, Z + 0.75), (cx - 0.8, cy, Z + 0.95), 0.2, M["T2_Bot_Banh"], segs=20)      # bánh
        g.cyl((cx - 0.8, cy, Z + 0.95), (cx - 0.8, cy, Z + 0.98), 0.2, M["T2_Bong_Hong"], segs=20)
        for k in range(6):
            g.cyl((cx - 0.2 + k * 0.25, cy + 0.2, Z + 0.75), (cx - 0.2 + k * 0.25, cy + 0.2, Z + 0.87), 0.035,
                  M["T2_Bong_Do" if k % 2 else "T2_Bong_Lam"], segs=10)
            g.cyl((cx - 0.2 + k * 0.25, cy - 0.15, Z + 0.75), (cx - 0.2 + k * 0.25, cy - 0.15, Z + 0.76), 0.1, M["T2_Vai_Trang"], segs=14)
        g.lathe([(0.0, 0.0), (0.2, 0.0), (0.25, 0.12), (0.0, 0.12)], (cx + 1.0, cy, Z + 0.75), M["T2_Go"], segs=16)
        for k in range(5):
            g.lathe([(0.0, 0.0), (0.06, 0.03), (0.0, 0.08)], (cx + 0.95 + (k % 3) * 0.06, cy - 0.05 + (k // 3) * 0.1, Z + 0.86),
                    M["T2_Bong_Do" if k % 2 else "T2_Bong_Vang"], segs=8)
    g.box((0, -3.2, Z + 0.55), (1.2, 0.7, 0.05), M["T2_Go"])                        # bàn trà thấp của mẹ
    for sx in (-0.5, 0.5):
        for sy in (-0.28, 0.28):
            g.box((sx, -3.2 + sy, Z + 0.27), (0.05, 0.05, 0.54), M["T2_Go_Sam"])
    for sx in (-4.0, 4.0):                                                         # cột băng rôn
        g.cyl((sx, 5.8, Z), (sx, 5.8, Z + 3.3), 0.06, M["T2_Vang_Kim"], segs=10)
    for (x, y) in ((-7.2, -6.2), (7.2, -6.2), (-7.2, 6.2), (7.2, 6.2), (-4.0, 5.8), (4.0, 5.8)):
        bong_bay(g, x, y, Z + (3.3 if abs(y - 5.8) < 0.1 else 0.9), n=6, seed=int(x * 10 + y), day=0.9)
    # thùng pháo hoa xếp góc đông
    for k in range(7):
        cx, cy = 6.6 + (k % 2) * 0.62, -3.2 + (k // 2) * 0.62
        cz = Z + 0.23 + (0.46 if k == 6 else 0)
        g.box((cx, cy, cz), (0.58, 0.56, 0.45), M["T2_Thung_Phao"])
        g.box((cx, cy, cz + 0.23), (0.6, 0.58, 0.02), M["T2_Bang_Vang"])
        for j in range(4):
            g.cyl((cx - 0.15 + (j % 2) * 0.3, cy - 0.12 + (j // 2) * 0.24, cz + 0.23), (cx - 0.15 + (j % 2) * 0.3, cy - 0.12 + (j // 2) * 0.24, cz + 0.33),
                  0.07, M["T2_Bong_Vang" if j % 2 else "T2_Bong_Lam"], segs=10)
    # dây đèn
    pts = [(-7.6, -6.6), (-4.0, 5.8), (4.0, 5.8), (7.6, -6.6)]
    for (a, b) in zip(pts, pts[1:]):
        for j in range(15):
            u = (j + 0.5) / 15
            x = a[0] + (b[0] - a[0]) * u; y = a[1] + (b[1] - a[1]) * u
            sag = 0.5 * math.sin(math.pi * u)
            g.box((x, y, Z + 3.0 - sag), (0.07, 0.07, 0.1), M["T2_DenDay" if j % 2 else "T2_Bong_Vang"])
    st = g.done(c, bevel=0.005); st.parent = mai
    b, t = W.bien("ST_BangRon", "MỪNG THẮNG CỬ – TIỆC LỚP 6A", 7.6, 0.85, (0, 5.75, Z + 2.75), 0, nen="T2_Bang_Do",
                  mau_chu="T2_Bang_Vang", coll_=c, size=0.4, vien="T2_Vang_Kim")
    b.parent = mai
    ch = []
    for k in range(7):
        t = W.chu(f"ST_Thung_Chu{k}", "PHÁO HOA", 0.09, (6.6 + (k % 2) * 0.62, -3.2 + (k // 2) * 0.62 - 0.285, Z + 0.25 + (0.46 if k == 6 else 0)),
                  (R_(90), 0, 0), "T2_Bang_Vang", c, extrude=0.003)
        t.parent = mai
    CANH["san_thuong"] = dict(mai=mai, z=Z)


# =====================================================================
# N11: kho pháo hoa tầng 150   |   N13: cầu thang tầng cao
# =====================================================================
def kho_phao(c):
    z0 = W.z_tang(150)
    X0, X1, Y0, Y1 = -7.9, -1.5, 9.2, 16.0
    g = MB("Kho_Vo")
    g.box(((X0 + X1) / 2, (Y0 + Y1) / 2, z0 + 0.05), (X1 - X0, Y1 - Y0, 0.1), M["T2_San_Kho"])
    for (cx, cy, sx, sy) in (((X0 + X1) / 2, Y1 - 1.0, X1 - X0 - 0.4, 0.1), (-2.7, (Y0 + Y1) / 2, 0.1, Y1 - Y0 - 2.4)):
        g.box((cx, cy, z0 + 0.102), (sx, sy, 0.006), M["T2_Vach_Vang"])            # vạch vàng an toàn trên sàn
    g.box(((X0 + X1) / 2, (Y0 + Y1) / 2, z0 + 3.0), (X1 - X0, Y1 - Y0, 0.1), M["T2_TranTrang"])
    for yy in (Y0 + 1.2, (Y0 + Y1) / 2, Y1 - 1.2):                     # ống chữa cháy đỏ chạy dọc trần + đầu phun
        g.cyl((X0 + 0.1, yy, z0 + 2.8), (X1 - 0.1, yy, z0 + 2.8), 0.045, M["T2_Chu_Do"], segs=10)
        for k in range(int((X1 - X0) / 1.5)):
            xx = X0 + 0.75 + k * 1.5
            g.cyl((xx, yy, z0 + 2.8), (xx, yy, z0 + 2.68), 0.025, M["T2_Vang_Kim"], segs=8)
    tuong_y(g, X0 + 0.05, Y0, Y1, z0, z0 + 3.0, 0.1, M["T2_BeTong_Son"], [(12.0, 13.4, z0 + 1.0, z0 + 2.4)])
    tuong_y(g, X1 - 0.05, Y0, Y1, z0, z0 + 3.0, 0.1, M["T2_BeTong_Son"])
    tuong_x(g, Y0 + 0.05, X0, X1, z0, z0 + 3.0, 0.1, M["T2_BeTong_Son"])
    tuong_x(g, Y1 - 0.05, X0, X1, z0, z0 + 3.0, 0.1, M["T2_BeTong_Son"])
    for (cx, cy, sx, sy) in ((X0 + 0.11, (Y0 + Y1) / 2, 0.02, Y1 - Y0), (X1 - 0.11, (Y0 + Y1) / 2, 0.02, Y1 - Y0),
                             ((X0 + X1) / 2, Y1 - 0.11, X1 - X0, 0.02)):
        g.box((cx, cy, z0 + 0.6), (sx, sy, 1.0), M["T2_BeTong_SonDuoi"])
    khung_cs(g, X0, 12.7, z0 + 1.7, 1.4, 1.4, "T2_Vien_Trang", 'y', -1)
    for k in range(3):                                                             # kệ sắt + thùng
        for lv in range(3):
            g.box((-6.0 + k * 1.6, Y1 - 0.5, z0 + 0.2 + lv * 0.9), (1.5, 0.6, 0.05), M["T2_SatDen"])
            for j in range(2):
                g.box((-6.35 + k * 1.6 + j * 0.7, Y1 - 0.5, z0 + 0.45 + lv * 0.9), (0.6, 0.5, 0.45), M["T2_Thung_Phao"])
        for sx in (-0.72, 0.72):
            g.box((-6.0 + k * 1.6 + sx, Y1 - 0.5, z0 + 1.4), (0.05, 0.6, 2.8), M["T2_SatDen"])
    for k in range(6):                                                             # chồng thùng giữa kho (thùng cháy ở đây)
        cx, cy = -4.6 + (k % 3) * 0.66, 12.0 + (k // 3) * 0.62
        g.box((cx, cy, z0 + 0.33), (0.6, 0.56, 0.46), M["T2_Thung_Phao"])
        g.box((cx, cy, z0 + 0.57), (0.62, 0.58, 0.02), M["T2_Bang_Vang"])
    g.box((-4.0, Y0 + 0.4, z0 + 0.4), (1.0, 0.6, 0.7), M["T2_Go"])
    for k in range(5):                                                             # thùng xếp sát tường trái (cạnh cửa sổ)
        cx, cy, lv = -7.25 + (k % 2) * 0.66, 9.9 + (k // 4) * 0.62, (k // 2) % 2
        g.box((cx, cy, z0 + 0.33 + lv * 0.48), (0.6, 0.56, 0.46), M["T2_Thung_Phao"])
        g.box((cx, cy, z0 + 0.57 + lv * 0.48), (0.62, 0.58, 0.02), M["T2_Bang_Vang"])
    g.box((-6.9, 11.4, z0 + 0.12), (1.2, 1.0, 0.12), M["T2_Go"])                  # pallet gỗ
    g.cyl((-4.6, 13.0, z0 + 3.0), (-4.6, 13.0, z0 + 2.5), 0.01, M["T2_SatDen"], segs=6)
    g.box((-4.6, 13.0, z0 + 2.45), (0.1, 0.1, 0.12), M["T2_DenTran"])
    kv = g.done(c, bevel=0.006)
    for k in range(6):
        cx, cy = -4.6 + (k % 3) * 0.66, 12.0 + (k // 3) * 0.62
        t = W.chu(f"Kho_ChuThung{k}", "PHÁO HOA\nCẤM LỬA", 0.075, (cx, cy - 0.285, z0 + 0.36), (R_(90), 0, 0), "T2_Bang_Vang", c, extrude=0.002)
        t.data.align_y = 'CENTER'
    W.bien("Kho_BienTang", "TẦNG 150", 1.8, 0.6, (X1 - 0.12, 13.6, z0 + 2.1), R_(-90), nen="T2_Bang_Vang", mau_chu="T2_Chu_Den",
           coll_=c, size=0.36, vien="T2_Vien_Den")
    W.bien("Kho_BienKho", "KHO PHÁO HOA · CẤM LỬA", 2.6, 0.4, (-4.7, Y1 - 0.14, z0 + 2.65), R_(180), nen="T2_Bang_Do",
           mau_chu="T2_Bang_Vang", coll_=c, size=0.17)
    ld = bpy.data.lights.new("Kho_Den", 'AREA'); ld.energy = 180; ld.size = 3.0; ld.color = (1.0, 0.9, 0.7)
    lo = bpy.data.objects.new("Kho_Den", ld); c.objects.link(lo); lo.location = (-4.6, 12.6, z0 + 2.8)
    CANH["kho"] = dict(z0=z0, chay=Vector((-4.6, 12.0, z0 + 0.6)))


def cau_thang(c):
    z0 = W.z_tang(279)
    X0, X1, Y0, Y1 = 2.5, 6.3, 16.5, 22.6
    g = MB("CT_Vo")
    nfl = 3
    zt = z0 + nfl * FH
    tuong_y(g, X0, Y0, Y1, z0 - 1.0, zt, 0.12, M["T2_BeTong_Son"])
    tuong_y(g, X1, Y0, Y1, z0 - 1.0, zt, 0.12, M["T2_BeTong_Son"])
    tuong_x(g, Y0, X0, X1, z0 - 1.0, zt, 0.12, M["T2_BeTong_Son"])
    tuong_x(g, Y1, X0, X1, z0 - 1.0, zt, 0.12, M["T2_BeTong_Son"])
    for (cx, cy, sx, sy) in ((X0 + 0.07, (Y0 + Y1) / 2, 0.02, Y1 - Y0), (X1 - 0.07, (Y0 + Y1) / 2, 0.02, Y1 - Y0)):
        for f in range(-1, nfl):
            g.box((cx, cy, z0 + f * FH + 0.5), (sx, sy, 0.9), M["T2_BeTong_SonDuoi"])
    xm = (X0 + X1) / 2
    wv = (X1 - X0 - 0.3) / 2
    for f in range(-1, nfl):
        zb = z0 + f * FH
        g.box((xm, Y0 + 0.8, zb), (X1 - X0, 1.5, 0.2), M["T2_BeTong"])                 # chiếu nghỉ sàn
        g.box((xm, Y1 - 0.8, zb + FH / 2), (X1 - X0, 1.5, 0.2), M["T2_BeTong"])        # chiếu nghỉ giữa
        n_b = 9
        L = (Y1 - 1.55) - (Y0 + 1.55)
        for k in range(n_b):
            # vế 1 (bên trái, đi lên về +Y), vế 2 (bên phải, đi lên về -Y)
            y1_ = Y0 + 1.55 + (k + 0.5) * L / n_b
            g.box((X0 + 0.06 + wv / 2, y1_, zb + (k + 1) * FH / 2 / (n_b + 1)), (wv, L / n_b + 0.02, 0.16), M["T2_BeTong"])
            y2_ = Y1 - 1.55 - (k + 0.5) * L / n_b
            g.box((X1 - 0.06 - wv / 2, y2_, zb + FH / 2 + (k + 1) * FH / 2 / (n_b + 1)), (wv, L / n_b + 0.02, 0.16), M["T2_BeTong"])
        for sx, z_a, z_b in ((xm - 0.08, zb, zb + FH / 2), (xm + 0.08, zb + FH / 2, zb + FH)):
            a = Vector((sx, Y0 + 1.55, (z_a if sx < xm else z_b) + 0.95)); b_ = Vector((sx, Y1 - 1.55, (z_b if sx < xm else z_a) + 0.95))
            g.cyl(a, b_, 0.03, M["T2_Bong_Vang"], segs=8)
            for k in range(6):
                p = a.lerp(b_, (k + 0.5) / 6)
                g.cyl(p - Vector((0, 0, 0.9)), p, 0.015, M["T2_SatDen"], segs=6)
    for f in range(nfl):
        zb = z0 + f * FH
        g.box((X1 - 0.08, Y0 + 0.8, zb + 2.35), (0.06, 0.6, 0.22), M["T2_Den_XanhLa"])
        g.box((X0 + 0.1, Y1 - 0.8, zb + FH / 2 + 2.2), (0.1, 0.14, 0.14), M["T2_Den_Do"])
        g.box((xm, Y0 + 0.8, zb + FH - 0.12), (0.5, 0.5, 0.04), M["T2_DenTran"])
    cv = g.done(c, bevel=0.005)
    so = []
    for f in range(nfl):
        zb = z0 + f * FH
        t = W.chu(f"CT_So{f}", f"TẦNG {279 + f}", 0.42, (xm, Y0 + 0.07, zb + 1.7), (R_(90), 0, R_(180)), "T2_Bong_Vang", c, extrude=0.004)
        t.data.align_y = 'CENTER'
        so.append(t)
        t4 = W.chu(f"CT_SoBen{f}", f"TẦNG {279 + f}", 0.3, (X0 + 0.1, Y0 + 1.25, zb + 1.95), (R_(90), 0, R_(90)), "T2_Bong_Vang", c,
                   extrude=0.004)
        t4.data.align_y = 'CENTER'
        so.append(t4)
        t2 = W.chu(f"CT_LoiThoat{f}", "LỐI THOÁT", 0.08, (X1 - 0.115, Y0 + 0.8, zb + 2.35), (R_(90), 0, R_(-90)), "T2_Chu_Trang", c,
                   extrude=0.002)
        t2.data.align_y = 'CENTER'
    for f in range(nfl):
        la = bpy.data.lights.new(f"CT_Den{f}", 'POINT'); la.energy = 90; la.color = (0.95, 0.97, 1.0)
        lo = bpy.data.objects.new(f"CT_Den{f}", la); c.objects.link(lo); lo.location = (xm, (Y0 + Y1) / 2, z0 + f * FH + 2.4)
    lr = bpy.data.lights.new("CT_LuaDuoi", 'POINT'); lr.energy = 0; lr.color = (1.0, 0.45, 0.1); lr.shadow_soft_size = 1.0
    lo = bpy.data.objects.new("CT_LuaDuoi", lr); c.objects.link(lo); lo.location = (xm, (Y0 + Y1) / 2, z0 - 0.3)
    CANH["cau_thang"] = dict(z0=z0, so=so, X0=X0, X1=X1, Y0=Y0, Y1=Y1, lua=lo, wv=wv)


def dat_so_cau_thang(k0):
    for i, t in enumerate(CANH["cau_thang"]["so"]):
        t.data.body = f"TẦNG {k0 + i // 2}"


# =====================================================================
# Khói, lửa (khối tròn kiểu Roblox, động theo thời gian)
# =====================================================================
def _cau(name, coll_, r, mat, sub=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(M[mat])
    ob = bpy.data.objects.new(name, me); coll_.objects.link(ob)
    return ob


class Khoi:
    """nhóm cụm khói/lửa; dat(t, ...) đặt lại vị trí theo thời gian"""
    def __init__(self, name, coll_, n, mat="T2_Khoi", r=1.0, seed=0, mats=None):
        rnd = random.Random(seed)
        self.p = []
        for k in range(n):
            mm = mats[k % len(mats)] if mats else mat
            ob = _cau(f"{name}_{k}", coll_, 1.0, mm)
            ob.visible_shadow = False
            self.p.append((ob, rnd.random(), rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(0.7, 1.3)))
        self.hien(False)

    def hien(self, v=True):
        for ob, *_ in self.p: ob.hide_render = ob.hide_viewport = not v

    def cot(self, t, goc, cao, rong=6.0, toc=4.0, r0=2.0, r1=7.0, lech=Vector((-1, 0, 0)), chu_ky=None):
        """cột khói bốc từ goc lên cao 'cao' (m): mỗi cụm chạy vòng theo pha"""
        goc = Vector(goc)
        T = chu_ky or (cao / toc)
        for ob, ph, a, b, s in self.p:
            u = (ph + t / T) % 1.0
            z = u * cao
            off = lech * (u * rong * 1.6) + Vector((a * rong * (0.3 + u), b * rong * (0.3 + u) * 0.8, 0))
            ob.location = goc + off + Vector((0, 0, z))
            rr = (r0 + (r1 - r0) * u) * s
            sw = 1.0 + 0.08 * math.sin(t * 3.0 + ph * 20)
            ob.scale = (rr * sw, rr, rr * 0.85)

    def bung(self, t, goc, rr=1.0, toc=1.0):
        """lửa/khói bùng tại chỗ: cụm nở to dần, nhấp nháy"""
        goc = Vector(goc)
        for ob, ph, a, b, s in self.p:
            u = (ph + t * toc) % 1.0
            ob.location = goc + Vector((a * 0.4 * rr, b * 0.4 * rr, u * 1.2 * rr))
            k = (1 - u) * rr * s * (0.35 + 0.15 * math.sin(t * 17 + ph * 30))
            ob.scale = (k, k, k * 1.3)


def khoi_lua(c):
    CANH["khoi_thap"] = Khoi("KhoiThap", c, 70, mats=["T2_Khoi", "T2_Khoi2", "T2_Khoi"], seed=3)
    CANH["lua_thap"] = Khoi("LuaThap", c, 16, mats=["T2_Lua", "T2_Lua_Vang"], seed=4)
    CANH["lua_nho"] = Khoi("LuaNho", c, 14, mats=["T2_Lua", "T2_Lua_Vang", "T2_Lua"], seed=5)
    CANH["khoi_nho"] = Khoi("KhoiNho", c, 18, mats=["T2_Khoi2", "T2_Khoi"], seed=6)
    ll = bpy.data.lights.new("Lua_Den", 'POINT'); ll.energy = 0; ll.color = (1.0, 0.45, 0.1); ll.shadow_soft_size = 0.5
    lo = bpy.data.objects.new("Lua_Den", ll); c.objects.link(lo)
    CANH["lua_den"] = lo


# =====================================================================
# Xe cứu hỏa + thang
# =====================================================================
def xe_cuu_hoa(c):
    root = obj_rong("XeCH", c, (-40, -1.6, 0))
    g = MB("XeCH_Than")
    g.box((-0.6, 0, 1.25), (6.4, 2.4, 1.6), M["T2_DoTuoi"])                       # thùng
    g.box((3.45, 0, 1.45), (1.7, 2.4, 2.0), M["T2_DoTuoi"])                      # cabin
    g.box((4.31, 0, 1.85), (0.04, 2.1, 0.9), M["T2_Kinh"])
    for sy in (-1, 1):
        g.box((3.45, sy * 1.21, 1.9), (1.2, 0.03, 0.75), M["T2_Kinh"])
        g.box((-0.6, sy * 1.21, 1.0), (6.4, 0.03, 0.14), M["T2_Son_Trang"])       # sọc trắng
        g.box((-0.6, sy * 1.215, 1.4), (6.0, 0.02, 0.05), M["T2_PhanQuang" if "T2_PhanQuang" in M else "T2_Bong_Vang"])
        for x in (-2.8, -1.2, 3.3):
            g.cyl((x, sy * 1.1, 0.5), (x, sy * 1.3, 0.5), 0.5, M["T2_Lop"], segs=18)
            g.cyl((x, sy * 1.29, 0.5), (x, sy * 1.33, 0.5), 0.25, M["T2_Kim"], segs=12)
        g.box((-0.6, sy * 1.22, 1.75), (5.6, 0.04, 0.5), M["T2_Kim"])               # hộc dụng cụ
    g.box((4.33, 0, 0.75), (0.1, 2.4, 0.35), M["T2_Kim"])
    for sy in (-0.8, 0.8):
        g.box((4.32, sy, 1.05), (0.06, 0.3, 0.2), M["T2_Den_Am"])
    g.box((3.45, 0, 2.5), (0.5, 1.6, 0.14), M["T2_Vien_Den"])
    g.box((3.45, -0.55, 2.62), (0.4, 0.4, 0.12), M["T2_Den_Do"])
    g.box((3.45, 0.55, 2.62), (0.4, 0.4, 0.12), M["T2_Bong_Lam"])
    g.box((-2.6, 0, 2.15), (1.4, 1.4, 0.3), M["T2_SatDen"])                      # bàn xoay thang
    than = g.done(c, bevel=0.03); than.parent = root
    piv = obj_rong("XeCH_ThangGoc", c, (-2.6, 0, 2.45), root)                      # trục nâng thang (xoay quanh X cục bộ)
    g = MB("XeCH_ThangDoan")                                                       # 1 m thang, lặp bằng Array dọc +Y
    for sx in (-0.32, 0.32):
        g.box((sx, 0.5, 0), (0.08, 1.02, 0.16), M["T2_Son_Trang"])
    g.cyl((-0.32, 0.5, 0.0), (0.32, 0.5, 0.0), 0.025, M["T2_Kim"], segs=8)
    th = g.done(c); th.parent = piv
    a = th.modifiers.new("Mang", 'ARRAY'); a.use_relative_offset = False; a.use_constant_offset = True
    a.constant_offset_displace = (0, 1.0, 0); a.count = 6
    g = MB("XeCH_ThangDau")
    g.box((0, 0.15, 0.0), (0.9, 0.3, 0.3), M["T2_Kim"])
    g.cyl((0, 0.3, 0.1), (0, 0.8, 0.1), 0.06, M["T2_Kim"], segs=10)
    dau = g.done(c, bevel=0.01); dau.parent = piv; dau.location = (0, 6.0, 0)
    b, t = W.bien("XeCH_BienToiDa", "TỐI ĐA 30 TẦNG", 2.2, 0.55, (0, 0.05, 0.2), 0, nen="T2_Bang_Vang", mau_chu="T2_Chu_Do", coll_=c,
                  size=0.25, vien="T2_Vien_Den", tilt=-90)                     # nằm trong mặt thang, chữ đọc từ phía phố
    b.parent = dau
    CANH["xe"] = dict(root=root, piv=piv, thang=th, dau=dau, bien=b)


def dat_thang(dai, goc_do):
    """thang dài 'dai' m, nghiêng goc_do so với mặt đất (0 = nằm ngang chĩa về +Y, 90 = thẳng đứng)"""
    x = CANH["xe"]
    x["thang"].modifiers["Mang"].count = max(1, int(dai))
    x["dau"].location = (0, max(1, int(dai)) * 1.0, 0)
    x["piv"].rotation_euler = (R_(goc_do), 0, 0)          # thang chĩa về +Y (phía tháp) khi xe chạy dọc +X


# =====================================================================
# Đạo cụ nhỏ
# =====================================================================
def bia_cat_tong(c):
    g = MB("Bia")
    g.box((0, 0, 0), (0.72, 0.012, 0.5), M["T2_Bia"])
    for sx in (-1, 1):
        g.box((sx * 0.355, -0.007, 0), (0.012, 0.004, 0.5), M["T2_Go_Sam"])
    bia = g.done(c, bevel=0.002)
    t1 = W.chu("Bia_Dong1", "300 − 33 = 267", 0.085, (0, -0.008, 0.11), (R_(90), 0, 0), "T2_Chu_Den", c, font=W.FONT_PHAN, extrude=0.0005)
    t2 = W.chu("Bia_Dong2", "+ 1 TRỆT = 268", 0.085, (0, -0.008, -0.04), (R_(90), 0, 0), "T2_Chu_Den", c, font=W.FONT_PHAN, extrude=0.0005)
    for t in (t1, t2): t.parent = bia; t.data.align_y = 'CENTER'
    g = MB("Bia_Vong")
    for k in range(24):
        a0, a1 = 2 * math.pi * k / 24, 2 * math.pi * (k + 1) / 24
        p0 = Vector((0.2 + math.cos(a0) * 0.1, -0.009, -0.04 + math.sin(a0) * 0.07))
        p1 = Vector((0.2 + math.cos(a1) * 0.1, -0.009, -0.04 + math.sin(a1) * 0.07))
        g.cyl(p0, p1, 0.006, M["T2_Chu_Do"], segs=6)
    vg = g.done(c); vg.parent = bia
    t3 = W.chu("Bia_MoiVao", "MỜI VÀO\nCHƠI!", 0.13, (0, 0.008, 0), (R_(90), 0, R_(180)), "T2_Chu_Do", c, font=W.FONT_PHAN, extrude=0.0005)
    t3.parent = bia; t3.data.align_y = 'CENTER'
    g = MB("ButLong")
    g.cyl((0, 0, 0), (0, 0, 0.13), 0.009, M["T2_Chu_Den"], segs=8)
    g.cyl((0, 0, 0.13), (0, 0, 0.15), 0.005, M["T2_Chu_Den"], segs=8)
    but = g.done(c)
    CANH["bia"] = dict(bia=bia, d1=t1, d2=t2, vong=vg, moi=t3, but=but)
    return bia


def to_truy_na(c):
    """tờ truy nã dán cột đèn phố (cột x = -40, y = 4.6), mặt hướng -Y"""
    g = MB("TruyNa")
    g.box((0, 0, 0), (0.5, 0.008, 0.68), M["T2_Giay"])
    g.box((0, -0.005, 0.07), (0.22, 0.004, 0.2), M["T2_Bang_Kem"])
    g.box((0, -0.007, 0.07), (0.16, 0.004, 0.17), M["T2_Da_Trom" if "T2_Da_Trom" in M else "T2_Gach_Kem"])
    g.box((0, -0.009, 0.09), (0.165, 0.004, 0.04), M["T2_Chu_Den"])
    g.box((0, -0.009, 0.155), (0.17, 0.004, 0.05), M["T2_MuLen_Xam" if "T2_MuLen_Xam" in M else "T2_Gach_Xam"])
    tn = g.done(c)
    tn.location = (-40.0, 4.6 - 0.11, 2.1)
    for nm, body, sz, z, mm in (("TruyNa_T1", "TRUY NÃ", 0.1, 0.25, "T2_Chu_Do"), ("TruyNa_T2", "TRỘM KHÉT", 0.065, -0.09, "T2_Chu_Den"),
                                ("TruyNa_T3", "CAO 80 PHÂN", 0.058, -0.2, "T2_Chu_Do")):
        t = W.chu(nm, body, sz, (0, -0.006, z), (R_(90), 0, 0), mm, c, extrude=0.001)
        t.parent = tn; t.data.align_y = 'CENTER'
    CANH["truy_na"] = tn


def dien_thoai(name, c, chu=None, anh_thap=False):
    g = MB(name)
    g.box((0, 0, 0), (0.075, 0.01, 0.15), M["T2_DienThoai"])
    g.box((0, -0.0055, 0), (0.066, 0.002, 0.135), M["T2_ManHinh"])
    if anh_thap:
        for k, (x, h, mm) in enumerate(((-0.018, 0.1, "T2_Bong_Vang"), (0.012, 0.075, "T2_Bong_Lam"), (0.024, 0.04, "T2_Bong_Hong"))):
            g.box((x, -0.0068, -0.06 + h / 2), (0.02, 0.001, h), M[mm])
    ob = g.done(c, bevel=0.003)
    if chu:
        t = W.chu(name + "_Chu", chu, 0.016, (0, -0.0075, 0.052), (R_(90), 0, 0), "T2_Chu_Do", c, extrude=0.0005)
        t.parent = ob; t.data.align_y = 'CENTER'
    return ob


def vo_kay(c):
    g = MB("VoKay")
    g.box((0, 0, 0), (0.21, 0.29, 0.016), M["T2_Vo_Xanh"])
    g.box((0, 0.04, 0.0085), (0.14, 0.06, 0.002), M["T2_Giay"])
    vo = g.done(c, bevel=0.002)
    t = W.chu("VoKay_Chu", "KAY\n1 TẦNG", 0.042, (0.0, -0.05, 0.0095), (0, 0, R_(12)), "T2_Chu_Do", c, font=W.FONT_PHAN, extrude=0.0005)
    t.parent = vo; t.data.align_y = 'CENTER'
    t2 = W.chu("VoKay_Ten", "Kay - 6A", 0.018, (0, 0.04, 0.0098), (0, 0, 0), "T2_Chu_Den", c, extrude=0.0003)
    t2.parent = vo
    CANH["vo"] = vo
    return vo


def bo_hoa(name, c):
    g = MB(name)
    g.lathe([(0.0, -0.18), (0.02, -0.18), (0.08, 0.06), (0.0, 0.06)], (0, 0, 0), M["T2_Giay"], segs=12)
    rnd = random.Random(len(name))
    for k in range(7):
        a = k * 0.9
        g.lathe([(0.0, -0.03), (0.035, 0.0), (0.0, 0.035)], (math.cos(a) * 0.05, math.sin(a) * 0.05, 0.08 + rnd.uniform(0, 0.03)),
                M["T2_Hoa_Do" if k % 3 else "T2_Hoa_Vang"], segs=10)
    for k in range(4):
        a = k * 1.6 + 0.3
        g.box((math.cos(a) * 0.07, math.sin(a) * 0.07, 0.05), (0.03, 0.03, 0.08), M["T2_La2"])
    return g.done(c, bevel=0.002)


def am_nuoc(name, c):
    g = MB(name)
    g.lathe([(0.0, 0.0), (0.1, 0.0), (0.11, 0.1), (0.08, 0.17), (0.04, 0.19), (0.0, 0.2)], (0, 0, 0), M["T2_Kim"], segs=24)
    g.cyl((0, -0.09, 0.06), (0, -0.2, 0.16), 0.018, M["T2_Kim"], segs=10)
    for k in range(8):
        a0, a1 = math.pi * k / 8, math.pi * (k + 1) / 8
        g.cyl((math.cos(a0) * 0.08, 0.0, 0.2 + math.sin(a0) * 0.1), (math.cos(a1) * 0.08, 0.0, 0.2 + math.sin(a1) * 0.1), 0.012,
              M["T2_SatDen"], segs=6)
    return g.done(c, bevel=0)


def cua_cuon_co_ba(c):
    """cửa cuốn trước cửa nhà cô Ba (hộp cuốn trên + tấm lá kéo xuống, chiều cao chỉnh bằng scale z)"""
    info = W.NHA["Nha_CoBa"]
    root, d = info["root"], info["d"]
    g = MB("CoBa_HopCuon")
    g.box((0, -d / 2 - 0.25, 2.75), (1.9, 0.35, 0.35), M["T2_Kim"])
    hc = g.done(c, bevel=0.02); hc.parent = root
    g = MB("CoBa_CuaCuon")
    for k in range(22):
        g.box((0, 0, -(k + 0.5) * 0.12), (1.8, 0.03, 0.1), M["T2_Kim"])
    cc = g.done(c, bevel=0.005); cc.parent = root; cc.location = (0, -d / 2 - 0.3, 2.6)
    info["cua_cuon"] = cc
    return cc


def hang_rao_hang_xom(c):
    """hàng rào gỗ giữa nhà E (x 33) và nhà F (x 45): hai hàng xóm gọi điện qua rào"""
    g = MB("HangRao_HX")
    for k in range(10):
        y = 7.2 + k * 0.2
        g.box((39.3, y, 0.62), (0.05, 0.1, 1.0), M["T2_Son_Trang"])
        g.lathe([(0.0, 0.0), (0.06, 0.0), (0.0, 0.08)], (39.3, y, 1.12), M["T2_Son_Trang"], segs=4)
    for z in (0.35, 0.9):
        g.box((39.28, 8.1, z), (0.04, 2.0, 0.07), M["T2_Son_Trang"])
    g.done(c, bevel=0.005)


# =====================================================================
def dung_them():
    T.mats()
    vat_lieu_them()
    C = W.coll("T2_Pho")
    CK = W.coll("T2_NhaKay")
    nha_kay_moi(CK)
    mai_kay_cam(CK)
    cua_so_268(W.coll("T2_CS268"))
    for nha in ("Nha_C", "ThapTT", "Nha_Tin", "Nha_F", "Nha_CoBa", "Nha_B"):
        cua_mo(nha, C)
    sanh_thang_may(W.coll("T2_N3"))
    truong_lop(W.coll("T2_N8"))
    san_thuong(W.coll("T2_N10"))
    kho_phao(W.coll("T2_N11"))
    cau_thang(W.coll("T2_N13"))
    khoi_lua(W.coll("T2_Khoi"))
    xe_cuu_hoa(W.coll("T2_XeCH"))
    cd = W.coll("T2_DaoCu")
    bia_cat_tong(cd); to_truy_na(C); vo_kay(cd)
    CANH["dt_tin"] = dien_thoai("DT_Tin", cd, "120 TẦNG", anh_thap=True)
    CANH["dt_kay"] = dien_thoai("DT_Kay", cd)
    CANH["dt_me"] = dien_thoai("DT_Me", cd)
    CANH["dt_hx1"] = dien_thoai("DT_HX1", cd); CANH["dt_hx2"] = dien_thoai("DT_HX2", cd)
    CANH["hoa"] = [bo_hoa(f"BoHoa_{k}", cd) for k in range(6)]
    CANH["am_nuoc"] = am_nuoc("AmNuoc_CoBa", cd)
    cua_cuon_co_ba(C)
    hang_rao_hang_xom(C)
    for nm in ("T2_N3", "T2_N11", "T2_N13"):
        W.coll(nm).hide_render = True
    # mây quanh ngọn tháp: lùi ra xa >= 85 m để thấy mây ngang tầm mà không che sân thượng
    for ob in bpy.data.objects:
        if not ob.name.startswith("May_3"): continue
        p = ob.location
        v = Vector((p.x - 0.0, p.y - 16.0))
        if v.length < 85:
            v = (v.normalized() if v.length > 1e-3 else Vector((1, 0))) * 85
            ob.location = (v.x, 16.0 + v.y, p.z)
    return CANH
