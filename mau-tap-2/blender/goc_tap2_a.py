# -*- coding: utf-8 -*-
"""Tập 2 "Nhà cao người thấp" — góc máy câu 1–21 (58 góc). Câu 22–42 ở goc_tap2_b.py.
Mỗi góc: cắt ngay trước chữ trong CAT (mốc từng chữ của giọng), máy 2 động tác, có thứ chuyển động trong khung."""
from dong_co_tap2 import *


# =====================================================================
# Tiện ích dùng chung (file b cũng dùng)
# =====================================================================
def V(x, y, z):
    return Vector((x, y, z))


def X(nm):
    """x cửa chính của nhà phố"""
    return W.NHA[nm]["root"].location.x


def zm(n):
    """cao độ mái nhà n tầng"""
    return W.H_TRET + (n - 1) * W.FH


def mg(x, y, dz=0.0):
    """toạ độ trên sân thượng tháp thị trưởng (299 tầng)"""
    bpy.context.view_layer.update()
    return TT["mai"].matrix_world @ Vector((x, y, C.CANH["san_thuong"]["z"] + dz))


def nk(x, y, z=Z_SAN_KAY):
    """toạ độ trong nhà Kay (cục bộ theo gốc nhà)"""
    return tg(NK_ROOT, x, y, z)


def me_co(f):
    """mẹ to gấp f lần cỡ hiện tại (f = 153/54 là lúc chưa đi nhà ai); ấm trà giữ nguyên cỡ"""
    b = BASE["Me"]
    me.scale = (b.x * f, b.y * f, b.z * f)
    if am.parent is me:
        s = me.get("ti_le", 1.0)
        am.scale = (1 / (s * f),) * 3


def am_rot(nghieng=-20, tilt=0.0):
    """xoay ấm mẹ ôm: tilt > 0 = chúc vòi xuống rót"""
    am.rotation_euler = (R_(tilt), 0, R_(90 + nghieng))


def nhun(r, k, a=0.07):
    """nhún dẹt xuống rồi về, thấp hơn trước 1 chút (mất 1 phân, phóng đại cho thấy)"""
    b = BASE[r.name]
    kk = max(0.0, min(1.0, k))
    f = 1.0 - a * math.sin(math.pi * kk) - (0.012 if kk >= 1 else 0.0)
    r.scale = (b.x, b.y, b.z * f)


def hoa_cam(hoa, r, ben="P"):
    """bó hoa cầm tay (tư thế cam_truoc), bông hướng lên"""
    cam_vat(hoa, r, ben, lech=(0.0, -0.06, -0.3))
    hoa.rotation_euler = (R_(90), 0, 0)
    return hoa


def vao_cua(r, nha, u, p0, h, di_=(0.0, 0.5), cua_=(0.25, 0.6), lun_=(0.5, 0.92), dx=-0.05, rz_cuoi=185,
            amp=24.0, tay_=True, mat_sau="ngac_nhien", buoc_dai=0.34, y_=8.72):
    """khách đi lên bậc cửa nhà phố, cửa mở vào trong (lá cửa chìm vào ô tối),
    vạch đỏ hạ xuống đỉnh đầu rồi tụt một nấc khi khách nhún xuống (mất 1 phân)"""
    x0 = X(nha)
    di(r, p0, (x0 + dx, y_, 0), doan(u, *di_), amp=amp, rz_cuoi=rz_cuoi, tay_=tay_, buoc_dai=buoc_dai)
    cua(nha, 80 * ss(doan(u, *cua_)))
    k = doan(u, *lun_)
    nhun(r, k)
    vach(nha, 0.26 + h + 0.05 * (1 - ss(doan(u, lun_[0] - 0.2, lun_[0]))) - 0.03 * ss(k))
    if mat_sau and k > 0.2:
        mat(r, mat_sau)


def thang_gap(dai=5):
    """thang xe cứu hoả gập nằm dọc nóc xe, chĩa về đầu xe"""
    x = C.CANH["xe"]
    x["thang"].modifiers["Mang"].count = dai
    x["dau"].location = (0, dai, 0)
    x["piv"].rotation_euler = (R_(3), 0, R_(-90))


def dau_xe():
    bpy.context.view_layer.update()
    return C.CANH["xe"]["dau"].matrix_world.translation.copy()


def hoi_bay(goc_fn, t, cao_=0.5, to=1.4):
    """hơi trà bốc lên từ điểm goc_fn() (toạ độ thế giới)"""
    hoi = NK["hoi"]
    inv = NK_ROOT.matrix_world.inverted()
    g = goc_fn()
    for k, o in enumerate(hoi):
        o.hide_render = False
        ph = (t * 0.6 + k / len(hoi)) % 1.0
        w = Vector((g.x + 0.025 * math.sin(6 * ph + k), g.y, g.z + cao_ * ph))
        o.location = inv @ w
        s_ = 0.5 + to * ph
        o.scale = (s_, s_, s_)


GA = [bpy.data.objects.get(n) for n in ("Kay_Ga", "Kay_Ga2")]
BIA = C.CANH["bia"]
CHEN_TAY = []                   # chén cầm tay của khách (bản sao chén ngửa)
for _k in range(3):
    _c = NK["chen_ngua"][0].copy(); _c.name = f"ChenTay_{_k}"; CNV.objects.link(_c); _c.hide_render = True
    CHEN_TAY.append(_c)
giu(*GA, NK.get("cau_thang"), NK.get("nap_tran"), NK.get("nap_mai"), NK.get("vach_mai"), *NK["chen_ngua"], *NK["chen_up"],
    NK.get("am_ban"), BIA["bia"], BIA["d1"], BIA["d2"], BIA["vong"], BIA["moi"], BIA["but"], *CHEN_TAY,
    C.CANH["xe"]["root"], C.CANH["xe"]["piv"], C.CANH["xe"]["dau"], am)


def nha_kay(n, so=None):
    """nhà Kay n tầng (số lẻ = tầng đang mọc); biển nóc + biển trong nhà đổi theo; cầu thang xoắn hiện khi n > 1"""
    DOI.add("Nha_Kay")
    W.dat_tang("Nha_Kay", n)
    s_ = int(so if so is not None else math.floor(n + 1e-6))
    W.dat_so_tang("Nha_Kay", s_)
    NK["bien_trong"].data.body = f"NHÀ KAY: {s_} TẦNG"
    cao_ = n > 1.001 or (so is not None and so > 1)
    if NK.get("cau_thang") is not None: NK["cau_thang"].hide_render = not cao_
    if NK.get("nap_tran") is not None: NK["nap_tran"].hide_render = cao_


def mk(x, y, dz=0.0):
    """toạ độ trên mái nhà Kay (mặt ngói z 0,3 cục bộ), theo nhà đang cao bao nhiêu"""
    bpy.context.view_layer.update()
    return NK["mai"].matrix_world @ Vector((x, y, 0.3 + dz))


_CAO = {}


def bia_truoc(r, lat=0.0, ra=0.36):
    """bìa các-tông cầm trước ngực r (hai tay đưa ra); lat = xoay bìa thêm (180 = quay mặt sau ra trước)"""
    b = BIA["bia"]
    b.parent = None
    if r.name not in _CAO: _CAO[r.name] = cao(r)
    rz = r.rotation_euler.z
    fwd = Vector((math.sin(rz), -math.cos(rz), 0.0))
    b.location = r.location + fwd * ra + Vector((0, 0, 0.6 * _CAO[r.name]))
    b.rotation_euler = (0, 0, rz + R_(lat))
    hien(b, True)
    tay_the(r, "hai_tay_truoc", 0.85)
    return b


