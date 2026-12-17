# -*- coding: utf-8 -*-
"""Tập 2 bản sửa 17/12 (anh: "Phần thua kênh mẫu thì làm lại cho giống đi").
Đo 102 góc bản đã đăng: người to (cao >= nửa khung) 23% thời lượng, không người 32%. Kênh mẫu (đếm 3 video): người to 23–53%
(giữa 43%), cảnh trơn không người 4–14%. File này ghi đè các góc cần sửa (GOC[id]), góc cũ vẫn nằm trong goc_tap2_a/b:
  - gan(): giữ nguyên hướng máy, kéo máy lại gần chủ thể (k < 1), đổi tiêu cự, thêm trượt ngang theo người
  - các góc viết lại: người to ở tiền cảnh, phía sau là nhà/tháp (kiểu kênh mẫu), máy lướt theo người đi
Chạy: quay_tap2.py nạp file này sau goc_tap2_a/b."""
from goc_tap2_b import *
from goc_tap2_b import _dcd, _goc_lerp

GOC_CU = dict(GOC)


def gan(gid, k=1.0, lens=None, frac=None, ngang=0.0, dz=0.0):
    """kéo máy lại gần chủ thể: p' = s + (p - s) * k; lens/frac mới; ngang = trượt ngang (phần khoảng cách mỗi giây, dương
    = sang phải khung); dz = hạ/nâng máy (m)"""
    cu = GOC_CU[gid]

    def moi():
        g = cu()
        sp = dict(g["cam"])
        theo0 = sp["theo"]

        def theo(e):
            p, s = theo0(e)
            p, s = Vector(p), Vector(s)
            p = s + (p - s) * k + Vector((0, 0, dz))
            if ngang:
                f = s - p
                f.z = 0
                if f.length > 1e-6:
                    f.normalize()
                    p = p + Vector((f.y, -f.x, 0)) * (ngang * (s - p).length * e * DUR[0])
            return p, s
        sp["theo"] = theo
        if lens:
            l0 = sp["lens"]
            sp["lens"] = lens
            if sp.get("lens1") is not None:
                sp["lens1"] = sp["lens1"] * lens / l0
        if frac is not None:
            sp["frac"] = frac
        g["cam"] = sp
        return g
    moi.__doc__ = (cu.__doc__ or "") + f" [sửa 17/12: máy gần x{k}]"
    GOC[gid] = moi


def yaw_sau(a, b):
    """yaw để máy đứng bên kia a so với b: b nằm ngay sau lưng a trong khung"""
    d = Vector(a) - Vector(b)
    return math.degrees(math.atan2(d.x, -d.y))


# =====================================================================
# Góc kéo lại gần (giữ hướng máy đã duyệt)
# =====================================================================
gan("02b", k=0.82)
gan("05b", k=0.72, ngang=0.05)
gan("06b", k=0.7, ngang=0.04)
gan("06c", k=0.7)
gan("08b", k=0.76, lens=24)
gan("11a", k=0.6, lens=28)
gan("11b", k=0.75, ngang=0.04)
gan("12a", k=0.8)
gan("21b", k=0.8)
gan("26a", k=0.68, ngang=0.04)
gan("27b", k=0.65, ngang=0.05)
gan("28a", k=0.8)
gan("32a", k=0.42, lens=26)
gan("34a", k=0.75)
gan("34b", k=0.75)
gan("36a", k=0.5, lens=28)
gan("03a", k=1.3)                                         # lùi máy: đầu khách ngó thước nằm trọn trong khung
gan("36c", k=0.7, lens=28)


# =====================================================================
# Góc viết lại
# =====================================================================
@goc("01a")
def _():
    """khách đi dọc vỉa hè về phía máy, rẽ vào cửa nhà C; máy thấp lùi trước mặt, sau lưng khách là phố tháp (thay drone)"""
    k = DAN[0][0]; b = DAN[3][0]
    dat_dat(k, XC + 2.7, 7.25, -90)
    dat_dat(b, XC + 5.5, -5.6, -90)

    def anim(u, t):
        di(k, (XC + 2.7, 7.25, 0), (XC + 0.7, 7.55, 0), u, deu=True)
        di(b, (XC + 5.5, -5.6, 0), (XC + 3.0, -5.6, 0), u, deu=True)
    return dict(cam=Q(lambda: dau(k), yaw=-72, pitch=-7, dist=2.0, lens=26, frac=0.36, vp=0.06, vo=6), anim=anim)


