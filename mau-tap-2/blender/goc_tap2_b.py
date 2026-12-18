# -*- coding: utf-8 -*-
"""Tập 2 "Nhà cao người thấp" — góc máy câu 22–42 (52 góc). Dùng chung tiện ích của goc_tap2_a.py."""
from goc_tap2_a import *
from dong_co_tap2 import _goc_lerp


CAT.update({
    22: ["sát"], 23: [], 24: ["trừ", "Cộng"], 25: ["mẹ"], 26: ["nói", "mọi"], 27: [], 28: ["Hôm"],
    29: ["Bụp.", "hắn", "Cô"], 30: ["uống", "rồi"], 31: [], 32: ["Hai", "các"], 33: ["ngay"], 34: ["Ông"],
    35: ["rồi", "Bụp,"], 36: ["Không#1", "Mẹ#2"], 37: ["Không"], 38: ["cạn"], 39: ["Nhà", "mà"], 40: ["Nó"],
    41: ["Nhà#1", "Nhà#2"], 42: ["Lần"],
})

TAG79 = W.chu("Tag79", "79 PHÂN", 0.07, (0, 0, 0), (R_(90), 0, 0), "T2_Chu_Do", CNV, extrude=0.002)
TAG79.hide_render = True

XK = 11.92                      # tâm cửa trước nhà Kay
KQ = (11.0, -1.6)               # chỗ Kay đứng trên vỉa hè đối diện nhà mình (câu 22–23)
RZ_KQ = huong(KQ[0], KQ[1], 11.9, 9.0)
KP = (6.0, -9.7)                # mép quảng trường, Kay quay ra đám đông (câu 24–25)
CS = C.CANH["cs268"]
ZC, Y0 = CS["z0"], CS["y0"]     # bậu cửa sổ 268, giữa cửa sổ
Z269 = W.z_tang(269)            # sàn phòng sau cửa sổ 268
G150 = Vector((-8.6, 13.0, W.z_tang(150) + 1.2))


def trong_nha_kay(x, y):
    return 8.45 < x < 15.35 and 9.05 < y < 15.95


def di_k(r, p0, p1, k, **kw):
    """đi, tự lấy cao độ: ngoài phố theo zf, trong nhà Kay là sàn 0,2"""
    pos = di(r, p0, p1, k, **kw)
    if trong_nha_kay(pos.x, pos.y):
        r.location.z = Z_SAN_KAY + r.get("_nay", 0.0)
    return pos


def chen_tay(chen, r, lech=(0.0, -0.06, -0.3)):
    """chén đứng thẳng ở đầu cẳng tay phải (gọi trong anim, sau tay_the)"""
    bpy.context.view_layer.update()
    chen.parent = None
    chen.location = P[r.name]["CangTay_P"].matrix_world @ Vector(lech)
    chen.rotation_euler = (0, 0, 0)
    chen.hide_render = False


def khoi_mong(t, cao_=40, rong=3.0):
    """khói tàn: còn vài cuộn mỏng, lửa tắt"""
    C.CANH["khoi_thap"].hien(True)
    C.CANH["khoi_thap"].cot(3.0 + t, G150, cao_, rong=rong, toc=4, r0=1.0, r1=3.2, lech=Vector((-0.8, -0.4, 0)))


def kay_canh_cua(mat_="cuoi_nhe", lat=180):
    """Kay đứng cạnh cửa nhà mình, giơ bìa MỜI VÀO CHƠI ra phố"""
    dat_dat(kay, 10.55, 8.25, 15, mat_)
    bia_truoc(kay, lat=lat)


def hang_doi(u, ds, buoc=0.0, x0=XK, y_dau=8.3):
    """hàng người nối từ bậc cửa nhà Kay ra phố rồi rẽ trái; buoc = mét cả hàng tiến lên trong góc"""
    pts = [Vector((x0, y_dau)), Vector((x0, 4.6)), Vector((x0 - 0.6, 4.3)), Vector((2.0, 4.3))]
    seg = [(pts[i], pts[i + 1], (pts[i + 1] - pts[i]).length) for i in range(len(pts) - 1)]

    def diem(s):
        for a, b, L in seg:
            if s <= L:
                return a.lerp(b, s / L), (a - b)
            s -= L
        a, b, L = seg[-1]
        return b, (a - b)

    for i, r in enumerate(ds):
        s0 = 0.85 * i + 0.4
        p0, h0 = diem(s0)
        p1, h1 = diem(max(0.0, s0 - buoc))
        lech = 0.14 * (1 if i % 2 else -1)
        n = Vector((-h0.y, h0.x)).normalized() * lech if h0.length > 1e-6 else Vector((0, 0))
        di_k(r, (p0.x + n.x, p0.y + n.y, 0), (p1.x + n.x, p1.y + n.y, 0), u, deu=True, amp=22)


# =====================================================================
# Câu 22: "Tôi nhìn cái nhà một tầng của mình, | sát vách cái tháp đang cháy."
# =====================================================================
@goc("22a")
def _():
    """qua vai Kay: căn nhà một tầng bên kia phố"""
    dat_dat(kay, KQ[0], KQ[1], RZ_KQ, "buon")
    a = DAN[6][0]
    dat_dat(a, 8.0, 4.4, -90)

    def anim(u, t):
        di(a, (8.0, 4.4, 0), (9.4, 4.4, 0), u, deu=True)
    return dict(cam=P2((11.35, -2.9, 1.85), (11.3, -2.35, 1.82), (11.9, 9.0, 2.2), (11.9, 9.0, 2.05), lens=40, frac=0.45), anim=anim)


@goc("22b")
def _():
    """ngửa vút từ nhà một tầng lên vách tháp tới cột khói tầng 150"""
    mat_troi_khoi(0.75)

    def anim(u, t):
        mat_troi_khoi(0.75, t)
    return dict(cam=P2((16.5, -1.5, 1.0), (16.2, -0.6, 1.2), (11.9, 9.2, 2.0), (2.0, 13.0, 160), lens=18, frac=0.5),
                anim=anim, bo_qua=("Khoi", "Lua"))


# =====================================================================
# Câu 23: "Mười hai năm chưa ai tới. | Còn nguyên."
# =====================================================================
@goc("23a")
def _():
    """từ trên nhìn xuống: ấm trà và 12 chén úp còn nguyên"""
    def anim(u, t):
        hoi_bay(lambda: nk(-0.8, 0.24, 0.72), t, cao_=0.4, to=1.2)
    return dict(cam=Q(nk(-0.45, 0.3, 0.6), yaw=15, pitch=40, dist=1.1, lens=24, frac=0.45, vp=0.25, vo=8), anim=anim)


# @goc("23b")  bỏ: gộp vào góc kế bên cho nhịp cắt trung vị 1,4 s
def _():
    """cận mặt Kay: nghĩ ra"""
    dat_dat(kay, KQ[0], KQ[1], RZ_KQ, "nghi")

    def anim(u, t):
        mat_doi(kay, u, "nghi", 0.45, "quyet_tam")
    return dict(cam=Q(lambda: dau(kay), yaw=RZ_KQ + 12, pitch=3, dist=0.8, lens=35, frac=0.42, vp=0.35, vo=5), anim=anim)


# =====================================================================
# Câu 24: "Tôi đếm. Ba trăm người, | trừ tôi và ba mươi hai người trên kia, còn 267. | Cộng tầng trệt, 268."
# =====================================================================
DAN_QT2 = DAN_QT + [(6.2, -12.2, -175), (7.8, -11.4, 170), (9.0, -12.8, 165), (8.4, -14.4, -170)]