XC = -17.5                      # nhà C: 4 tầng, khách đầu tiên của video
ST = ["cuoi", "cuoi_lon", "ngac_nhien", "cuoi_nhe", "cuoi", "cuoi_lon", "cuoi", "cuoi_nhe"]
CHO_ST = [(-3.9, -1.75, 0), (-2.2, -1.85, 10), (2.3, -1.8, -10), (3.8, -1.75, 5), (-0.9, -4.0, 60), (1.9, -4.3, -40),
          (-5.2, 1.0, 20), (5.0, 0.9, -25)]          # chỗ đứng 8 bạn lớp 6A trên sân thượng (khung I đã duyệt)
QT = 0.18                       # mặt lát quảng trường
DAN_QT = [(-0.4, -12.5, -150), (2.7, -12.3, -165), (0.6, -11.0, -155), (-1.8, -11.7, -145), (3.6, -12.7, -170),
          (-2.6, -12.4, -140), (4.6, -11.6, -175), (-3.6, -10.6, -150)]

CAT.update({
    1: ["mình", "còn"], 2: ["Là"], 3: ["Tầng", "nên"], 4: ["Sáng", "cả#2"], 5: ["Anh", "chưa"],
    6: ["trộm#2", "trèo"], 7: ["Quý"], 8: ["cao"], 9: ["Tụi"], 10: ["ngày", "Tôi"],
    11: ["ấm", "thấp"], 12: ["Nhà", "Còn"], 13: [], 14: ["cũng"], 15: ["phòng"],
    16: ["còn", "Nên"], 17: ["mời", "Mẹ"], 18: ["kho"], 19: ["cầu", "Ông", "và"], 20: [], 21: ["Mẹ", "Trà"],
})


# =====================================================================
# Câu 1: "Ở thị trấn này, tới chơi nhà ai lần đầu, | mình thấp đi một phân, | còn nhà người ta cao thêm một tầng."
# =====================================================================
@goc("01a")
def _():
    """drone lao xuống phố tháp, khách đang đi về cửa nhà C"""
    k = DAN[0][0]; a = DAN[2][0]; b = DAN[3][0]
    dat_dat(k, XC - 2.2, 5.3, 150)
    dat_dat(a, XC - 8.5, 5.6, 90)
    dat_dat(b, XC + 5.5, -5.6, -90)

    def anim(u, t):
        di(k, (XC - 2.2, 5.3, 0), (XC - 0.4, 7.7, 0), u, deu=True)
        di(a, (XC - 8.5, 5.6, 0), (XC - 6.0, 5.6, 0), u, deu=True)
        di(b, (XC + 5.5, -5.6, 0), (XC + 3.0, -5.6, 0), u, deu=True)
    return dict(cam=P2((-30, -28, 38), (-24, -18, 22), (XC, 10, 8), (XC, 10, 5), lens=20, frac=0.45), anim=anim)


@goc("01b")
def _():
    """khách đứng bậc cửa nhà C, mặt hướng máy, cạnh thước: cửa mở, vạch đỏ hạ chạm đỉnh đầu,
    đúng chữ "thấp" (1,90 s = 28% góc) người nhún dẹt hẳn xuống, vạch sập theo, mặt hoảng: hiểu luật ngay không cần nghe"""
    k = DAN[0][0]
    x0 = X("Nha_C")
    dat_dat(k, x0 + 0.02, 8.72, 35, "thuong")
    h = cao(k)
    b = BASE[k.name]
    z_dinh = k.location.z - W.NHA["Nha_C"]["vach"].parent.matrix_world.translation.z + h   # đỉnh đầu thật, theo gốc nhà

    def anim(u, t):
        cua("Nha_C", 80 * ss(doan(u, 0.0, 0.3)))
        kk = doan(u, 0.25, 0.6)
        f = 1.0 - 0.13 * math.sin(math.pi * kk) - 0.03 * ss(kk)          # nhún dẹt rồi về, thấp hẳn đi (phóng đại 1 phân)
        k.scale = (b.x * (1 + 0.08 * math.sin(math.pi * kk)), b.y, b.z * f)
        vach("Nha_C", z_dinh + 0.2 * (1 - ss(doan(u, 0.04, 0.22))) - 0.03 * h * ss(doan(u, 0.25, 0.36)))   # thước hạ xuống đo đầu, rồi sập theo cú nhún
        mat(k, "ngac_nhien" if u > 0.27 else "thuong")
    nhin = dau(k) + Vector((0.3, 0.0, 0.08))           # điểm nhìn CỐ ĐỊNH giữa đầu khách và thước: người nhún thì thấy tụt trong khung
    return dict(cam=Q(nhin, yaw=35, pitch=-12, dist=1.95, lens=24, frac=0.4, vp=0.12, vo=-6), anim=anim, muc=0.44,
                chap_nhan=(("Dan0", "Nha_C_OCuaToi"), ("Dan0", "Nha_C_Tret")), co_dinh=("Dan0",))


@goc("01c")
def _():
    """góc thấp ngửa lên mái nhà C: tầng mới trồi lên, biển 4 -> 5 TẦNG"""
    def anim(u, t):
        moc_tang("Nha_C", 4, doan(u, 0.12, 0.7))
    return dict(cam=Q(V(XC, 9.1, zm(5) + 0.4), yaw=-18, pitch=-52, dist=15, lens=22, frac=0.36, vp=0.1, vo=5), anim=anim)


# =====================================================================
# Câu 2: "Nên người tốt nhất thị trấn cũng là người lùn nhất. | Là mẹ tôi."
# =====================================================================
@goc("02a")
def _():
    """mẹ (54 phân) lon ton ôm ấm trà giữa người qua lại, máy thấp lướt theo"""
    dat_dat(me, 2.6, 5.7, 90, "cuoi"); me_xach_am(-10)
    a = DAN[4][0]; b = DAN[5][0]
    dat_dat(a, 6.6, 6.45, -90); dat_dat(b, 1.0, 6.4, 90)

    def anim(u, t):
        di(me, (2.6, 5.7, 0), (3.9, 5.7, 0), u, buoc_dai=0.12, amp=34, tay_=False, deu=True)
        di(a, (6.6, 6.45, 0), (4.6, 6.45, 0), u, deu=True)
        di(b, (1.0, 6.4, 0), (2.8, 6.4, 0), u, deu=True)
    return dict(cam=Q(lambda: dau(me), yaw=-12, pitch=3, dist=2.3, lens=24, frac=0.45, vp=0.08, vx=0.03), anim=anim)


@goc("02b")
def _():
    """khung B: Kay cạnh mẹ trước nhà một tầng sát vách tháp, đẩy vào mẹ"""
    dat(kay, (12.5, 6.1, 0.15), -20, "cuoi_nhe")
    dat(me, (11.75, 5.55, 0.15), -5, "cuoi"); me_xach_am(-20)
    P["Kay"]["Dau"].rotation_euler.x += R_(12)
    return dict(cam=P2((13.0, 3.05, 0.5), (12.6, 3.9, 0.55), (11.9, 6.5, 1.55), (11.85, 6.1, 1.2), lens=22, lens1=26, frac=0.42))


