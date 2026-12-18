# -*- coding: utf-8 -*-
"""
Nhân vật DỰNG TẠM cho vòng khung mẫu (chưa phải đợt 2): Cầy + ông Sáu, theo HoSoNhanVat.md mục 3B.
Kiểu avatar Roblox: thân khối bo tròn, đầu trụ tròn, tóc là khối có hình (từng lọn), mặt có lông mày biểu cảm,
áo có nếp + viền. Mặt vẽ bằng numpy (mắt oval đen có điểm sáng, lông mày tách rời phía trên, miệng nhỏ).
Dùng: import từ script khung mẫu sau khi đã import dung_set_cau40 as S.
"""
import bpy, math, os, random, re
import numpy as np
from mathutils import Vector, Matrix
import dung_set_cau40 as S

MB, M, N, L = S.MB, S.M, S.N, S.L
math_node, mixc, ramp, bump, comb, noise_tex = S.math_node, S.mixc, S.ramp, S.bump, S.comb, S.noise_tex
rotx, roty, rotz = S.rotx, S.roty, S.rotz

# ---------------------------------------------------------------------
# Vẽ mặt (SDF + khử răng cưa)
# ---------------------------------------------------------------------
FS = 512
_yy, _xx = (np.mgrid[0:FS, 0:FS].astype(np.float32) + 0.5) / FS   # _yy = v (0 đáy → 1 đỉnh)

def _cover(img, d, col, soft=1.2):
    a = np.clip(0.5 - d * FS / soft, 0.0, 1.0)
    for k in range(3):
        img[..., k] = img[..., k] * (1 - a) + col[k] * a
    img[..., 3] = np.maximum(img[..., 3], a)

def _ell(cx, cy, a, b):
    return (np.sqrt(((_xx - cx) / a) ** 2 + ((_yy - cy) / b) ** 2) - 1.0) * min(a, b)

def _poly(pts, r0, r1=None):
    """khoảng cách tới đường gấp khúc, bán kính đổi dần r0→r1 (nét bút)"""
    r1 = r0 if r1 is None else r1
    d = np.full(_xx.shape, 9.0, np.float32)
    n = len(pts) - 1
    for i in range(n):
        (ax, ay), (bx, by) = pts[i], pts[i + 1]
        vx, vy = bx - ax, by - ay
        L2 = vx * vx + vy * vy + 1e-9
        t = np.clip(((_xx - ax) * vx + (_yy - ay) * vy) / L2, 0, 1)
        dist = np.hypot(_xx - (ax + t * vx), _yy - (ay + t * vy))
        rr = r0 + (r1 - r0) * ((i + t) / n)
        d = np.minimum(d, dist - rr)
    return d

def _brow(cx, cy, length, tilt, arch, thick, side):
    """lông mày: cung cong nhẹ; tilt>0 = đầu trong (gần sống mũi) nâng lên"""
    pts = []
    for k in range(9):
        t = k / 8.0                      # 0 = đầu trong, 1 = đuôi ngoài
        x = cx - side * (length / 2) + side * length * t
        y = cy + tilt * (0.5 - t) + arch * (1 - (2 * t - 1) ** 2)
        pts.append((x, y))
    return _poly(pts, thick, thick * 0.62)

def _cover_k(img, d, col, soft=1.2, k=1.0):
    """như _cover nhưng phủ mờ (má hồng)"""
    a = np.clip(0.5 - d * FS / soft, 0.0, 1.0) * k
    for c in range(3):
        img[..., c] = img[..., c] * (1 - a) + col[c] * a
    img[..., 3] = np.maximum(img[..., 3], a)

def _arc(cx, cy, w, h, n=12):
    """cung: h>0 cong lên (∩), h<0 võng xuống (∪)"""
    return [(cx - w + 2 * w * k / n, cy + h * math.sin(math.pi * k / n)) for k in range(n + 1)]

def _rrect(cx, cy, hx, hy, r):
    qx = np.abs(_xx - cx) - hx + r; qy = np.abs(_yy - cy) - hy + r
    return np.hypot(np.maximum(qx, 0), np.maximum(qy, 0)) + np.minimum(np.maximum(qx, qy), 0) - r

def _tham_so_bc(ek, eye_w, eye_h, blush):
    """tham số mắt, lông mày theo biểu cảm (tách khỏi make_face để chuyển dần giữa hai biểu cảm)"""
    lid, lid_slope, eyes = None, -0.35, "open"
    tears = sweat = hatch = False
    ps, pdx, pdy, bk, basym = 0.42, 0.0, 0.0, 1.0, {}         # con ngươi (tỉ lệ, lệch), độ đậm lông mày, lông mày lệch
    gloom = sweat2 = suoi = dong_le = gian_mark = False
    if ek == "thuong":
        btilt, barch, by = 0.0, 0.012, 0.645
    elif ek == "lo":           # lo/sợ: đầu trong lông mày nâng lên, mắt to hơn
        btilt, barch, by = 0.045, 0.004, 0.66
        eye_h *= 1.08; eye_w *= 1.04
    elif ek == "nghiem":       # nghiêm: đầu trong hạ xuống (chữ V), mí trên cắt ngang mắt
        btilt, barch, by = -0.05, 0.006, 0.635
        lid = 0.34
    elif ek == "ngac_nhien":
        btilt, barch, by = 0.0, 0.03, 0.70
        eye_h *= 1.12
    elif ek in ("noi_a", "noi_o"):   # đang nói: lông mày hơi nâng
        btilt, barch, by = 0.01, 0.016, 0.655
    elif ek == "nham":         # nhắm mắt (mệt, sốt)
        btilt, barch, by = 0.03, 0.006, 0.64
        eyes = "closed"
    elif ek == "buon":         # buồn: đầu trong lông mày nâng, mí trên rủ về phía đuôi mắt
        btilt, barch, by = 0.05, 0.004, 0.655
        lid, lid_slope = 0.45, 0.35
    elif ek == "khoc":
        btilt, barch, by = 0.06, 0.0, 0.66
        lid, lid_slope, tears = 0.3, 0.35, True
    elif ek == "cuoi_nhe":
        btilt, barch, by = 0.0, 0.016, 0.655
    elif ek == "cuoi":         # cười tươi: mắt cong ^ ^
        btilt, barch, by = 0.0, 0.024, 0.675
        eyes = "happy"
    elif ek == "cuoi_nguong":  # cười ngượng: mắt cong, má đỏ gạch chéo, giọt mồ hôi
        btilt, barch, by = 0.04, 0.006, 0.655
        eyes, hatch, sweat = "happy", True, True
        blush = max(blush, 0.6)
    elif ek == "cuoi_guong":   # cười gượng: nhe răng, lông mày nhíu lo, mồ hôi
        btilt, barch, by = 0.05, 0.004, 0.66
        sweat = True
    elif ek == "do_gay":       # mặt đỏ gay: lông mày chữ V, mí cắt, miệng mím run
        btilt, barch, by = -0.045, 0.004, 0.64
        lid, sweat = 0.4, True
    elif ek == "hoang":          # hoảng: mắt trắng to, con ngươi nhỏ, lông mày vọt cao
        btilt, barch, by = 0.02, 0.03, 0.725
        eyes, ps, bk, sweat = "trang", 0.3, 1.3, True
        eye_w *= 1.3; eye_h *= 1.22
    elif ek == "so":             # sợ: mắt trắng, con ngươi bé tí, đầu trong lông mày dựng, vạch u ám, mồ hôi hai bên
        btilt, barch, by = 0.075, 0.0, 0.70
        eyes, ps, bk = "trang", 0.24, 1.3
        gloom = sweat = sweat2 = True
        eye_w *= 1.2; eye_h *= 1.15
    elif ek == "het":            # la hét: mắt nhắm tịt > <, lông mày dựng
        btilt, barch, by = 0.06, 0.0, 0.69
        eyes, bk, sweat = "nheo", 1.35, True
    elif ek == "nghi":           # nghi ngờ: mắt lim dim liếc ngang, một bên lông mày nhướng
        btilt, barch, by = -0.02, 0.008, 0.645
        eyes, lid, lid_slope, ps, pdx, bk = "lim", 0.12, -0.15, 0.5, 0.35, 1.3
        basym = {1: (0.05, 0.045)}
    elif ek == "tu_dac":         # tự đắc: mắt lim dim, lông mày nhướng cả hai
        btilt, barch, by = -0.01, 0.024, 0.675
        eyes, lid, lid_slope, ps, bk = "lim", 0.05, 0.0, 0.5, 1.3
    elif ek == "gian":           # giận: lông mày chữ V đậm, mắt trắng mí cắt chéo
        btilt, barch, by = -0.085, 0.0, 0.63
        eyes, ps, lid, lid_slope, bk, gian_mark = "trang", 0.42, 0.5, -0.6, 1.45, True
    elif ek == "cuoi_lon":       # cười lớn: mắt ^ ^ đậm, lông mày cao
        btilt, barch, by = 0.0, 0.03, 0.69
        eyes, bk = "happy", 1.25
    elif ek == "kinh_ngac":      # thán phục: mắt đen to lấp lánh, lông mày cao
        btilt, barch, by = 0.01, 0.03, 0.715
        eyes, bk = "sao", 1.2
        eye_w *= 1.18; eye_h *= 1.15
    elif ek == "khoc_lon":       # khóc to: mắt nhắm cong, hai dòng nước mắt
        btilt, barch, by = 0.08, 0.0, 0.67
        eyes, suoi, bk = "nheo_khoc", True, 1.3
    elif ek == "quyet_tam":      # quyết tâm: lông mày hạ chữ V, mí phẳng
        btilt, barch, by = -0.055, 0.004, 0.64
        lid, lid_slope, bk = 0.5, -0.3, 1.35
    elif ek == "xuc_dong":       # xúc động: mắt to long lanh, nước mắt đọng, lông mày đầu trong nâng
        btilt, barch, by = 0.055, 0.004, 0.67
        eyes, dong_le, bk = "sao", True, 1.2
        eye_w *= 1.1; eye_h *= 1.1
    elif ek == "ngo":            # ngơ ngác: mắt trắng tròn, con ngươi chấm, mày thẳng cao
        btilt, barch, by = 0.0, 0.006, 0.71
        eyes, ps, bk = "trang", 0.2, 1.25
        eye_w *= 1.15; eye_h *= 1.1
    elif ek == "chan":           # chán / thản nhiên: mí sụp nửa mắt, liếc ngang
        btilt, barch, by = 0.0, 0.004, 0.635
        eyes, lid, lid_slope, ps, pdx, bk = "lim", 0.0, 0.0, 0.5, -0.4, 1.25
    elif ek == "nguong_lon":     # ngượng chín mặt: mắt > <, má đỏ gạch, mồ hôi
        btilt, barch, by = 0.05, 0.004, 0.67
        eyes, hatch, sweat, bk = "nheo", True, True, 1.2
        blush = max(blush, 0.8)
    else:
        btilt, barch, by = 0.0, 0.01, 0.645
    return dict(btilt=btilt, barch=barch, by=by, eye_w=eye_w, eye_h=eye_h, lid=lid, lid_slope=lid_slope, eyes=eyes,
                tears=tears, sweat=sweat, hatch=hatch, blush=blush, ps=ps, pdx=pdx, pdy=pdy, bk=bk, basym=basym,
                gloom=gloom, sweat2=sweat2, suoi=suoi, dong_le=dong_le, gian_mark=gian_mark)