def dam_dong_qt(n=12):
    mat_troi_khoi(0.78)
    W.dat_dong_ho(4, 3)
    for k, (x_, y_, rz_) in enumerate(DAN_QT2[:n]):
        dat(DAN[k][0], (x_, y_, QT), rz_, "so" if k % 3 == 0 else ("kinh_ngac" if k % 3 == 1 else "lo"))
        P[DAN[k][0].name]["Dau"].rotation_euler.x -= R_(18)


@goc("24a")
def _():
    """Kay chỉ tay đếm đám đông đang ngửa cổ, máy lướt ngang"""
    dam_dong_qt(12)
    dat(kay, (KP[0], KP[1], QT), 12, "nghi")
    tp_ = P["Kay"]["Tay_P"]

    def anim(u, t):
        tay_the(kay, "chi", 0.9)
        tp_.rotation_euler.z = R_(-35 + 70 * u)
        noi(kay, t, seq=("nghi", "noi_a", "nghi", "noi_o"))
        mat_troi_khoi(0.78, t)
    return dict(cam=P2((8.2, -8.8, 1.9), (6.7, -8.9, 2.0), (5.0, -13.0, 1.2), (3.0, -13.2, 1.2), lens=22, frac=0.45),
                anim=anim, bo_qua=("Khoi", "Lua"))


def bia_ke(gio):
    """Kay cầm bìa trước ngực ở mép quảng trường; gio 'tru' = dòng 1, 'cong' = thêm dòng 2 + vòng đỏ"""
    dam_dong_qt(6)
    dat(kay, (KP[0], KP[1], QT), 0, "nghi")
    b = bia_truoc(kay)
    BIA["moi"].hide_render = True
    BIA["d2"].hide_render = gio == "tru"
    BIA["vong"].hide_render = gio == "tru"
    return b


@goc("24b")
def _():
    """cận bìa: 300 − 33 = 267"""
    b = bia_ke("tru")

    def anim(u, t):
        bia_truoc(kay)
        BIA["moi"].hide_render = True; BIA["d2"].hide_render = True; BIA["vong"].hide_render = True
        mat_troi_khoi(0.78, t)
    return dict(cam=Q(lambda: BIA["bia"].location + Vector((0, 0, 0.02)), yaw=0, pitch=4, dist=1.3, lens=30, frac=0.45,
                      vp=0.15, vx=0.04), anim=anim, bo_qua=("Bia", "Khoi", "Lua"))


@goc("24c")
def _():
    """dòng 2 hiện: + 1 TRỆT = 268, khoanh đỏ số 268"""
    b = bia_ke("cong")
    vg = BIA["vong"]

    def anim(u, t):
        bia_truoc(kay)
        BIA["moi"].hide_render = True
        BIA["d2"].hide_render = u < 0.08
        k = ss(doan(u, 0.3, 0.75))
        vg.hide_render = k <= 0.01
        vg.scale = (max(0.01, k), 1, max(0.01, k))
        vg.location = (0.2 * (1 - k) - 0.05, 0.0, -0.04 * (1 - k))      # phóng quanh tâm vòng (quanh số 268), không quanh gốc bìa
        mat_doi(kay, u, "nghi", 0.4, "quyet_tam")
        mat_troi_khoi(0.78, t)
    return dict(cam=Q(lambda: BIA["bia"].location + Vector((0, 0, 0.02)), yaw=-8, pitch=6, dist=1.35, lens=30, frac=0.45,
                      vp=0.12, vo=6), anim=anim, bo_qua=("Bia", "Khoi", "Lua"))


# =====================================================================
# Câu 25: "Tôi hét vào điện thoại: | mẹ dẫn các bạn xuống tầng 268!"
# =====================================================================
@goc("25a")
def _():
    """Kay hét vào điện thoại, sau lưng là tháp bốc khói"""
    mat_troi_khoi(0.8)
    dat(kay, (KP[0], KP[1], QT), 0, "het")
    tay_the(kay, "nghe_dt"); cam_vat(C.CANH["dt_kay"], kay)

    def anim(u, t):
        noi(kay, t, seq=("het", "noi_o", "het", "noi_a"))
        mat_troi_khoi(0.8, t)
    return dict(cam=Q(lambda: dau(kay), yaw=25, pitch=-10, dist=1.1, lens=26, frac=0.4, vp=0.35, rung=2.0), anim=anim,
                bo_qua=("Khoi", "Lua"))


@goc("25b")
def _():
    """trên sân thượng: mẹ ôm ấm dẫn đầu, các bạn chạy theo"""
    dat(me, mg(1.6, -4.6), 90, "quyet_tam"); me_xach_am(-15)
    doan_ = [(TRE[0][0], 2.6, -4.35), (TRE[2][0], 3.45, -4.8), (tin, 4.35, -5.25), (TRE[4][0], 5.2, -4.8)]
    mats_ = ["so", "hoang", "so", "hoang"]
    for i, (r_, x_, y_) in enumerate(doan_):
        dat(r_, mg(x_, y_), 90, mats_[i])
    dat(tt, mg(0.0, 2.2), 20, "hoang"); tay_the(tt, "om_dau", 0.8)

    def anim(u, t):
        di(me, mg(1.6, -4.6), mg(-0.4, -4.6), u, buoc_dai=0.14, amp=34, tay_=False, deu=True, mat_dat=False)
        for r_, x_, y_ in doan_:
            chay(r_, mg(x_, y_), mg(x_ - 2.2, y_), u, deu=True, mat_dat=False)
    return dict(cam=P2(mg(-2.0, -6.0, 1.0), mg(-2.6, -5.7, 0.85), mg(2.2, -4.6, 0.45), mg(0.6, -4.6, 0.45), lens=24, frac=0.45),
                anim=anim)


# =====================================================================
# Câu 26: "Rồi tôi đứng lên bậc cửa, | nói câu chưa bao giờ dám nói: | mọi người vào nhà cháu chơi đi!"
# =====================================================================
@goc("26a")
def _():
    """Kay ôm bìa bước lên bậc cửa nhà mình rồi quay ra phố"""
    dat_dat(kay, XK, 7.0, 180, "quyet_tam")

    def anim(u, t):
        di(kay, (XK, 7.0, 0), (XK, 8.55, 0), u, rz_cuoi=0, amp=26)
        bia_truoc(kay)
        BIA["moi"].hide_render = True
    return dict(cam=Q(V(XK, 8.2, 1.0), yaw=12, pitch=-6, dist=3.6, lens=24, frac=0.42, vp=0.15, vx=0.05), anim=anim,
                bo_qua=("Bia",))


@goc("26b")
def _():
    """lật bìa: MỜI VÀO CHƠI!"""
    dat_dat(kay, XK, 8.55, 0, "nghi")

    def anim(u, t):
        bia_truoc(kay, lat=180 * ss(doan(u, 0.2, 0.75)), ra=0.5)
        mat_doi(kay, u, "nghi", 0.5, "quyet_tam")
    return dict(cam=Q(lambda: BIA["bia"].location + Vector((0, 0, 0.22)), yaw=0, pitch=3, dist=1.6, lens=28, frac=0.42, vp=0.2,
                      vo=4), anim=anim, bo_qua=("Bia",))


CROWD_26 = [(10.3, 6.2), (11.1, 5.0), (10.2, 3.9), (11.0, 3.0), (9.4, 5.0), (13.6, 6.1), (14.4, 5.0), (13.6, 3.6),
            (14.5, 2.9), (15.2, 6.0)]