# =====================================================================
# Câu 3: "Lần hai thì không tính. | Tầng mới mọc ngay dưới mái, | nên nhìn nóc nhà là biết ai được quý."
# =====================================================================
@goc("03a")
def _():
    """khách quay lại lần hai: vạch đứng yên, khách ngó thước"""
    dat_nha("Nha_C", 5)
    k = DAN[0][0]
    dat_dat(k, XC + 0.25, 7.95, 180, "thuong")
    h = cao(k)
    vach("Nha_C", 0.26 + h - 0.02)

    def anim(u, t):
        di(k, (XC + 0.25, 7.95, 0), (XC - 0.05, 8.38, 0), doan(u, 0, 0.6), amp=22, rz_cuoi=125)
        if u > 0.55: mat(k, "nghi")
    return dict(cam=Q(V(XC + 0.3, 8.75, 1.75), yaw=52, pitch=4, dist=2.2, lens=28, frac=0.4, vp=0.3, vx=-0.04), anim=anim)


@goc("03b")
def _():
    """tầng mới trồi lên ngay dưới mái nhà D (33 -> 34)"""
    xd = X("Nha_D")

    def anim(u, t):
        moc_tang("Nha_D", 33, doan(u, 0.05, 0.75))
    return dict(cam=Q(V(xd, 9.5, zm(33) + 0.5), yaw=-28, pitch=4, dist=13, lens=24, frac=0.45, vp=0.12, vz=0.06), anim=anim)


@goc("03c")
def _():
    """kéo ra nhanh từ biển nóc 102 TẦNG lộ cả rừng nóc cao thấp"""
    return dict(cam=Q(V(X("Nha_G"), 9.2, zm(102) + 1.85), yaw=-20, pitch=8, dist=9, lens=20, lens1=16, frac=0.4, vp=-0.8, vo=6))


# =====================================================================
# Câu 4: "Trước bầu cử, ông thị trưởng mời cả thị trấn tới dự tiệc. | Sáng ra, nhà ông cao 299 tầng, | cả thị trấn lùn đi một phân."
# =====================================================================
@goc("04a")
def _():
    """thị trưởng đứng dưới băng rôn MỜI CẢ THỊ TRẤN DỰ TIỆC vẫy dân vào"""
    dat_dat(tt, 0.6, 6.95, -15, "cuoi_guong")
    g = [DAN[1][0], DAN[2][0], DAN[3][0]]
    dat_dat(g[0], -0.6, 4.6, 180); dat_dat(g[1], -0.35, 3.6, 180); dat_dat(g[2], -0.75, 2.7, 180)

    def anim(u, t):
        noi(tt, t, seq=("noi_a", "cuoi_guong", "noi_o", "cuoi_guong"))
        tay_the(tt, "vay", 0.75 + 0.25 * math.sin(t * 9))
        di(g[0], (-0.6, 4.6, 0), (-0.5, 6.5, 0), u, deu=True)
        di(g[1], (-0.35, 3.6, 0), (-0.25, 5.5, 0), u, deu=True)
        di(g[2], (-0.75, 2.7, 0), (-0.65, 4.6, 0), u, deu=True)
    return dict(cam=Q(V(0.5, 7.4, 2.3), yaw=22, pitch=-6, dist=5.8, lens=24, frac=0.45, vp=0.1, vx=0.05), anim=anim)


@goc("04b")
def _():
    """ngửa nhanh từ biển 299 TẦNG lên ngọn tháp chọc mây"""
    a = DAN[4][0]
    dat_dat(a, -1.2, 5.4, 160)

    def anim(u, t):
        di(a, (-1.2, 5.4, 0), (-0.9, 6.6, 0), u, deu=True)
    return dict(cam=P2((3.2, -6.5, 1.4), (2.8, -5.2, 1.5), (0, 8.84, 8.2), (0, 12, 170), lens=18, frac=0.5), anim=anim)


@goc("04c")
def _():
    """hàng người trước cổng lần lượt nhún xuống (mất một phân), thị trưởng cười khoái chí"""
    q = [(DAN[1][0], -0.55, 6.55), (DAN[2][0], -0.3, 5.85), (DAN[3][0], -0.6, 5.15), (DAN[5][0], -0.35, 4.45),
         (DAN[6][0], -0.65, 3.75)]
    for r_, x_, y_ in q:
        dat_dat(r_, x_, y_, 180)
    dat_dat(tt, 0.6, 6.95, -40, "cuoi_lon")

    def anim(u, t):
        for i, (r_, x_, y_) in enumerate(q):
            nhun(r_, doan(u, 0.12 + 0.1 * i, 0.5 + 0.1 * i), a=0.08)
        tay_the(tt, "vo_tay", 0.6 + 0.4 * abs(math.sin(t * 7)))
    return dict(cam=Q(V(-0.4, 5.2, 1.3), yaw=72, pitch=5, dist=5.2, lens=24, frac=0.45, vp=0.12, vo=-5), anim=anim)


# =====================================================================
# Câu 5: "Nhà cô Ba bán xôi cao 87 tầng. | Anh nào tới tán cũng lùn một phân, | chưa ai được mời lần hai."
# =====================================================================
@goc("05a")
def _():
    """lượn quanh biển nóc 87 TẦNG nhà cô Ba"""
    return dict(cam=Q(V(X("Nha_CoBa"), 9.2, zm(87) + 1.7), yaw=-30, pitch=10, dist=10, lens=22, frac=0.42, vo=9, vp=0.15))


@goc("05b")
def _():
    """anh chàng ôm hoa tới cửa tiệm xôi, cô Ba đứng cửa cười; tới nơi nhún mất một phân"""
    xb = X("Nha_CoBa")
    dat_dat(cb, xb + 0.15, 8.55, 0, "cuoi")
    k = DAN[0][0]
    dat_dat(k, xb - 2.0, 6.2, 140, "cuoi")
    tay_the(k, "cam_truoc"); hoa_cam(C.CANH["hoa"][0], k)
    p1 = (xb - 0.5, 7.55, 0)

    def anim(u, t):
        di(k, (xb - 2.0, 6.2, 0), p1, doan(u, 0, 0.8), tay_=False, rz_cuoi=156)
        nhun(k, doan(u, 0.72, 1.0))
    return dict(cam=Q(lambda: dau(k), yaw=55, pitch=4, dist=3.2, lens=26, frac=0.4, vp=0.08, vx=-0.03), anim=anim)


@goc("05c")
def _():
    """cửa cuốn sập xuống trước mặt anh chàng tới lần hai"""
    xb = X("Nha_CoBa")
    k = DAN[2][0]
    dat_dat(k, xb - 0.05, 8.0, 180, "cuoi")
    tay_the(k, "cam_truoc"); hoa_cam(C.CANH["hoa"][1], k)
    cc = W.NHA["Nha_CoBa"]["cua_cuon"]

    def anim(u, t):
        cc.scale = (1, 1, lin(0.03, 1.0, doan(u, 0.05, 0.5) ** 1.6))
        DOI.add("Nha_CoBa")
        kk = ss(doan(u, 0.5, 0.85))
        tay_the(k, "cam_truoc", 1 - 0.6 * kk)
        P[k.name]["Dau"].rotation_euler.x = R_(16 * kk)
        mat(k, "buon" if u > 0.5 else "cuoi")
    return dict(cam=Q(V(xb - 0.05, 8.2, 1.5), yaw=40, pitch=6, dist=3.0, lens=26, frac=0.42, vp=0.12, vo=-4), anim=anim)