@goc("07a")
def _():
    """hai hàng xóm cách nhau cái hàng rào vẫn gọi điện cho nhau: qua vai người này thấy người kia"""
    a = DAN[1][0]; b = DAN[3][0]
    dat_dat(a, 38.4, 8.1, 75, "cuoi"); dat_dat(b, 40.2, 8.15, -80, "cuoi")
    tay_the(a, "nghe_dt"); tay_the(b, "nghe_dt")
    cam_vat(C.CANH["dt_hx1"], a); cam_vat(C.CANH["dt_hx2"], b)

    def anim(u, t):
        noi(a if u < 0.5 else b, t)
    return dict(cam=P2((37.15, 7.3, 1.62), (37.45, 7.45, 1.6), (39.9, 8.2, 1.45), lens=30, frac=0.42), anim=anim)


@goc("09a")
def _():
    """Kay đứng trước nhà một tầng, máy thấp sát Kay ngửa lên: nhà Kay lọt thỏm, vách tháp 299 tầng sát bên"""
    dat_dat(kay, 12.5, 6.35, 27, "ngo")

    def anim(u, t):
        if u > 0.5: mat(kay, "buon")
    return dict(cam=P2((13.25, 4.85, 1.0), (13.0, 5.2, 1.45), (11.8, 9.2, 2.5), (11.2, 9.6, 2.9), lens=20, frac=0.42), anim=anim)


@goc("12b")
def _():
    """mẹ lon ton giữa rừng tháp, máy sát đất lùi trước mặt mẹ, ngửa lên (thay drone)"""
    dat_dat(me, 27.4, 6.0, 90, "cuoi"); me_xach_am(-15)

    def anim(u, t):
        di(me, (27.4, 6.0, 0), (28.6, 6.0, 0), u, buoc_dai=0.12, amp=34, tay_=False, deu=True)
    return dict(cam=Q(lambda: dau(me), yaw=62, pitch=-20, dist=0.9, lens=20, frac=0.48, vp=0.04, vo=8), anim=anim)


@goc("13b")
def _():
    """mẹ trong phòng khách nghe điện thoại, cười (cận)"""
    dat(me, nk(0.35, 0.05), 10, "cuoi")
    tay_the(me, "nghe_dt"); cam_vat(C.CANH["dt_me"], me)

    def anim(u, t):
        noi(me, t, seq=("cuoi", "noi_a", "cuoi_nhe", "noi_o"))
    return dict(cam=Q(lambda: dau(me), yaw=14, pitch=4, dist=0.95, lens=28, frac=0.42, vp=0.1, vx=0.05), anim=anim)


@goc("16a")
def _():
    """tiệc trong sảnh tháp: máy thấp trước mặt mẹ ôm ấm len giữa khách, sau lưng thị trưởng dang tay"""
    TT["tret"].hide_render = True; coll_hien("T2_N3", True)
    r = TT["root"]; zs = 0.2
    dat(me, tg(r, 2.0, 0.4, zs), 160, "cuoi"); me_xach_am(-10)
    g = [(DAN[0][0], 3.75, -0.85, -40), (DAN[3][0], -1.2, 0.6, 160), (DAN[6][0], -2.0, -2.0, 110),
         (DAN[8][0], 3.3, 1.2, -120), (DAN[9][0], -2.4, -3.3, 30)]
    for (rr, x_, y_, rz_) in g:
        dat(rr, tg(r, x_, y_, zs), rz_, "cuoi")
    dat(tt, tg(r, 0.3, 2.7, zs), 0, "cuoi_guong"); tay_the(tt, "gio_hai_tay", 0.45)
    yw = yaw_sau(tg(r, 2.2, -0.0, zs), tg(r, 0.3, 2.7, zs))

    def anim(u, t):
        di(me, tg(r, 2.0, 0.4, zs), tg(r, 2.4, -0.4, zs), u, buoc_dai=0.12, amp=30, tay_=False, deu=True, mat_dat=False)
        noi(tt, t)
    return dict(cam=Q(lambda: dau(me), yaw=yw, pitch=-4, dist=0.95, lens=26, frac=0.42, vp=0.05, vx=0.05), anim=anim)


@goc("17b")
def _():
    """khung I: sân thượng, cận một bạn vỗ tay, thị trưởng dang tay phía sau"""
    san_thuong_vui()
    vt = [TRE[1][0], TRE[3][0], TRE[6][0], TRE[0][0]]
    yw = yaw_sau(mg(-2.2, -1.85), mg(0.0, 2.6)) - 10

    def anim(u, t):
        for i, r_ in enumerate(vt):
            tay_the(r_, "vo_tay", 0.7 + 0.3 * math.sin(t * 12 + i))
    return dict(cam=Q(lambda: dau(TRE[1][0]), yaw=yw, pitch=6, dist=1.5, lens=26, frac=0.4, vo=-6, vp=0.08), anim=anim)