@goc("26c")
def _():
    """toàn cảnh: Kay giơ bìa trên bậc cửa, cả phố quay lại nhìn"""
    dat_dat(kay, XK, 8.55, 0, "quyet_tam")
    rs = []
    for k, (x_, y_) in enumerate(CROWD_26):
        r_ = DAN[k][0]
        dat_dat(r_, x_, y_, huong(x_, y_, 0.0, 14.0), "so")
        rs.append((r_, x_, y_))
    mat_troi_khoi(0.82)

    def anim(u, t):
        bia_truoc(kay, lat=180)
        tay_the(kay, "hai_tay_truoc", 0.85 + 0.15 * ss(doan(u, 0.1, 0.4)))
        noi(kay, t, seq=("noi_a", "cuoi", "noi_o", "noi_a"))
        for i, (r_, x_, y_) in enumerate(rs):
            k = ss(doan(u, 0.1 + 0.04 * i, 0.55 + 0.04 * i))
            r_.rotation_euler.z = _goc_lerp(R_(huong(x_, y_, 0.0, 14.0)), R_(huong(x_, y_, XK, 8.55)), k)
            P[r_.name]["Dau"].rotation_euler.x = R_(-22 * (1 - k))
            if k > 0.5: mat(r_, "ngac_nhien")
        mat_troi_khoi(0.82, t)
    return dict(cam=Q(V(XK, 8.6, 1.5), yaw=12, pitch=6, dist=9.5, lens=24, frac=0.42, vp=0.1, vo=-4), anim=anim,
                bo_qua=("Bia", "Khoi", "Lua"))


# =====================================================================
# Câu 27: "Ai vào cũng mất một phân. | Không ai đứng lại tính."
# =====================================================================
# @goc("27a")  bỏ: gộp vào góc kế bên cho nhịp cắt trung vị 1,4 s
def _():
    """biển luật trên cửa nhà Kay + thước đo, người đi ngang phía dưới"""
    a, b = DAN[1][0], DAN[2][0]
    dat_dat(a, 10.2, 7.55, -90); dat_dat(b, 13.9, 6.9, 90)

    def anim(u, t):
        di(a, (10.2, 7.55, 0), (11.4, 7.55, 0), u, deu=True)
        di(b, (13.9, 6.9, 0), (12.6, 6.9, 0), u, deu=True)
    return dict(cam=Q(V(XK + 0.35, 8.85, 2.3), yaw=10, pitch=2, dist=2.6, lens=28, frac=0.45, vp=0.3, vx=0.04), anim=anim)


@goc("27b")
def _():
    """hàng người đi thẳng tới cửa, không ai dừng; tên trộm dẫn đầu"""
    kay_canh_cua()
    ds = [tr, cb] + [DAN[k][0] for k in (2, 3, 4, 5)]
    for r_ in ds:
        dat_dat(r_, XK, 6.0, 180, "cuoi")
    mat(tr, "ngo")

    def anim(u, t):
        hang_doi(u, ds, buoc=0.9, y_dau=8.75)
        bia_truoc(kay, lat=180)
    return dict(cam=Q(V(XK, 8.0, 1.3), yaw=-68, pitch=14, dist=4.4, lens=24, frac=0.42, vp=0.12, vx=0.05), anim=anim,
                bo_qua=("Bia",))


# =====================================================================
# Câu 28: "Mười hai năm, mẹ tới nhà cả thị trấn. | Hôm nay, cả thị trấn tới nhà mẹ."
# =====================================================================
@goc("28a")
def _():
    """hồi trước: mẹ (còn cao) ôm ấm bước vào cửa nhà C, máy theo sau lưng"""
    xg = XC
    dat_dat(me, xg + 0.2, 6.9, 180, "cuoi"); me_xach_am(-10)
    F0 = 2.3
    me_co(F0)
    h = cao(me)

    def anim(u, t):
        di(me, (xg + 0.2, 6.9, 0), (xg - 0.05, 8.72, 0), doan(u, 0, 0.6), buoc_dai=0.26, amp=28, tay_=False, rz_cuoi=185)
        cua("Nha_C", 80 * ss(doan(u, 0.3, 0.65)))
        k = ss(doan(u, 0.6, 0.95))
        f = F0 - 0.06 * k
        me_co(f)
        vach("Nha_C", 0.26 + h * f / F0 + 0.04 * (1 - ss(doan(u, 0.45, 0.65))))
    return dict(cam=Q(lambda: dau(me), yaw=14, pitch=8, dist=2.0, lens=24, frac=0.42, vp=0.12, vx=0.04), anim=anim,
                bo_qua=("OCuaToi", "Tret", "LaCua"))


@goc("28b")
def _():
    """drone bay lên: hàng người nối dài từ cửa nhà Kay ra phố"""
    kay_canh_cua("cuoi")
    ds = [tr, cb] + [DAN[k][0] for k in range(10)]
    for r_ in ds:
        dat_dat(r_, XK, 6.0, 180, "cuoi")
    mat_troi_khoi(0.82)

    def anim(u, t):
        hang_doi(u, ds, buoc=0.4)
        bia_truoc(kay, lat=180)
        mat_troi_khoi(0.82, t)
    return dict(cam=P2((19.0, -6.0, 7.0), (18.0, -9.0, 17.0), (10.5, 6.0, 1.2), (10.5, 7.5, 3.0), lens=22, frac=0.45), anim=anim,
                bo_qua=("Bia", "Khoi", "Lua"))


# =====================================================================
# Câu 29: "Tên trộm vào đầu tiên, lần đầu đi cửa chính. | Bụp. Nhà tôi lên hai tầng, | hắn còn 79 phân. | Cô Ba vào, ba tầng."
# =====================================================================
@goc("29a")
def _():
    """tên trộm lần đầu bước lên cửa chính, cửa mở vào trong"""
    kay_canh_cua()
    dat_dat(tr, XK + 0.02, 7.6, 180, "ngac_nhien")
    dat_dat(cb, XK - 0.12, 6.75, 180, "cuoi")

    def anim(u, t):
        di(tr, (XK + 0.02, 7.6, 0), (XK, 8.75, 0), doan(u, 0.0, 0.85), buoc_dai=0.18, amp=24)
        cua("Nha_Kay", 85 * ss(doan(u, 0.0, 0.4)))
        if u > 0.55: mat(tr, "cuoi_nhe")
        bia_truoc(kay, lat=180)
    return dict(cam=Q(lambda: dau(tr), yaw=-25, pitch=4, dist=1.6, lens=26, frac=0.42, vp=0.12, vx=0.05), anim=anim,
                bo_qua=("Bia",))


@goc("29b")
def _():
    """BỤP: nhà Kay trồi lên tầng hai"""
    kay_canh_cua("ngac_nhien")
    cua("Nha_Kay", 85)
    dat_dat(cb, XK - 0.1, 8.0, 180, "ngac_nhien")
    d = DAN[2][0]; dat_dat(d, XK + 0.1, 7.1, 180, "ngac_nhien")

    def anim(u, t):
        moc_tang("Nha_Kay", 1, doan(u, 0.02, 0.5))
        bia_truoc(kay, lat=180)
    return dict(cam=Q(V(11.9, 9.0, 3.6), yaw=15, pitch=7, dist=10.5, lens=24, frac=0.45, vp=0.15, vz=0.04, rung=2.5), anim=anim,
                bo_qua=("Bia",))