# =====================================================================
# Câu 6: "Kẻ trộm cũng tính. Tên | trộm khét nhất giờ cao 80 phân, | trèo cửa sổ không tới."
# =====================================================================
@goc("06a")
def _():
    """đẩy nhanh vào tờ TRUY NÃ trên cột đèn"""
    a = DAN[7][0]
    dat_dat(a, -38.6, 5.9, -90)

    def anim(u, t):
        di(a, (-38.6, 5.9, 0), (-40.4, 5.9, 0), u, deu=True)
    return dict(cam=Q(V(-40.0, 4.48, 2.1), yaw=10, pitch=-3, dist=1.7, lens=30, frac=0.42, vp=0.35, vx=0.03), anim=anim)


@goc("06b")
def _():
    """tên trộm 80 phân rón rén dọc vỉa hè, máy thấp lướt theo"""
    dat_dat(tr, -44.2, 6.5, 90, "gian")

    def anim(u, t):
        di(tr, (-44.2, 6.5, 0), (-42.9, 6.55, 0), u, buoc_dai=0.16, amp=22, tay_=False, deu=True, nay=0.03)
        tay_the(tr, "hai_tay_truoc", 0.7)
    return dict(cam=Q(lambda: dau(tr), yaw=-15, pitch=-2, dist=1.6, lens=26, frac=0.42, vp=0.1, vx=0.05), anim=anim)


@goc("06c")
def _():
    """kiễng chân giơ tay mà cửa sổ vẫn quá đầu"""
    x0 = X("Nha_B") + 3.05
    dat_dat(tr, x0, 8.2, 180, "het")
    z0 = tr.location.z

    def anim(u, t):
        tay_the(tr, "voi", 0.8 + 0.2 * math.sin(t * 10))
        tr.location.z = z0 + 0.035 * abs(math.sin(t * 6))
    return dict(cam=Q(V(x0, 8.35, 1.05), yaw=-20, pitch=-4, dist=2.1, lens=24, frac=0.45, vp=0.12, vz=0.04), anim=anim)


# =====================================================================
# Câu 7: "Nên ở đây, quý ít thì gọi điện. | Quý nhiều mới tới nhà."
# =====================================================================
@goc("07a")
def _():
    """hai hàng xóm cách nhau cái hàng rào vẫn gọi điện cho nhau"""
    a = DAN[1][0]; b = DAN[3][0]
    dat_dat(a, 38.4, 8.1, 75, "cuoi"); dat_dat(b, 40.2, 8.15, -80, "cuoi")
    tay_the(a, "nghe_dt"); tay_the(b, "nghe_dt")
    cam_vat(C.CANH["dt_hx1"], a); cam_vat(C.CANH["dt_hx2"], b)

    def anim(u, t):
        noi(a if u < 0.5 else b, t)
    return dict(cam=Q(V(39.3, 8.1, 1.55), yaw=-35, pitch=3, dist=3.6, lens=24, frac=0.42, vp=0.1, vx=0.05), anim=anim)


@goc("07b")
def _():
    """anh ôm hoa bước vào cửa nhà F, vạch đỏ tụt"""
    xf = X("Nha_F")
    k = DAN[4][0]
    dat_dat(k, xf + 0.6, 7.3, 200, "cuoi")
    tay_the(k, "cam_truoc"); hoa_cam(C.CANH["hoa"][2], k)
    h = cao(k)

    def anim(u, t):
        vao_cua(k, "Nha_F", u, (xf + 0.6, 7.3, 0), h, di_=(0, 0.55), cua_=(0.05, 0.4), lun_=(0.55, 0.95), rz_cuoi=180, tay_=False, y_=8.3)
    return dict(cam=Q(V(xf + 0.2, 8.6, 1.7), yaw=-38, pitch=4, dist=2.6, lens=26, frac=0.4, vp=0.15, vx=0.04), anim=anim,
                chap_nhan=(("Dan4", "Nha_F_OCuaToi"), ("Dan4", "Nha_F_Tret"), ("BoHoa_2", "Nha_F_OCuaToi"), ("BoHoa_2", "Nha_F_Tret")),
                co_dinh=("Dan4",))


# =====================================================================
# Câu 8: "Tôi là Kay, 12 tuổi, | cao nhất lớp 6A, vì chưa tới nhà ai."
# =====================================================================
@goc("08a")
def _():
    """Kay đi ra cổng về phía máy, vừa đi vừa nói"""
    dat_dat(kay, 12.0, 7.7, 0, "cuoi_nhe")

    def anim(u, t):
        di(kay, (12.0, 7.7, 0), (12.05, 6.3, 0), u, deu=True)
        noi(kay, t)
    return dict(cam=Q(lambda: dau(kay), yaw=6, pitch=-6, dist=2.0, lens=24, frac=0.36, vp=0.1, vx=0.04), anim=anim)


@goc("08b")
def _():
    """khung H: lớp 6A xếp hàng đo chiều cao, Kay cao nhất"""
    z0 = C.LOP["z0"] + 0.06
    dat(kay, (9.5, -32.45, z0), -90, "cuoi_nhe")
    for i, (y, k) in enumerate(((-31.55, 0), (-30.75, 1), (-34.35, 2), (-35.15, 3), (-35.95, 4))):
        dat(TRE[k][0], (9.35 - 0.12 * (i % 2), y, z0), -90 + (10 if y > -32 else -10), ST[k])
    return dict(cam=P2((5.6, -34.2, z0 + 1.75), (5.75, -32.5, z0 + 1.65), (9.6, -33.2, z0 + 1.45), (9.6, -32.6, z0 + 1.45),
                       lens=20, frac=0.45))


# =====================================================================
# Câu 9: "Nhà tôi một tầng, nằm sát vách nhà thị trưởng như cái chuồng gà. | Tụi bạn gọi tôi là Kay Một Tầng."
# =====================================================================
@goc("09a")
def _():
    """từ mái nhà Kay (gà, chuồng gà, biển 1 TẦNG) cẩu lên dọc vách tháp 299 tầng"""
    dat_dat(kay, 12.1, 7.75, 0, "ngo")
    return dict(cam=P2((14.5, 5.5, 5.2), (15.5, 3.0, 20.0), (12.5, 12.0, 3.9), (4.0, 12.0, 32.0), lens=20, frac=0.5))


@goc("09b")
def _():
    """cận cuốn vở "KAY 1 TẦNG", kéo ra lộ hai bạn chỉ trỏ cười"""
    z0 = C.LOP["z0"]
    vo = C.CANH["vo"]; hien(vo, True)
    vo.location = (5.4, -33.55, z0 + 0.728); vo.rotation_euler = (0, 0, R_(-90))
    a = TRE[1][0]; b = TRE[3][0]
    dat(a, (6.85, -34.3, z0 + 0.06), -105, "cuoi_lon")
    dat(b, (6.9, -32.9, z0 + 0.06), -75, "cuoi_lon")
    za, zb_ = a.location.z, b.location.z

    def anim(u, t):
        tay_the(a, "chi", 0.85)
        a.location.z = za + 0.012 * abs(math.sin(t * 14))
        b.location.z = zb_ + 0.012 * abs(math.sin(t * 13 + 1))
    return dict(cam=Q(V(5.4, -33.55, z0 + 0.74), yaw=-95, pitch=30, dist=1.1, lens=26, frac=0.45, vp=-0.35), anim=anim)