@goc("19c")
def _():
    """sân thượng hoảng loạn: một bạn chạy về phía máy, sau lưng thị trưởng ôm đầu"""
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
    yw = yaw_sau(mg(4.1, -2.7), mg(0.0, 2.2)) + 16                 # lệch để bạn chạy không che thị trưởng

    def anim(u, t):
        for r_, a, b in run:
            chay(r_, a, b, u, deu=True, mat_dat=False)
    return dict(cam=Q(lambda: dau(TRE[3][0]), yaw=yw, pitch=4, dist=1.7, lens=26, frac=0.4, vp=0.05, vo=6, rung=1.6),
                anim=anim)


@goc("25b")
def _():
    """trên sân thượng: máy lùi trước mặt mẹ ôm ấm dẫn đầu, các bạn chạy theo sau lưng mẹ"""
    dat(me, mg(1.6, -4.6), 90, "quyet_tam"); me_xach_am(-15)
    doan_ = [(TRE[0][0], 2.6, -4.35), (TRE[2][0], 3.45, -4.8), (tin, 4.35, -5.25), (TRE[4][0], 5.2, -4.8)]
    mats_ = ["so", "hoang", "so", "hoang"]
    for i, (r_, x_, y_) in enumerate(doan_):
        dat(r_, mg(x_, y_), 90, mats_[i])
    dat(tt, mg(0.0, 2.2), 20, "hoang"); tay_the(tt, "om_dau", 0.8)
    yw = yaw_sau(mg(1.6, -4.6), mg(3.4, -4.7)) + 22

    def anim(u, t):
        di(me, mg(1.6, -4.6), mg(-0.4, -4.6), u, buoc_dai=0.14, amp=34, tay_=False, deu=True, mat_dat=False)
        for r_, x_, y_ in doan_:
            chay(r_, mg(x_, y_), mg(x_ - 2.2, y_), u, deu=True, mat_dat=False)
    return dict(cam=Q(lambda: dau(me), yaw=yw, pitch=2, dist=0.95, lens=26, frac=0.42, vp=0.04), anim=anim)


@goc("28b")
def _():
    """hàng người nối dài tới cửa nhà Kay: máy thấp đứng ngay đầu hàng, người gần to, hàng lùi xa về cửa (thay drone)"""
    kay_canh_cua("cuoi")
    ds = [tr, cb] + [DAN[k][0] for k in range(10)]
    for r_ in ds:
        dat_dat(r_, XK, 6.0, 180, "cuoi")
    mat_troi_khoi(0.82)

    def anim(u, t):
        hang_doi(u, ds, buoc=0.4)
        bia_truoc(kay, lat=180)
        mat_troi_khoi(0.82, t)
    return dict(cam=P2((XK + 1.35, 3.0, 1.35), (XK + 1.05, 3.5, 1.4), (XK - 0.1, 7.9, 1.7), lens=24, frac=0.42), anim=anim,
                bo_qua=("Bia", "Khoi", "Lua"))


@goc("29b")
def _():
    """BỤP: máy thấp trước Kay giơ bìa cạnh cửa, ngửa qua đầu Kay thấy nhà trồi lên tầng hai"""
    kay_canh_cua("ngac_nhien")
    cua("Nha_Kay", 85)
    dat_dat(cb, XK - 0.1, 8.0, 180, "ngac_nhien")
    d = DAN[2][0]; dat_dat(d, XK + 0.1, 7.1, 180, "ngac_nhien")

    def anim(u, t):
        moc_tang("Nha_Kay", 1, doan(u, 0.02, 0.5))
        bia_truoc(kay, lat=180)
    return dict(cam=P2((9.95, 6.6, 1.25), (10.0, 6.8, 1.2), (10.85, 8.95, 1.95), (10.85, 8.95, 2.2), lens=20, frac=0.4, rung=2.5),
                anim=anim, bo_qua=("Bia",))


@goc("33a")
def _():
    """mái vọt lên rồi khựng đúng tầng 268, nảy nhẹ: máy bay theo sát Kay"""
    nha_kay(262)
    NK["nap_mai"].rotation_euler.y = R_(-115)
    dat(kay, mk(-1.2, -0.4), -60, "ngac_nhien")

    def anim(u, t):
        e = doan(u, 0.0, 0.55)
        n_ = 268 - 6 * (1 - e) ** 3 + 0.3 * math.sin(math.pi * doan(u, 0.55, 0.9))
        nha_kay(n_, so=268 if e >= 0.85 else None)
        kay.location = mk(-1.2, -0.4)
        lun(kay, doan(u, 0.5, 0.8))
    return dict(cam=Q(lambda: mk(-1.0, -0.2, 1.25), yaw=-40, pitch=6, dist=2.3, lens=24, frac=0.42, vp=0.08, vx=0.05, rung=1.6),
                anim=anim, bo_qua=BQ_MAI)