@goc("29c")
def _():
    """tên trộm nhìn thước: vạch đỏ hạ xuống đỉnh đầu, 79 phân"""
    nha_kay(2)
    cua("Nha_Kay", 85)
    rz_ = huong(12.2, 8.7, 12.68, 8.9)
    dat_dat(tr, 12.2, 8.7, rz_, "ngac_nhien")
    h = cao(tr)
    vd = NK["vach"]

    def anim(u, t):
        z_ = 0.26 + h + 0.25 * (1 - ss(doan(u, 0.0, 0.35))) - 0.02 * ss(doan(u, 0.45, 0.7))
        vach("Nha_Kay", z_)
        bpy.context.view_layer.update()
        TAG79.location = vd.matrix_world.translation + Vector((0.24, -0.04, -0.02))
        TAG79.hide_render = u < 0.5
        mat_doi(tr, u, "ngac_nhien", 0.55, "nham")
    return dict(cam=Q(V(12.45, 8.8, 1.05), yaw=35, pitch=4, dist=1.35, lens=28, frac=0.42, vp=0.15, vx=-0.04), anim=anim)


@goc("29d")
def _():
    """cô Ba bước vào, máy ngửa theo: nhà lên ba tầng"""
    nha_kay(2)
    cua("Nha_Kay", 85)
    dat_dat(cb, XK, 7.5, 180, "cuoi")
    d = DAN[2][0]; dat_dat(d, XK + 0.12, 6.4, 180, "cuoi")

    def anim(u, t):
        di_k(cb, (XK, 7.5, 0), (XK, 9.8, 0), doan(u, 0.0, 0.6))
        di(d, (XK + 0.12, 6.4, 0), (XK + 0.12, 7.4, 0), u, deu=True)
        moc_tang("Nha_Kay", 2, doan(u, 0.5, 0.95))
    return dict(cam=P2((13.6, 4.6, 1.3), (13.3, 4.1, 2.9), (11.9, 8.8, 1.3), (11.9, 9.0, 7.6), lens=24, frac=0.45), anim=anim)


# =====================================================================
# Câu 30: "Mỗi người vào cửa trước, | uống một ngụm trà của mẹ, | rồi ra cửa sau. Hai giây một người."
# =====================================================================
def nha_kay_tiep_khach(n):
    nha_kay(n)
    cua("Nha_Kay", 100)
    for o in NK["chen_up"]: o.hide_render = True
    for o in NK["chen_ngua"]: o.hide_render = False


@goc("30a")
def _():
    """trong nhà nhìn ra: khách lần lượt bước qua cửa trước"""
    nha_kay_tiep_khach(14)
    a, b, c = DAN[2][0], DAN[3][0], DAN[4][0]
    pa0, pa1, pb0, pb1 = nk(0.02, -3.9, 0), nk(0.02, -2.6, 0), nk(0.12, -4.9, 0), nk(0.12, -4.0, 0)
    dat_dat(a, pa0.x, pa0.y, 180, "cuoi"); dat_dat(b, pb0.x, pb0.y, 180, "cuoi")
    dat(c, nk(-0.4, -0.6), 180, "cuoi_nhe")
    tay_the(c, "uong", 0.8)

    def anim(u, t):
        di_k(a, pa0, pa1, u, deu=True)
        di_k(b, pb0, pb1, u, deu=True)
        nhun(a, doan(u, 0.3, 0.75))
        chen_tay(CHEN_TAY[0], c)
    return dict(cam=P2(nk(1.55, 1.2, 1.55), nk(1.3, 0.7, 1.5), nk(0.0, -3.3, 1.2), nk(0.0, -3.3, 1.12), lens=22, frac=0.45),
                anim=anim, bo_qua=("ChenTay",))


@goc("30b")
def _():
    """khách nhấp ngụm trà bên bàn, ấm trà bốc hơi"""
    nha_kay_tiep_khach(15)
    c = DAN[4][0]
    dat(c, nk(-0.4, -0.6), 180, "cuoi_nhe")

    def anim(u, t):
        tay_the(c, "uong", 0.6 + 0.4 * ss(doan(u, 0.1, 0.45)) - 0.3 * ss(doan(u, 0.75, 1.0)))
        chen_tay(CHEN_TAY[0], c)
        mat_doi(c, u, "cuoi_nhe", 0.6, "cuoi")
        hoi_bay(lambda: nk(-0.8, 0.24, 0.72), t, cao_=0.4, to=1.2)
    return dict(cam=Q(lambda: dau(c), yaw=205, pitch=4, dist=1.1, lens=30, frac=0.42, vp=0.15, vo=6), anim=anim,
                bo_qua=("ChenTay", "HoiAm"))


@goc("30c")
def _():
    """khách ra cửa sau, biển trong nhà nhảy số"""
    nha_kay_tiep_khach(41)
    cua("Nha_Kay", 80, sau=True)
    a, b = DAN[5][0], DAN[6][0]
    dat(a, nk(1.55, 1.7), 180, "cuoi"); dat(b, nk(0.8, -1.5), 180, "cuoi")

    def anim(u, t):
        di_k(a, nk(1.55, 1.7), nk(1.6, 4.4), u, deu=True, tay_=False)      # lách giữa khung cửa sau và tủ bếp
        di_k(b, nk(0.8, -1.5), nk(1.2, 0.9), u, deu=True)
        n_ = 41 if u < 0.5 else 42
        NK["bien_trong"].data.body = f"NHÀ KAY: {n_} TẦNG"
    return dict(cam=P2(nk(-1.2, -2.4, 1.55), nk(-0.95, -1.9, 1.5), nk(1.4, 3.2, 1.6), nk(1.4, 3.3, 1.5), lens=22, frac=0.45),
                anim=anim, chap_nhan=(("Dan5", "KayNha_Vo"), ("Dan5", "KayNha_CuaSau")), co_dinh=("Dan5",))   # lách qua khung cửa sau


# =====================================================================
# Câu 31: "Tôi trèo lên mái. | Mỗi người khách đẩy tôi lên thêm một tầng."
# =====================================================================
BQ_MAI = ("DoMai", "NapMai", "Nha_Kay_Mai", "ThuocMai", "VachMai", "BacMai")


# @goc("31a")  bỏ: gộp vào góc kế bên cho nhịp cắt trung vị 1,4 s
def _():
    """Kay chui lên khỏi cửa mái"""
    nha_kay(44)
    nm_ = NK["nap_mai"]
    dat(kay, mk(1.2, 1.0, -1.3), 0, "quyet_tam")

    def anim(u, t):
        nm_.rotation_euler.y = R_(-115 * ss(doan(u, 0.0, 0.3)))
        kay.location = mk(1.2, 1.0, lin(-1.3, 0.24, ss(doan(u, 0.05, 0.85))))
        tay_the(kay, "voi", 0.6 * (1 - ss(doan(u, 0.6, 1.0))))
    return dict(cam=Q(lambda: mk(1.2, 1.0, 1.1), yaw=-30, pitch=12, dist=2.6, lens=24, frac=0.42, vp=0.2, vz=0.05), anim=anim,
                bo_qua=BQ_MAI)


@goc("31b")
def _():
    """mái vọt lên: vách tháp lướt xuống sau lưng Kay"""
    nha_kay(45)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    dat(kay, mk(-0.6, -0.9), 70, "ngac_nhien")

    def anim(u, t):
        nha_kay(lin(45, 75, u))
        kay.location = mk(-0.6, -0.9)
        tay(kay, "T", -10, 0, -35); tay(kay, "P", -10, 0, 35)
        mat_doi(kay, u, "ngac_nhien", 0.5, "cuoi_lon")
    return dict(cam=Q(lambda: mk(-0.6, -0.9, 1.3), yaw=72, pitch=-8, dist=2.4, lens=22, frac=0.42, vp=0.12, vo=6), anim=anim,
                bo_qua=BQ_MAI)