# =====================================================================
# Câu 10: "Thằng Tin nhà 120 tầng, | ngày nào cũng hỏi: nhà mày mấy tầng rồi? | Tôi bảo: đang sửa."
# =====================================================================
@goc("10a")
def _():
    """khung D: Tin trước nhà 120 tầng, chỉ lên nóc"""
    dat(tin, (-53.6, 6.3, 0.15), 18, "tu_dac")
    tay(tin, "P", -150, 0, 10, cang=-10)
    P["Tin"]["Dau"].rotation_euler = (R_(8), 0, R_(-10))

    def anim(u, t):
        noi(tin, t, seq=("tu_dac", "noi_a", "tu_dac", "noi_o"))
    # khung mặt: máy thấp ngửa nhìn mặt Tin (mặt ở 40–46% khung, trên dải phụ đề), lượn + đẩy, thấy nhà phía trên
    return dict(cam=Q(lambda: dau(tin), yaw=8, pitch=-22, dist=2.1, lens=22, frac=0.42, vp=0.1, vo=8), anim=anim)


RZ_KAY_LOP = huong(8.95, -33.4, 9.3, -34.6)
RZ_TIN_LOP = huong(9.3, -34.6, 8.95, -33.4)


@goc("10b")
def _():
    """qua vai Kay: Tin giơ điện thoại 120 TẦNG hỏi "nhà mày mấy tầng rồi?" """
    z0 = C.LOP["z0"] + 0.06
    dat(kay, (8.95, -33.4, z0), RZ_KAY_LOP, "thuong")
    dat(tin, (9.3, -34.6, z0), RZ_TIN_LOP, "tu_dac")
    tay_the(tin, "cam_truoc"); cam_vat(C.CANH["dt_tin"], tin)

    def anim(u, t):
        noi(tin, t, seq=("noi_a", "tu_dac", "noi_o", "noi_a", "tu_dac"))
    return dict(cam=Q(lambda: dau(tin), yaw=RZ_TIN_LOP + 14, pitch=6, dist=2.1, lens=30, frac=0.4, vp=0.12, vx=0.04), anim=anim)


@goc("10c")
def _():
    """cận Kay gãi đầu cười gượng: "đang sửa" """
    z0 = C.LOP["z0"] + 0.06
    dat(kay, (8.95, -33.4, z0), RZ_KAY_LOP, "cuoi_nguong")
    tay(kay, "P", -150, 0, 30, cang=-60)

    def anim(u, t):
        noi(kay, t, seq=("cuoi_nguong", "noi_a", "cuoi_nguong", "noi_o"))
    return dict(cam=Q(lambda: dau(kay), yaw=RZ_KAY_LOP + 18, pitch=4, dist=1.0, lens=35, frac=0.4, vp=0.15, vo=5), anim=anim)


# =====================================================================
# Câu 11: "Mẹ tôi bán trà dạo, xách | ấm vào đủ 99 nhà, | thấp đi 99 phân."
# =====================================================================
@goc("11a")
def _():
    """mẹ ôm ấm lon ton về phía máy, sau lưng là hai tháp cao"""
    dat_dat(me, 27.4, 6.5, 0, "cuoi"); me_xach_am(-15)

    def anim(u, t):
        di(me, (27.4, 6.5, 0), (27.45, 5.6, 0), u, buoc_dai=0.12, amp=34, tay_=False, deu=True)
    return dict(cam=Q(lambda: dau(me), yaw=-8, pitch=-8, dist=1.4, lens=24, frac=0.45, vp=0.12, vx=0.05), anim=anim)


@goc("11b")
def _():
    """hồi trước (mẹ còn cao 1 mét): ôm ấm bước vào cửa nhà B, vạch tụt theo đầu mẹ"""
    xb = X("Nha_B")
    dat_dat(me, xb - 0.3, 7.6, 180, "cuoi"); me_xach_am(-10)
    F0 = 1.9
    me_co(F0)
    h = cao(me)

    def anim(u, t):
        di(me, (xb - 0.3, 7.6, 0), (xb - 0.08, 8.72, 0), doan(u, 0, 0.5), buoc_dai=0.24, amp=28, tay_=False, rz_cuoi=185)
        cua("Nha_B", 80 * ss(doan(u, 0.25, 0.6)))
        k = ss(doan(u, 0.55, 0.9))
        f = F0 - 0.08 * k
        me_co(f)
        vach("Nha_B", 0.26 + h * f / F0 + 0.04 * (1 - ss(doan(u, 0.4, 0.6))))
    return dict(cam=Q(V(xb, 8.6, 1.2), yaw=-40, pitch=5, dist=2.4, lens=26, frac=0.42, vp=0.15, vx=0.04), anim=anim,
                chap_nhan=(("Me", "Nha_B_OCuaToi"), ("Me", "Nha_B_Tret"), ("AmTraMe", "Nha_B_OCuaToi"), ("AmTraMe", "Nha_B_Tret")),
                co_dinh=("Me",))


@goc("11c")
def _():
    """mẹ đứng cạnh thước cửa, teo dần từ 1m53 xuống 54 phân, vạch đỏ bám đỉnh đầu"""
    xe_ = X("Nha_E")
    dat(me, (xe_ - 0.2, 8.62, 0.26), 0, "cuoi"); me_xach_am(-20)
    h0 = cao(me)
    F0 = 153 / 54

    def anim(u, t):
        k = doan(u, 0.05, 0.9)
        f = F0 + (1 - F0) * ss(k)
        me_co(f)
        vach("Nha_E", 0.26 + h0 * f + 0.012)
    return dict(cam=Q(V(xe_ + 0.1, 8.6, 1.75), s1=V(xe_ + 0.1, 8.6, 1.0), yaw=-10, pitch=4, dist=2.9, lens=24, frac=0.42,
                      vp=0.12, vx=0.03), anim=anim)


# =====================================================================
# Câu 12: "Giờ mẹ đứng chưa tới hông tôi. | Nhà nào cũng có một tầng của mẹ. | Còn nhà mẹ, 12 năm chưa ai tới."
# =====================================================================
@goc("12a")
def _():
    """Kay đứng cạnh mẹ: mẹ chưa tới hông"""
    dat(kay, (12.45, 6.25, 0.15), -25, "cuoi_nhe")
    dat(me, (11.8, 5.75, 0.15), 15, "cuoi")
    P["Kay"]["Dau"].rotation_euler.x += R_(14)
    tay(kay, "T", -20, 0, -10, cang=-30)
    return dict(cam=Q(V(12.15, 6.0, 0.75), yaw=12, pitch=2, dist=2.7, lens=24, frac=0.45, vp=0.12, vz=0.04))


@goc("12b")
def _():
    """drone vút lên giữa rừng tháp"""
    return dict(cam=P2((22, -3, 25), (17, -10, 95), (-2, 12, 45), (-2, 12, 150), lens=18, frac=0.5))


@goc("12c")
def _():
    """đẩy chậm qua hàng rào vào cửa nhà Kay đóng im"""
    gk = [o for o in bpy.data.objects if o.name.startswith("Kay_Ga")]

    def anim(u, t):
        for i, o in enumerate(gk):
            o.rotation_euler.z = R_(70 + 25 * math.sin(t * 3 + i))
    return dict(cam=Q(V(11.95, 9.0, 1.5), yaw=14, pitch=4, dist=6.2, lens=26, frac=0.45, vp=0.13, vx=0.035), anim=anim)