BUOC_CHUYEN = 4      # số bước chuyển giữa hai biểu cảm (ảnh ~1, ~2, ~3); 6 khung ở 24 khung/giây
_LIEN = ("btilt", "barch", "by", "eye_w", "eye_h", "lid_slope", "blush", "ps", "pdx", "pdy", "bk")


def _tron_bc(P, Q, t):
    """trộn hai bộ tham số: số trôi dần (lông mày, độ mở mắt, con ngươi), thứ rời (kiểu mắt, nước mắt, mồ hôi)
    đổi ở giữa; kiểu mắt khác nhau thì bước giữa khép mi (chớp che bước đổi mắt)"""
    R = dict(P if t < 0.5 else Q)
    for k in _LIEN:
        R[k] = P[k] + (Q[k] - P[k]) * t
    la, lb = (1.1 if P["lid"] is None else P["lid"]), (1.1 if Q["lid"] is None else Q["lid"])
    R["lid"] = la + (lb - la) * t
    if R["lid"] > 1.05: R["lid"] = None
    R["basym"] = {s_: tuple(P["basym"].get(s_, (0.0, 0.0))[j] * (1 - t) + Q["basym"].get(s_, (0.0, 0.0))[j] * t for j in (0, 1))
                  for s_ in set(P["basym"]) | set(Q["basym"])}
    R["chop"] = P["eyes"] != Q["eyes"] and 0.3 < t < 0.7
    return R