# =====================================================================
# Câu 32: "Năm mươi. Một trăm. | Hai trăm. Khói bốc lên từng tầng, | các bạn chạy xuống từng tầng."
# =====================================================================
@goc("32a")
def _():
    """bay song song với mái: biển số nhảy 50 -> 100"""
    nha_kay(50)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    dat(kay, mk(0.0, 0.2), 10, "cuoi_lon")
    P["Kay"]["Dau"].rotation_euler.x -= R_(15)

    def anim(u, t):
        nha_kay(lin(50, 100.4, u))
        kay.location = mk(0.0, 0.2)
    return dict(cam=Q(lambda: mk(0.0, 1.0, 1.0), yaw=15, pitch=10, dist=7, lens=24, frac=0.42, vp=0.15, vo=5), anim=anim,
                bo_qua=BQ_MAI)


@goc("32b")
def _():
    """toàn cảnh: cột nhà Kay vượt qua cột khói tầng 150, 200 tầng"""
    nha_kay(185)
    mat_troi_khoi(0.9)

    def anim(u, t):
        nha_kay(lin(185, 212, u))
        mat_troi_khoi(0.9, t)
    return dict(cam=P2((45, -45, 560), (42, -40, 585), (8, 12, 560), (8, 12, 600), lens=24, frac=0.45), anim=anim,
                bo_qua=("Khoi", "Lua"))


@goc("32c")
def _():
    """khung K: các bạn chạy xuống cầu thang, khói dưới chân"""
    ct, zb, xv = cau_thang_chay()
    Lb = (ct["Y1"] - 1.55) - (ct["Y0"] + 1.55)

    def bac(k):
        return ct["Y0"] + 1.55 + (k + 0.5) * Lb / 9, zb + (k + 1) * W.FH / 2 / 10 + 0.08

    ds = [(tin, 2.6, 0.0, -0.25, "so"), (TRE[1][0], 5.6, 3.0, 0.3, "hoang"), (TRE[3][0], 8.6, 5.6, -0.2, "so")]
    for r_, k0, k1, dx, m_ in ds:
        y, z = bac(k0); dat(r_, (xv + dx, y, z), 0, m_)
    C.CANH["khoi_nho"].hien(True)
    ct["lua"].data.energy = 250

    def anim(u, t):
        for r_, k0, k1, dx, m_ in ds:
            ya, za = bac(k0); yb, zb_ = bac(k1)
            chay(r_, (xv + dx, ya, za), (xv + dx, yb, zb_), u, deu=True, mat_dat=False)
        C.CANH["khoi_nho"].cot(0.5 + t, Vector((xv + 1.0, ct["Y0"] + 4.2, zb - 1.2)), 2.6, rong=0.45, toc=1.0, r0=0.18, r1=0.5,
                               lech=Vector((0.15, 0.4, 0)))
    return dict(cam=P2((ct["X1"] - 0.35, ct["Y0"] + 0.45, zb + 1.25), (ct["X1"] - 0.45, ct["Y0"] + 0.95, zb + 1.15),
                       (xv - 0.3, ct["Y0"] + 3.2, zb + 1.2), lens=17, frac=0.45, rung=1.5), anim=anim)


# =====================================================================
# Câu 33: "Mái nhà tôi dừng ở tầng 268, | ngay trước cửa sổ nhà thị trưởng."
# =====================================================================
@goc("33a")
def _():
    """mái vọt lên rồi khựng đúng tầng 268, nảy nhẹ"""
    nha_kay(262)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    dat(kay, mk(-1.2, -0.4), -60, "ngac_nhien")

    def anim(u, t):
        e = doan(u, 0.0, 0.55)
        n_ = 268 - 6 * (1 - e) ** 3 + 0.3 * math.sin(math.pi * doan(u, 0.55, 0.9))
        nha_kay(n_, so=268 if e >= 0.85 else None)
        kay.location = mk(-1.2, -0.4)
        lun(kay, doan(u, 0.5, 0.8))
    return dict(cam=Q(V(11.9, 9.6, zm(268) + 1.2), yaw=22, pitch=5, dist=7.5, lens=24, frac=0.45, vp=0.1, vx=0.04, rung=1.6),
                anim=anim, bo_qua=BQ_MAI)


@goc("33b")
def _():
    """khung L: cửa sổ 268 bật mở, mẹ và các bạn ló ra"""
    nha_kay(268)
    dat(kay, mk(-1.85, -0.3), -80, "cuoi_nhe")
    dat(me, (8.3, Y0, ZC + 0.04), 105, "xuc_dong"); me_xach_am(-20)
    dat(tin, (8.08, Y0 - 0.45, ZC - 0.42), 90, "ngac_nhien")
    dat(TRE[5][0], (8.08, Y0 + 0.45, ZC - 0.36), 90, "cuoi_lon")

    def anim(u, t):
        C.mo_cs268(ss(doan(u, 0.0, 0.45)))
    return dict(cam=P2((9.7, 8.2, ZC + 1.5), (9.55, 8.75, ZC + 1.45), (9.0, 12.1, ZC + 0.55), lens=28, frac=0.45), anim=anim,
                bo_qua=("CS268",), chap_nhan=(("ThapTT_TangB", ""),), co_dinh=("Me",))   # phần lưng khuất sau vách trong cửa sổ


# =====================================================================
# Câu 34: "Thằng Tin bước sang mái đầu tiên. | Ông thị trưởng kẹt bụng ở cửa sổ mất mười giây."
# =====================================================================
def cua_so_mo(n=268):
    nha_kay(n)
    C.mo_cs268(1.0)


@goc("34a")
def _():
    """Tin trèo qua bậu cửa sổ, nhảy sang mái nhà Kay"""
    cua_so_mo()
    p_in = Vector((7.55, Y0 - 0.05, Z269))
    p_bau = Vector((8.17, Y0 - 0.05, ZC))
    p_bac = mk(-3.05, -0.4, 0.3)
    p_mai = mk(-2.35, -0.75)
    dat(tin, p_in, 90, "cuoi_lon")
    dat(kay, mk(0.3, 1.6), -60, "cuoi")
    dat(TRE[5][0], (7.5, Y0 + 0.55, Z269), 90, "cuoi")
    dat(me, (7.45, Y0 - 0.75, Z269), 100, "cuoi"); me_xach_am(-20)

    def anim(u, t):
        if u < 0.3:
            k = ss(u / 0.3); p = p_in.lerp(p_bau, k); p.z += 0.25 * math.sin(math.pi * k)
        elif u < 0.6:
            k = ss((u - 0.3) / 0.3); p = p_bau.lerp(p_bac, k); p.z += 0.2 * math.sin(math.pi * k)
        else:
            k = (u - 0.6) / 0.4
            di(tin, p_bac, p_mai, k, mat_dat=False, rz_cuoi=110)
            return
        tin.location = p
        tin.rotation_euler.z = R_(90)
        tay_the(tin, "gio_hai_tay", 0.35)
    return dict(cam=P2((11.0, 9.6, ZC + 0.95), (10.75, 9.95, ZC + 0.8), (8.4, Y0, ZC + 0.35), lens=24, frac=0.45), anim=anim,
                bo_qua=("CS268",) + BQ_MAI, chap_nhan=(("ThapTT_TangB", ""),), co_dinh=("Tin",))   # trèo ra từ sau vách trong