# =====================================================================
# Câu 13: "Ai cũng quý mẹ. | Nhưng toàn quý qua điện thoại."
# =====================================================================
# @goc("13a")  bỏ: gộp vào góc kế bên cho nhịp cắt trung vị 1,4 s
def _():
    """bà hàng xóm đứng bậc cửa vẫy tay cười với mẹ"""
    a = DAN[5][0]
    dat_dat(a, X("Nha_D") + 0.3, 8.05, 10, "cuoi")

    def anim(u, t):
        tay_the(a, "vay", 0.75 + 0.25 * math.sin(t * 10))
        noi(a, t, seq=("cuoi", "noi_a", "cuoi", "noi_o"))
    return dict(cam=Q(lambda: dau(a), yaw=-5, pitch=-6, dist=2.0, lens=28, frac=0.4, vp=0.22, vx=0.06), anim=anim)


@goc("13b")
def _():
    """mẹ trong phòng khách nghe điện thoại, cười"""
    dat(me, nk(0.35, 0.05), 10, "cuoi")
    tay_the(me, "nghe_dt"); cam_vat(C.CANH["dt_me"], me)

    def anim(u, t):
        noi(me, t, seq=("cuoi", "noi_a", "cuoi_nhe", "noi_o"))
    return dict(cam=P2(nk(1.9, -2.6, 1.25), nk(1.45, -1.85, 1.05), lambda: dau(me), lens=24, frac=0.42), anim=anim)


# =====================================================================
# Câu 14: "Nhìn mẹ, tôi sợ. | Tôi không dám tới nhà ai, | cũng không dám mời ai."
# =====================================================================
RZ_KAY_NHIN_ME = huong(0.9, 1.3, 0.35, 0.05)


# @goc("14a")  bỏ: gộp vào góc kế bên cho nhịp cắt trung vị 1,4 s
def _():
    """cận mặt Kay sợ, nhìn mẹ"""
    dat(me, nk(0.35, 0.05), 160, "cuoi")
    dat(kay, nk(0.9, 1.3), RZ_KAY_NHIN_ME, "so")
    P["Kay"]["Dau"].rotation_euler.x += R_(14)
    return dict(cam=Q(lambda: dau(kay), yaw=RZ_KAY_NHIN_ME + 12, pitch=4, dist=0.95, lens=35, frac=0.4, vp=0.28, vo=6))


@goc("14b")
def _():
    """tay Kay vươn tới cửa nhà Tin rồi rụt lại, lùi nửa bước"""
    xt = X("Nha_Tin")
    dat_dat(kay, xt - 0.15, 8.15, 180, "lo")
    y0 = kay.location.y

    def anim(u, t):
        k = ss(doan(u, 0.0, 0.45)) * (1 - ss(doan(u, 0.6, 0.9)))
        tay_the(kay, "chi", 0.85 * k)
        mat(kay, "lo" if u < 0.6 else "so")
        kay.location.y = y0 - 0.12 * ss(doan(u, 0.62, 0.95))
    return dict(cam=Q(V(xt - 0.1, 8.55, 1.3), yaw=78, pitch=4, dist=1.7, lens=30, frac=0.42, vp=0.15, vx=-0.04), anim=anim)


@goc("14c")
def _():
    """Kay một mình trước cổng, máy giật lùi vút lên: nhà một tầng lọt thỏm cạnh tháp"""
    dat_dat(kay, 12.0, 7.75, 0, "buon")
    P["Kay"]["Dau"].rotation_euler.x += R_(10)
    A_, C_, D_ = Vector((12.25, 5.9, 1.55)), Vector((17.0, -7.0, 10.0)), Vector((5.0, 12.0, 16.0))

    def theo(e):                                          # khung mặt: điểm nhìn bám đầu Kay lâu hơn (e^2,2) rồi mới ngẩng lên tháp
        return A_.lerp(C_, e), dau(kay).lerp(D_, e ** 2.2)
    return dict(cam=dict(theo=theo, lens=24, lens1=18, frac=0.42, ham=False, rung=1.0))


# =====================================================================
# Câu 15: "Sáng nào mẹ cũng pha sẵn một ấm trà, | phòng khi có khách. | Chưa ai uống bao giờ."
# =====================================================================
@goc("15a")
def _():
    """khung F: mẹ ôm ấm trà nóng bốc hơi, Kay nhìn"""
    NK["am_ban"].hide_render = True
    dat(me, nk(0.35, 0.05), -45, "cuoi"); me_xach_am(-25)
    dat(kay, nk(0.9, 1.3), 0, "thuong")

    def anim(u, t):
        hoi_bay(lambda: me.matrix_world @ Vector((0.0, -0.75, 0.5)), t)
    return dict(cam=P2(nk(1.9, -2.6, 1.25), nk(1.5, -1.95, 1.12), nk(-0.2, 0.6, 0.8), nk(0.0, 0.4, 0.75), lens=22, lens1=24,
                       frac=0.45), anim=anim)


# @goc("15b")  bỏ: gộp vào góc kế bên cho nhịp cắt trung vị 1,4 s
def _():
    """cận ấm trà + 12 chén úp, lượn thấp"""
    def anim(u, t):
        hoi_bay(lambda: nk(-0.8, 0.24, 0.72), t, cao_=0.4, to=1.2)
    return dict(cam=Q(nk(-0.5, 0.3, 0.6), yaw=-25, pitch=16, dist=0.9, lens=28, frac=0.45, vp=0.12, vo=10), anim=anim)


@goc("15c")
def _():
    """ấm trà mới pha bốc hơi, chén úp ở tiền cảnh, cửa đóng im phía sau"""
    def anim(u, t):
        hoi_bay(lambda: nk(-0.8, 0.24, 0.72), t, cao_=0.4, to=1.2)
    return dict(cam=Q(nk(-0.1, 0.3, 0.55), yaw=172, pitch=12, dist=1.4, lens=24, frac=0.45, vp=-0.15, vx=0.03), anim=anim)


# =====================================================================
# Câu 16: "Hôm ông thị trưởng mở tiệc, mẹ rót trà cho cả thị trấn, | còn tôi đứng ngoài cổng. | Nên nhà ông thiếu đúng một người."
# =====================================================================
@goc("16a")
def _():
    """tiệc trong sảnh tháp: mẹ ôm ấm len giữa khách, thị trưởng dang tay"""
    TT["tret"].hide_render = True; coll_hien("T2_N3", True)
    r = TT["root"]; zs = 0.2
    dat(me, tg(r, 2.3, -0.2, zs), 150, "cuoi"); me_xach_am(-10)
    g = [(DAN[0][0], 3.0, -1.7, -20), (DAN[3][0], -1.2, 0.6, 160), (DAN[6][0], -2.0, -2.0, 110),
         (DAN[8][0], 3.3, 1.2, -120), (DAN[9][0], -2.4, -3.3, 30)]          # chừa đường nhìn tới mẹ
    for (rr, x_, y_, rz_) in g:
        dat(rr, tg(r, x_, y_, zs), rz_, "cuoi")
    dat(tt, tg(r, 0.3, 2.7, zs), 0, "cuoi_guong"); tay_the(tt, "gio_hai_tay", 0.45)

    def anim(u, t):
        di(me, tg(r, 2.3, -0.2, zs), tg(r, 1.75, -0.75, zs), u, buoc_dai=0.12, amp=30, tay_=False, deu=True, mat_dat=False)
        noi(tt, t)
    return dict(cam=Q(tg(r, 0.7, 0.0, 1.0), yaw=-22, pitch=9, dist=6.2, lens=22, frac=0.45, vp=0.1, vo=4), anim=anim)


