# -*- coding: utf-8 -*-
"""
Dựng bối cảnh ngoài trời tập 2: phố tháp (N1), cổng tháp thị trưởng (N2), tiệm xôi cô Ba (N4), nhà Kay (N6),
quảng trường (N12), rừng tháp xa + mây. Lưu tap2_set.blend.
Chạy: blender -b --factory-startup --python-exit-code 1 -P dung_set_tap2.py
Gọi lại được từ script khác: import dung_set_tap2 as D; D.dung() (dựng vào scene đang mở).
"""
import bpy, sys, os, math, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import the_gioi_tap2 as W
S, M, MB = W.S, W.M, W.MB
R_ = math.radians
OUT_BLEND = os.path.join(HERE, "tap2_set.blend")

# (tên, x, số tầng, bề ngang, kiểu màu, mái, bancong) — dãy bắc (mặt tiền y = 9, nhìn ra phố)
DAY_BAC = [("Nha_A", -66, 45, 8, "lam", "phang", True), ("Nha_Tin", -54, 120, 9, "kem", "phang", True),
           ("Nha_B", -42, 64, 8, "bacha", "phang", False), ("Nha_CoBa", -30, 87, 9, "vang", "phang", True),
           ("Nha_C", -17.5, 4, 7, "hong", "doc", False), ("ThapTT", 0, 299, 16, "thitruong", "phang", True),
           ("Nha_Kay", 11.9, 1, 7, "kay", "phang", False), ("Nha_D", 21.5, 33, 8, "tim", "phang", False),
           ("Nha_E", 33, 77, 9, "cam", "phang", True), ("Nha_F", 45, 18, 8, "bacha", "doc", False),
           ("Nha_G", 57, 102, 9, "hong", "phang", True), ("Nha_H", 69, 52, 8, "lam", "phang", False)]
# dãy nam (mặt tiền y = -9) — chừa quảng trường x -12..22
DAY_NAM = [("NhaN_A", -66, 38, 8, "vang", "phang", False), ("NhaN_B", -54, 9, 8, "cam", "doc", False),
           ("NhaN_C", -42, 71, 8, "tim", "phang", True), ("NhaN_D", -30, 26, 9, "kem", "phang", False),
           ("NhaN_E", -19, 140, 8, "lam", "phang", True), ("NhaN_F", 30, 58, 8, "hong", "phang", False),
           ("NhaN_G", 42, 13, 8, "bacha", "doc", False), ("NhaN_H", 54, 95, 9, "cam", "phang", True),
           ("NhaN_I", 66, 30, 8, "vang", "phang", False)]