def make_face(name, kind="thuong", brow_col=(0.05, 0.035, 0.03), eye_col=(0.025, 0.02, 0.025),
              brow_thick=0.024, eye_w=0.047, eye_h=0.08, eye_dx=0.135, eye_y=0.47, mouth_dy=0.0, mouth_s=1.0,
              lashes=False, lip_col=None, blush=0.0, nep=0.0, chop=False):
    img = np.zeros((FS, FS, 4), np.float32)
    eye_w0, eye_h0 = eye_w, eye_h
    lid, lid_slope, eyes = None, -0.35, "open"
    tears = sweat = hatch = False
    # tên kiểu: <biểu cảm>[~<biểu cảm sau>~<bước>][@g<liếc>b<nhướng>][+<miệng>] (18/12/2026: chuyển dần, mặt sống)
    ek, mk = kind.split("+", 1) if "+" in kind else (kind, None)
    song_g, song_b = 0, 0
    if "@" in ek:
        ek, sg_ = ek.split("@", 1)
        m_ = re.match(r"g(-?\d+)b(-?\d+)", sg_)
        if m_: song_g, song_b = int(m_.group(1)), int(m_.group(2))
    chuyen = None
    if "~" in ek:
        a_, b_, k_ = ek.split("~")
        chuyen = (a_, b_, int(k_) / BUOC_CHUYEN)
        ek = a_ if chuyen[2] < 0.5 else b_
    if mk is None: mk = ek
    if "+" in kind and ek in KIEU_RO: mouth_s *= 1.2          # nói khi đang biểu cảm mạnh: miệng mở to hơn
    P_ = _tham_so_bc(ek, eye_w, eye_h, blush)
    if chuyen is not None:
        P_ = _tron_bc(_tham_so_bc(chuyen[0], eye_w, eye_h, blush), _tham_so_bc(chuyen[1], eye_w, eye_h, blush), chuyen[2])
        chop = chop or P_["chop"]
    (btilt, barch, by, eye_w, eye_h, lid, lid_slope, eyes, tears, sweat, hatch, blush, ps, pdx, pdy, bk, basym,
     gloom, sweat2, suoi, dong_le, gian_mark) = (P_[k] for k in ("btilt", "barch", "by", "eye_w", "eye_h", "lid",
     "lid_slope", "eyes", "tears", "sweat", "hatch", "blush", "ps", "pdx", "pdy", "bk", "basym", "gloom", "sweat2",
     "suoi", "dong_le", "gian_mark"))
    if song_g or song_b:            # mặt sống: liếc mắt (con ngươi), nhướng mày (mỗi nấc 0,8 cm, đầu trong nâng nhẹ)
        pdx += 0.3 * song_g
        by += 0.008 * song_b; btilt += 0.01 * song_b
    eye_w = min(eye_w, max(eye_w0, 0.152)); eye_h = min(eye_h, max(eye_h0, 0.15))   # mắt nền đã to: biểu cảm phóng ít thôi
    if eyes == "open":              # mặt thường cũng mắt trắng to viền đen, con ngươi tròn (kiểu avatar Roblox biểu cảm)
        eyes, ps = "trang", max(ps, 0.44)
    by += (eye_y - 0.47) + max(0.0, eye_h0 - 0.08) * 0.9      # mắt to hơn -> lông mày lên theo
    blen = 0.115 * max(1.0, min(1.25, eye_w0 / 0.08))
    if chop:                        # chớp mắt: giữ lông mày + miệng của biểu cảm, chỉ khép mi
        eyes, lid, tears = "closed", None, False
    if nep > 0:                     # nếp nhăn mờ (người lớn tuổi, mệt): quầng dưới mắt
        nc = (0.42, 0.22, 0.15)
        for side in (-1, 1):
            ex = 0.5 + side * eye_dx
            _cover_k(img, _poly(_arc(ex + side * 0.004, eye_y - eye_h * 1.3, eye_w * 0.75, -eye_h * 0.18), 0.003), nc, soft=2.0, k=nep * 0.8)
    for side in (-1, 1):
        ex = 0.5 + side * eye_dx
        if blush > 0:
            _cover_k(img, _ell(ex + side * 0.02, eye_y - eye_h * 1.5, 0.052, 0.03), (0.86, 0.34, 0.3), soft=22, k=blush)
        if hatch:
            yc = eye_y - eye_h * 1.5
            for j in range(3):
                x0 = ex + side * 0.02 - 0.026 + j * 0.024
                _cover(img, _poly([(x0 - 0.007, yc - 0.013), (x0 + 0.007, yc + 0.013)], 0.0042), (0.72, 0.16, 0.13))
        if eyes == "open":
            d = _ell(ex, eye_y, eye_w, eye_h)
            if lid is not None:
                # mí trên: cắt phần trên; lid_slope<0 nghiêng xuống về phía sống mũi (giận), >0 rủ về đuôi mắt (buồn)
                cut = (eye_y + eye_h * lid) - side * (_xx - ex) * lid_slope
                d = np.maximum(d, _yy - cut)
            _cover(img, d, eye_col)
            # điểm sáng
            _cover(img, _ell(ex - 0.016, eye_y + eye_h * (0.28 if lid is None else 0.05), eye_w * 0.36, eye_h * 0.24), (1, 1, 1))
            _cover(img, _ell(ex + 0.017, eye_y - eye_h * 0.38, eye_w * 0.16, eye_h * 0.1), (1, 1, 1))
            if lashes:              # nét mí trên đậm + 2 sợi mi cong ở đuôi mắt
                ytop = eye_y + eye_h * (0.98 if lid is None else lid)
                pts = [(ex + side * eye_w * t, ytop - eye_w * t * lid_slope) for t in np.linspace(-0.5, 0.9, 9)]
                if lid is None:
                    pts = [(ex + side * eye_w * t, eye_y + eye_h * math.sqrt(max(0.0, 1 - t * t)) * 1.02) for t in np.linspace(-0.55, 0.98, 9)]
                _cover(img, _poly(pts, 0.0062, 0.0075), eye_col)
                for k_, (dx, dy) in enumerate(((0.95, 0.42), (0.72, 0.78))):
                    x0, y0 = ex + side * eye_w * dx, eye_y + eye_h * dy
                    _cover(img, _poly([(x0, y0), (x0 + side * 0.022, y0 + 0.014 - 0.006 * k_)], 0.0055, 0.0022), eye_col)
        elif eyes in ("trang", "lim", "sao"):     # mắt trắng có viền + con ngươi (kiểu mặt Roblox biểu cảm)
            ew, eh = eye_w * 1.05, eye_h
            ol = 0.013 if eye_w0 > 0.085 else 0.009
            cut = None if lid is None else (eye_y + eh * lid) - side * (_xx - ex) * lid_slope
            clip = (lambda d: d) if cut is None else (lambda d: np.maximum(d, _yy - cut))
            _cover(img, clip(_ell(ex, eye_y, ew + ol, eh + ol)), eye_col)
            _cover(img, clip(_ell(ex, eye_y, ew, eh)), (0.98, 0.97, 0.95))
            if eyes == "sao": ps = max(ps, 0.62)          # thán phục / xúc động: con ngươi to, nhiều đốm sáng
            px, py = ex + pdx * ew * 0.45, eye_y + pdy * eh - (0.25 * eh if eyes == "lim" else 0.0)
            pr, prh = ps * ew, ps * eh * 0.9
            _cover(img, np.maximum(clip(_ell(px, py, pr, prh)), _ell(ex, eye_y, ew, eh)), eye_col)
            _cover(img, clip(_ell(px - pr * 0.35, py + prh * 0.38, pr * 0.32, prh * 0.26)), (1, 1, 1))
            if eyes == "sao":
                _cover(img, clip(_ell(px + pr * 0.4, py - prh * 0.42, pr * 0.16, prh * 0.12)), (1, 1, 1))
                _cover(img, clip(_ell(px + pr * 0.5, py + prh * 0.1, pr * 0.09, prh * 0.07)), (1, 1, 1))
            if lashes:              # nét mí trên đậm hơn + 2 sợi mi ở đuôi mắt
                ytop = (lambda x: eye_y + eh * math.sqrt(max(0.0, 1 - ((x - ex) / ew) ** 2)) + ol * 0.5)
                pts = [(ex + side * ew * t, ytop(ex + side * ew * t)) for t in np.linspace(-0.6, 0.98, 11)]
                if cut is None:
                    _cover(img, _poly(pts, 0.0068, 0.0085), eye_col)
                for k_, (dx, dy) in enumerate(((0.97, 0.3), (0.78, 0.7))):
                    x0, y0 = ex + side * ew * dx, eye_y + eh * dy
                    _cover(img, _poly([(x0, y0), (x0 + side * 0.026, y0 + 0.016 - 0.007 * k_)], 0.0058, 0.0022), eye_col)
            if cut is not None:      # nét mí trên đậm
                lx = np.linspace(ex - ew * 1.1, ex + ew * 1.1, 9)
                pts = [(x, (eye_y + eh * lid) - side * (x - ex) * lid_slope) for x in lx]
                _cover(img, np.maximum(_poly(pts, 0.0072), _ell(ex, eye_y, ew + 0.012, eh + 0.012)), eye_col)
        elif eyes == "nheo":        # > <  (đỉnh chĩa vào sống mũi)
            w_, h_ = eye_w * 1.15, eye_h * 0.5
            pts = [(ex + side * w_ * 0.55, eye_y + h_), (ex - side * w_ * 0.55, eye_y), (ex + side * w_ * 0.55, eye_y - h_)]
            _cover(img, _poly(pts, 0.0105), eye_col)
        elif eyes == "nheo_khoc":   # nhắm tịt khi khóc: > < dẹt, đuôi rủ xuống
            w_, h_ = eye_w * 1.2, eye_h * 0.36
            pts = [(ex + side * w_ * 0.6, eye_y + h_ * 0.6), (ex - side * w_ * 0.5, eye_y + h_ * 0.15), (ex + side * w_ * 0.6, eye_y - h_)]
            _cover(img, _poly(pts, 0.0105), eye_col)
        elif eyes == "sao_cu":      # (cũ) mắt đen to, ba đốm sáng lấp lánh
            _cover(img, _ell(ex, eye_y, eye_w, eye_h), eye_col)
            _cover(img, _ell(ex - 0.012, eye_y + eye_h * 0.3, eye_w * 0.44, eye_h * 0.3), (1, 1, 1))
            _cover(img, _ell(ex + 0.016, eye_y - eye_h * 0.36, eye_w * 0.22, eye_h * 0.14), (1, 1, 1))
            _cover(img, _ell(ex + 0.021, eye_y + eye_h * 0.12, eye_w * 0.12, eye_h * 0.08), (1, 1, 1))
        elif eyes == "closed":      # ‿ mi khép
            _cover(img, _poly(_arc(ex, eye_y - eye_h * 0.1, eye_w * 1.05, -eye_h * 0.42), 0.0085), eye_col)
            if lashes:
                for k_ in range(2):
                    x0 = ex + side * eye_w * (0.55 + 0.4 * k_); y0 = eye_y - eye_h * (0.42 - 0.25 * k_) * (1.0 if k_ else 0.9)
                    _cover(img, _poly([(x0, y0), (x0 + side * 0.012, y0 - 0.02)], 0.0045, 0.002), eye_col)
        elif eyes == "happy":       # ^ ^
            _cover(img, _poly(_arc(ex, eye_y - eye_h * 0.3, eye_w * 1.05, eye_h * 0.7), 0.0095), eye_col)
        if tears:                   # vệt nước mắt chảy xuống má + vũng nước ở mi dưới
            tc = (0.52, 0.76, 0.98)
            _cover(img, _poly(_arc(ex, eye_y - eye_h * 0.95, eye_w * 0.95, -eye_h * 0.12), 0.007), tc)
            st = [(ex + side * eye_w * 0.35, eye_y - eye_h * 0.95), (ex + side * eye_w * 0.5, eye_y - eye_h * 1.7),
                  (ex + side * eye_w * 0.42, eye_y - eye_h * 2.5)]
            _cover(img, _poly(st, 0.009, 0.014), tc)
            _cover(img, _ell(st[1][0] - 0.003, st[1][1] + 0.01, 0.003, 0.009), (1, 1, 1))
        if suoi:                    # hai dòng nước mắt chảy dài xuống cằm
            tc = (0.5, 0.75, 0.98)
            st = [(ex + side * eye_w * 0.25, eye_y - eye_h * 0.45), (ex + side * eye_w * 0.55, eye_y - eye_h * 1.6),
                  (ex + side * eye_w * 0.5, eye_y - eye_h * 2.6), (ex + side * eye_w * 0.62, 0.17)]
            _cover(img, _poly(st, 0.011, 0.019), tc)
            _cover(img, _poly([(x - side * 0.004, y) for x, y in st[:3]], 0.0025), (0.9, 0.97, 1.0))
        if dong_le:                 # nước mắt đọng ở mi dưới
            _cover(img, _poly(_arc(ex, eye_y - eye_h * 0.93, eye_w * 0.92, -eye_h * 0.12), 0.0065), (0.52, 0.76, 0.98))
        dby, dtl = basym.get(side, (0.0, 0.0))
        _cover(img, _brow(0.5 + side * (eye_dx + 0.008), by + dby, blen, btilt + dtl, barch, brow_thick * bk, side), brow_col)
    for sd in ((1,) if sweat else ()) + ((-1,) if sweat2 else ()):   # giọt mồ hôi ở thái dương
        cx, cy = 0.5 + sd * (eye_dx + 0.085), by + 0.02
        _cover(img, _poly([(cx, cy + 0.05), (cx, cy + 0.008)], 0.003, 0.021), (0.55, 0.8, 1.0))
        _cover(img, _ell(cx - 0.007, cy + 0.006, 0.005, 0.008), (1, 1, 1))
    if gian_mark:                   # dấu giận 💢 ở góc trán
        cx, cy = 0.5 + eye_dx + 0.06, by + 0.085
        for sx in (-1, 1):
            for sy in (-1, 1):
                pts = [(cx + sx * 0.007, cy + sy * 0.032), (cx + sx * 0.011, cy + sy * 0.011), (cx + sx * 0.032, cy + sy * 0.007)]
                _cover(img, _poly(pts, 0.0058), (0.86, 0.1, 0.08))
    if gloom:                       # vạch u ám trên trán (sợ xanh mặt)
        for k_, x in enumerate((0.43, 0.48, 0.53, 0.58)):
            y0 = by + 0.05 + 0.012 * (k_ % 2)
            _cover_k(img, _poly([(x, y0), (x, y0 + 0.085)], 0.0055, 0.0035), (0.32, 0.34, 0.72), k=0.85)
    mc = (0.36, 0.11, 0.09) if lip_col is None else lip_col
    dk, tg, th_ = (0.22, 0.05, 0.05), (0.62, 0.24, 0.22), (0.97, 0.95, 0.9)
    face_img_, img = img, np.zeros_like(img)          # miệng vẽ lên lớp riêng
    if mk == "thuong":
        pts = [(0.5 - 0.045 + 0.09 * k / 8, 0.305 - 0.022 * (1 - ((k / 8) * 2 - 1) ** 2)) for k in range(9)]
        _cover(img, _poly(pts, 0.0085), mc)
    elif mk == "lo":           # miệng mím lượn sóng nhỏ
        pts = [(0.5 - 0.05 + 0.1 * k / 10, 0.30 + 0.009 * math.sin(k / 10 * 2 * math.pi)) for k in range(11)]
        _cover(img, _poly(pts, 0.0075), mc)
    elif mk == "nghiem":
        _cover(img, _poly([(0.47, 0.29), (0.53, 0.29)], 0.007), mc)
    elif mk == "ngac_nhien":
        _cover(img, _ell(0.5, 0.29, 0.024, 0.032), mc)
    elif mk == "noi_a":           # miệng mở "a": hình bán nguyệt, lưỡi hồng ở đáy
        ms = mouth_s
        d_m = np.maximum(_ell(0.5, 0.3, 0.05 * ms, 0.036 * ms), _yy - (0.3 + 0.012 * ms))
        _cover(img, d_m, dk)
        _cover(img, np.maximum(_ell(0.5, 0.3 - 0.032 * ms, 0.03 * ms, 0.014 * ms), d_m), tg)
    elif mk == "noi_o":           # miệng tròn "o"
        _cover(img, _ell(0.5, 0.292, 0.026 * mouth_s, 0.03 * mouth_s), dk)
    elif mk == "nham":
        _cover(img, _poly(_arc(0.5, 0.29, 0.024, 0.006), 0.0065), mc)
    elif mk == "buon":
        _cover(img, _poly(_arc(0.5, 0.282, 0.042, 0.02), 0.008), mc)
    elif mk == "khoc":            # há miệng mếu: nửa trên hình elip
        d_m = np.maximum(_ell(0.5, 0.27, 0.046, 0.042), 0.27 - _yy)
        _cover(img, d_m, dk)
        _cover(img, np.maximum(_ell(0.5, 0.268, 0.028, 0.012), d_m), tg)
    elif mk == "cuoi_nhe":
        _cover(img, _poly(_arc(0.5, 0.31, 0.055, -0.028), 0.0085), mc)
    elif mk == "cuoi":            # miệng chữ D: nửa dưới elip, hàm răng trên, lưỡi
        d_m = np.maximum(_ell(0.5, 0.315, 0.066, 0.058), _yy - 0.315)
        _cover(img, d_m, dk)
        _cover(img, np.maximum(d_m, (0.315 - 0.016) - _yy), th_)
        _cover(img, np.maximum(_ell(0.5, 0.266, 0.036, 0.018), d_m), tg)
    elif mk == "cuoi_nguong":
        pts = [(0.5 - 0.042 + 0.084 * t, 0.302 - 0.016 * math.sin(math.pi * t) + 0.004 * math.sin(3 * math.pi * t)) for t in np.linspace(0, 1, 13)]
        _cover(img, _poly(pts, 0.0075), mc)
    elif mk == "hoang":             # há to: elip tối, hàm răng trên, lưỡi
        ms = mouth_s
        d_m = _ell(0.5, 0.262, 0.06 * ms, 0.066 * ms)
        _cover(img, d_m, dk)
        _cover(img, np.maximum(d_m, (0.262 + 0.042 * ms) - _yy), th_)
        _cover(img, np.maximum(_ell(0.5, 0.214, 0.04 * ms, 0.024 * ms), d_m), tg)
    elif mk == "het":               # la hét: miệng rộng phẳng trên, răng trên, lưỡi
        ms = mouth_s
        top = 0.31
        d_m = np.maximum(_ell(0.5, 0.272, 0.078 * ms, 0.105 * ms), _yy - top)
        _cover(img, d_m, dk)
        _cover(img, np.maximum(d_m, (top - 0.017) - _yy), th_)
        _cover(img, np.maximum(_ell(0.5, 0.205, 0.05 * ms, 0.03 * ms), d_m), tg)
    elif mk in ("nghi", "tu_dac"):  # nhếch mép một bên
        pts = [(0.455 + 0.095 * t, 0.297 + 0.004 * t + 0.022 * t ** 3) for t in np.linspace(0, 1, 12)]
        _cover(img, _poly(pts, 0.0085), mc)
    elif mk == "cuoi_lon":          # miệng chữ D rất to, răng trên, lưỡi
        d_m = np.maximum(_ell(0.5, 0.315, 0.085, 0.085), _yy - 0.315)
        _cover(img, d_m, dk)
        _cover(img, np.maximum(d_m, (0.315 - 0.018) - _yy), th_)
        _cover(img, np.maximum(_ell(0.5, 0.248, 0.048, 0.026), d_m), tg)
    elif mk in ("ngo", "chan"):     # gạch ngang
        _cover(img, _poly([(0.468, 0.292), (0.532, 0.292)], 0.0072), mc)
    elif mk == "kinh_ngac":         # chữ o vừa
        _cover(img, _ell(0.5, 0.282, 0.03, 0.038), dk)
    elif mk == "khoc_lon":          # gào khóc: nửa trên elip to, lưỡi
        d_m = np.maximum(_ell(0.5, 0.245, 0.07, 0.07), 0.245 - _yy)
        _cover(img, d_m, dk)
        _cover(img, np.maximum(_ell(0.5, 0.25, 0.04, 0.016), d_m), tg)
    elif mk == "quyet_tam":         # mím chặt, khoé trễ
        _cover(img, _poly(_arc(0.5, 0.29, 0.04, 0.011), 0.0085), mc)
    elif mk == "xuc_dong":          # cười mếu
        pts = [(0.455 + 0.09 * t, 0.305 - 0.018 * math.sin(math.pi * t) + 0.004 * math.sin(3 * math.pi * t)) for t in np.linspace(0, 1, 13)]
        _cover(img, _poly(pts, 0.0078), mc)
    elif mk == "nguong_lon":        # miệng lượn sóng to
        pts = [(0.45 + 0.1 * t, 0.297 + 0.011 * math.sin(3 * math.pi * t)) for t in np.linspace(0, 1, 15)]
        _cover(img, _poly(pts, 0.0085), mc)
    elif mk in ("cuoi_guong", "so", "gian"):   # nhe cả hàm răng (sợ/giận: to hơn, viền đậm)
        g = 1.0 if mk == "cuoi_guong" else 1.3
        d_m = _rrect(0.5, 0.288, 0.072 * g, 0.026 * g, 0.014 * g)
        _cover(img, d_m, th_)
        for x in (0.44, 0.47, 0.5, 0.53, 0.56):
            xx = 0.5 + (x - 0.5) * g
            _cover(img, np.maximum(_poly([(xx, 0.288 - 0.028 * g), (xx, 0.288 + 0.028 * g)], 0.0022 * g), d_m), (0.55, 0.5, 0.48))
        _cover(img, np.maximum(_poly([(0.5 - 0.08 * g, 0.288), (0.5 + 0.08 * g, 0.288)], 0.0022 * g), d_m), (0.55, 0.5, 0.48))
        _cover(img, np.abs(d_m) - 0.004 * g, dk)
    elif mk == "do_gay":
        pts = [(0.5 - 0.045 + 0.09 * t, 0.29 + 0.007 * math.sin(4 * math.pi * t)) for t in np.linspace(0, 1, 13)]
        _cover(img, _poly(pts, 0.007), mc)
    mimg = img; img = face_img_
    sh = int(round(mouth_dy * FS))
    if sh: mimg = np.roll(mimg, sh, axis=0)
    a_ = mimg[..., 3:4]
    img[..., :3] = img[..., :3] * (1 - a_) + mimg[..., :3]
    img[..., 3] = np.maximum(img[..., 3], mimg[..., 3])
    im = bpy.data.images.new(name, FS, FS, alpha=True)
    im.pixels.foreach_set(img.ravel())
    p = os.path.join(S.TEX, name + ".png")
    im.filepath_raw = p; im.file_format = 'PNG'; im.save(); im.pack()
    return im