@goc("16b")
def _():
    """Kay đứng ngoài hàng rào vàng nhìn vào, máy từ trong rào nhìn ra"""
    dat_dat(kay, -2.95, 6.45, 180, "buon")
    tay_the(kay, "hai_tay_truoc", 0.6)
    return dict(cam=Q(lambda: dau(kay), yaw=172, pitch=3, dist=2.0, lens=30, frac=0.4, vp=0.15, vx=0.04))


@goc("16c")
def _():
    """lượn quanh biển nóc 299 TẦNG trên ngọn tháp"""
    return dict(cam=Q(V(0, 9.2, zm(299) + 1.6), yaw=-28, pitch=14, dist=24, lens=22, frac=0.45, vo=9, vp=0.12))


# =====================================================================
# Câu 17: "Thứ Bảy, ông thắng cử, | mời lớp 6A lên sân thượng chờ xem pháo hoa. | Mẹ được thuê lên rót trà."
# =====================================================================
@goc("17a")
def _():
    """thị trưởng giơ hai tay mừng thắng cử dưới băng rôn"""
    dat(tt, mg(0.0, 2.6), 0, "cuoi_lon")

    def anim(u, t):
        tay_the(tt, "gio_hai_tay", ss(doan(u, 0.0, 0.35)))
    return dict(cam=Q(lambda: dau(tt), yaw=10, pitch=-10, dist=2.4, lens=24, frac=0.36, vp=0.2, vz=0.06), anim=anim)


def san_thuong_vui():
    dat(tt, mg(0.0, 2.6), 0, "cuoi_lon"); tay_the(tt, "gio_hai_tay", 0.6)
    dat(me, mg(0.95, -3.25), -70, "cuoi"); me_xach_am(-20)
    for k, (x_, y_, rz_) in enumerate(CHO_ST):
        dat(TRE[k][0], mg(x_, y_), rz_, ST[k])
    dat(tin, mg(0.6, -1.4), 15, "cuoi")


@goc("17b")
def _():
    """khung I: lượn quanh sân thượng, các bạn vỗ tay"""
    san_thuong_vui()
    vt = [TRE[1][0], TRE[3][0], TRE[6][0]]

    def anim(u, t):
        for i, r_ in enumerate(vt):
            tay_the(r_, "vo_tay", 0.7 + 0.3 * math.sin(t * 12 + i))
    return dict(cam=Q(mg(0.3, 0.3, 1.0), yaw=33, pitch=16, dist=14.6, lens=24, frac=0.45, vo=-7, vp=0.1), anim=anim)


@goc("17c")
def _():
    """mẹ chúc ấm rót trà bên bàn trà thấp"""
    san_thuong_vui()

    def anim(u, t):
        am_rot(-20, 38 * ss(doan(u, 0.1, 0.5)))
    return dict(cam=Q(lambda: dau(me), yaw=-25, pitch=30, dist=1.4, lens=28, frac=0.42, vp=0.15, vo=6), anim=anim)


# =====================================================================
# Câu 18: "Đoàng. Bốn giờ chiều, | kho pháo hoa ở tầng 150 bén lửa."
# =====================================================================
@goc("18a")
def _():
    """đồng hồ quảng trường chỉ 4 giờ, máy rung vì tiếng nổ"""
    W.dat_dong_ho(4, 0)
    a = DAN[2][0]
    dat(a, (-4.2, -13.6, QT), -150, "kinh_ngac")
    P[a.name]["Dau"].rotation_euler.x -= R_(20)
    return dict(cam=Q(V(-6, -11.8, 4.9), yaw=-12, pitch=-6, dist=3.0, lens=28, frac=0.42, vp=0.4, vx=0.04, rung=3.5))


@goc("18b")
def _():
    """khung J: thùng pháo hoa bén lửa trong kho tầng 150"""
    thap_rong(True); coll_hien("T2_N11", True)
    z0 = C.CANH["kho"]["z0"]
    g_ = Vector((-3.94, 12.0, z0 + 0.62))
    C.CANH["lua_nho"].hien(True); C.CANH["khoi_nho"].hien(True)
    ld = C.CANH["lua_den"]; ld.location = g_ + Vector((0, -0.3, 0.3))

    def anim(u, t):
        C.CANH["lua_nho"].bung(0.37 + t, g_, rr=0.35 + 0.35 * ss(u), toc=1.2)
        C.CANH["khoi_nho"].cot(0.37 + t, g_ + Vector((0, 0, 0.4)), 1.0 + 0.8 * u, rong=0.35, toc=1.2, r0=0.12, r1=0.32 + 0.2 * u,
                               lech=Vector((-0.3, 0.2, 0)))
        ld.data.energy = 140 * (0.8 + 0.4 * abs(math.sin(t * 17)))
    return dict(cam=P2((-2.3, 10.0, z0 + 1.35), (-2.85, 10.8, z0 + 1.28), (-5.0, 14.4, z0 + 0.85), (-4.6, 13.6, z0 + 0.8),
                       lens=18, frac=0.5, rung=2.5), anim=anim, bo_qua=("Khoi", "Lua"))


# =====================================================================
# Câu 19: "Thang máy kẹt. Lửa chặn | cầu thang ở giữa. | Ông thị trưởng, 30 đứa trẻ | và mẹ tôi kẹt trên sân thượng."
# =====================================================================
@goc("19a")
def _():
    """khung G: hai bảng KẸT đỏ trên cửa thang máy, bác bảo vệ ôm đầu"""
    TT["tret"].hide_render = True; coll_hien("T2_N3", True)
    r = TT["root"]
    a = DAN[7][0]
    dat(a, tg(r, 0.0, 5.0, 0.2), 25, "hoang")

    def anim(u, t):
        tay_the(a, "om_dau", ss(doan(u, 0.1, 0.5)))
    return dict(cam=P2(tg(r, 1.9, 2.4, 1.5), tg(r, 1.45, 3.15, 1.45), tg(r, -0.6, 6.4, 1.25), tg(r, -0.7, 6.4, 1.4), lens=20,
                       frac=0.45, rung=1.6), anim=anim)


def cau_thang_chay():
    thap_rong(True); coll_hien("T2_N13", True)
    ct = C.CANH["cau_thang"]
    zb = ct["z0"] + W.FH
    C.dat_so_cau_thang(279)
    xv = ct["X0"] + 0.06 + ct["wv"] / 2
    return ct, zb, xv