def thap_thi_truong(c):
    """thêm đồ cho tháp thị trưởng: cổng vòm + băng rôn, thảm đỏ, hàng rào sắt chóp vàng, bảng '299 TẦNG' lớn"""
    g = MB("TT_Cong")
    for sx in (-2.3, 2.3):
        g.box((sx, 7.3, 1.6), (0.3, 0.3, 3.2), M["T2_Vang_Kim"])
        g.lathe([(0.0, 0.0), (0.2, 0.0), (0.0, 0.35)], (sx, 7.3, 3.2), M["T2_Vang_Kim"], segs=12)
    g.box((0, 8.2, 0.17), (2.0, 2.0, 0.02), M["T2_DoTuoi"])                         # thảm đỏ
    g.box((0, 5.8, 0.16), (2.0, 3.0, 0.02), M["T2_DoTuoi"])
    for x in [k * 0.25 for k in range(-31, 32)]:
        if abs(x) < 2.6: continue
        g.box((x, 7.15, 0.75), (0.05, 0.05, 1.3), M["T2_SatDen"])
        g.lathe([(0.0, 0.0), (0.05, 0.0), (0.0, 0.14)], (x, 7.15, 1.4), M["T2_Vang_Kim"], segs=8)
    for z in (0.35, 1.2):
        for sx in (-1, 1):
            g.box((sx * 5.3, 7.15, z), (5.4, 0.04, 0.05), M["T2_SatDen"])
    g.done(c, bevel=0.01)
    W.bien("TT_BangRon", "MỜI CẢ THỊ TRẤN DỰ TIỆC", 4.9, 0.7, (0, 7.12, 2.85), 0, nen="T2_Bang_Do", mau_chu="T2_Bang_Vang",
           coll_=c, size=0.34, vien="T2_Vang_Kim")
    W.bien("TT_Bang299", "299 TẦNG", 9.0, 2.6, (0, 8.84, 8.2), 0, nen="T2_Bang_Do", mau_chu="T2_Bang_Vang", coll_=c, size=1.75,
           vien="T2_Vang_Kim", day=0.12)
    W.bien("TT_TenNha", "NHÀ THỊ TRƯỞNG", 4.0, 0.55, (0, 8.82, 4.35), 0, nen="T2_Vien_Den", mau_chu="T2_Bang_Vang", coll_=c,
           size=0.32, vien="T2_Vang_Kim")
    for sx in (-1, 1):                                                                # chậu cây cảnh hai bên cửa
        g = MB(f"TT_Chau{sx}")
        g.lathe([(0.0, 0.0), (0.35, 0.0), (0.45, 0.7), (0.0, 0.7)], (sx * 1.6, 7.9, 0.15), M["T2_Gach_Kem"], segs=20)
        g.box((sx * 1.6, 7.9, 1.3), (0.7, 0.7, 1.0), M["T2_La1"])
        g.box((sx * 1.6, 7.9, 2.0), (0.5, 0.5, 0.5), M["T2_La2"])
        g.done(c, bevel=0.06)


def nha_kay(c):
    """nhà Kay: một tầng ván bạc màu, mái bằng có cửa mái + gà + chuồng gà; biển '1 TẦNG' giăng mạng nhện; hàng rào gỗ"""
    info = W.NHA["Nha_Kay"]
    mai = info["mai"]
    g = MB("Kay_DoMai")
    g.box((1.2, 1.0, 0.45), (1.0, 1.0, 0.3), M["T2_Go_Sam"])                       # cửa mái (khung)
    g.box((1.2, 1.0, 0.62), (0.9, 0.9, 0.05), M["T2_Go"])                          # nắp cửa mái
    g.box((-2.0, 1.8, 0.9), (1.6, 1.2, 1.0), M["T2_Go"])                           # chuồng gà trên mái
    g.box((-2.0, 1.8, 1.48), (1.8, 1.4, 0.16), M["T2_Mai_Do"])
    g.box((-2.0, 1.18, 0.75), (0.5, 0.04, 0.6), M["T2_Bang_Den"])
    kd = g.done(c, bevel=0.01); kd.parent = mai
    ga = W.ga(c, "Kay_Ga", (1.6, -3.3, 0.98), R_(-25)); ga.parent = mai
    bn = info.get("bien_noc")
    if bn is not None:                                                             # biển nóc nhà Kay: nhỏ, lùi về sau mái
        bb = bn.parent
        bb.location = (0.0, 2.6, 1.6); bb.scale = (0.75, 0.75, 0.75)
    ga2 = W.ga(c, "Kay_Ga2", (-1.4, 0.5, 0.32), R_(60)); ga2.parent = mai
    info["ga"] = ga
    # mạng nhện trên biển "1 TẦNG"
    b = info["bien_tang_bang"]
    g = MB("Kay_MangNhen")
    for k in range(5):
        a = R_(-90 + k * 22)
        ln = 0.28
        g.box((0.45 - math.cos(a) * ln / 2 * 0.6, -0.05, 0.2 + math.sin(a) * ln / 2), (0.006, 0.004, ln), M["T2_MangNhen"], S.roty(a + R_(90)))
    for r in (0.08, 0.16, 0.24):
        g.box((0.45 - r * 0.5, -0.05, 0.2 - r * 0.5), (0.004, 0.004, r * 1.3), M["T2_MangNhen"], S.roty(R_(45)))
    mn = g.done(c); mn.parent = b
    # hàng rào gỗ trắng + cổng nhỏ trước sân
    g = MB("Kay_HangRao")
    for x in [8.6 + k * 0.3 for k in range(23)]:
        if 11.2 < x < 12.7: continue
        g.box((x, 7.2, 0.6), (0.1, 0.05, 0.9), M["T2_Son_Kem"])
        g.lathe([(0.0, 0.0), (0.06, 0.0), (0.0, 0.08)], (x, 7.2, 1.05), M["T2_Son_Kem"], segs=4)
    for z in (0.35, 0.85):
        g.box((9.9, 7.18, z), (2.6, 0.04, 0.07), M["T2_Son_Kem"])
        g.box((14.05, 7.18, z), (2.7, 0.04, 0.07), M["T2_Son_Kem"])
    g.box((15.4, 7.6, 0.4), (0.4, 0.4, 0.5), M["T2_Go"])                          # ghế đẩu gỗ
    g.done(c, bevel=0.008)
    g = MB("Kay_HopThu")
    g.box((9.2, 7.0, 1.1), (0.36, 0.5, 0.3), M["T2_Cua_XanhNgoc"])
    g.box((9.2, 7.0, 0.55), (0.08, 0.08, 1.0), M["T2_Go_Sam"])
    g.done(c, bevel=0.02)