@goc("34b")
def _():
    """thị trưởng kẹt bụng giữa khung cửa sổ, Kay và Tin kéo, bật ra"""
    cua_so_mo()
    dat(tt, (7.5, Y0, Z269), 90, "het")
    dat(kay, mk(-2.4, 0.25), -90, "quyet_tam")
    dat(tin, mk(-2.4, -1.25), -90, "quyet_tam")
    for r_ in (kay, tin):
        r_.rotation_euler.x = R_(-9)
    x0 = tt.location.x

    def anim(u, t):
        bat = ss(doan(u, 0.78, 0.95))
        tt.rotation_euler = (R_(38 - 18 * bat), 0, R_(90 + 7 * math.sin(t * 19) * (1 - bat)))
        tt.location.x = x0 + 0.35 * bat
        tay_the(tt, "hai_tay_truoc", 0.9)
        tay_the(kay, "hai_tay_truoc", 0.9); tay_the(tin, "hai_tay_truoc", 0.8)
        mat_doi(tt, u, "het", 0.865, "cuoi_nguong")          # bật ra ở cuối góc: góc sau mở bằng mặt mới
        mat_doi(kay, u, "quyet_tam", 0.865, "cuoi_lon")
    return dict(cam=Q(V(8.3, Y0, ZC + 0.35), yaw=90, pitch=8, dist=3.3, lens=24, frac=0.42, vp=0.12, vo=5), anim=anim,
                bo_qua=("CS268",) + BQ_MAI, chap_nhan=(("ThiTruong", "ThapTT_TangB"), ("ThiTruong", "CS268")), co_dinh=("ThiTruong",))   # kẹt bụng: chủ ý


# =====================================================================
# Câu 35: "Ba mươi hai người đứng kín mái, | rồi từng người chui xuống cửa mái. | Bụp, bụp, ba mươi mốt lần."
# =====================================================================
CHO_MAI = [(-2.6, -2.8), (-1.55, -2.8), (-0.5, -2.8), (0.55, -2.8), (1.6, -2.8), (2.65, -2.8),
           (-2.1, -1.75), (-1.05, -1.75), (0.0, -1.75), (1.05, -1.75),
           (-2.3, -0.7), (-1.25, -0.7), (-0.2, -0.7), (0.85, -0.7), (1.9, -0.55), (2.95, -0.6),
           (-2.45, 0.4), (-1.5, 0.35), (-0.45, 0.35), (-2.1, 1.45), (-1.0, 1.45)]


def mai_dong_nguoi():
    nha_kay(268)
    C.mo_cs268(1.0)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    ai = [kay, me, tin, tt] + [TRE[k][0] for k in range(10)] + [DAN[k][0] for k in range(7)]
    mats_ = ["cuoi", "cuoi", "cuoi_lon", "cuoi_nguong", "cuoi", "cuoi_lon", "ngac_nhien", "cuoi", "cuoi_nhe"]
    for i, (r_, (x_, y_)) in enumerate(zip(ai, CHO_MAI)):
        dat(r_, mk(x_, y_), (i * 47) % 360 - 180, mats_[i % len(mats_)])
        if r_.name.startswith("Dan"):
            b = BASE[r_.name]; r_.scale = (b.x * 0.78, b.y * 0.78, b.z * 0.78)
    me_xach_am(-20)
    return ai


@goc("35a")
def _():
    """drone lượn trên mái chật kín người"""
    mai_dong_nguoi()
    return dict(cam=Q(lambda: mk(0.0, 0.0, 0.5), yaw=30, pitch=55, dist=13, lens=22, frac=0.45, vo=8, vp=0.12),
                bo_qua=BQ_MAI)


@goc("35b")
def _():
    """từng bạn chui xuống cửa mái"""
    nha_kay(268)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    a, b, c = TRE[0][0], TRE[1][0], TRE[2][0]
    dat(a, mk(1.2, 1.0, 0.24), 0, "cuoi")
    dat(b, mk(1.2, -0.35), 0, "cuoi_lon")
    dat(c, mk(1.35, -1.25), 0, "cuoi")
    dat(kay, mk(-0.25, 0.9), 90, "cuoi")
    dat(TRE[3][0], mk(-0.9, -0.8), 40, "cuoi_nhe")

    def anim(u, t):
        a.location = mk(1.2, 1.0, lin(0.24, -1.3, ss(doan(u, 0.0, 0.55))))
        if u > 0.56: hien(a, False)                        # chui hẳn xuống rồi: khỏi đứng dưới chân bạn sau
        else: hien(a); mat(a, "cuoi")
        if u < 0.75:
            k = doan(u, 0.3, 0.72)
            p = mk(1.2, -0.35).lerp(mk(1.2, 1.0, 0.24), ss(k))
            di(b, mk(1.2, -0.35), mk(1.2, 1.0, 0.24), k, mat_dat=False)
        else:
            b.location = mk(1.2, 1.0, lin(0.24, -0.5, ss(doan(u, 0.75, 1.0))))
        di(c, mk(1.35, -1.25), mk(1.25, -0.35), doan(u, 0.35, 0.95), mat_dat=False)
        tay_the(kay, "chi", 0.6)
        nha_kay(268 if u < 0.5 else 269)
    return dict(cam=Q(lambda: mk(1.2, 0.6, 0.9), yaw=-35, pitch=22, dist=2.6, lens=24, frac=0.42, vp=0.15, vx=0.05), anim=anim,
                bo_qua=BQ_MAI, chap_nhan=(("Tre0", "Nha_Kay_Tang"), ("Tre1", "Nha_Kay_Tang")), co_dinh=("Tre0", "Tre1"))   # chui cửa mái


@goc("35c")
def _():
    """từ xa: mái nhà Kay bụp bụp lên tới ngang nóc tháp 299"""
    nha_kay(269)

    def anim(u, t):
        k = 30 * u
        n_ = 269 + int(k) + min(1.0, (k - int(k)) / 0.4)
        nha_kay(min(299.0, n_))
    return dict(cam=Q(V(6.0, 12.0, 850), yaw=28, pitch=3, dist=75, lens=24, frac=0.45, vp=0.1, vz=0.02, rung=1.5), anim=anim)


# =====================================================================
# Câu 36: "Mẹ xuống sau cùng. | Không tiếng bụp. Không mất phân nào. | Mẹ đâu phải khách. Mẹ về nhà."
# =====================================================================
@goc("36a")
def _():
    """mẹ ôm ấm xuống cửa mái sau cùng, Kay đứng nhìn"""
    nha_kay(299)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    dat(me, mk(1.2, 0.05), 180, "cuoi"); me_xach_am(-10)
    dat(kay, mk(-0.3, 0.5), 70, "cuoi_nhe")

    def anim(u, t):
        if u < 0.35:
            di(me, mk(1.2, 0.05), mk(1.2, 1.0, 0.24), u / 0.35, buoc_dai=0.12, amp=30, tay_=False, mat_dat=False)
        else:
            me.location = mk(1.2, 1.0, lin(0.24, -0.45, ss(doan(u, 0.4, 1.0))))
    return dict(cam=Q(lambda: mk(1.2, 1.0, 0.6), yaw=25, pitch=22, dist=1.9, lens=26, frac=0.42, vp=0.15, vo=5), anim=anim,
                bo_qua=BQ_MAI)