@goc("19b")
def _():
    """lửa chặn giữa cầu thang"""
    ct, zb, xv = cau_thang_chay()
    g_ = Vector((xv + 0.2, ct["Y0"] + 3.6, zb + 0.3))
    C.CANH["lua_nho"].hien(True); C.CANH["khoi_nho"].hien(True)
    ct["lua"].data.energy = 300

    def anim(u, t):
        C.CANH["lua_nho"].bung(0.5 + t, g_, rr=0.6, toc=1.3)
        C.CANH["khoi_nho"].cot(0.5 + t, g_ + Vector((0, 0, 0.3)), 2.4, rong=0.45, toc=1.0, r0=0.18, r1=0.5, lech=Vector((0.15, 0.4, 0)))
    return dict(cam=P2((ct["X1"] - 0.35, ct["Y0"] + 0.45, zb + 1.25), (ct["X1"] - 0.5, ct["Y0"] + 1.0, zb + 1.2),
                       (xv - 0.3, ct["Y0"] + 3.2, zb + 1.0), lens=17, frac=0.5, rung=1.8), anim=anim)


@goc("19c")
def _():
    """sân thượng hoảng loạn: thị trưởng ôm đầu, các bạn chạy tán loạn"""
    dat(tt, mg(0.0, 2.2), 10, "hoang"); tay_the(tt, "om_dau", 0.9)
    cho = [(-3.9, -1.75, 20), (-2.2, -1.85, -10), (2.3, -1.8, 15), (3.8, -1.75, -20), (-0.9, -4.0, 40), (1.9, -4.3, -30),
           (-5.2, 1.0, 30), (5.0, 0.9, -35)]
    mats_ = ["so", "hoang", "so", "het", "hoang", "so", "het", "hoang"]
    for k, (x_, y_, rz_) in enumerate(cho):
        dat(TRE[k][0], mg(x_, y_), rz_, mats_[k])
    dat(tin, mg(0.6, -1.4), 0, "so")
    run = [(TRE[0][0], mg(-3.9, -1.75), mg(-4.6, -3.4)), (TRE[3][0], mg(3.8, -1.75), mg(4.4, -3.6)),
           (TRE[6][0], mg(-5.2, 1.0), mg(-5.8, -0.8))]
    for k in (1, 4, 7):
        tay_the(TRE[k][0], "om_dau", 0.8)

    def anim(u, t):
        for r_, a, b in run:
            chay(r_, a, b, u, deu=True, mat_dat=False)
    return dict(cam=Q(mg(0.0, -1.0, 1.2), yaw=-35, pitch=16, dist=9, lens=22, frac=0.45, vo=7, vp=0.12, rung=1.6), anim=anim)


@goc("19d")
def _():
    """mẹ ôm ấm trà, run run"""
    dat(me, mg(0.95, -3.25), -30, "so"); me_xach_am(-20)
    x0 = me.location.x

    def anim(u, t):
        me.location.x = x0 + 0.004 * math.sin(t * 40)
    return dict(cam=Q(lambda: dau(me), yaw=-15, pitch=12, dist=1.1, lens=30, frac=0.42, vp=0.2, vo=-6), anim=anim)


# =====================================================================
# Câu 20: "Xe cứu hỏa tới, | thang chỉ với tới tầng 30."
# =====================================================================
# @goc("20a")  bỏ: gộp vào góc kế bên cho nhịp cắt trung vị 1,4 s
def _():
    """xe cứu hoả lao vào phố, phanh trước tháp"""
    coll_hien("T2_XeCH", True)
    thang_gap(5)
    root = C.CANH["xe"]["root"]
    root.location = (-11.0, -1.6, 0.0)

    def anim(u, t):
        root.location = (lin(-11.0, -2.6, 1 - (1 - u) ** 2), -1.6, 0.0)
    return dict(cam=Q(V(1.0, -1.6, 1.6), yaw=-62, pitch=3, dist=5.5, lens=22, frac=0.45, vp=0.2, vo=6), anim=anim)


@goc("20b")
def _():
    """thang vươn lên vùn vụt rồi khựng ở tầng 30, biển TỐI ĐA 30 TẦNG"""
    coll_hien("T2_XeCH", True)
    C.CANH["xe"]["root"].location = (-2.6, -1.6, 0.0)

    def anim(u, t):
        C.dat_thang(lin(45, 85, 1 - (1 - doan(u, 0, 0.8)) ** 2), 83)
    return dict(cam=P2(lambda: dau_xe() + Vector((-1.8, -3.2, -1.2)), lambda: dau_xe() + Vector((-1.6, -2.9, -1.1)),
                       lambda: dau_xe() + Vector((0.3, 2.0, 5.0)), lens=20, frac=0.5), anim=anim)


# =====================================================================
# Câu 21: "Cả thị trấn đứng dưới ngửa cổ. | Mẹ gọi cho tôi: 15 phút nữa khói lên tới đây. | Trà mẹ pha sẵn rồi, con về nhà uống đi."
# =====================================================================
def quang_truong_nhin(n=8, kay_=True):
    coll_hien("T2_XeCH", True)
    C.CANH["xe"]["root"].location = (-2.6, -1.6, 0.0); C.dat_thang(85, 83)
    W.dat_dong_ho(4, 2)
    if kay_:
        dat(kay, (1.2, -13.2, QT), -160, "so")
        P["Kay"]["Dau"].rotation_euler.x -= R_(15)
    for k, (x_, y_, rz_) in enumerate(DAN_QT[:n]):
        dat(DAN[k][0], (x_, y_, QT), rz_, "so" if k % 2 else "kinh_ngac")
        P[DAN[k][0].name]["Dau"].rotation_euler.x -= R_(18)


@goc("21a")
def _():
    """khung N: cả phố ngửa cổ nhìn khói bung ở tầng 150"""
    mat_troi_khoi(0.55)
    quang_truong_nhin(8)

    def anim(u, t):
        mat_troi_khoi(0.55 + 0.1 * u, t)
    return dict(cam=P2((1.6, -15.3, 0.9), (1.9, -14.7, 1.0), (-1.43, -6.61, 10.45), (-1.6, -6.2, 11.5), lens=16, frac=0.5),
                anim=anim, bo_qua=("Khoi", "Lua"))


@goc("21b")
def _():
    """mẹ đứng sát lan can sân thượng gọi cho Kay"""
    dat(me, mg(1.5, -5.4), 0, "lo")
    tay_the(me, "nghe_dt"); cam_vat(C.CANH["dt_me"], me)
    dat(TRE[4][0], mg(-0.9, -4.0), 40, "so"); dat(TRE[5][0], mg(2.6, -3.9), -30, "hoang")
    dat(tt, mg(0.0, 2.2), 10, "hoang"); tay_the(tt, "om_dau", 0.9)

    def anim(u, t):
        noi(me, t, seq=("noi_a", "lo", "noi_o", "noi_a", "lo"))
    return dict(cam=Q(lambda: dau(me), yaw=12, pitch=8, dist=1.1, lens=28, frac=0.42, vp=0.1, vx=0.04), anim=anim)


@goc("21c")
def _():
    """Kay áp điện thoại giữa quảng trường, mặt nghẹn lại"""
    mat_troi_khoi(0.7)
    quang_truong_nhin(4)
    tay_the(kay, "nghe_dt"); cam_vat(C.CANH["dt_kay"], kay)
    P["Kay"]["Dau"].rotation_euler.x += R_(15)

    def anim(u, t):
        mat(kay, "so" if u < 0.3 else "xuc_dong")
        mat_troi_khoi(0.7, t)
    return dict(cam=Q(lambda: dau(kay), yaw=-140, pitch=6, dist=1.15, lens=30, frac=0.4, vp=0.12, vo=-5), anim=anim,
                bo_qua=("Khoi", "Lua"))