@goc("35a")
def _():
    """ba mươi hai người đứng kín mái: máy lượn sát hàng đầu (thay drone)"""
    mai_dong_nguoi()
    return dict(cam=Q(lambda: mk(-0.3, -2.8, 1.25), yaw=12, pitch=10, dist=1.9, lens=22, frac=0.42, vo=9, vp=0.08),
                bo_qua=BQ_MAI)


@goc("42b")
def _():
    """câu cuối: Kay quay lại cười ngay cửa nhà Tin, máy thấp lùi chậm và hạ dần, nhà Tin vút lên sau lưng Kay"""
    DEN_CUA_TIN.hide_render = False
    dat_dat(kay, XT - 0.05, 8.72, 180, "cuoi")
    dat_dat(tin, XT - 0.85, 8.55, -30, "cuoi_lon")
    moc_tang("Nha_Tin", 120, 1.0)
    cua("Nha_Tin", 80)

    def anim(u, t):
        _dcd.energy = 130
        kay.rotation_euler.z = _goc_lerp(R_(180), R_(0), ss(doan(u, 0.0, 0.35)))
        if u > 0.3: mat(kay, "cuoi_lon")
    return dict(cam=P2((XT + 0.35, 7.55, 0.95), (XT + 0.8, 6.4, 0.45), lambda: dau(kay) + Vector((0, 0, 0.3)),
                       lens=22, lens1=18, frac=0.4),
                anim=anim, bo_qua=("OCuaToi", "Tret", "LaCua"))


@goc("02a")
def _():
    """mẹ (54 phân) lon ton ôm ấm trà giữa người qua lại, máy sát đất lùi trước mặt mẹ"""
    dat_dat(me, 2.6, 5.7, 90, "cuoi"); me_xach_am(-10)
    a = DAN[4][0]; b = DAN[5][0]
    dat_dat(a, 6.6, 6.45, -90); dat_dat(b, 1.0, 6.4, 90)

    def anim(u, t):
        di(me, (2.6, 5.7, 0), (3.9, 5.7, 0), u, buoc_dai=0.12, amp=34, tay_=False, deu=True)
        di(a, (6.6, 6.45, 0), (4.6, 6.45, 0), u, deu=True)
        di(b, (1.0, 6.4, 0), (2.8, 6.4, 0), u, deu=True)
    return dict(cam=Q(lambda: dau(me), yaw=68, pitch=-6, dist=0.85, lens=28, frac=0.42, vp=0.04, vx=0.04), anim=anim)


@goc("15a")
def _():
    """khung F: mẹ ôm ấm trà nóng bốc hơi (cận), Kay đứng sau nhìn"""
    NK["am_ban"].hide_render = True
    dat(me, nk(0.35, 0.05), -45, "cuoi"); me_xach_am(-25)
    dat(kay, nk(0.9, 1.3), 0, "thuong")

    def anim(u, t):
        hoi_bay(lambda: me.matrix_world @ Vector((0.0, -0.75, 0.5)), t)
    return dict(cam=Q(lambda: dau(me), yaw=-25, pitch=6, dist=0.95, lens=28, frac=0.45, vp=0.1, vx=0.05), anim=anim)


@goc("29d")
def _():
    """cô Ba bước vào cửa, máy theo sát sau vai rồi mới ngửa lên: nhà lên ba tầng"""
    nha_kay(2)
    cua("Nha_Kay", 85)
    dat_dat(cb, XK, 7.5, 180, "cuoi")

    def anim(u, t):
        di_k(cb, (XK, 7.5, 0), (XK, 9.8, 0), doan(u, 0.0, 0.6))
        moc_tang("Nha_Kay", 2, doan(u, 0.5, 0.95))
    D_ = Vector((11.9, 9.0, 7.6))

    def theo(e):                                          # bám sau vai cô Ba tới bậc cửa thì dừng, rồi ngửa lên
        h = dau(cb)
        p = Vector((XK - 0.55, min(h.y - 1.4, 7.6), 1.6 + 0.5 * ss(doan(e, 0.5, 1.0))))
        return p, h.lerp(D_, ss(doan(e, 0.45, 1.0)))
    return dict(cam=dict(theo=theo, lens=24, lens1=None, frac=0.42, ham=False, rung=1.0), anim=anim)


@goc("22a")
def _():
    """qua vai Kay: căn nhà một tầng bên kia phố (máy sát vai hơn cho đầu Kay vào khung)"""
    dat_dat(kay, KQ[0], KQ[1], RZ_KQ, "buon")
    a = DAN[6][0]
    dat_dat(a, 8.0, 4.4, -90)

    def anim(u, t):
        di(a, (8.0, 4.4, 0), (9.4, 4.4, 0), u, deu=True)
    return dict(cam=P2((11.25, -2.8, 1.68), (11.2, -2.3, 1.66), (11.9, 9.0, 2.2), (11.9, 9.0, 2.05), lens=36, frac=0.42), anim=anim)