KIEU_RO = {"ngo", "chan", "hoang", "so", "het", "nghi", "tu_dac", "gian", "cuoi_lon", "kinh_ngac", "khoc_lon", "quyet_tam", "xuc_dong", "nguong_lon"}

# mặt dán Roblox cổ điển, to (16/12/2026 anh chốt avatar Roblox): mắt đen bầu dục lớn, cách xa nhau, miệng to; bỏ má hồng
# mắt tròn to (mỗi mắt ~1/5 bề ngang mặt), đơn vị: eye_w theo u (1 = 0,315 m cung mặt), eye_h theo v (1 = 0,34 m)
FACE_ARGS = {"cay": dict(eye_w=0.132, eye_h=0.13, eye_dx=0.19, eye_y=0.49, brow_thick=0.03, mouth_s=1.3),
             "ongsau": dict(brow_col=(0.93, 0.92, 0.88), brow_thick=0.034, eye_w=0.118, eye_h=0.115, eye_y=0.5, eye_dx=0.182,
                            mouth_dy=-0.022, mouth_s=1.3),   # miệng ông Sáu hạ xuống khe giữa ria và râu
             "me": dict(lashes=True, lip_col=(0.5, 0.2, 0.2), brow_thick=0.024, eye_w=0.126, eye_h=0.125, eye_dx=0.188, eye_y=0.49,
                        nep=0.25, mouth_s=1.25),
             "coba": dict(lashes=True, lip_col=(0.6, 0.16, 0.14), brow_thick=0.024, eye_w=0.128, eye_h=0.127, eye_dx=0.19, eye_y=0.49,
                          mouth_s=1.25),
             "thitruong": dict(brow_thick=0.038, eye_w=0.115, eye_h=0.11, eye_y=0.5, eye_dx=0.178, mouth_dy=-0.03, mouth_s=1.3)}

def anh_chop(who, kind):
    """ảnh mặt chớp mắt (cùng biểu cảm kind, mi khép) — tạo một lần rồi dùng lại"""
    nm = f"mat_{who}_{kind}__chop"
    return bpy.data.images.get(nm) or make_face(nm, kind, chop=True, **FACE_ARGS[who])

def anh_mat(who, kind):
    """ảnh mặt theo tên kiểu (kể cả ảnh chuyển "a~b~k", mặt sống "a@g1b0", miệng "+noi_a") — vẽ một lần rồi dùng lại"""
    return bpy.data.images.get(f"mat_{who}_{kind}") or make_face(f"mat_{who}_{kind}", kind, **FACE_ARGS[who])

def set_face(parts, who, kind):
    """đổi biểu cảm/khẩu hình trên đầu đã dựng (dùng khi diễn lời thoại: thuong ↔ noi_a ↔ noi_o)"""
    im = bpy.data.images.get(f"mat_{who}_{kind}") or make_face(f"mat_{who}_{kind}", kind, **FACE_ARGS[who])
    m = parts["Dau"].data.materials[0]
    for n in m.node_tree.nodes:
        if n.type == 'TEX_IMAGE': n.image = im

# ---------------------------------------------------------------------
# Vật liệu nhân vật
# ---------------------------------------------------------------------
HEAD_R, HEAD_H, FACE_SPAN = 0.175, 0.34, 1.8
SKIN_KAY = (0.70, 0.46, 0.31)          # da nâu sáng (trước 0.80/0.56/0.40 lên hình bị nhợt)
SKIN_ONG = (0.66, 0.45, 0.32)