@goc("36b")
def _():
    """thước cửa mái: đầu mẹ đi qua, vạch đỏ đứng yên"""
    nha_kay(299)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    dat(me, mk(1.2, 1.0, 0.24), 180, "cuoi"); me_xach_am(-10)
    h = cao(me)
    NK["vach_mai"].location.z = 0.54 + h + 0.01

    def anim(u, t):
        me.location = mk(1.2, 1.0, lin(0.24, -0.6, ss(doan(u, 0.05, 0.8))))
    return dict(cam=Q(lambda: mk(0.85, 1.0, 0.75), yaw=110, pitch=6, dist=1.3, lens=30, frac=0.42, vp=0.15, vx=0.04),
                anim=anim, bo_qua=BQ_MAI, chap_nhan=(("Me", "Nha_Kay_TangB"), ("AmTraMe", "Nha_Kay_TangB")), co_dinh=("Me",))


@goc("36c")
def _():
    """mẹ bước xuống chân cầu thang xoắn, về tới phòng khách"""
    nha_kay(299)
    p0, p1 = nk(-2.0, 0.15), nk(-1.35, 0.6)
    rz_ = huong(p0.x, p0.y, p1.x, p1.y)
    dat(me, p0, rz_, "xuc_dong"); me_xach_am(-10)

    def anim(u, t):
        di(me, p0, p1, doan(u, 0.0, 0.7), buoc_dai=0.12, amp=30, tay_=False, mat_dat=False)
        mat_doi(me, u, "xuc_dong", 0.55, "cuoi")
    return dict(cam=Q(lambda: dau(me), yaw=rz_ + 15, pitch=10, dist=1.5, lens=26, frac=0.42, vp=0.15, vx=0.04), anim=anim)


# =====================================================================
# Câu 37: "Năm giờ, pháo cháy hết, lửa tự tắt. | Không ai bị làm sao."
# =====================================================================
@goc("37a")
def _():
    """đồng hồ quảng trường 5 giờ, ngửa lên: khói chỉ còn sợi mỏng"""
    W.dat_dong_ho(5, 0)
    nha_kay(299)
    khoi_mong(0.0)

    def anim(u, t):
        khoi_mong(t, cao_=40 - 15 * u)
    return dict(cam=P2((-5.3, -15.2, 3.9), (-5.5, -14.6, 4.3), (-6.0, -11.78, 4.9), (-4.0, 2.0, 45.0), lens=22, frac=0.45),
                anim=anim, bo_qua=("Khoi",))


CHO_37 = [(6.4, 6.3), (7.3, 6.9), (8.2, 6.2), (9.1, 6.85), (10.0, 6.15), (13.9, 6.3), (14.8, 6.9), (15.7, 6.2), (16.6, 6.8),
          (5.5, 6.9), (10.9, 6.6), (12.95, 6.65)]


@goc("37b")
def _():
    """cả phố an toàn, vỗ tay reo trước nhà Kay"""
    nha_kay(299)
    ai = [DAN[k][0] for k in range(7)] + [TRE[k][0] for k in range(4)] + [tin]
    for i, (r_, (x_, y_)) in enumerate(zip(ai, CHO_37)):
        dat_dat(r_, x_, y_, -15 + (i * 13) % 30, "cuoi_lon")

    def anim(u, t):
        for i, r_ in enumerate(ai):
            tay_the(r_, "vo_tay", 0.7 + 0.3 * math.sin(t * 13 + i * 1.7))
    return dict(cam=P2((7.0, 3.2, 1.5), (10.0, 3.0, 1.55), (8.0, 6.8, 1.4), (11.0, 6.8, 1.45), lens=22, frac=0.45), anim=anim)


# =====================================================================
# Câu 38: "Ấm trà mười hai năm không ai uống, | cạn trong chín phút."
# =====================================================================
@goc("38a")
def _():
    """mẹ dốc ngược ấm trà: không còn giọt nào"""
    nha_kay_tiep_khach(299)
    cua("Nha_Kay", 0)
    dat(me, nk(0.9, -1.2), 160, "ngac_nhien"); me_xach_am(-20)

    def anim(u, t):
        k_ = ss(doan(u, 0.05, 0.6))
        am_rot(-20, 100 * k_)
        s_ = me.get("ti_le", 1.0)                                      # nhấc ấm sang bên khi dốc ngược: vòi khỏi chạm sàn, không che mặt
        am.location.x = 0.2 * k_ / s_
        am.location.z = (0.13 + 0.12 * k_) / s_
        mat_doi(me, u, "ngac_nhien", 0.6, "cuoi")
    return dict(cam=Q(lambda: dau(me), yaw=185, pitch=8, dist=0.95, lens=28, frac=0.42, vp=0.2, vo=6), anim=anim)


@goc("38b")
def _():
    """12 chén ngửa đã cạn, đẩy nhanh từ trên xuống"""
    nha_kay_tiep_khach(299)
    cua("Nha_Kay", 0)
    return dict(cam=Q(nk(-0.4, 0.3, 0.5), yaw=35, pitch=55, dist=1.4, lens=28, frac=0.45, vp=0.3, vo=8))


# =====================================================================
# Câu 39: "Cả thị trấn thấp đi một phân vì mẹ. | Nhà mẹ cao bằng nhà thị trưởng, | mà mẹ chưa từng mở tiệc."
# =====================================================================
@goc("39a")
def _():
    """lướt qua mặt cả phố cười: ai cũng thấp đi một chút"""
    nha_kay(299)
    cho = [(13.2, 5.2), (12.2, 6.1), (11.3, 5.0), (10.4, 6.0), (9.5, 5.1), (8.6, 6.1), (7.7, 5.0), (14.1, 6.2)]
    ai = [DAN[k][0] for k in range(8)]
    for i, (r_, (x_, y_)) in enumerate(zip(ai, cho)):
        dat_dat(r_, x_, y_, -10 + (i * 11) % 20, "cuoi" if i % 2 else "cuoi_lon")
        lun(r_, 1.0)
    return dict(cam=P2((13.5, 1.4, 1.3), (10.5, 1.6, 1.35), (12.5, 6.2, 1.9), (9.5, 6.2, 2.0), lens=22, frac=0.45))


@goc("39b")
def _():
    """drone ngang nóc: hai cột 299 tầng đứng cạnh nhau"""
    nha_kay(299)
    return dict(cam=P2((40, -50, 872), (36, -46, 896), (5, 13, 884), (5, 13, 892), lens=24, frac=0.45))


@goc("39c")
def _():
    """mẹ và Kay đứng trên bậc cửa nhà mình, cười"""
    nha_kay(299)
    dat_dat(kay, 12.45, 8.65, -15, "cuoi")
    dat_dat(me, 11.65, 8.6, 10, "cuoi"); me_xach_am(-10)
    P["Kay"]["Dau"].rotation_euler.x += R_(10)

    def anim(u, t):
        if u > 0.5: mat(kay, "cuoi_lon")
    return dict(cam=Q(V(12.05, 8.6, 0.95), yaw=8, pitch=0, dist=2.6, lens=24, frac=0.45, vp=0.12, vz=0.05), anim=anim)


# =====================================================================
# Câu 40: "Thằng Tin không hỏi nhà tôi mấy tầng nữa. | Nó hỏi: bao giờ mày sang nhà tao?"
# =====================================================================
@goc("40a")
def _():
    """lớp học: Tin cất điện thoại, đi tới bàn Kay"""
    z0 = C.LOP["z0"] + 0.06
    dat(kay, (8.95, -33.4, z0), RZ_KAY_LOP, "thuong")
    dat(tin, (9.45, -35.3, z0), RZ_TIN_LOP, "cuoi_nhe")

    def anim(u, t):
        di(tin, (9.45, -35.3, z0), (9.3, -34.6, z0), doan(u, 0.0, 0.8), mat_dat=False, rz_cuoi=RZ_TIN_LOP)
    return dict(cam=Q(V(9.1, -33.95, z0 + 1.4), yaw=-80, pitch=4, dist=2.4, lens=26, frac=0.42, vp=0.12, vx=0.04), anim=anim)