def tiem_xoi(c):
    """tiệm xôi cô Ba: bảng hiệu + mái hiên sọc + cửa cuốn (ở giữa mặt tiền nhà cô Ba, lệch phải cửa nhà)"""
    info = W.NHA["Nha_CoBa"]
    root, d = info["root"], info["d"]
    g = MB("CoBa_MaiHien")
    for k in range(9):
        g.box((-3.6 + k * 0.9, -d / 2 - 0.62, 3.22), (0.9, 1.3, 0.06), M["T2_DoTuoi" if k % 2 else "T2_Son_Trang"], S.rotx(R_(-18)))
    mh = g.done(c, bevel=0.0); mh.parent = root
    b, t = W.bien("CoBa_BienHieu", "XÔI CÔ BA", 3.6, 0.7, (0, -d / 2 - 0.2, W.H_TRET + 0.62), 0, nen="T2_Bang_Vang", mau_chu="T2_Chu_Do",
                  coll_=c, size=0.42, vien="T2_Vien_Nau", parent=root)
    info["bien_hieu"] = b


def dung(luu=True):
    random.seed(2)
    W.vat_lieu(); W.m_troi(); W.anh_sang(); W.cai_render()
    C = W.coll("T2_Pho"); CX = W.coll("T2_Xa"); CM = W.coll("T2_May")
    W.pho(C); W.quang_truong(C)
    for k, (nm, x, n, w, kieu, mai, bc) in enumerate(DAY_BAC):
        d = 14.0 if nm == "ThapTT" else (7.0 if w <= 8 else 8.0)
        W.nha_thap(nm, x, n, w=w, d=d, kieu=kieu, bac=True, mai=mai, coll_=C, seed=10 + k, ban_cong=bc,
                   do_noc=(nm != "Nha_Kay"))
    for k, (nm, x, n, w, kieu, mai, bc) in enumerate(DAY_NAM):
        W.nha_thap(nm, x, n, w=w, d=7.0, kieu=kieu, bac=False, mai=mai, coll_=C, seed=40 + k, ban_cong=bc)
    thap_thi_truong(C); nha_kay(C); tiem_xoi(C)
    W.thap_xa(CX); W.may_troi(CM)
    W.dat_dong_ho(4, 2)
    if luu:
        bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)
        print("@@SAVED", OUT_BLEND)


if __name__ == "__main__":
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
    dung()
    deps = bpy.context.evaluated_depsgraph_get()
    print("@@STATS objects", len(bpy.context.scene.objects))