def m_head(name, skin, face_img):
    m, nt, b, o = S.mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    sep = N(nt, 'ShaderNodeSeparateXYZ'); L(nt, tc.outputs['Object'], sep.inputs[0])
    th = math_node(nt, 'ARCTAN2', sep.outputs[0], math_node(nt, 'MULTIPLY', sep.outputs[1], -1.0))
    u = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', th, 1.0 / FACE_SPAN), 0.5)
    v = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', sep.outputs[2], 1.0 / HEAD_H), 0.5)
    tx = N(nt, 'ShaderNodeTexImage'); tx.image = face_img; tx.extension = 'CLIP'; tx.interpolation = 'Cubic'
    L(nt, comb(nt, u, v, 0.0), tx.inputs['Vector'])
    # da: hơi ửng ở má/mũi, tối nhẹ ở cằm
    n1 = noise_tex(nt, tc.outputs['Object'], 9.0, 3, 0.5)
    skin2 = tuple(c * 0.9 for c in skin)
    skin_c = mixc(nt, ramp(nt, n1.outputs[0], [(0.3, (0, 0, 0)), (0.7, (1, 1, 1))]), skin2, skin)
    col = mixc(nt, tx.outputs['Alpha'], skin_c, tx.outputs['Color'])
    L(nt, col, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.48
    b.inputs['Subsurface Weight'].default_value = 0.12
    b.inputs['Subsurface Radius'].default_value = (0.9, 0.45, 0.3)
    b.inputs['Subsurface Scale'].default_value = 0.03
    # mắt bóng hơn da
    # mắt/lông mày/miệng KHÔNG phản chiếu đèn (đèn studio lớn làm mắt đen thành xám nhợt); điểm sáng đã vẽ trong ảnh mặt
    L(nt, math_node(nt, 'ADD', 0.48, math_node(nt, 'MULTIPLY', tx.outputs['Alpha'], 0.3)), b.inputs['Roughness'])
    L(nt, math_node(nt, 'SUBTRACT', 0.5, math_node(nt, 'MULTIPLY', tx.outputs['Alpha'], 0.45)), b.inputs['Specular IOR Level'])
    M[name] = m
    return m

def m_skin(name, skin):
    m, nt, b, o = S.mat_new(name)
    b.inputs['Base Color'].default_value = (*skin, 1)
    b.inputs['Roughness'].default_value = 0.5
    b.inputs['Subsurface Weight'].default_value = 0.1
    b.inputs['Subsurface Radius'].default_value = (0.9, 0.45, 0.3)
    b.inputs['Subsurface Scale'].default_value = 0.03
    M[name] = m
    return m

def m_cloth(name, col, fold_scale=2.2, fold_amt=0.16, rough=0.82, sheen=0.25, dir_='Z', weave=70.0):
    """vải kiểu áo avatar: mảng sáng tối mềm + vài nếp nhăn mảnh (sóng ít méo), vân dệt nhỏ"""
    m, nt, b, o = S.mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    mp = N(nt, 'ShaderNodeMapping')
    mp.inputs['Rotation'].default_value = (0.0, math.radians(28), math.radians(10)) if dir_ == 'Z' else (math.radians(8), 0.0, 0.0)
    L(nt, tc.outputs['Object'], mp.inputs['Vector'])
    wv = N(nt, 'ShaderNodeTexWave')
    wv.wave_type = 'BANDS'; wv.bands_direction = dir_; wv.wave_profile = 'SIN'
    wv.inputs['Scale'].default_value = fold_scale
    wv.inputs['Distortion'].default_value = 4.5
    wv.inputs['Detail'].default_value = 2.5
    wv.inputs['Detail Scale'].default_value = 0.8
    L(nt, mp.outputs[0], wv.inputs['Vector'])
    crease = ramp(nt, wv.outputs['Fac'], [(0.0, (0, 0, 0)), (0.16, (1, 1, 1))])
    nmask = noise_tex(nt, tc.outputs['Object'], 2.3, 2, 0.5)          # nếp chỉ hiện từng mảng (khuỷu, nách, gấu)
    mask = ramp(nt, nmask.outputs[0], [(0.5, (0, 0, 0)), (0.68, (1, 1, 1))])
    crease = math_node(nt, 'MAXIMUM', crease, math_node(nt, 'SUBTRACT', 1.0, mask))
    n2 = noise_tex(nt, tc.outputs['Object'], 1.6, 2, 0.45)
    big = ramp(nt, n2.outputs[0], [(0.32, (0.86, 0.86, 0.86)), (0.68, (1, 1, 1))])
    dark = tuple(c * (1 - fold_amt) for c in col)
    c1 = mixc(nt, crease, dark, col)
    c1 = mixc(nt, 1.0, c1, big, 'MULTIPLY')
    L(nt, c1, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Sheen Weight'].default_value = sheen
    b.inputs['Sheen Tint'].default_value = (1.0, 0.95, 0.88, 1)
    n3 = noise_tex(nt, tc.outputs['Object'], weave, 2, 0.4)
    hgt = math_node(nt, 'ADD', crease, math_node(nt, 'MULTIPLY', n3.outputs[0], 0.12))
    L(nt, bump(nt, hgt, 0.22, 0.01), b.inputs['Normal'])
    m["mau_goc"] = tuple(col)          # màu phẳng đại diện (mau_phang_tay_chan của bộ máy dùng)
    M[name] = m
    return m

def m_hair(name, col=(0.016, 0.013, 0.012), tip=(0.045, 0.034, 0.028)):
    m, nt, b, o = S.mat_new(name)
    tc = N(nt, 'ShaderNodeTexCoord')
    n1 = noise_tex(nt, tc.outputs['Object'], 6.0, 3, 0.5)
    c = mixc(nt, ramp(nt, n1.outputs[0], [(0.35, (0, 0, 0)), (0.75, (1, 1, 1))]), col, tip)
    L(nt, c, b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.36
    b.inputs['Coat Weight'].default_value = 0.25
    b.inputs['Coat Roughness'].default_value = 0.3
    n2 = noise_tex(nt, tc.outputs['Object'], 40.0, 2, 0.5)
    L(nt, bump(nt, n2.outputs[0], 0.12, 0.003), b.inputs['Normal'])
    M[name] = m
    return m

def m_plain(name, col, rough=0.6, metal=0.0, emit=None, estr=0.0):
    m, nt, b, o = S.mat_new(name)
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    M[name] = m
    return m

KHONG_AO = True   # anh chốt 17/12/2026: "a ko muốn khối bị loang màu sang nhau" -> mỗi khối một màu phẳng, không tối loang AO


def add_ao(m, strength=0.45, dist=0.12):
    """tối nhẹ chỗ khuất (dưới cổ áo, nách, nếp gấp). TẮT từ 17/12/2026 (KHONG_AO): AO làm màu khối này
    loang sang khối kia ở chỗ giáp nhau (vai-thân, ống quần-giày), anh chê."""
    if KHONG_AO:
        return
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    sock = b.inputs['Base Color']
    src = sock.links[0].from_socket if sock.links else None
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = dist
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 1.0 - strength
    L(nt, ao.outputs['AO'], mr.inputs['Value'])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.0
    if src is not None: L(nt, src, mx.inputs[6])
    else: mx.inputs[6].default_value = sock.default_value
    L(nt, mr.outputs[0], mx.inputs[7])
    L(nt, mx.outputs[2], sock)

_MATS_DONE = False
def build_char_materials():
    global _MATS_DONE
    if _MATS_DONE: return
    _MATS_DONE = True
    m_cloth("Ao_XanhReu", (0.16, 0.25, 0.085), fold_scale=2.4, fold_amt=0.22)
    m_cloth("Ao_XanhReuDam", (0.085, 0.14, 0.045), fold_scale=5.0, fold_amt=0.08)          # viền cổ/gấu/tay
    m_cloth("Quan_NauDat", (0.26, 0.15, 0.075), fold_scale=2.6, fold_amt=0.22, dir_='X')
    m_cloth("Quan_NauDatSang", (0.36, 0.23, 0.12), fold_scale=5.0, fold_amt=0.08, dir_='X')  # ống xắn
    m_cloth("Tui_Vai", (0.46, 0.36, 0.22), fold_scale=3.0, fold_amt=0.12, weave=120)
    m_cloth("Tui_VaiDam", (0.27, 0.19, 0.11), fold_scale=3.0, fold_amt=0.1, weave=120)
    m_cloth("AoDai_TrangNga", (0.72, 0.66, 0.52), fold_scale=2.0, fold_amt=0.2, sheen=0.3)
    m_cloth("AoDai_Vien", (0.60, 0.53, 0.40), fold_scale=5.0, fold_amt=0.08)
    m_cloth("Quan_Den", (0.035, 0.032, 0.03), fold_scale=2.6, fold_amt=0.25, dir_='X', sheen=0.3)
    m_cloth("Khan_Den", (0.018, 0.016, 0.015), fold_scale=11.0, fold_amt=0.6, dir_='Z', sheen=0.12, rough=0.6)
    m_hair("Toc_Den")
    m_hair("Toc_Bac", (0.46, 0.455, 0.44), (0.74, 0.73, 0.70))
    m_hair("Rau_Bac", (0.70, 0.69, 0.66), (0.9, 0.89, 0.86))
    m_skin("Da_Cay", SKIN_KAY)
    m_skin("Da_OngSau", (0.66, 0.45, 0.32))
    for nm in ("Ao_XanhReu", "Ao_XanhReuDam", "Quan_NauDat", "Quan_NauDatSang", "Tui_Vai", "Tui_VaiDam", "AoDai_TrangNga",
               "AoDai_Vien", "Quan_Den", "Khan_Den", "Toc_Den", "Toc_Bac", "Rau_Bac"):
        add_ao(M[nm])
    m_plain("De_Dep", (0.06, 0.04, 0.03), 0.6)
    m_plain("Nut_Ao", (0.22, 0.13, 0.06), 0.35)
    m_plain("Nut_Vai", (0.70, 0.63, 0.50), 0.6)
    m_plain("Giay_So", (0.80, 0.74, 0.58), 0.9)
    m_plain("Bia_So", (0.34, 0.12, 0.07), 0.7)

# ---------------------------------------------------------------------
# Hình khối dùng chung
# ---------------------------------------------------------------------
def head_mesh(g, mat, r=HEAD_R, h=HEAD_H):
    """đầu trụ bo tròn kiểu Roblox, tâm tại gốc"""
    hz = h / 2; rr = 0.07
    prof = [(0.0, -hz)]
    for k in range(5):
        a = (k / 4) * (math.pi / 2)
        prof.append((r - rr + rr * math.sin(a), -hz + rr - rr * math.cos(a)))
    for k in range(5):
        a = (k / 4) * (math.pi / 2)
        prof.append((r - rr + rr * math.cos(a), hz - rr + rr * math.sin(a)))
    prof.append((0.0, hz))
    g.lathe(prof, (0, 0, 0), mat, segs=40)

def hair_cap(g, mat, front_z=0.105, back_z=-0.15, side_z=-0.03, r=HEAD_R + 0.018, top=0.232, segs=40, rings=9):
    """mũ tóc phủ đầu: viền dưới cao ở trán, thấp dần ra sau gáy"""
    bm = g.bm
    idx = g.mi(mat)
    dome_c = 0.09
    grid = []
    for i in range(rings + 1):
        t = i / rings
        row = []
        for j in range(segs):
            th = 2 * math.pi * j / segs - math.pi          # 0 = phía trước (-Y)
            a = abs(th) / math.pi                           # 0 trước → 1 sau
            zb = front_z + (side_z - front_z) * min(1, a * 2.2) if a < 0.45 else side_z + (back_z - side_z) * min(1, (a - 0.45) / 0.4)
            z = zb + (top - zb) * t
            if z > dome_c:
                q = (z - dome_c) / (top - dome_c)
                rad = r * math.sqrt(max(0.0, 1 - q * q))
            else:
                rad = r
            row.append(bm.verts.new((rad * math.sin(th), -rad * math.cos(th), z)))
        grid.append(row)
    for i in range(rings):
        for j in range(segs):
            j2 = (j + 1) % segs
            f = bm.faces.new((grid[i][j], grid[i][j2], grid[i + 1][j2], grid[i + 1][j]))
            f.material_index = idx; f.smooth = True
            for loop, uv in zip(f.loops, ((j / segs, i / rings), ((j + 1) / segs, i / rings), ((j + 1) / segs, (i + 1) / rings), (j / segs, (i + 1) / rings))):
                loop[g.uv].uv = uv
    # mép dưới: lật vào trong một chút cho dày
    inner = []
    for j in range(segs):
        v = grid[0][j].co
        inner.append(bm.verts.new((v.x * 0.9, v.y * 0.9, v.z + 0.01)))
    for j in range(segs):
        j2 = (j + 1) % segs
        f = bm.faces.new((inner[j], inner[j2], grid[0][j2], grid[0][j])); f.material_index = idx; f.smooth = True

def lock(g, mat, pts, r0, r1=0.004, segs=8):
    n = len(pts)
    radii = [r0 + (r1 - r0) * (k / (n - 1)) ** 1.3 for k in range(n)]
    g.tube(pts, radii, mat, segs=segs, cap=True, v0=0.0)

def rbox(g, c, s, mat, R=None):
    g.box(c, s, mat, R, jitter_uv=True)

def finish(g, root, pivot, coll, bevel=0.022, seg=3, parent=None, subsurf=0):
    ob = g.done(coll, bevel=bevel if bevel else 0.0)
    if bevel:
        ob.modifiers["Bevel"].segments = seg
    if subsurf:
        ss = ob.modifiers.new("Subsurf", 'SUBSURF'); ss.levels = subsurf; ss.render_levels = subsurf
    ob.parent = parent or root
    ob.location = pivot
    return ob

def storm_lantern(name, coll, energy=22.0, body="SatDo"):
    """đèn bão cầm tay: gốc tại móc quai (đỉnh), thân treo bên dưới"""
    g = MB(name)
    bodym = M[body]; glass = M["KinhDen"]
    c = Vector((0, 0, -0.38))
    g.lathe([(0.0, 0.0), (0.1, 0.0), (0.108, 0.03), (0.1, 0.065), (0.06, 0.08), (0.0, 0.08)], c, bodym, segs=24)
    g.lathe([(0.04, 0.08), (0.078, 0.12), (0.088, 0.18), (0.074, 0.24), (0.04, 0.27)], c, glass, segs=24)
    g.lathe([(0.0, 0.33), (0.055, 0.31), (0.085, 0.285), (0.08, 0.27), (0.035, 0.27)], c, bodym, segs=24)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        p = Vector((math.cos(a) * 0.098, math.sin(a) * 0.098, 0))
        g.cyl(c + p + Vector((0, 0, 0.07)), c + p * 0.72 + Vector((0, 0, 0.285)), 0.0065, bodym, segs=6)
    # bấc + núm vặn
    g.cyl(c + Vector((0.1, 0, 0.05)), c + Vector((0.135, 0, 0.05)), 0.012, M["DongThau"], segs=8)
    # quai xách
    hp = [c + Vector((0.09 * math.cos(t), 0, 0.33 + 0.09 * math.sin(t))) for t in np.linspace(0, math.pi, 11)]
    g.tube(hp, 0.0065, bodym, segs=6, cap=False)
    ob = g.done(coll)
    ob.visible_shadow = False
    ld = bpy.data.lights.new(name + "_Lua", 'POINT')
    ld.energy = energy; ld.color = (1.0, 0.58, 0.26); ld.shadow_soft_size = 0.035
    lo = bpy.data.objects.new(name + "_Lua", ld); coll.objects.link(lo)
    lo.parent = ob; lo.location = c + Vector((0, 0, 0.17))
    return ob

def thick_book(name, coll, w=0.17, d=0.23, t=0.06):
    g = MB(name)
    g.box((0, 0, t / 2), (w, d, t), M["Giay_So"])
    g.box((0, 0, t + 0.004), (w + 0.012, d + 0.012, 0.008), M["Bia_So"])
    g.box((0, 0, -0.004), (w + 0.012, d + 0.012, 0.008), M["Bia_So"])
    g.box((-w / 2 - 0.004, 0, t / 2), (0.012, d + 0.012, t + 0.016), M["Bia_So"])
    ob = g.done(coll, bevel=0.003)
    return ob

# ---------------------------------------------------------------------
# CẦY — 12 tuổi, áo xanh rêu, quần nâu đất, túi vải đeo chéo hông phải, tóc đen chỏm dựng
# ---------------------------------------------------------------------
def build_cay(name="NV_Cay", face="thuong", coll=None):
    """Kay bản avatar Roblox (16/12/2026): hoodie xanh rêu, jean, giày thể thao, túi đeo chéo, tóc đen bồng"""
    import avatar_roblox as AV
    return AV.build_kay(name, face, coll or S.C_NV)

def _build_cay_cu(name="NV_Cay", face="thuong", coll=None):
    build_char_materials()
    coll = coll or S.C_NV
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = {}
    ao, aod, qn, qns = M["Ao_XanhReu"], M["Ao_XanhReuDam"], M["Quan_NauDat"], M["Quan_NauDatSang"]
    da = M["Da_Cay"]
    # --- chân (gốc ở hông) ---
    for sx, nm in ((-1, "Chan_T"), (1, "Chan_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, 0, -0.16), (0.2, 0.22, 0.32), qn)                    # đùi (gốc hông)
        chan = finish(g, root, (sx * 0.107, 0, 0.62), coll)
        parts[nm] = chan
        g = MB(f"{name}_Ong{nm}")                                         # ống chân (gốc ở gối, z = -0.3)
        rbox(g, (0, 0, -0.11), (0.196, 0.216, 0.26), qn)
        rbox(g, (0, 0, -0.2), (0.215, 0.235, 0.075), qns)                # ống quần xắn
        rbox(g, (0, -0.015, -0.275), (0.17, 0.2, 0.09), da)              # cổ chân + bàn chân
        rbox(g, (0, -0.035, -0.3), (0.185, 0.27, 0.04), M["De_Dep"])      # dép
        rbox(g, (0, -0.07, -0.265), (0.19, 0.035, 0.03), M["De_Dep"])     # quai dép
        parts["Ong" + nm] = finish(g, root, (0, 0, -0.3), coll, parent=chan)
    # --- thân (gốc ở hông) ---
    g = MB(f"{name}_Than")
    rbox(g, (0, 0, 0.29), (0.46, 0.25, 0.5), ao)
    rbox(g, (0, 0, 0.035), (0.475, 0.262, 0.07), aod)                # gấu áo (viền)
    rbox(g, (0, 0, -0.03), (0.47, 0.258, 0.08), qn)                   # cạp quần
    # cổ áo: hai vạt chéo chữ V + viền sau gáy
    for sx in (-1, 1):
        rbox(g, (sx * 0.055, -0.124, 0.5), (0.13, 0.025, 0.045), aod, rotz(0) @ roty(sx * math.radians(-32)))
    rbox(g, (0, 0.0, 0.548), (0.2, 0.2, 0.03), aod)
    rbox(g, (0, -0.127, 0.41), (0.035, 0.012, 0.2), aod)              # nẹp khuy
    for k in range(3):
        g.lathe([(0.0, 0.0), (0.016, 0.0), (0.016, 0.006), (0.0, 0.008)], (0, -0.133, 0.44 - k * 0.075), M["Nut_Ao"], segs=12, R=rotx(math.radians(90)))
    # túi ngực trái
    rbox(g, (-0.12, -0.127, 0.36), (0.1, 0.012, 0.1), aod)
    rbox(g, (-0.12, -0.131, 0.405), (0.108, 0.014, 0.028), ao)
    # dây đeo chéo: vai trái → hông phải (trước + sau)
    a = Vector((-0.17, 0, 0.56)); b_ = Vector((0.21, 0, 0.1))
    for sy in (-1, 1):
        pa = a + Vector((0, sy * 0.132, 0)); pb = b_ + Vector((0, sy * 0.132, 0))
        mid = (pa + pb) / 2; ln = (pb - pa).length
        ang = math.atan2(pb.x - pa.x, pb.z - pa.z)
        rbox(g, mid, (0.055, 0.014, ln), M["Tui_Vai"], roty(ang))
    rbox(g, (-0.17, 0, 0.565), (0.07, 0.27, 0.02), M["Tui_Vai"])        # quai vắt qua vai
    # túi vải hông phải: thân túi + nắp + đường may
    rbox(g, (0.27, -0.01, 0.07), (0.09, 0.25, 0.22), M["Tui_Vai"])
    rbox(g, (0.31, -0.01, 0.15), (0.03, 0.255, 0.1), M["Tui_VaiDam"], roty(math.radians(8)))
    g.lathe([(0.0, 0.0), (0.018, 0.0), (0.018, 0.008), (0.0, 0.01)], (0.33, -0.01, 0.105), M["Nut_Ao"], segs=12, R=roty(math.radians(90)))
    parts["Than"] = finish(g, root, (0, 0, 0.62), coll)
    # --- tay (gốc ở vai) ---
    for sx, nm in ((-1, "Tay_T"), (1, "Tay_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, 0, -0.13), (0.165, 0.205, 0.28), ao)                # tay áo ngắn
        rbox(g, (0, 0, -0.265), (0.175, 0.215, 0.045), aod)             # viền tay áo
        rbox(g, (0, 0, -0.27), (0.148, 0.183, 0.06), da)                # khuỷu (che khe khi gập)
        tay = finish(g, root, (sx * 0.315, 0, 1.11), coll)
        parts[nm] = tay
        g = MB(f"{name}_Cang{nm}")                                        # cẳng tay + bàn tay (gốc ở khuỷu)
        rbox(g, (0, 0, -0.135), (0.15, 0.185, 0.27), da)
        parts["Cang" + nm] = finish(g, root, (0, 0, -0.285), coll, parent=tay)
    # --- cổ + đầu ---
    g = MB(f"{name}_Co")
    g.cyl((0, 0, -0.02), (0, 0, 0.05), 0.07, da, segs=16)
    finish(g, root, (0, 0, 1.18), coll, bevel=0)
    face_img = make_face(f"mat_cay_{face}", face)
    hm = m_head(f"Dau_Cay_{face}", SKIN_KAY, face_img)
    g = MB(f"{name}_Dau")
    head_mesh(g, hm)
    dau = finish(g, root, (0, 0, 1.18 + 0.035 + HEAD_H / 2), coll, bevel=0)
    parts["Dau"] = dau
    # --- tóc: mũ tóc + lọn to (kiểu tóc mesh avatar), chỏm trước dựng nhẹ, hất sang phải ---
    g = MB(f"{name}_Toc")
    tm = M["Toc_Den"]
    hair_cap(g, tm, front_z=0.11, back_z=-0.13, side_z=-0.01)
    random.seed(12)
    # chỏm trước: 3 lọn dày vểnh lên rồi cong ra sau, lệch phải
    for x, h_ in ((-0.075, 0.035), (-0.015, 0.05), (0.05, 0.042)):
        pts = [(x, -0.14, 0.16), (x + 0.012, -0.178, 0.205), (x + 0.03, -0.165, 0.245 + h_ * 0.5), (x + 0.05, -0.11, 0.255 + h_)]
        lock(g, tm, pts, 0.046, 0.006)
    # mái lệch: 2 lọn rủ xuống trán bên phải, ngắn trên lông mày
    for x0, x1 in ((0.07, 0.125), (0.12, 0.16)):
        pts = [(x0, -0.15, 0.17), (x0 + 0.03, -0.185, 0.14), (x1, -0.18, 0.105)]
        lock(g, tm, pts, 0.042, 0.008)
    # lọn tóc bao hai bên + gáy (to, rủ xuống, hơi vểnh ngọn)
    for k in range(9):
        th = math.radians(-112 + k * (224 / 8)) + math.pi
        sx_, sy_ = math.sin(th), -math.cos(th)
        z0 = 0.07 + 0.03 * random.random()
        r0 = HEAD_R + 0.01
        p0 = (sx_ * r0, sy_ * r0, z0 + 0.07)
        p1 = (sx_ * (r0 + 0.028), sy_ * (r0 + 0.028), z0 - 0.02)
        p2 = (sx_ * (r0 + 0.04), sy_ * (r0 + 0.04), z0 - 0.1 - 0.025 * random.random())
        lock(g, tm, [p0, p1, p2], 0.06, 0.01)
    # đỉnh đầu: 3 lọn ngắn xoáy ra sau
    for k in range(3):
        th = math.radians(160 + k * 22 - 22) + math.pi
        sx_, sy_ = math.sin(th), -math.cos(th)
        pts = [(sx_ * 0.05, sy_ * 0.05, 0.225), (sx_ * 0.12, sy_ * 0.12, 0.245), (sx_ * 0.19, sy_ * 0.19, 0.215)]
        lock(g, tm, pts, 0.06, 0.01)
    # gáy: hàng lọn ngắn rủ thấp che viền dưới mũ tóc
    for k in range(7):
        th = math.radians(-60 + k * 20) + math.pi
        sx_, sy_ = math.sin(th), -math.cos(th)
        r0 = HEAD_R + 0.006
        pts = [(sx_ * r0, sy_ * r0, -0.05), (sx_ * (r0 + 0.01), sy_ * (r0 + 0.01), -0.1),
               (sx_ * (r0 + 0.012), sy_ * (r0 + 0.012), -0.135 - 0.01 * (k % 2))]
        lock(g, tm, pts, 0.05, 0.03)
    toc = finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau, subsurf=1)
    parts["Toc"] = toc
    root["parts"] = list(p.name for p in parts.values())
    return root, parts

def pose_cay(parts, kind="dung"):
    for p in parts.values():
        if p.name.endswith("_Toc"): continue
        p.rotation_euler = (0, 0, 0)
    if kind == "dung":          # đứng, tay phải nắm dây túi (gập khuỷu), đầu hơi cúi
        parts["Tay_P"].rotation_euler = (math.radians(-10), 0, math.radians(12))
        parts["CangTay_P"].rotation_euler = (math.radians(-28), 0, 0)
        parts["CangTay_T"].rotation_euler = (math.radians(-10), 0, 0)
        parts["Tay_T"].rotation_euler = (math.radians(4), 0, math.radians(-4))
        parts["Dau"].rotation_euler = (math.radians(-7), 0, math.radians(14))
    elif kind == "di":          # bước đi
        parts["Chan_T"].rotation_euler = (math.radians(-24), 0, 0)
        parts["Chan_P"].rotation_euler = (math.radians(22), 0, 0)
        parts["OngChan_P"].rotation_euler = (math.radians(34), 0, 0)        # chân sau co gối
        parts["OngChan_T"].rotation_euler = (math.radians(6), 0, 0)
        parts["Tay_T"].rotation_euler = (math.radians(24), 0, math.radians(-4))
        parts["Tay_P"].rotation_euler = (math.radians(-26), 0, math.radians(4))
        parts["CangTay_T"].rotation_euler = (math.radians(-12), 0, 0)
        parts["CangTay_P"].rotation_euler = (math.radians(-30), 0, 0)
        parts["Dau"].rotation_euler = (math.radians(-10), 0, 0)

# ---------------------------------------------------------------------
# ÔNG SÁU — ông lão gầy cao, áo dài trắng ngà, khăn đóng đen, râu bạc dài, đèn bão + sổ dày; NGỒI ghế đẩu
# gốc nhân vật = sàn dưới ghế; mặt hướng -Y
# ---------------------------------------------------------------------
def build_ong_sau(name="NV_OngSau", face="nghiem", coll=None, lantern_energy=24.0):
    """ông Sáu bản avatar Roblox: áo len cardigan trắng ngà, mũ nồi lưỡi trai, râu bạc, đèn bão + sổ; ngồi ghế đẩu"""
    import avatar_roblox as AV
    return AV.build_ong_sau(name, face, coll or S.C_NV, lantern_energy=lantern_energy)

def _build_ong_sau_cu(name="NV_OngSau", face="nghiem", coll=None, lantern_energy=24.0):
    build_char_materials()
    coll = coll or S.C_NV
    root = bpy.data.objects.new(name, None); coll.objects.link(root)
    parts = {}
    ad, adv, qd, da = M["AoDai_TrangNga"], M["AoDai_Vien"], M["Quan_Den"], M["Da_OngSau"]
    HIP = 0.46
    # ghế đẩu gỗ
    g = MB(f"{name}_Ghe")
    GY, GZ = -0.03, 0.34                     # mặt ghế ngay dưới mông (mặt trên = 0.365 = đáy đùi)
    rbox(g, (0, GY, GZ), (0.4, 0.36, 0.05), M["GoSang"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            rbox(g, (sx * 0.16, GY + sy * 0.14, 0.16), (0.045, 0.045, 0.33), M["Go"], roty(sx * 0.06) @ rotx(-sy * 0.06))
    for sy in (-1, 1):                       # thanh giằng nối hai chân ghế mỗi bên
        rbox(g, (0, GY + sy * 0.145, 0.09), (0.36, 0.028, 0.028), M["Go"])
    finish(g, root, (0, 0, 0), coll, bevel=0.008)
    # chân: đùi ngang ra trước + cẳng chân thẳng xuống
    for sx, nm in ((-1, "Chan_T"), (1, "Chan_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, -0.21, 0.0), (0.185, 0.48, 0.19), qd)                       # đùi (gốc hông)
        chan = finish(g, root, (sx * 0.1, 0.02, HIP), coll)
        parts[nm] = chan
        g = MB(f"{name}_Ong{nm}")                                               # ống chân (gốc ở gối)
        rbox(g, (0, 0, -0.23), (0.175, 0.19, 0.46), qd)
        rbox(g, (0, -0.05, -0.43), (0.18, 0.3, 0.07), M["De_Dep"])             # giày vải đen
        parts["Ong" + nm] = finish(g, root, (0, -0.42, 0.0), coll, parent=chan)
    # thân áo dài (gốc hông), hơi nghiêng tới trước
    g = MB(f"{name}_Than")
    TW, TD, TH = 0.42, 0.22, 0.64
    rbox(g, (0, 0, TH / 2), (TW, TD, TH), ad)
    # cổ đứng (viền) + vạt chéo bên phải + 5 khuy vải
    g.lathe([(0.085, 0.0), (0.09, 0.0), (0.09, 0.06), (0.085, 0.06)], (0, 0, TH), adv, segs=20)
    pts = [(0.02, -0.112, TH - 0.01), (0.12, -0.113, TH - 0.06), (0.19, -0.113, TH - 0.14), (0.2, -0.113, TH - 0.22)]
    for i in range(len(pts) - 1):
        a = Vector(pts[i]); b_ = Vector(pts[i + 1]); mid = (a + b_) / 2
        ang = math.atan2(b_.x - a.x, b_.z - a.z)
        rbox(g, mid, (0.022, 0.01, (b_ - a).length + 0.01), adv, roty(ang))
    for k, p in enumerate(pts + [(0.2, -0.113, TH - 0.3)]):
        g.lathe([(0.0, 0.0), (0.012, 0.0), (0.012, 0.006), (0.0, 0.008)], (p[0], -0.117, p[2]), M["Nut_Vai"], segs=10, R=rotx(math.radians(90)))
    # vạt trước phủ đùi rồi buông trước gối; vạt sau buông sau ghế
    rbox(g, (0, -0.24, 0.105), (TW - 0.04, 0.46, 0.02), ad)                 # vạt trước phủ lên đùi
    for k, xx in enumerate((-0.11, -0.04, 0.03, 0.1)):                     # vạt buông trước gối: 4 dải xếp nếp
        rbox(g, (xx, -0.475 - 0.006 * (k % 2), -0.02), (0.08, 0.016, 0.24), ad, rotx(math.radians(5 + 3 * (k % 2))) @ roty(math.radians(3 * (k - 1.5))))
    rbox(g, (0, -0.488, -0.14), (0.3, 0.02, 0.022), adv)
    th = finish(g, root, (0, 0.02, HIP), coll)
    g = MB(f"{name}_VatSau")
    rbox(g, (0, 0.105, 0.372), (TW - 0.03, 0.15, 0.014), ad)                     # vạt sau trải trên mặt ghế
    for k, xx in enumerate((-0.13, 0.0, 0.13)):                               # buông sau mép ghế, 3 dải xếp nếp
        rbox(g, (xx, 0.168 + 0.006 * (k % 2), 0.27), (0.13, 0.014, 0.2), ad, rotx(math.radians(-6 - 4 * (k % 2))) @ roty(math.radians(4 * (k - 1))))
    finish(g, root, (0, 0, 0), coll, bevel=0.006)
    th.rotation_euler = (math.radians(-6), 0, 0)
    parts["Than"] = th
    # tay áo dài (dài tới cổ tay) — gốc vai, gắn theo thân
    for sx, nm in ((-1, "Tay_T"), (1, "Tay_P")):
        g = MB(f"{name}_{nm}")
        rbox(g, (0, 0, -0.14), (0.15, 0.18, 0.29), ad)                          # bắp tay (gốc vai)
        tay = finish(g, root, (sx * 0.29, 0, TH - 0.06), coll, parent=th)
        parts[nm] = tay
        g = MB(f"{name}_Cang{nm}")                                               # cẳng tay (gốc khuỷu)
        rbox(g, (0, 0, -0.12), (0.146, 0.176, 0.26), ad)
        rbox(g, (0, 0, -0.245), (0.158, 0.188, 0.035), adv)
        rbox(g, (0, 0, -0.33), (0.135, 0.16, 0.13), da)
        parts["Cang" + nm] = finish(g, root, (0, 0, -0.27), coll, parent=tay)
    # cổ + đầu
    g = MB(f"{name}_Co")
    g.cyl((0, 0, -0.02), (0, 0, 0.06), 0.065, da, segs=16)
    finish(g, root, (0, 0, TH), coll, bevel=0, parent=th)
    face_img = make_face(f"mat_ongsau_{face}", face, **FACE_ARGS["ongsau"])
    hm = m_head(f"Dau_OngSau_{face}", SKIN_ONG, face_img)
    g = MB(f"{name}_Dau")
    head_mesh(g, hm, r=0.168, h=0.34)
    dau = finish(g, root, (0, 0, TH + 0.04 + 0.17), coll, bevel=0, parent=th)
    parts["Dau"] = dau
    # khăn đóng: vành quấn nhiều lớp + đỉnh phẳng; tóc bạc lộ ở gáy
    g = MB(f"{name}_Khan")
    km = M["Khan_Den"]
    g.lathe([(0.0, 0.215), (0.16, 0.215), (0.188, 0.205), (0.196, 0.17), (0.196, 0.11), (0.19, 0.075), (0.172, 0.068), (0.165, 0.09)], (0, 0, 0), km, segs=40)
    for k in range(4):           # nếp quấn chéo
        zc = 0.09 + k * 0.03
        g.lathe([(0.193, zc - 0.012), (0.2, zc), (0.193, zc + 0.012)], (0, 0, 0), km, segs=40, R=rotx(math.radians(4 * (1 if k % 2 else -1))))
    hair_g = g
    hair_cap(hair_g, M["Toc_Bac"], front_z=0.12, back_z=0.0, side_z=0.06, r=0.172, top=0.12, rings=3)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau)
    g = MB(f"{name}_TocGay")
    for k in range(31):          # tóc bạc cắt ngắn sát: lọn nhỏ chồng nhau thành một mảng có rãnh, ôm thái dương và gáy
        th_ = math.radians(-118 + k * (236 / 30)) + math.pi
        sx_, sy_ = math.sin(th_), -math.cos(th_)
        r0 = 0.168
        zt = -0.01 - 0.008 * ((k * 7) % 3)
        pts = [(sx_ * r0, sy_ * r0, 0.075), (sx_ * (r0 + 0.007), sy_ * (r0 + 0.007), 0.03), (sx_ * (r0 + 0.004), sy_ * (r0 + 0.004), zt)]
        lock(g, M["Toc_Bac"], pts, 0.03, 0.02)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau, subsurf=1)
    # râu bạc dài + ria
    g = MB(f"{name}_Rau")
    rm = M["Rau_Bac"]
    random.seed(6)
    # râu cằm: 5 lọn dày mọc dưới miệng, dồn thành một chòm nhọn (không có lọn ở góc hàm → không giống bàn tay)
    for k, x in enumerate((-0.07, -0.035, 0.0, 0.035, 0.07)):
        ln = 0.26 - abs(x) * 1.6
        pts = [(x, -0.148, -0.128), (x * 1.05, -0.164, -0.175), (x * 0.8, -0.174, -0.175 - ln * 0.55), (x * 0.4, -0.17, -0.175 - ln)]
        lock(g, rm, pts, 0.044 - abs(x) * 0.1, 0.006)
    # mép trên chòm râu: một cuộn ngang trơn che các đầu lọn (hết lởm chởm như đốt ngón tay)
    lock(g, rm, [(-0.078, -0.146, -0.124), (-0.04, -0.163, -0.13), (0.0, -0.168, -0.132), (0.04, -0.163, -0.13), (0.078, -0.146, -0.124)], 0.03, 0.026)
    for sx in (-1, 1):          # ria rủ hai bên khóe miệng
        pts = [(sx * 0.008, -0.17, -0.036), (sx * 0.05, -0.172, -0.046), (sx * 0.085, -0.164, -0.07), (sx * 0.1, -0.15, -0.088)]
        lock(g, rm, pts, 0.02, 0.007)
    finish(g, root, (0, 0, 0), coll, bevel=0, parent=dau)
    # đèn bão (tay phải đưa ra trước) + sổ dày (tay trái đặt trên đùi)
    den = storm_lantern(f"{name}_DenBao", coll, energy=lantern_energy)
    so = thick_book(f"{name}_So", coll)
    so.parent = root
    root["parts"] = list(p.name for p in parts.values())
    return root, parts, den, so

def pose_ong_sau(root, parts, den, so, lantern_side=1, arm=(-84, 22), elbow=0.0, left=(-38, -6), left_elbow=0.0):
    """tay phải giơ đèn bão (arm = góc X, góc Z của vai; elbow = gập khuỷu), tay trái giữ sổ trên đùi"""
    tp, tt = parts["Tay_P"], parts["Tay_T"]
    tp.rotation_euler = (math.radians(arm[0]), 0, math.radians(arm[1] * lantern_side))
    parts["CangTay_P"].rotation_euler = (math.radians(elbow), 0, 0)
    tt.rotation_euler = (math.radians(left[0]), 0, math.radians(left[1]))
    parts["CangTay_T"].rotation_euler = (math.radians(left_elbow), 0, 0)
    parts["Dau"].rotation_euler = (math.radians(4), 0, math.radians(18 * lantern_side))
    bpy.context.view_layer.update()
    # bàn tay phải → móc quai đèn
    hand = root.matrix_world.inverted() @ (parts["CangTay_P"].matrix_world @ Vector((0, 0.0, -0.37)))
    den.parent = root
    den.location = hand
    # sổ đặt trên đùi trái
    so.location = (-0.1, -0.24, 0.585); so.rotation_euler = (0, 0, math.radians(8))