@goc("40b")
def _():
    """cận Tin: bao giờ mày sang nhà tao?"""
    z0 = C.LOP["z0"] + 0.06
    dat(kay, (8.95, -33.4, z0), RZ_KAY_LOP, "cuoi_nhe")
    dat(tin, (9.3, -34.6, z0), RZ_TIN_LOP, "cuoi")

    def anim(u, t):
        noi(tin, t, seq=("noi_a", "cuoi", "noi_o", "cuoi_lon", "noi_a"))
        tay_the(tin, "chi", 0.5 + 0.2 * math.sin(t * 5))
    # khung mặt: lùi máy cho đầu cao 27–33% khung (trước đây tràn cả bề ngang)
    return dict(cam=Q(lambda: dau(tin), yaw=RZ_TIN_LOP + 28, pitch=4, dist=1.15, lens=24, frac=0.4, vp=0.1, vo=-5), anim=anim)


# =====================================================================
# Câu 41: "Hôm sau, tôi sang. | Nhà nó lên 121 tầng. | Nhà thị trưởng vẫn thiếu đúng một người."
# =====================================================================
XT = -54.0
# đèn ấm rọi mặt tiền nhà Tin (mặt tiền nằm trong bóng: áo tím Kay ngả xanh, lẫn với áo xanh của Tin) — chỉ bật ở 41a, 42a, 42b
_dcd = bpy.data.lights.new("Tin_DenCua", 'AREA'); _dcd.energy = 320; _dcd.size = 4.0; _dcd.color = (1.0, 0.95, 0.9)
DEN_CUA_TIN = bpy.data.objects.new("Tin_DenCua", _dcd); bpy.context.scene.collection.objects.link(DEN_CUA_TIN)
DEN_CUA_TIN.location = (XT + 0.6, 5.4, 3.0); DEN_CUA_TIN.rotation_euler = (R_(72), 0, 0); DEN_CUA_TIN.hide_render = True
giu(DEN_CUA_TIN)


@goc("41a")
def _():
    """Kay đi tới cửa nhà Tin, Tin đứng bậc cửa vẫy"""
    DEN_CUA_TIN.hide_render = False; _dcd.energy = 320
    dat_dat(kay, XT + 0.3, 6.3, 180, "cuoi")
    dat_dat(tin, XT - 0.85, 8.55, 25, "cuoi_lon")

    def anim(u, t):
        di(kay, (XT + 0.3, 6.3, 0), (XT + 0.08, 7.85, 0), u, deu=True)
        tay_the(tin, "vay", 0.75 + 0.25 * math.sin(t * 10))
    return dict(cam=Q(lambda: dau(kay), yaw=15, pitch=6, dist=2.1, lens=24, frac=0.42, vp=0.12, vx=0.05), anim=anim)


@goc("41b")
def _():
    """nóc nhà Tin: 120 -> 121 TẦNG"""
    def anim(u, t):
        moc_tang("Nha_Tin", 120, doan(u, 0.1, 0.7))
    return dict(cam=Q(V(XT, 9.2, zm(121) + 1.4), yaw=-22, pitch=8, dist=14, lens=24, frac=0.45, vp=0.12, vo=5), anim=anim)


@goc("41c")
def _():
    """ông thị trưởng thở dài một mình trước cổng tháp"""
    nha_kay(299)
    dat_dat(tt, 0.3, 7.6, -20, "buon")

    def anim(u, t):
        nhun(tt, doan(u, 0.15, 0.85), a=0.04)
        P["ThiTruong"]["Dau"].rotation_euler.x = R_(14 * ss(doan(u, 0.2, 0.7)))
    return dict(cam=Q(lambda: dau(tt), yaw=-8, pitch=2, dist=2.3, lens=28, frac=0.4, vp=0.12, vx=0.04), anim=anim)


# =====================================================================
# Câu 42: "Tôi thấp đi một phân. | Lần đầu tiên, tôi thấy mình lớn."
# =====================================================================
@goc("42a")
def _():
    """Kay bước lên bậc cửa nhà Tin: vạch đỏ tụt xuống đỉnh đầu"""
    DEN_CUA_TIN.hide_render = False; _dcd.energy = 320
    dat_dat(kay, XT + 0.1, 7.9, 180, "cuoi_nhe")
    dat_dat(tin, XT - 0.85, 8.55, -30, "cuoi")
    h = cao(kay)

    def anim(u, t):
        vao_cua(kay, "Nha_Tin", u, (XT + 0.1, 7.9, 0), h, di_=(0.0, 0.35), cua_=(0.0, 0.4), lun_=(0.35, 0.95), rz_cuoi=185,
                amp=20, mat_sau="cuoi_nhe")
    return dict(cam=P2((XT + 1.9, 6.35, 1.4), (XT + 1.45, 7.0, 1.5), (XT + 0.35, 9.0, 1.95), lens=26, frac=0.5), anim=anim,
                bo_qua=("OCuaToi", "Tret", "LaCua"), co_dinh=("Kay",))


@goc("42b")
def _():
    """Kay quay lại cười; máy kéo lùi, bay lên lộ nhà Tin 121 tầng giữa phố"""
    DEN_CUA_TIN.hide_render = False
    dat_dat(kay, XT - 0.05, 8.72, 180, "cuoi")
    dat_dat(tin, XT - 0.85, 8.55, -30, "cuoi_lon")
    moc_tang("Nha_Tin", 120, 1.0)
    cua("Nha_Tin", 80)

    def anim(u, t):
        # phơi sáng góc này đo ở giữa (máy đã bay cao) nên đèn cửa yếu hơn 42a và tắt dần khi máy bay lên, khỏi cháy sáng
        _dcd.energy = 130 * (1 - ss(doan(u, 0.35, 0.6)))
        kay.rotation_euler.z = _goc_lerp(R_(180), R_(0), ss(doan(u, 0.0, 0.35)))
        if u > 0.3: mat(kay, "cuoi_lon")
    A, B_, C_ = Vector((XT + 0.3, 6.6, 1.7)), Vector((XT + 0.9, 5.2, 2.4)), Vector((XT + 3, 1.0, 42))
    D_ = Vector((XT + 1, 10.5, 36))

    def theo(e):                                          # 40% đầu lùi chậm thấy Kay quay lại cười, rồi mới bay lên
        h = dau(kay)
        if e < 0.4:
            return A.lerp(B_, e / 0.4), h
        k = (e - 0.4) / 0.6
        k = 1 - (1 - k) ** 2
        return B_.lerp(C_, k), h.lerp(D_, k)
    # đoạn sát cửa (40% đầu) sáng hơn đoạn bay cao: hạ 0,55 stop ở đầu, về 0 khi máy đã lên (đo: 0,61–0,68 -> ~0,5)
    return dict(cam=dict(theo=theo, lens=24, lens1=18, frac=0.45, ham=False, rung=1.0), anim=anim,
                phoi_doi=lambda u: -0.9 * (1 - ss(doan(u, 0.36, 0.5))),
                bo_qua=("OCuaToi", "Tret", "LaCua"))
