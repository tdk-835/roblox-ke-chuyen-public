# -*- coding: utf-8 -*-
"""
Bộ máy quay tập 2 "Nhà cao người thấp" (viết lại theo kiểu quay_cau40, không sửa file tập 1):
  - dựng thị trấn + các nơi mới + nhân vật một lần
  - chia mỗi câu lời bình thành 2–3 góc, cắt ngay trước một chữ (mốc từng chữ của giọng thật)
  - camera chạy tuyến tính từ khung đầu (2 động tác), tuỳ chọn hãm cuối; rung tay nhẹ
  - lớp "sống": thở, đầu nhìn quanh, tay đung đưa, chớp mắt; nói thì đổi khẩu hình + vung tay
  - đi bộ khớp bước (không trượt), nảy nhẹ; trồi tầng, biển đếm, thước, cửa
Các góc khai báo ở goc_tap2_a.py / goc_tap2_b.py; chạy bằng quay_tap2.py.
"""
import bpy, sys, os, math, json, zlib, re
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
for ob in list(bpy.data.objects): bpy.data.objects.remove(ob)
import dung_set_tap2 as D
import nhan_vat_tap2 as T
import canh_tap2 as C
W, S, NV, NP, AV = D.W, T.S, T.NV, T.NP, T.AV
import nhan_vat_dan_cau40 as ND
R_ = math.radians
FPS = 24
TAP = os.path.normpath(os.path.join(HERE, ".."))
sc = bpy.context.scene
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def arg(n, d):
    return type(d)(argv[argv.index(n) + 1]) if n in argv else d


RES, MAU = arg("--res", 540), arg("--mau", 16)
D.dung(luu=False)
C.dung_them()
W.cai_render(RES, MAU)
DO_VAT = {}   # anh 18/12/2026 (tập 5): "tay có cầm thước đâu", "bạt đâu, kinh không khí à". Tập khai đạo cụ lời kể nhắc:
#   {"thước": ("Thuoc", True), "võng": "Vong", "cân": None} = chữ -> tiền tố tên object (True: phải nằm trong tay khi
#   lời nhắc; None: chữ đó không phải đồ). --soi in @@DO (cong-cu/soi_cam_do.py). Góc khai "cam_tay" (đồ đang cầm,
#   được chồng vào tay/người) và "tay_khong" (người đang vẫy/chỉ, giơ tay không là cố ý).
KHONG_FAST_GI = True   # anh 18/12/2026 00:12: "quần áo dính liền thân nó như là chân vẫn bị loang màu" -> vệt tối loang dưới
# gấu váy, giữa hai chân là bóng gián tiếp (Fast GI / horizon scan) của Eevee, không phải vật liệu: tắt cho khối phẳng như kênh mẫu
if KHONG_FAST_GI: bpy.context.scene.eevee.use_fast_gi = False
sc.render.fps = FPS
CNV = W.coll("T2_NhanVat")
cam_d = bpy.data.cameras.new("QuayCam")
CAM = bpy.data.objects.new("QuayCam", cam_d); CNV.objects.link(CAM); sc.camera = CAM
cam_d.clip_end = 30000; cam_d.clip_start = 0.05; cam_d.dof.use_dof = False
TT, NK = W.NHA["ThapTT"], W.NHA["Nha_Kay"]
NK_ROOT = NK["root"]
Z_SAN_KAY = 0.2

# =====================================================================
# Mốc giọng -> góc máy
# =====================================================================
MOC = {m["cau"]: m for m in json.load(open(os.path.join(TAP, "am-thanh", "moc-giong-ban6.json"), encoding="utf-8"))["moc"]}
TU = json.load(open(os.path.join(TAP, "am-thanh", "moc-tu-ban6.json"), encoding="utf-8"))["tu"]
END = 155.65
GOC = {}            # id -> hàm dựng góc
TY = {}             # câu -> tỉ lệ chia (tuỳ chọn)


def goc(gid):
    def deco(fn):
        GOC[gid] = fn
        return fn
    return deco


def khoang_cau(n):
    t0 = 0.0 if n == 1 else MOC[n]["bat_dau"]
    t1 = MOC[n + 1]["bat_dau"] if n + 1 in MOC else END
    return t0, t1


CAT = {}            # câu -> danh sách chữ cắt góc ("Tầng", "cả#2" = lần xuất hiện thứ 2)
T0 = [0.0]          # giây bắt đầu của góc đang quay (đồng hồ chung của cả video)


def lich():
    """[(id, câu, t0, t1)] cho mọi góc đã khai báo, liền nhau từ 0 tới END; cắt ngay trước chữ trong CAT"""
    out = []
    for n in sorted(MOC):
        ids = sorted(g for g in GOC if int(g[:2]) == n)
        if not ids:
            raise SystemExit(f"câu {n} chưa có góc")
        t0, t1 = khoang_cau(n)
        chu = [w for w in TU if w["cau"] == n]
        cat = [t0]
        if n in CAT:
            for c in CAT[n]:
                nm, k = (c.split("#") + ["1"])[:2]
                hit = [w["t"] for w in chu if w["w"] == nm]
                if len(hit) < int(k):
                    raise SystemExit(f"câu {n}: không thấy chữ {c}")
                cat.append(hit[int(k) - 1] - 0.04)
        else:
            for k in range(1, len(ids)):
                cat.append(t0 + (t1 - t0) * k / len(ids))
        cat.append(t1)
        if len(cat) != len(ids) + 1:
            raise SystemExit(f"câu {n}: {len(ids)} góc nhưng {len(cat) - 1} đoạn")
        for k, g in enumerate(ids):
            out.append((g, n, cat[k], cat[k + 1]))
    return out


def khung(t0, t1):
    return int(round(t0 * FPS)), int(round(t1 * FPS))


# =====================================================================
# Tiện ích cảnh
# =====================================================================
def hien(ob, v=True):
    for o in [ob] + list(ob.children_recursive):
        o.hide_render = not v


def coll_hien(ten, v):
    W.coll(ten).hide_render = not v


def tg(root_nha, lx, ly, lz=0.0):
    """toạ độ cục bộ của một nhà/vật -> thế giới"""
    return root_nha.matrix_world @ Vector((lx, ly, lz))


CUA_BAC = [info["root"].location.x for nm, info in W.NHA.items() if isinstance(info, dict) and "root" in info and info["root"].location.y > 0]


def zf(x, y):
    """cao độ mặt đất ngoài phố (vỉa hè 0,15; cỏ 0,12; bậc thềm trước cửa dãy bắc 0,16 / 0,26)"""
    if 7.9 <= y < 9.05:
        for hx_ in CUA_BAC:
            if abs(x - hx_) < 1.15:
                return 0.26 if (y >= 8.4 and abs(x - hx_) < 0.95) else 0.16
    ay = abs(y)
    if ay < 4.0: return 0.0
    if ay < 7.0: return 0.15
    if ay < 9.0: return 0.12
    return 0.0


def huong(x, y, tx, ty):
    """góc quay Z (độ) để nhân vật (mặt -Y khi rz = 0) nhìn về (tx, ty)"""
    return math.degrees(math.atan2(tx - x, -(ty - y)))


def ss(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def lin(a, b, x):
    x = max(0.0, min(1.0, x))
    return a + (b - a) * x


def doan(u, a, b):
    """tiến độ 0..1 của u trong đoạn [a, b]"""
    return max(0.0, min(1.0, (u - a) / max(1e-6, b - a)))


# ---------- nhà: tầng mọc, biển, thước, cửa ----------
DOI = set()


def moc_tang(nha, n0, k, nay=0.25):
    """nhà đang n0 tầng; k 0..1: tầng mới trồi lên (vọt quá 1 chút rồi về), biển đếm đổi khi k >= 0,5"""
    DOI.add(nha)
    if k <= 0:
        W.dat_tang(nha, n0); W.dat_so_tang(nha, n0); return
    if k >= 1:
        W.dat_tang(nha, n0 + 1); W.dat_so_tang(nha, n0 + 1); return
    h = ss(k / 0.6) * (1 + nay * math.sin(math.pi * doan(k, 0.45, 1.0)))
    W.dat_tang(nha, n0 + max(0.001, min(1.0 + nay * 0.4, h)) if h < 1 else n0 + 1)
    if h > 1:
        W.NHA[nha]["mai"].location.z += (h - 1) * W.FH
    W.dat_so_tang(nha, n0 + (1 if k >= 0.5 else 0))


def dat_nha(nha, n, so=None):
    DOI.add(nha)
    W.dat_tang(nha, n); W.dat_so_tang(nha, so if so is not None else int(n))


def cua(nha, goc_do, sau=False):
    """mở lá cửa nhà (độ; dương = mở ra ngoài phía phố)"""
    info = W.NHA[nha]
    lc = info.get("la_cua_sau" if sau else "la_cua")
    if lc is not None:
        lc.rotation_euler.z = R_(goc_do)
        DOI.add(nha)


def vach(nha, z):
    """con trượt đỏ trên thước cửa: đặt ở cao độ z (m, so với chân cửa)"""
    info = W.NHA[nha]
    if "vach" in info:
        info["vach"].location.z = z
        DOI.add(nha)


# ---------- máy quay ----------
DUR = [1.5]          # độ dài góc đang quay (giây), bộ chạy đặt trước khi gọi hàm góc


def _v(x):
    return x() if callable(x) else Vector(x)


def Q(s, yaw=0.0, pitch=5.0, dist=2.5, lens=30, frac=0.4, vp=0.12, vx=0.0, vz=0.0, vo=0.0, vpit=0.0, s1=None, ham=False,
      lens1=None, rung=1.0):
    """máy nhìn chủ thể s (toạ độ hoặc hàm trả toạ độ, vd đầu người đang đi) từ góc yaw (0 = phía -Y nhìn sang +Y),
    pitch độ, cách dist. Mỗi giây: đẩy vào vp×dist, trượt ngang vx×dist (dương = sang phải khung), nâng vz×dist,
    lượn vo độ, ngẩng vpit độ. Tuyến tính từ khung đầu; ham = hãm ở 30% cuối."""
    def fn(e):
        tt = e * DUR[0]
        S = _v(s)
        if s1 is not None:
            S = S.lerp(_v(s1), e)
        yw, pt = R_(yaw + vo * tt), R_(pitch + vpit * tt)
        dv = Vector((math.sin(yw) * math.cos(pt), -math.cos(yw) * math.cos(pt), math.sin(pt)))
        phai = Vector((math.cos(yw), math.sin(yw), 0.0))
        p = S + dv * dist * (1 - vp * tt) + phai * (vx * dist * tt) + Vector((0, 0, vz * dist * tt))
        return p, S
    return dict(theo=fn, lens=lens, lens1=lens1, frac=frac, ham=ham, rung=rung)


def P2(p0, p1, s0, s1=None, lens=30, frac=0.4, ham=False, lens1=None, rung=1.0):
    """máy chạy thẳng p0 -> p1, nhìn s0 -> s1 (mỗi điểm là toạ độ hoặc hàm)"""
    def fn(e):
        S = _v(s0) if s1 is None else _v(s0).lerp(_v(s1), e)
        return _v(p0).lerp(_v(p1), e), S
    return dict(theo=fn, lens=lens, lens1=lens1, frac=frac, ham=ham, rung=rung)


def nhip(u, ham):
    if not ham: return u
    a = 0.7
    k = 1 / (1 - (1 - a) / 2)
    if u < a: return k * u
    x = u - a
    return k * (a + x - x * x / (2 * (1 - a)))


def dat_cam(spec, u):
    e = nhip(max(0.0, min(1.0, u)), spec.get("ham", False))
    p, s = spec["theo"](e)
    p, s = Vector(p), Vector(s)
    lens = spec["lens"] if spec.get("lens1") is None else spec["lens"] + (spec["lens1"] - spec["lens"]) * e
    cam_d.lens = lens
    vh = 2 * 18.0 / lens
    d = (s - p).length
    t = s - Vector((0, 0, (0.5 - spec["frac"]) * vh * d))
    CAM.location = p
    CAM.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler()


def rung_cam(T_, k=1.0):
    tau = 2 * math.pi
    CAM.rotation_euler[0] += R_(k * (0.16 * math.sin(tau * 0.47 * T_) + 0.07 * math.sin(tau * 1.13 * T_ + 1.0)))
    CAM.rotation_euler[2] += R_(k * (0.2 * math.sin(tau * 0.31 * T_ + 2.0) + 0.08 * math.sin(tau * 0.97 * T_)))
    if k > 1.5:
        CAM.rotation_euler[1] += R_(0.22 * k * math.sin(tau * 1.3 * T_) * math.sin(tau * 0.45 * T_))


# =====================================================================
# Nhân vật
# =====================================================================
def _parts(root):
    pre = root.name + "_"
    out = {}
    for nm in root.get("parts", []):
        ob = bpy.data.objects.get(nm)
        if ob is not None:
            out[nm[len(pre):] if nm.startswith(pre) else nm] = ob
    for ob in bpy.data.objects:
        if ob.name.startswith(pre + "OngChan_") and ob.name[len(pre):] not in out:
            out[ob.name[len(pre):]] = ob
    return out


def _rieng_mat(parts):
    """mỗi nhân vật một bản mesh + vật liệu đầu riêng (đổi mặt người này không lây sang người kia)"""
    d = parts["Dau"]
    d.data = d.data.copy()
    d.data.materials[0] = d.data.materials[0].copy()


kay, kp = T.kay("Kay", "thuong", CNV)
me, mp = T.me_nho("Me", "cuoi", CNV)
am = T.am_tra("AmTraMe", CNV)
tin, tp = T.tin("Tin", "tu_dac", CNV)
tt, ttp = T.thi_truong("ThiTruong", "cuoi_guong", CNV)
cb, cbp = T.co_ba("CoBa", "cuoi", CNV)
tr, trp = T.trom("Trom", "gian", CNV)
chh, chp = T.cuu_hoa("CuuHoa", "quyet_tam", CNV)
_AO = ("nau", "xanhxam", "xamtro", "nauden")
DAN = [T.dan(f"Dan{k}", gioi=("nam", "nu")[k % 2], ao=_AO[k % 4], quan="den", face="thuong", coll=CNV, da=k,
             non=(k in (1, 4, 6, 9))) for k in range(12)]      # 17/12: thêm mũ cho 4/12 người qua đường (Kênh mẫu: đám đông nhiều phụ kiện)
TRE = [T.tre(f"Tre{k}", k, "cuoi", CNV) for k in range(10)]
P = {}
WHO = {"Kay": "cay", "Me": "me", "Tin": "tin", "ThiTruong": "thitruong", "CoBa": "coba", "Trom": "trom", "CuuHoa": "danong"}
for r, p_ in [(kay, kp), (me, mp), (tin, tp), (tt, ttp), (cb, cbp), (tr, trp), (chh, chp)] + DAN + TRE:
    P[r.name] = p_
    if r.name not in WHO:
        WHO[r.name] = r.get("who") or ("danba" if "nu" in r.name else "danong")
    if r.name != "Trom":
        _rieng_mat(p_)
BASE = {r.name: bpy.data.objects[r.name].scale.copy() for r in [kay, me, tin, tt, cb, tr, chh] + [d[0] for d in DAN + TRE]}
NHAN_VAT = [kay, me, tin, tt, cb, tr, chh] + [d[0] for d in DAN + TRE]


def mat(r, kind):
    who = WHO[r.name]
    if who == "trom":                    # mặt trộm bịt mặt: vẽ từ cùng make_face nên có cả ảnh chuyển "a~b~k"
        T.dat_mat_trom(P[r.name], kind)
    else:
        NV.set_face(P[r.name], who, kind)


NOI_NOW = set()


def _mat_nen(r):
    """biểu cảm nền (mắt, lông mày) đang dán trên đầu r, đọc từ tên ảnh mặt"""
    node = _tex_node(P[r.name]["Dau"])
    wk = _who_kind(node.image.name) if node is not None and node.image is not None else None
    ek = wk[1].split("+")[0] if wk else "thuong"
    ek = ek.split("@")[0]                 # bỏ lớp mặt sống (liếc, nhướng): SONG tự thêm lại mỗi khung
    return "thuong" if ek in ("noi_a", "noi_o") else ek


def noi(r, t, seq=("noi_a", "thuong", "noi_o", "noi_a", "thuong")):
    """khẩu hình khi nói: CHỈ đổi miệng, giữ nguyên mắt + lông mày của biểu cảm nền.
    (17/12/2026 anh chê tập 5 "m chuyển mặt kiểu gì đấy như là m thay mặt vậy": bản cũ đổi cả mặt
    thuong/noi_a/cuoi_nhe 5 lần mỗi giây nên mắt, lông mày nhảy liên tục như dán mặt khác vào.)"""
    nen = _mat_nen(r)
    m = seq[int(t * 5.0) % len(seq)]
    mat(r, nen if m == "thuong" else f"{nen}+{m}")
    NOI_NOW.add(P[r.name]["Dau"].name)


TAY_MOT_KHOI = True   # anh chốt 17/12/2026: "a muốn làm tay như video của kênh mẫu một khối thôi ko bẻ nữa"


def tay_mot_khoi():
    """tay một khối như kênh mẫu: duỗi thẳng cẳng tay theo bắp tay (khuỷu = 0), dồn nửa góc gập khuỷu lên vai
    để tư thế vẫn gần như cũ. Cộng qua SONG nên tự gỡ ở khung sau."""
    for r in NHAN_VAT:
        p = P[r.name]
        for s_ in ("T", "P"):
            ta, ct = p.get("Tay_" + s_), p.get("CangTay_" + s_)
            if ta is None or ct is None: continue
            gx = ct.rotation_euler[0]
            for i in range(3):
                if ct.rotation_euler[i]: SONG.add(ct, "rotation_euler", i, -ct.rotation_euler[i])
            if gx: SONG.add(ta, "rotation_euler", 0, 0.5 * gx)


MAU_PHANG_TAY_CHAN = True  # anh chốt 17/12/2026: "tay chỉ chia ra màu quần áo với màu tay thôi ko cần mấy các vệt vệt",
# "chân ... mặc quần thì sẽ có màu quần và giày dép, nếu mặc váy thì màu váy rồi da chân xong đến giày dép"


def _mau_dai_dien(m):
    """màu phẳng đại diện của một vật liệu: mau_goc lúc tạo, hoặc màu Base Color, hoặc màu sáng nhất không trung tính
    đứng trước Base Color (vải kiểu m_cloth trộn 'màu tối' với 'màu gốc')"""
    if m.get("mau_goc"): return tuple(m["mau_goc"])[:3]
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None) if m.node_tree else None
    if b is None: return tuple(m.diffuse_color)[:3]
    bc = b.inputs['Base Color']
    if not bc.is_linked: return tuple(bc.default_value)[:3]
    ung, xem, hang = [], set(), [bc.links[0].from_node]
    while hang:
        n = hang.pop()
        if n.name in xem: continue
        xem.add(n.name)
        if n.type == 'RGB': ung.append(tuple(n.outputs[0].default_value)[:3])
        for i_ in n.inputs:
            if i_.is_linked: hang += [l.from_node for l in i_.links]
            elif i_.type == 'RGBA': ung.append(tuple(i_.default_value)[:3])
    ung = [c for c in ung if not (min(c) > 0.8 and max(c) - min(c) < 0.03)]
    return max(ung, key=lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]) if ung else (0.5, 0.5, 0.5)


def _lam_phang(m):
    """sửa tại chỗ: Base Color một màu, bỏ vân/vệt/gân (Normal), bỏ tán xạ dưới da (không loang sang khối bên)"""
    if m.get("_phang") or m.node_tree is None: return
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None: return
    c = _mau_dai_dien(m)
    for ten in ('Base Color', 'Normal'):
        for l in list(b.inputs[ten].links): m.node_tree.links.remove(l)
    b.inputs['Base Color'].default_value = (*c, 1.0)
    if b.inputs['Roughness'].is_linked:
        for l in list(b.inputs['Roughness'].links): m.node_tree.links.remove(l)
        b.inputs['Roughness'].default_value = 0.6
    b.inputs['Subsurface Weight'].default_value = 0.0
    m["_phang"] = True


def mau_phang_tay_chan():
    """tay = màu tay áo + màu da; chân = màu quần + màu giày (váy/quần đùi: + da chân). Mỗi vùng một màu phẳng.
    Gộp bo tay áo, sọc, vòng vào tay áo hoặc da; gấu quần vào quần; đế, dây, sọc giày vào giày."""
    for r in NHAN_VAT:
        p = P[r.name]
        co = p.get("Co") or bpy.data.objects.get(r.name + "_Co")
        da = {sl.material for sl in co.material_slots if sl.material} if co is not None and co.type == 'MESH' else set()
        if not da: continue
        for s_ in ("T", "P"):
            for tren, duoi, la_chan in (("Tay_", "CangTay_", False), ("Chan_", "OngChan_", True)):
                obs = []
                for k_ in (tren + s_, duoi + s_):
                    o = p.get(k_)
                    if o is None: continue
                    obs += [x for x in [o] + list(o.children_recursive)
                            if x.type == 'MESH' and x.name.startswith(r.name + "_")]
                if not obs: continue
                dt = {}
                for o in obs:
                    me = o.data
                    for pg in me.polygons:
                        m = o.material_slots[pg.material_index].material if pg.material_index < len(o.material_slots) else None
                        if m is not None and m not in da: dt[m] = dt.get(m, 0.0) + pg.area
                if not dt: continue
                zmin = min((o.matrix_world @ Vector(c)).z for o in obs for c in o.bound_box)
                th = p.get(tren + s_)
                quan = None
                if la_chan and th is not None and th.type == 'MESH':
                    dq = {}
                    for pg in th.data.polygons:
                        m = th.material_slots[pg.material_index].material if pg.material_index < len(th.material_slots) else None
                        if m is not None and m not in da: dq[m] = dq.get(m, 0.0) + pg.area
                    quan = max(dq, key=dq.get) if dq else None
                chinh = max(dt, key=dt.get)
                giay = None
                if la_chan:
                    dg_ = {}
                    for o in obs:
                        for pg in o.data.polygons:
                            m = o.material_slots[pg.material_index].material if pg.material_index < len(o.material_slots) else None
                            if m is None or m in da or m is quan: continue
                            if (o.matrix_world @ pg.center).z < zmin + 0.13: dg_[m] = dg_.get(m, 0.0) + pg.area
                    giay = max(dg_, key=dg_.get) if dg_ else None
                da_m = next(iter(da))
                for o in obs:
                    me = o.data
                    sl = {sl_.material: i for i, sl_ in enumerate(o.material_slots)}
                    def chi_so(m_):
                        if m_ not in sl:
                            me.materials.append(m_); sl[m_] = len(o.material_slots) - 1
                        return sl[m_]
                    nda = sum(pg.area for pg in me.polygons if pg.material_index < len(o.material_slots)
                              and o.material_slots[pg.material_index].material in da)
                    tong = sum(pg.area for pg in me.polygons) or 1.0
                    for pg in me.polygons:
                        m = o.material_slots[pg.material_index].material if pg.material_index < len(o.material_slots) else None
                        if m is None or m in da: continue
                        if la_chan:
                            if giay is not None and (o.matrix_world @ pg.center).z < zmin + 0.13: dich_ = giay
                            else: dich_ = quan or chinh
                        else:
                            dich_ = chinh if (m is chinh or nda < 0.5 * tong) else da_m      # vòng tay trên da -> da
                        if dich_ is not m: pg.material_index = chi_so(dich_)
                    for sl_ in o.material_slots:
                        if sl_.material is not None: _lam_phang(sl_.material)


EP_SAT_NGUOI = True  # anh chốt 17/12/2026: "trang phcuj chỉ nằm trong khoảng người ko thừa ra ngoài ... kể cả mặc vãy",
# "cho đầu dính hẳn vào thân đi ko đc thừa cổ ra"
DO_MAC = ("Vay", "Ao", "Quan", "Skirt", "Dress")   # đồ mặc gắn vào GỐC (không vào thân) vẫn ép
DAU_CAM = 0.01   # đáy đầu thấp hơn mặt thân 1 cm (khuất dưới vành đầu, không thấy lún vào áo)
VAY_DU = 0.004   # anh 17/12/2026 23:59: "a muốn nó dính vào người nhưng mà vẫn phải nhìn ra váy"
PHU_KIEN = ("Toc", "Mu", "Non", "Kinh", "Cam", "BitMat", "Tui")   # đồ đội đầu, kính, túi: không ép (túi chéo là nhận diện Kay)


def _hop_chinh(o):
    """khung x, y (tọa độ riêng của khối) của vật liệu chiếm nhiều diện tích nhất: đó là thân khối thật"""
    me = o.data
    dt = {}
    for pg in me.polygons: dt[pg.material_index] = dt.get(pg.material_index, 0.0) + pg.area
    if not dt: return None
    ch = max(dt, key=dt.get)
    vs = {i for pg in me.polygons if pg.material_index == ch for i in pg.vertices}
    xs = [me.vertices[i].co.x for i in vs]; ys = [me.vertices[i].co.y for i in vs]
    return min(xs), max(xs), min(ys), max(ys)


def ep_sat_nguoi():
    """quần áo, váy, bo tay áo, giày dính sát khối người như Roblox: đỉnh nào thò ra ngoài khung x, y của khối chính
    (thân, bắp tay, đùi) thì kéo về mép khung. Đồ gắn vào thân (AoChiTiet, váy) ép vào khung thân. Cổ ẩn, đầu hạ
    xuống chạm đỉnh thân (không lộ cổ). Tóc GIỮ NGUYÊN khối 3D như cũ (anh 17/12/2026 23:51: "a vẫn muốn tóc như cũ
    ko dính vào đầu"): không ép; chỉ cần tóc ngồi đúng trên đầu, không lệch, không hở (soi_khoi báo TOC_BAY)."""
    xong = set()

    def ep(o, hop, M_=None):
        if o.type != 'MESH' or hop is None: return
        k_ = (o.data.name, None if M_ is None else tuple(round(x, 4) for row in M_ for x in row))
        if k_ in xong: return
        xong.add(k_)
        x0, x1, y0, y1 = hop
        Mi = M_.inverted() if M_ is not None else None
        for v in o.data.vertices:
            c = M_ @ v.co if M_ is not None else v.co.copy()
            n = Vector((min(max(c.x, x0), x1), min(max(c.y, y0), y1), c.z))
            if (n - c).length > 1e-6: v.co = Mi @ n if Mi is not None else n
        o.data.update()

    bpy.context.view_layer.update()
    for r in NHAN_VAT:
        p = P[r.name]
        than = p.get("Than")
        for s_ in ("T", "P"):
            for tren, duoi in (("Tay_", "CangTay_"), ("Chan_", "OngChan_")):
                up = p.get(tren + s_)
                if up is None or up.type != 'MESH': continue
                hop = _hop_chinh(up)
                ep(up, hop)
                dw = p.get(duoi + s_)
                if dw is not None and dw.type == 'MESH':
                    ep(dw, hop)          # cẳng dựng cùng tâm x, y với khúc trên (khớp chỉ dời theo z)
        if than is not None and than.type == 'MESH':
            hop = _hop_chinh(than)
            ep(than, hop)
            for o in r.children_recursive:
                if not o.name.startswith(r.name + "_"): continue         # đồ cầm, đạo cụ gắn vào người: không ép
                ten = o.name[len(r.name):].lstrip("_")
                if o.type != 'MESH' or o is than or ten in p or ten.split("_")[0] in ("Co", "Dau") or any(t in ten for t in PHU_KIEN):
                    continue
                if o.parent is not than and not (o.parent is r and any(t in ten for t in DO_MAC)):
                    continue                             # chỉ đồ mặc; đồ, đạo cụ gắn vào gốc (thúng xôi...) không ép
                du = VAY_DU                  # váy, vạt áo: lớp mỏng 4 mm ngoài khối để gấu váy thành nét rõ, vẫn dính người
                ep(o, (hop[0] - du, hop[1] + du, hop[2] - du, hop[3] + du), than.matrix_world.inverted() @ o.matrix_world)
        dau = p.get("Dau")
        co = bpy.data.objects.get(r.name + "_Co")
        if co is not None: bpy.data.objects.remove(co, do_unlink=True)     # bỏ hẳn cổ (bộ máy bật/tắt hiện theo góc)
        if dau is not None and than is not None:
            bpy.context.view_layer.update()
            dg = bpy.context.evaluated_depsgraph_get()
            evd = dau.evaluated_get(dg); md = evd.to_mesh()            # đáy đầu thật (lưới đã bo tròn)
            day = min((dau.matrix_world @ v.co).z for v in md.vertices)
            evd.to_mesh_clear()
            # đáy đầu đặt ĐÚNG lên mặt trên thân ngay dưới tâm đầu (anh 18/12/2026 00:01: "đầu sao lại chèn vào áo",
            # "như kiểu cũ chặt phần cổ dán vào thân"): không lún vào áo, không hở
            from mathutils.bvhtree import BVHTree
            ev = than.evaluated_get(dg); me = ev.to_mesh()
            mw = than.matrix_world
            bvh = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(pg.vertices) for pg in me.polygons])
            ev.to_mesh_clear()
            tam = dau.matrix_world.translation
            loc, *_ = bvh.ray_cast(Vector((tam.x, tam.y, day + 0.3)), Vector((0, 0, -1)), 1.0)
            if loc is not None and dau.parent is not None:      # cắm 1 cm: gật, nghiêng khi nói không hở khe (vành đầu che kín)
                dau.location += dau.parent.matrix_world.inverted().to_3x3() @ Vector((0, 0, loc.z - DAU_CAM - day))
            # khớp cổ ở ĐÁY đầu (như Roblox): gật, lắc, nghiêng quanh đáy đầu thì đầu không nhấc khỏi thân
            if dau.type == 'MESH' and dau.data.name not in xong and dau.parent is not None:
                xong.add(dau.data.name)
                bpy.context.view_layer.update()
                zb = min(v.co.z for v in dau.data.vertices)
                giu_ = [(c, c.matrix_world.copy()) for c in dau.children]
                for v in dau.data.vertices: v.co.z -= zb
                dau.data.update()
                dau.location += dau.parent.matrix_world.inverted().to_3x3() @ (dau.matrix_world.to_3x3() @ Vector((0, 0, zb)))
                bpy.context.view_layer.update()
                for c, mw_ in giu_: c.matrix_world = mw_
                # mặt dán đọc tọa độ Object của đầu: neo vào một Empty ở tâm đầu cũ để mặt không trượt
                neo = bpy.data.objects.new(dau.name + "_NeoMat", None)
                for col_ in dau.users_collection: col_.objects.link(neo)
                neo.parent = dau; neo.location = (0, 0, -zb); neo.hide_render = True; neo.hide_viewport = True
                for sl in dau.material_slots:
                    if sl.material and sl.material.node_tree:
                        for n in sl.material.node_tree.nodes:
                            if n.type == 'TEX_COORD' and n.object is None: n.object = neo
    bpy.context.view_layer.update()


CHAN_MOT_KHOI = True  # anh chốt 17/12/2026: "dáng đi cũng giống kênh mẫu kiểu roblox ý ko gập chân"


def _chan_day(ch, dv):
    """đáy khối chân (z thấp nhất, mét) lúc này, và lúc bỏ góc đung đưa dv (xoay ngược quanh hông)"""
    M = ch.matrix_world
    H = M.translation
    ax = (M.to_3x3() @ Vector((1, 0, 0))).normalized()
    Rb = Matrix.Rotation(-dv, 3, ax)
    hien, nghi = [], []
    for ob in [ch] + list(ch.children_recursive):
        if ob.type != 'MESH': continue
        for c in ob.bound_box:
            w_ = ob.matrix_world @ Vector(c)
            hien.append(w_.z)
            nghi.append((H + Rb @ (w_ - H)).z)
    dung = (Rb @ (M.to_3x3() @ Vector((0, 0, -1))).normalized()).z < -0.7      # đùi gần thẳng đứng = đang đứng/đi
    return (min(hien) if hien else None), (min(nghi) if nghi else None), dung


def chan_mot_khoi(bay=()):
    """chân một khối như Roblox: gối = 0 (cẳng chân thẳng theo đùi), đi bằng đung đưa cả chân từ hông.
    Mặt sàn tham chiếu = đáy chân của tư thế đã dựng khi bỏ góc đung đưa (tư thế gốc đã soát chạm sàn).
    Duỗi gối rồi đung đưa thì đáy chân lệch khỏi mặt đó: dời cả người lên/xuống đúng phần lệch (đo thật trên
    hộp bao khối chân) để chân trụ luôn chạm sàn (anh rất ghét lơ lửng). Người đang ngồi (đùi nằm ngang)
    thì chỉ duỗi gối, không dời người. Cộng qua SONG nên tự gỡ ở khung sau."""
    can = []
    for r in NHAN_VAT:
        p = P[r.name]
        cs = [(p.get("Chan_" + s_), p.get("OngChan_" + s_)) for s_ in ("T", "P")]
        cs = [(ch, oc if (oc is not None and oc.type != 'EMPTY') else None) for ch, oc in cs if ch is not None]
        if any(ch.get("_vung") for ch, _ in cs) or any(oc is not None and any(oc.rotation_euler) for _, oc in cs):
            can.append((r, cs))
    if not can: return
    bpy.context.view_layer.update()
    mo = []
    for r, cs in can:
        ref, dung = [], True
        for ch, _ in cs:
            _, n_, d_ = _chan_day(ch, float(ch.get("_vung", 0.0)))
            if n_ is not None: ref.append(n_)
            dung &= d_
        mo.append((r, cs, min(ref) if ref else None, dung))
        for _, oc in cs:
            if oc is None: continue
            for i in range(3):
                if oc.rotation_euler[i]: SONG.add(oc, "rotation_euler", i, -oc.rotation_euler[i])
    bpy.context.view_layer.update()
    for r, cs, ref, dung in mo:
        sau = []
        di_ = any(abs(float(ch.get("_vung", 0.0))) > 1e-6 for ch, _ in cs)   # đang bước: không bù (bù theo pha làm người nhún giật)
        for ch, _ in cs:
            _, n_, _d = _chan_day(ch, float(ch.get("_vung", 0.0)))      # sau khi duỗi gối, vẫn bỏ góc đung đưa
            if n_ is not None: sau.append(n_)
            ch["_vung"] = 0.0
        if di_ or not dung or ref is None or not sau or any(r.name.startswith(b_) for b_ in bay): continue
        d = ref - min(sau)              # chỉ bù phần duỗi gối (hằng số theo tư thế), KHÔNG bám sàn từng khung:
        if 1e-4 < abs(d) <= 0.15:       # bám sàn từng khung làm thân giật lên xuống (lỗi lag tập 5, 18/12/2026)
            SONG.add(r, "location", 2, d)


CHUYEN_GIAY = 0.25    # thời gian chuyển giữa hai biểu cảm (6 khung): mày, mắt trôi dần, miệng đổi giữa chừng


def mat_doi(r, u, truoc, moc, sau, dai=CHUYEN_GIAY, **_):
    """đổi biểu cảm NGAY TRONG GÓC, chuyển dần như thật (anh 18/12/2026: "biểu cảm bị sượng ... lúc thay thì lại
    xoay mặt lúc bảo sửa thì để sẵn mặt chỉ để im"). Quanh mốc `moc` (tiến độ góc 0..1, đặt đúng chữ trong lời):
    lông mày, độ mở mắt, con ngươi trôi dần qua BUOC_CHUYEN bước (ảnh "<trước>~<sau>~k" do lib vẽ bằng tham số),
    kiểu mắt khác nhau thì bước giữa khép mi như chớp, miệng đổi ở giữa. Không xoay đầu, không thay một nhát.
    Gọi nhiều lần trong một góc khi câu có nhiều cảm xúc (mỗi lần cách nhau ≥ 0,8 giây)."""
    h = 0.5 * dai / max(DUR[0], 1e-3)
    if truoc == sau:
        mat(r, sau if u >= moc else truoc)
        return
    if u <= moc - h:
        mat(r, truoc)
    elif u >= moc + h:
        mat(r, sau)
    else:
        k = max(1, min(NV.BUOC_CHUYEN - 1, int(round((u - (moc - h)) / (2 * h) * NV.BUOC_CHUYEN))))
        mat(r, f"{truoc}~{sau}~{k}")


def mat_chuoi(r, u, moc_ds, dai=CHUYEN_GIAY):
    """nhiều biểu cảm trong một góc: moc_ds = ["lo", (0.3, "ngac_nhien"), (0.7, "cuoi")] (biểu cảm đầu, rồi các mốc)"""
    cur = moc_ds[0]
    for moc, sau in moc_ds[1:]:
        h = 0.5 * dai / max(DUR[0], 1e-3)
        if u < moc + h:
            mat_doi(r, u, cur, moc, sau, dai)
            return
        cur = sau
    mat(r, cur)


REST = {}


def _chup_rest():
    for r in NHAN_VAT:
        REST[r.name] = [(o, o.location.copy(), o.rotation_euler.copy(), o.scale.copy()) for o in P[r.name].values()]


def tu_the(r):
    for o, l, ro, sc_ in REST[r.name]:
        o.location, o.rotation_euler, o.scale = l.copy(), ro.copy(), sc_.copy()


R = math.radians
TU_THE = {   # tư thế tay (độ): tên -> {bộ phận: (x, y, z)}
    "dung": {},
    "vo_tay": {"Tay_T": (-40, -4, -18), "Tay_P": (-40, 4, 18), "CangTay_T": (-70, 0, 28), "CangTay_P": (-70, 0, -28)},
    "chi": {"Tay_P": (-82, -6, 0), "CangTay_P": (-6, 0, 0)},
    "chi_len": {"Tay_P": (-150, -6, 10), "CangTay_P": (-10, 0, 0)},
    "khum_tay": {"Tay_T": (-58, -6, -24), "Tay_P": (-58, 6, 24), "CangTay_T": (-112, 0, 36), "CangTay_P": (-112, 0, -36)},
    "om_dau": {"Tay_T": (-150, 0, -30), "Tay_P": (-150, 0, 30), "CangTay_T": (-60, 0, 0), "CangTay_P": (-60, 0, 0)},
    "nghe_dt": {"Tay_P": (-30, 8, 30), "CangTay_P": (-128, 0, -22)},
    "cam_truoc": {"Tay_P": (-48, 0, 8), "CangTay_P": (-40, 0, -10)},
    "hai_tay_truoc": {"Tay_T": (-50, 0, -6), "Tay_P": (-50, 0, 6), "CangTay_T": (-40, 0, 10), "CangTay_P": (-40, 0, -10)},
    "gio_hai_tay": {"Tay_T": (-165, 0, -25), "Tay_P": (-165, 0, 25), "CangTay_T": (-15, 0, 0), "CangTay_P": (-15, 0, 0)},
    "voi": {"Tay_T": (-160, 0, -12), "Tay_P": (-160, 0, 12), "CangTay_T": (-8, 0, 0), "CangTay_P": (-8, 0, 0)},
    "vay": {"Tay_P": (-155, 0, 20), "CangTay_P": (-25, 0, 0)},
    "uong": {"Tay_P": (-40, 6, 20), "CangTay_P": (-118, 0, -30)},
    "nam_quai": {"Tay_P": (-10, 0, 0), "CangTay_P": (-70, 0, -40)},
}


def tay_the(r, ten, k=1.0):
    """đặt tư thế tay (trộn k 0..1 từ tư thế gốc) — tuyệt đối, gọi sau dat()"""
    p = P[r.name]
    goc = {o.name: ro for o, l, ro, s_ in REST[r.name]}
    for bp, (x, y, z) in TU_THE[ten].items():
        if bp in p:
            r0 = goc[p[bp].name]
            p[bp].rotation_euler = (r0.x + (R(x) - r0.x) * k, r0.y + (R(y) - r0.y) * k, r0.z + (R(z) - r0.z) * k)


def dat(r, loc, rz=0.0, mat_=None):
    r.location = Vector(loc)
    r.rotation_euler = (0, 0, R_(rz))
    r.scale = BASE[r.name].copy()
    hien(r)
    tu_the(r)
    if r is me:
        am.hide_render = True
    if mat_: mat(r, mat_)
    return r


def dat_dat(r, x, y, rz=0.0, mat_=None):
    """đặt nhân vật ngoài phố (tự lấy cao độ mặt đất)"""
    return dat(r, (x, y, zf(x, y)), rz, mat_)


def me_xach_am(nghieng=-20):
    T.me_om_am(me, mp, am, nghieng=nghieng)
    am.hide_render = False


def cao(r):
    bpy.context.view_layer.update()
    return T._cao(r)


def dau(r, dz=0.0):
    bpy.context.view_layer.update()
    return P[r.name]["Dau"].matrix_world.translation + Vector((0, 0, dz))


def tay(r, ben, x=0.0, y=0.0, z=0.0, cang=None):
    """xoay cánh tay (độ). ben 'T'/'P'; x âm = giơ ra trước"""
    p = P[r.name]
    p["Tay_" + ben].rotation_euler = (R_(x), R_(y), R_(z))
    if cang is not None and ("CangTay_" + ben) in p:
        p["CangTay_" + ben].rotation_euler = (R_(cang), 0, 0)


def lun(r, k):
    """nhún xuống một chút khi mất một phân (k 0..1 -> dẹt 4% rồi về 99%)"""
    b = BASE[r.name]
    f = 1.0 - 0.04 * math.sin(math.pi * max(0.0, min(1.0, k))) - (0.01 if k >= 1 else 0.0)
    r.scale = (b.x, b.y, b.z * f)


# ---------- lớp sống ----------
def _vis_names():
    vis = set()
    def walk(c):
        if c.hide_render: return
        for o in c.objects:
            if not o.hide_render: vis.add(o.name)
        for ch in c.children: walk(ch)
    walk(sc.collection)
    return vis


def _tex_node(dau_ob):
    if not dau_ob.data or not dau_ob.data.materials: return None
    m = dau_ob.data.materials[0]
    if not m or not m.node_tree: return None
    return next((n for n in m.node_tree.nodes if n.type == 'TEX_IMAGE'), None)


def _who_kind(nm):
    if not nm.startswith("mat_") or "__chop" in nm: return None
    rest = re.sub(r"\.\d{3}$", "", nm[4:])
    if rest.startswith("trom"): return None
    for who in sorted(NV.FACE_ARGS, key=len, reverse=True):
        if rest.startswith(who + "_"):
            return who, rest[len(who) + 1:]
    return None


KHONG_CHOP = {"nham", "cuoi", "cuoi_nguong", "khoc", "het", "cuoi_lon", "khoc_lon", "nguong_lon", "cuoi_bo"}


MAT_SONG = True      # anh 18/12/2026: mặt không được "để sẵn mặt chỉ để im" — SONG thêm liếc mắt, nhướng mày (_mat_song)
DUNG_IM_NHE = True   # anh 17/12/2026: "khi nhân vật đứng im không làm gì thì đừng cử động đừng thái quá cho tự nhiên hơn"
# đứng im, không nói: đầu nhích ≤2,4°, không đung đưa tay, thân xoay ≤0,4°; chỉ thở + chớp mắt.


class Song:
    def __init__(self):
        self.d, self.anh, self.nv, self.snap = [], [], [], []

    def giu(self, ob):
        self.snap.append((ob, ob.location.copy(), ob.rotation_euler.copy(), ob.scale.copy()))

    def chuan_bi(self):
        vis = _vis_names()
        self.nv = []
        for r in NHAN_VAT:
            p = P[r.name]
            d = p.get("Dau")
            if d is None or d.name not in vis: continue
            ph = (zlib.crc32(r.name.encode()) % 10007) / 10007.0
            r["_nay"] = 0.0
            node = _tex_node(d)
            self.nv.append(dict(r=r, p=p, ph=ph, node=node))
            for ob in [r] + list(p.values()):
                self.giu(ob)
            if node is not None: self.snap.append((node, node.image))

    def add(self, ob, path, i, dv):
        getattr(ob, path)[i] += dv
        self.d.append((ob, path, i, dv))

    def undo(self):
        for ob, path, i, dv in reversed(self.d):
            getattr(ob, path)[i] -= dv
        self.d = []
        for node, im in reversed(self.anh):
            node.image = im
        self.anh = []

    def ket_thuc(self):
        self.undo()
        for it in reversed(self.snap):
            if len(it) == 2:
                it[0].image = it[1]
            else:
                ob, l, r_, s_ = it
                ob.location, ob.rotation_euler, ob.scale = l, r_, s_
        self.nv, self.snap = [], []

    def _mat_song(self, c, node, T_, noi_):
        """mặt sống (anh 18/12/2026 "biểu cảm bị sượng"): mặt không đứng im — liếc mắt sang bên vài lần mỗi góc,
        nhướng mày theo nhịp nói. Chỉ đổi con ngươi và lông mày một nấc nhỏ, không đổi biểu cảm."""
        wk = _who_kind(node.image.name)
        if not wk: return
        ph = c["ph"]
        Pg = 2.4 + 1.6 * ph                          # mỗi 2,4–4 giây liếc một lần, 0,6 giây
        k_ = (T_ + ph * 11.0) % Pg
        g = (1 if int((T_ + ph * 11.0) / Pg) % 2 else -1) if k_ < 0.6 else 0
        b = 0
        if noi_:                                     # đang nói: mày nhướng theo nhịp câu (lên 1–2 nấc rồi hạ)
            x = math.sin(2 * math.pi * 0.55 * T_ + ph * 6.0)
            b = 2 if x > 0.8 else (1 if x > 0.35 else 0)
        if not g and not b: return
        ek, *mi = wk[1].split("+", 1)
        ek = ek.split("@")[0]
        kind = f"{ek}@g{g}b{b}" + (f"+{mi[0]}" if mi else "")
        try:
            im = NV.anh_mat(wk[0], kind)
        except Exception:
            return
        self.anh.append((node, node.image))
        node.image = im

    def apply(self, T_):
        tau = 2 * math.pi
        for c in self.nv:
            p, ph, r = c["p"], c["ph"], c["r"]
            a = ph * tau
            dau_ob = p["Dau"]
            noi_ = dau_ob.name in NOI_NOW
            k_ = 0.3 if (DUNG_IM_NHE and not noi_) else 1.0     # đứng im: chỉ nhích rất nhẹ (anh 17/12/2026)
            yaw = k_ * (5.0 * math.sin(tau * 0.11 * T_ + a) + 3.0 * math.sin(tau * 0.29 * T_ + 2.3 * a))
            pit = k_ * 2.5 * math.sin(tau * 0.19 * T_ + 1.7 * a)
            if noi_:
                pit += 3.0 * math.sin(tau * 1.2 * T_ + a)
                yaw += 4.0 * math.sin(tau * 0.8 * T_ + a)
            self.add(dau_ob, "rotation_euler", 0, R_(pit))
            self.add(dau_ob, "rotation_euler", 2, R_(yaw))
            for side, sg in (("T", 1), ("P", -1)):
                ta = p.get("Tay_" + side)
                if ta is None: continue
                if noi_:
                    self.add(ta, "rotation_euler", 0, R_(-10.0 * (0.5 + 0.5 * math.sin(tau * 0.9 * T_ + a + (0 if sg > 0 else 2.2)))))
                    self.add(ta, "rotation_euler", 1, R_(sg * 6.0 * (0.5 + 0.5 * math.sin(tau * 0.7 * T_ + a))))
                elif not DUNG_IM_NHE:
                    self.add(ta, "rotation_euler", 0, R_(3.0 * math.sin(tau * 0.33 * T_ + a + (0 if sg > 0 else 1.9))))
            self.add(r, "rotation_euler", 2, R_((0.4 if DUNG_IM_NHE and not noi_ else 1.4) * math.sin(tau * 0.07 * T_ + a)))
            node = c["node"]
            if node is not None and node.image is not None:
                Pp = 2.6 + 1.8 * ph
                if MAT_SONG and "~" not in node.image.name:
                    self._mat_song(c, node, T_, noi_)
                if ((T_ + ph * 7.0) % Pp) < 0.125:
                    wk = _who_kind(node.image.name)
                    if wk and re.split(r"[~@+]", wk[1])[0] not in KHONG_CHOP and "~" not in wk[1]:
                        try:
                            im = NV.anh_chop(*wk)
                            self.anh.append((node, node.image))
                            node.image = im
                        except Exception:
                            pass


SONG = Song()


def _goc_lerp(a, b, k):
    d = (b - a + math.pi) % (2 * math.pi) - math.pi
    return a + d * k


def buoc_cong(parts, ph, w, amp=30.0, tay_=True):
    if w <= 0: return
    a = math.sin(ph)
    if CHAN_MOT_KHOI: amp *= 0.65     # chân thẳng đung đưa ±20°: bàn chân gần như không nhấc khỏi sàn, thân không nhún
    SONG.add(parts["Chan_T"], "rotation_euler", 0, R_(-amp * a * w))
    SONG.add(parts["Chan_P"], "rotation_euler", 0, R_(amp * a * w))
    parts["Chan_T"]["_vung"] = R_(-amp * a * w); parts["Chan_P"]["_vung"] = R_(amp * a * w)
    kT, kP = parts.get("OngChan_T"), parts.get("OngChan_P")
    if not CHAN_MOT_KHOI and kT is not None and kT.type != 'EMPTY' and kP is not None:
        SONG.add(kT, "rotation_euler", 0, R_(1.3 * amp * max(0.0, a) ** 2 * w))
        SONG.add(kP, "rotation_euler", 0, R_(1.3 * amp * max(0.0, -a) ** 2 * w))
    if tay_:
        SONG.add(parts["Tay_T"], "rotation_euler", 0, R_(0.68 * amp * a * w))
        SONG.add(parts["Tay_P"], "rotation_euler", 0, R_(-0.68 * amp * a * w))


def di(r, p0, p1, k, buoc_dai=0.34, amp=30.0, tay_=True, rz_cuoi=None, nay=0.022, mat_dat=True, deu=False):
    """đi từ p0 tới p1 ở tiến độ k (0..1); bước khớp quãng đường. deu=True: đi đều suốt (đang đi sẵn từ trước khung đầu)"""
    p0, p1 = Vector(p0), Vector(p1)
    kk = max(0.0, min(1.0, k))
    if deu:
        s_ = kk
    else:
        A_ = 0.2
        if kk < A_: s_ = kk * kk / (2 * A_ * (1 - A_))
        elif kk < 1 - A_: s_ = (kk - A_ / 2) / (1 - A_)
        else: s_ = 1 - (1 - kk) ** 2 / (2 * A_ * (1 - A_))
    pos = p0.lerp(p1, s_)
    L = (Vector((p1.x, p1.y)) - Vector((p0.x, p0.y))).length
    ph = s_ * L / buoc_dai * math.pi
    w = 1.0 if deu else ((ss(k / 0.15) * ss((1 - k) / 0.15)) if 0 < k < 1 else 0.0)
    z = zf(pos.x, pos.y) if mat_dat else pos.z
    bob = 0.0 if CHAN_MOT_KHOI else 0.75 * nay * math.sin(ph) ** 2 * w   # chân một khối: thân giữ độ cao đều, không nhún
    r.location = Vector((pos.x, pos.y, z + bob)); r["_nay"] = bob
    hd = R_(huong(p0.x, p0.y, p1.x, p1.y))
    r.rotation_euler.z = _goc_lerp(hd, R_(rz_cuoi), ss((kk - 0.8) / 0.2)) if rz_cuoi is not None else hd
    buoc_cong(P[r.name], ph, w, amp, tay_)
    return pos


def chay(r, p0, p1, k, **kw):
    kw.setdefault("buoc_dai", 0.5); kw.setdefault("amp", 42.0); kw.setdefault("nay", 0.05)
    return di(r, p0, p1, k, **kw)


# =====================================================================
# Trạng thái cảnh
# =====================================================================
def thap_rong(v):
    for k in ("tangA", "tangB"):
        TT[k].hide_render = v


GIU = {}


def giu(*obs):
    """chụp trạng thái gốc của vật mà góc máy sẽ sửa (cha, vị trí, xoay, cỡ, ẩn); tat_ca_lai trả về đúng như cũ.
    Gọi lúc nạp file góc, trước khi góc nào chạy."""
    for ob in obs:
        if ob is not None and ob.name not in GIU:
            GIU[ob.name] = (ob, ob.parent, ob.matrix_parent_inverse.copy(), ob.location.copy(), ob.rotation_euler.copy(),
                            ob.scale.copy(), ob.hide_render)


def tat_ca_lai():
    for nm, (ob, par, mpi, l_, r_, s_, h_) in GIU.items():
        ob.parent = par; ob.matrix_parent_inverse = mpi
        ob.location, ob.rotation_euler, ob.scale, ob.hide_render = l_.copy(), r_.copy(), s_.copy(), h_
    if NK.get("bien_trong") is not None:
        NK["bien_trong"].data.body = "NHÀ KAY: 1 TẦNG"
    for ob in CNV.objects:
        if ob.type != 'CAMERA': ob.hide_render = True
    for nm in ("T2_N3", "T2_N11", "T2_N13"): coll_hien(nm, False)
    coll_hien("T2_XeCH", False)
    thap_rong(False)
    TT["tret"].hide_render = False
    for k in ("khoi_thap", "lua_thap", "lua_nho", "khoi_nho"): C.CANH[k].hien(False)
    C.CANH["lua_den"].data.energy = 0
    C.CANH["cau_thang"]["lua"].data.energy = 0
    for nha in list(DOI) + ["Nha_Kay", "Nha_CoBa"]:
        info = W.NHA[nha]
        W.dat_tang(nha, info["n"]); W.dat_so_tang(nha, info["n"])
        for k in ("la_cua", "la_cua_sau"):
            if info.get(k) is not None: info[k].rotation_euler.z = 0.0
        if "vach" in info: info["vach"].location.z = 1.55
        if info.get("cua_cuon") is not None: info["cua_cuon"].scale = (1, 1, 0.03)
    DOI.clear()
    C.mo_cs268(0)
    for o in NK["chen_ngua"]: o.hide_render = True
    for o in NK["chen_up"]: o.hide_render = False
    NK["am_ban"].hide_render = False
    for o in NK.get("hoi", []): o.hide_render = True
    for k in ("dt_tin", "dt_kay", "dt_me", "dt_hx1", "dt_hx2", "am_nuoc"):
        hien(C.CANH[k], False); C.CANH[k].parent = None
    for h in C.CANH["hoa"]:
        hien(h, False); h.parent = None
    hien(C.CANH["vo"], False)
    hien(C.CANH["bia"]["bia"], False); hien(C.CANH["bia"]["but"], False)
    W.dat_dong_ho(9, 5)
    CAM.rotation_euler = (0, 0, 0)


def cam_vat(vat, r, ben="P", lech=(0.0, -0.12, -0.26)):
    """gắn đạo cụ (điện thoại, hoa, bìa...) vào cẳng tay nhân vật"""
    p = P[r.name]
    tay_ob = p.get("CangTay_" + ben) or p["Tay_" + ben]
    vat.parent = tay_ob
    vat.matrix_parent_inverse.identity()
    vat.location = Vector(lech)
    vat.rotation_euler = (0, 0, 0)
    hien(vat, True)
    return vat


def mat_troi_khoi(muc, t=0.0):
    """khói đen bốc từ tầng 150 (muc 0..1: lớn dần), lửa ở cửa sổ kho"""
    z150 = W.z_tang(150)
    goc_ = Vector((-8.6, 13.0, z150 + 1.2))
    C.CANH["khoi_thap"].hien(True)
    C.CANH["khoi_thap"].cot(3.0 + t, goc_, 60 + 160 * muc, rong=8 + 8 * muc, toc=6, r0=2.5 + 1.0 * muc, r1=8 + 14 * muc,
                            lech=Vector((-0.8, -0.4, 0)))
    C.CANH["lua_thap"].hien(True); C.CANH["lua_thap"].bung(0.4 + t, goc_ + Vector((-0.6, 0, 0)), rr=2.2 + 1.2 * muc, toc=1.0)
    ld = C.CANH["lua_den"]; ld.location = goc_ + Vector((-2, 0, 1)); ld.data.energy = 60000
    return goc_


# =====================================================================
# Khởi động: tư thế đứng chuẩn rồi chụp làm tư thế gốc
# =====================================================================
NV.pose_cay(kp, "dung")
NP.pose_me(mp, "dung")
AV.pose_thi_truong(ttp)
NP.pose_co_ba(cb, cbp)
for r_, p_ in DAN + TRE:
    ND.pose_dan(p_, "dung")
bpy.context.view_layer.update()
if MAU_PHANG_TAY_CHAN: mau_phang_tay_chan()
if EP_SAT_NGUOI: ep_sat_nguoi()
_chup_rest()
QUAY = os.path.normpath(os.path.join(TAP, "render", "quay"))
os.makedirs(QUAY, exist_ok=True)
PHOI = os.path.join(QUAY, "phoi.json")
DICH_F = os.path.join(QUAY, "dich.json")          # chỗ đứng dịch thêm theo góc (bộ dò chống xuyên --giai ghi ra)
CONG_CU = os.path.normpath(next((p for p in (os.path.join(TAP, "..", "cong-cu"), os.path.join(TAP, "..", "roblox-ke-chuyen", "cong-cu"))
                                 if os.path.isfile(os.path.join(p, "soi_xuyen.py"))), os.path.join(TAP, "..", "cong-cu")))   # cong-cu của skill


def _chap(a, b, chap):
    """cặp chạm đã ghi rõ là chấp nhận (cầm nắm, chui qua cửa mái, khuất sau vách...)"""
    return any((x in a and y in b) or (x in b and y in a) for x, y in chap)


def _hang(nm):
    """ai dễ dịch chỗ hơn: dân/trẻ nền trước, Kay sau cùng"""
    if nm.startswith(("Dan", "Tre")): return 0
    return {"Tin": 3, "Trom": 4, "CuuHoa": 4, "CoBa": 5, "Me": 6, "ThiTruong": 7, "Kay": 9}.get(nm, 5)


def _render(path, res=None, mau=None):
    r = sc.render
    if res:
        r.resolution_x, r.resolution_y = res, res * 16 // 9
    if mau:
        sc.eevee.taa_render_samples = mau
    r.filepath = path
    bpy.ops.render.render(write_still=True)


def _an_coll():
    """các collection đang tắt render (tính cả collection cha)"""
    out = set()

    def walk(c, an):
        an = an or c.hide_render
        if an: out.add(c.name)
        for k in c.children: walk(k, an)
    walk(sc.collection, False)
    return out


def _hien_render(ob):
    if ob.hide_render: return False
    an = _an_coll()
    return any(c.name not in an for c in ob.users_collection)


def _khop(gid, chi):
    if not chi: return True
    return any(gid == c or (len(c) == 2 and gid.startswith(c)) for c in chi)


def quay():
    """--liet-ke | --anh (ảnh tĩnh giữa mỗi góc) | --phim (đủ khung) | --soi (xuyên/che ở 15-50-85%)
    --chi 01a,05 (góc hoặc cả câu)  --tu 10 --den 20 (theo câu)  --do-lai (đo lại phơi sáng)"""
    import time
    L = lich()
    json.dump([[g_, n_, a_, b_, *khung(a_, b_)] for g_, n_, a_, b_ in L], open(os.path.join(QUAY, "lich.json"), "w"), indent=0)
    chi = [c for c in arg("--chi", "").split(",") if c]
    tu, den = arg("--tu", 0), arg("--den", 99)
    if "--py" in argv:                                      # gỡ lỗi: chạy một đoạn Python sau khi dựng cảnh
        import __main__
        mod = sys.modules.get("goc_tap2_b") or sys.modules[__name__]
        try:
            exec(arg("--py", ""), dict(vars(mod)))
        except Exception:
            import traceback; traceback.print_exc()
    if "--liet-ke" in argv:
        durs = [t1 - t0 for _, _, t0, t1 in L]
        for gid, n, t0, t1 in L:
            print(f"@@GOC {gid} cau{n} {t0:7.2f}-{t1:7.2f} {t1 - t0:4.2f}s")
        sd = sorted(durs)
        print(f"@@TONG {len(L)} góc, {(len(L) - 1) / END * 60:.1f} cắt/phút, trung vị {sd[len(sd) // 2]:.2f}s, "
              f"ngắn {sd[0]:.2f}, dài {sd[-1]:.2f}")
        return
    phoi = json.load(open(PHOI, encoding="utf-8")) if os.path.exists(PHOI) else {}
    hk = W._nut_hau_ky("BaoHoa")
    ANH, PHIM, SOI, THU = "--anh" in argv, "--phim" in argv, "--soi" in argv, "--thu" in argv
    GIAI = "--giai" in argv
    DICH = json.load(open(DICH_F, encoding="utf-8")) if os.path.exists(DICH_F) else {}
    ROOT = {r.name: r for r in NHAN_VAT}
    t_bat = time.time()
    so_khung = 0
    NGUOI = {}
    for gid, n, t0, t1 in L:
        if not _khop(gid, chi) or not (tu <= n <= den): continue
        f0, f1 = khung(t0, t1)
        DUR[0] = (f1 - f0) / FPS
        T0[0] = f0 / FPS
        tat_ca_lai()
        try:
            g = GOC[gid]()
        except Exception as ex:
            import traceback; traceback.print_exc()
            print(f"@@LOI {gid} {ex}", flush=True)
            continue
        spec, anim = g["cam"], g.get("anim")
        bpy.context.view_layer.update()
        goc_dat = {r.name: r.location.copy() for r in NHAN_VAT}
        if GIAI: DICH[gid] = {}
        dich = DICH.setdefault(gid, {})
        chap = tuple(g.get("chap_nhan", ()))

        def dat_khung(F, f0=f0, f1=f1, anim=anim, spec=spec, dich=dich, goc_dat=goc_dat, bay=tuple(g.get("bay", ()))):
            u = (F - f0 + 0.5) / (f1 - f0)
            SONG.undo()
            NOI_NOW.clear()
            for nm in dich: ROOT[nm].location = goc_dat[nm].copy()
            if anim: anim(u, (F - f0) / FPS)
            if TAY_MOT_KHOI: tay_mot_khoi()
            if CHAN_MOT_KHOI: chan_mot_khoi(bay)
            for nm, (dx, dy) in dich.items():
                ROOT[nm].location.x += dx; ROOT[nm].location.y += dy
            SONG.apply(F / FPS)
            bpy.context.view_layer.update()
            dat_cam(spec, u)
            rung_cam(F / FPS, spec.get("rung", 1.0))
            if g.get("phoi_doi") and gid in phoi:           # phơi sáng đổi trong góc (stop, so với mức đo ở khung giữa)
                sc.view_settings.exposure = phoi[gid]["expo"] + g["phoi_doi"](u)

        SONG.chuan_bi()
        fm = f0 + int(arg("--u", float(g.get("u_anh", 0.5))) * (f1 - f0))
        if "--tia" in argv:                                 # bắn tia lưới 5x9 từ máy ở giữa góc: vật nào chiếm khung
            dat_khung(fm)
            dg = bpy.context.evaluated_depsgraph_get()
            fr = CAM.data.view_frame(scene=sc)
            mw = CAM.matrix_world
            o_ = mw.translation
            dem = {}
            for iy in range(9):
                for ix in range(5):
                    fx, fy = (ix + 0.5) / 5, (iy + 0.5) / 9
                    # view_frame: [phải-trên, phải-dưới, trái-dưới, trái-trên]
                    top = fr[3].lerp(fr[0], fx); bot = fr[2].lerp(fr[1], fx)
                    d_ = (mw.to_3x3() @ top.lerp(bot, fy)).normalized()
                    hit, loc, nor, idx, ob, _m = sc.ray_cast(dg, o_, d_)
                    k = f"{ob.name}@{(loc - o_).length:.1f}" if hit else "trời"
                    dem.setdefault(k.split("@")[0], []).append(f"{iy}{ix}:{(loc - o_).length:.1f}" if hit else f"{iy}{ix}")
            tom = sorted(dem.items(), key=lambda kv: -len(kv[1]))
            print(f"@@TIA {gid} cam=({o_.x:.1f},{o_.y:.1f},{o_.z:.1f}) " +
                  " | ".join(f"{k}x{len(v)}[{','.join(v[:4])}]" for k, v in tom[:6]), flush=True)
            SONG.ket_thuc()
            if g.get("sau"): g["sau"]()
            continue
        if "--thay-dan" in argv:                            # 17/12: góc nào thấy người qua đường vừa đổi đồ (mũ) -> render lại góc đó
            from bpy_extras.object_utils import world_to_camera_view as w2c
            ten_ = arg("--thay-dan-ten", "Dan1,Dan4,Dan6,Dan9").split(",")
            thay_ = {}
            for kk in (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95):
                dat_khung(f0 + int(kk * (f1 - f0)))
                dg = bpy.context.evaluated_depsgraph_get()
                for r in NHAN_VAT:
                    if r.name not in ten_: continue
                    obs = {o.name: o for o in [r] + list(r.children_recursive) + list(_parts(r).values())}
                    obs = [o for o in obs.values() if o.type == 'MESH' and _hien_render(o)]
                    xs, ys = [], []
                    for o in obs:
                        oe = o.evaluated_get(dg)
                        for c in oe.bound_box:
                            v = w2c(sc, CAM, oe.matrix_world @ Vector(c))
                            if v.z > 0.05: xs.append(v.x); ys.append(v.y)
                    if not xs: continue
                    x0, x1 = max(0.0, min(xs)), min(1.0, max(xs))
                    y0, y1 = max(0.0, min(ys)), min(1.0, max(ys))
                    if x1 > x0 and y1 - y0 >= 0.015:          # phần nằm trong khung cao ≥1,5% khung (không xét che: thà render dư)
                        thay_[r.name] = max(thay_.get(r.name, 0.0), round(y1 - y0, 3))
            print(f"@@DAN {gid} {json.dumps(thay_)}", flush=True)
            SONG.ket_thuc()
            if g.get("sau"): g["sau"]()
            continue
        if "--do-nguoi" in argv:                            # đo người trong khung (so với kênh mẫu): chiếu từng nhân vật lên máy
            from bpy_extras.object_utils import world_to_camera_view as w2c
            mau_ = []
            CHE_ = {}
            for kk in (0.15, 0.5, 0.85):
                dat_khung(f0 + int(kk * (f1 - f0)))
                dg = bpy.context.evaluated_depsgraph_get()
                o_ = CAM.matrix_world.translation.copy()
                ds = []
                for r in NHAN_VAT:
                    obs = {o.name: o for o in [r] + list(r.children_recursive) + list(_parts(r).values())}
                    obs = [o for o in obs.values() if o.type == 'MESH' and not o.hide_render]
                    if not obs: continue
                    hd = dau(r)
                    vh = w2c(sc, CAM, hd)
                    if not (vh.z > 0.05 and -0.02 <= vh.x <= 1.02 and -0.02 <= vh.y <= 1.02): continue
                    d_ = hd - o_
                    dn_, ga_, che_ = d_.normalized(), o_.copy(), False
                    for _l in range(40):                    # tia tới đầu, bỏ qua vật đang ẩn khi render
                        hit, loc, nor, idx, ob, _m = sc.ray_cast(dg, ga_, dn_, distance=max(0.0, (hd - ga_).length - 0.35))
                        if not hit: break
                        if not _hien_render(ob):
                            ga_ = loc + dn_ * 0.002; continue
                        che_ = not (ob.name == r.name or ob.name.startswith(r.name + "_"))
                        break
                    if che_:                                # đầu bị vật khác che
                        CHE_[r.name] = ob.name
                        continue
                    ys = []
                    for o in obs:
                        oe = o.evaluated_get(dg)
                        for c in oe.bound_box:
                            v = w2c(sc, CAM, oe.matrix_world @ Vector(c))
                            if v.z > 0.05: ys.append(v.y)
                    if not ys: continue
                    h_ = max(0.0, min(1.0, max(ys)) - max(0.0, min(ys)))
                    ds.append((round(h_, 3), r.name))
                ds.sort(reverse=True)
                mau_.append(ds)
            hs = sorted(m[0][0] if m else 0.0 for m in mau_)
            ai = mau_[1][0][1] if mau_[1] else "-"
            so = sorted(sum(1 for h_, _ in m if h_ >= 0.08) for m in mau_)[1]
            NGUOI[gid] = dict(dur=round(DUR[0], 3), h=hs[1], ai=ai, so=so)
            print(f"@@NGUOI {gid} {DUR[0]:.2f}s cao={hs[1]:.2f} ai={ai} so_nguoi={so}" + (f" che={CHE_}" if CHE_ else ""), flush=True)
            SONG.ket_thuc()
            if g.get("sau"): g["sau"]()
            continue
        if THU:                                             # chạy thử: dựng + chuyển động 3 thời điểm, không render
            try:
                for k in (0.0, 0.15, 0.5, 0.85, 0.999):
                    dat_khung(f0 + int(k * (f1 - f0)))
                print(f"@@OK {gid}", flush=True)
            except Exception as ex:
                import traceback; traceback.print_exc()
                print(f"@@LOI {gid} {ex}", flush=True)
            SONG.ket_thuc()
            if g.get("sau"): g["sau"]()
            continue
        if GIAI:                                            # dò chỗ đứng: dịch người xuyên tới ô gần nhất không chạm
            sys.path.insert(0, CONG_CU)
            import soi_xuyen as SX
            from mathutils.bvhtree import BVHTree
            bq = tuple(g.get("bo_qua", ())) + ("Khoi", "Lua", "HoiAm")
            co_dinh = set(g.get("co_dinh", ()))
            chu = {o.name: r.name for r in NHAN_VAT for o in SX._con_chau(r)}
            KS = [f0 + int(k * (f1 - f0)) for k in (0.15, 0.5, 0.85)]

            def loi():
                ds = []
                for F in KS:
                    dat_khung(F)
                    kq = SX.soi([r for r in NHAN_VAT if not r.hide_render], cam=None, bo_qua=bq, cam_tay=tuple(g.get("cam_tay", ())))
                    ds += [(x_[0], x_[1]) for x_ in kq["xuyen"] if not _chap(x_[0], x_[1], chap)]
                return ds

            def do_o(r, R_max):
                own = {o.name for o in SX._con_chau(r)}
                n_ = int(round(R_max / 0.15))
                o_ = sorted(((i * 0.15, j * 0.15) for i in range(-n_, n_ + 1) for j in range(-n_, n_ + 1)
                             if (i * i + j * j) * 0.0225 <= R_max ** 2 + 1e-6), key=lambda c: c[0] ** 2 + c[1] ** 2)
                data = []
                for F in KS:
                    dat_khung(F)
                    dg = bpy.context.evaluated_depsgraph_get()
                    vs, ps = [], []
                    for o in SX._con_chau(r):
                        if not SX._hien(o) or any(c_ in o.name for c_ in SX.CHAN) or any(b_ in o.name for b_ in bq): continue
                        oe = o.evaluated_get(dg); m_ = oe.to_mesh(); mw = oe.matrix_world
                        n0 = len(vs); vs += [mw @ v.co for v in m_.vertices]
                        ps += [tuple(n0 + i for i in p.vertices) for p in m_.polygons]; oe.to_mesh_clear()
                    if not ps: continue
                    lo = Vector([min(v[j] for v in vs) for j in range(3)]); hi = Vector([max(v[j] for v in vs) for j in range(3)])
                    kh = []
                    for o in sc.objects:
                        if o.type != 'MESH' or o.name in own or not SX._hien(o) or any(b_ in o.name for b_ in bq): continue
                        l2, h2 = SX._hop(o)
                        if (h2.x < lo.x - R_max or l2.x > hi.x + R_max or h2.y < lo.y - R_max or l2.y > hi.y + R_max
                                or h2.z < lo.z or l2.z > hi.z): continue
                        if any(_chap(p_, o.name, chap) for p_ in own): continue
                        t_, _ = SX._bvh_the_gioi(o, dg)
                        if t_: kh.append(t_)
                    p0 = r.location.copy()

                    def tua(x, y, z=p0.z, dg=dg):                 # mặt đỡ chân ngay dưới chỗ đứng
                        ok, loc, *_ = sc.ray_cast(dg, Vector((x, y, z + 0.05)), Vector((0, 0, -1)), distance=0.25)
                        return loc.z if ok else None
                    z0_ = tua(p0.x, p0.y)
                    sup = {c: (z0_ is None) or ((lambda z: z is not None and abs(z - z0_) < 0.04)(tua(p0.x + c[0], p0.y + c[1])))
                           for c in o_}
                    data.append((vs, ps, kh, sup))
                tot = None
                for c in o_:
                    if not all(d_[3][c] for d_ in data): continue
                    n = 0
                    for vs, ps, kh, sup in data:
                        off = Vector((c[0], c[1], 0))
                        tb = BVHTree.FromPolygons([v + off for v in vs], ps)
                        for t_ in kh:
                            n += len(tb.overlap(t_))
                        if tot and n >= tot[0]: break
                    if tot is None or n < tot[0]: tot = (n, c[0], c[1])
                    if n == 0: break
                return tot

            ds = loi(); n_dau = len(ds); da_thu = set()
            for vong in range(8):
                if not ds: break
                dem = {}
                for a, b in ds:
                    for x in (chu.get(a), chu.get(b)):
                        if x and x not in co_dinh and x not in da_thu: dem[x] = dem.get(x, 0) + 1
                if not dem: break
                nm = min(dem, key=lambda x: (_hang(x), -dem[x]))
                da_thu.add(nm)
                tot = do_o(ROOT[nm], 0.75 if _hang(nm) == 0 else 0.45)
                if tot and (tot[1] or tot[2]):
                    dich[nm] = [round(tot[1], 2), round(tot[2], 2)]
                    print(f"@@DICH {gid} {nm} {tot[1]:+.2f} {tot[2]:+.2f} còn {tot[0]}", flush=True)
                ds = loi()
            print(f"@@GIAI {gid} {n_dau} -> {len(ds)} {sorted(set(ds))[:6]}", flush=True)
            json.dump(DICH, open(DICH_F, "w", encoding="utf-8"), indent=0)
            SONG.ket_thuc()
            if g.get("sau"): g["sau"]()
            continue
        TC = arg("--thay-chu", "")                         # vật chữ (tên object) có lọt vào khung không: đổi chữ thì render lại góc nào
        if TC:
            from bpy_extras.object_utils import world_to_camera_view
            ob_tc = bpy.data.objects.get(TC)
            cha = {}
            def _ds(c_):
                for ch in c_.children: cha[ch.name] = c_; _ds(ch)
            _ds(sc.collection)
            def _an(o):
                if o is None or o.hide_render: return True
                for c_ in o.users_collection:
                    x = c_
                    while x is not None:
                        if x.hide_render: return True
                        x = cha.get(x.name)
                return False
            tot = 0
            for k in (0.05, 0.2, 0.35, 0.5, 0.65, 0.8, 0.95):
                dat_khung(f0 + int(k * (f1 - f0)))
                bpy.context.view_layer.update()
                if _an(ob_tc) or (ob_tc.parent is not None and _an(ob_tc.parent)): continue
                an_tam = [o for o in sc.objects if not o.hide_viewport and _an(o)]
                for o in an_tam: o.hide_viewport = True
                dg = bpy.context.evaluated_depsgraph_get()
                mw = ob_tc.matrix_world; bb = [Vector(v) for v in ob_tc.bound_box]
                lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
                cam_p = CAM.matrix_world.translation
                thay, xs = 0, []
                for fx in (0.1, 0.3, 0.5, 0.7, 0.9):
                    for fy in (0.25, 0.5, 0.75):
                        p_ = mw @ Vector((lo.x + fx * (hi.x - lo.x), lo.y + fy * (hi.y - lo.y), hi.z))
                        v_ = world_to_camera_view(sc, CAM, p_)
                        if v_.z <= 0 or not (0 <= v_.x <= 1 and 0 <= v_.y <= 1): continue
                        d_ = p_ - cam_p
                        ok, loc, nor, idx, hit, mt = sc.ray_cast(dg, cam_p, d_.normalized(), distance=d_.length + 0.2)
                        if not ok or hit.name in (ob_tc.name, ob_tc.parent.name if ob_tc.parent else "") or (loc - cam_p).length >= d_.length - 0.03:
                            thay += 1; xs.append(v_.x)
                for o in an_tam: o.hide_viewport = False
                if thay:
                    tot = max(tot, thay)
                    print(f"@@TC {gid} {k:.2f} {thay}/15 rong {max(xs) - min(xs):.2f} [{ob_tc.data.body}] chu {ob_tc.dimensions.x:.2f}m", flush=True)
            if tot: print(f"@@TCGOC {gid} {tot}", flush=True)
            SONG.ket_thuc()
            if g.get("sau"): g["sau"]()
            continue
        KM = "--khung-mat" in argv
        if SOI or KM:
            sys.path.insert(0, CONG_CU)
            import soi_xuyen, soi_khung_mat, soi_cham_san, soi_dau_than
            roots = [r for r in NHAN_VAT if not r.hide_render]
            # vai phụ dựng riêng trong tập (không nằm trong NHAN_VAT) cũng phải soi: tìm mọi gốc có con _Than + _Dau
            # (18/12/2026: người áo hồng lơ lửng giây 64 lọt bản Studio)
            _co = {r.name for r in roots}
            for o in sc.objects:
                if o.parent is None and o.name not in _co and not o.hide_render:
                    _ten = {c.name[len(o.name):].lstrip("_.") for c in o.children_recursive}
                    if {"Than", "Dau"} <= _ten or {"Torso", "Head"} <= _ten:
                        roots.append(o)
            print(f"@@NGUOI {gid} {len(roots)} nhân vật được soi", flush=True)
            for k in (0.15, 0.5, 0.85):
                dat_khung(f0 + int(k * (f1 - f0)))
                if KM:                                       # khung mặt: đầu tràn mép / mép cắt mặt / mặt chạm dải phụ đề
                    bpy.context.view_layer.update()
                    daus = [o for r in roots if not r.hide_render for o in r.children_recursive
                            if o.name.endswith("_Dau") and not o.hide_render]
                    lm = soi_khung_mat.soi(CAM, daus, scene=sc)
                    if lm:
                        print(f"@@KM {gid} {k:.2f} " + json.dumps([[a_, b_, c_] for a_, b_, c_ in lm], ensure_ascii=False), flush=True)
                    if not SOI: continue
                # vật đang ẩn khỏi ảnh render vẫn chặn tia ray_cast: tạm ẩn cả trong viewport cho phép soi che khỏi báo nhầm
                an_tam = [o for o in sc.objects if not o.hide_viewport and
                          (o.hide_render or any(c_.hide_render for c_ in o.users_collection))]
                for o in an_tam: o.hide_viewport = True
                kq = soi_xuyen.soi([r for r in roots if not r.hide_render], cam=CAM,
                                   bo_qua=tuple(g.get("bo_qua", ())) + ("Khoi", "Lua", "HoiAm"),
                                   cam_tay=tuple(g.get("cam_tay", ())))
                for o in an_tam: o.hide_viewport = False
                # chạm sàn (bài học tập 5): người/vật lơ lửng hoặc chìm >2 cm. Góc khai "bay" = ngoại lệ cố ý
                # (đang nhảy, rơi, treo); "dao_cu" = tên gốc đạo cụ cần soi thêm; "moi_vat" = soi mọi vật gốc trong khung
                dc_ = [o for o in sc.objects if o.parent is None and any(o.name.startswith(t) for t in g.get("dao_cu", ()))]
                ks = soi_cham_san.soi(roots, dao_cu=dc_, cam=CAM, moi_vat=bool(g.get("moi_vat")),
                                      bo_qua=("Khoi", "Lua", "HoiAm"),   # KHÔNG dùng bo_qua của góc: có mái/sàn đang đỡ người
                                      ngoai_le=tuple(g.get("bay", ())))
                if ks["lo_lung"] or ks["chim"]:
                    print(f"@@SAN {gid} {k:.2f} {json.dumps(ks, ensure_ascii=False)}", flush=True)
                # đầu rời thân (bài học tập 5): khe cổ–đầu, cổ–thân >1,2 cm sau khi áp tư thế + cử động
                kd = soi_dau_than.soi(roots, cam=CAM)
                if kd["roi"]:
                    print(f"@@DAU {gid} {k:.2f} {json.dumps(kd, ensure_ascii=False)}", flush=True)
                cn = [x for x in kq["xuyen"] if _chap(x[0], x[1], chap)]
                kq["xuyen"] = [x for x in kq["xuyen"] if not _chap(x[0], x[1], chap)]
                if cn: print(f"@@CHAPNHAN {gid} {k:.2f} {len(cn)}", flush=True)
                if kq["xuyen"] or kq["che"]:
                    print(f"@@SOI {gid} {k:.2f} {json.dumps(kq, ensure_ascii=False)}", flush=True)
            if SOI:                                          # đổi mặt lộ (bài học tập 5): ảnh mặt + độ quay mặt ở TỪNG khung
                import soi_doi_mat, soi_khoi, soi_giat, soi_cam_do
                chuoi, kh_, vt_ = [], {}, []
                # xuyên ở mỗi 6 khung (anh bắt tập 5, 18/12: tay chạm người khác, nằm xuyên võng, bụi cây xuyên chân lọt
                # giữa 3 khung mẫu), vật cảnh xuyên nhau, đạo cụ lời kể nhắc + tay cầm không khí
                bq_ = tuple(g.get("bo_qua", ())) + ("Khoi", "Lua", "HoiAm")
                ct_ = tuple(g.get("cam_tay", ()))
                can_, thieu_ = soi_cam_do.tu_trong_loi([w["w"] for w in TU if t0 <= w["t"] < t1], DO_VAT)
                xu_, do_, canh_, san_ = {}, [], [], {}
                dc_ = [o for o in sc.objects if o.parent is None and any(o.name.startswith(t) for t in g.get("dao_cu", ()))]
                for F in range(f0, f1):
                    dat_khung(F)
                    if (F - f0) % 6 == 3 or F == f0:
                        an_tam = [o for o in sc.objects if not o.hide_viewport and
                                  (o.hide_render or any(c_.hide_render for c_ in o.users_collection))]
                        for o in an_tam: o.hide_viewport = True
                        if F == f0:
                            canh_ = [x for x in soi_xuyen.soi_canh(CAM, bq_, roots) if not _chap(x[0], x[1], chap)]
                        for a_, b_, n_, d_ in soi_xuyen.soi(roots, cam=None, bo_qua=bq_, cam_tay=ct_)["xuyen"]:
                            if not _chap(a_, b_, chap):
                                x_ = xu_.setdefault((a_, b_), [F, 0, d_]); x_[1] += 1; x_[2] = max(x_[2], d_)
                        do_.append(soi_cam_do.doc(roots, CAM, can_))
                        # chạm sàn mỗi 6 khung (lơ lửng giữa góc lọt 3 khung mẫu 15/50/85%: bản Studio 18/12/2026)
                        ks_ = soi_cham_san.soi(roots, dao_cu=dc_, cam=CAM, moi_vat=bool(g.get("moi_vat")),
                                               bo_qua=("Khoi", "Lua", "HoiAm"), ngoai_le=tuple(g.get("bay", ())))
                        for loai_ in ("lo_lung", "chim"):
                            for x_ in ks_[loai_]:
                                v_ = san_.setdefault((loai_, x_[0], x_[1]), [F, 0, 0.0]); v_[1] += 1
                                v_[2] = max(v_[2], abs(x_[2]))
                        for o in an_tam: o.hide_viewport = False
                    chuoi.append(soi_doi_mat.doc_mat(roots, CAM))
                    vt_.append(soi_giat.doc_vi_tri(roots))      # giật, vọt lên rồi rơi, nhảy cóc (tập 5, 18/12/2026)
                    # tay/chân một khối + không loang màu (anh chốt 17/12/2026): soi MỌI khung vì gối chỉ gập giữa bước
                    for t_, loai_, ct_ in soi_khoi.soi(roots, vat_lieu=(F == f0)):
                        kh_.setdefault((t_, loai_, ct_.split(" lệch")[0]), [F, 0, ct_])[1] += 1
                for (a_, b_), (F_, n_, d_) in xu_.items():
                    print(f"@@XUYEN {gid} khung {F_} (+{n_ - 1} mẫu) {a_} <-> {b_} sâu {d_} cm", flush=True)
                for (loai_, ai_, bp_), (F_, n_, d_) in san_.items():
                    print(f"@@SAN6 {gid} {loai_} khung {F_} (+{n_ - 1} mẫu) {ai_} {bp_} {d_ * 100:.1f} cm", flush=True)
                for a_, b_, d_ in canh_:
                    print(f"@@XUYEN_CANH {gid} {a_} <-> {b_} sâu {d_} cm", flush=True)
                for loai_, ai_, ct_ in soi_cam_do.kiem(do_, can_, thieu_, tay_khong=tuple(g.get("tay_khong", ()))):
                    print(f"@@DO {gid} {loai_} {ai_}: {ct_}", flush=True)
                for t_, i_, loai_, ct_ in soi_giat.kiem(vt_, bo_qua=tuple(g.get("bay", ()))):
                    print(f"@@GIAT {gid} {loai_} khung {f0 + i_} ({(i_ + 0.5) / max(1, f1 - f0):.2f}) {t_}: {ct_}", flush=True)
                for (t_, loai_, _), (F_, n_, ct_) in kh_.items():
                    print(f"@@KHOI {gid} {loai_} khung {F_} (+{n_ - 1} khung) {t_}: {ct_}", flush=True)
                for t_, i_, mo_, loai_ in soi_doi_mat.kiem(chuoi, fps=FPS):
                    print(f"@@MAT {gid} {loai_} khung {f0 + i_} ({(i_ + 0.5) / max(1, f1 - f0):.2f}) {t_}: {mo_}", flush=True)
            SONG.ket_thuc()
            if g.get("sau"): g["sau"]()
            continue
        if gid not in phoi or "--do-lai" in argv:          # phơi sáng: đo một lần ở giữa góc, lưu lại
            dat_khung(fm)
            sc.view_settings.exposure = -0.1
            if hk: hk.inputs['Saturation'].default_value = W.BAO_HOA
            e, l, bh = W.tu_phoi_sang(g.get("muc", 0.49))
            phoi[gid] = dict(expo=round(e, 3), sat=round(bh, 3))
            json.dump(phoi, open(PHOI, "w", encoding="utf-8"), indent=1)
        sc.view_settings.exposure = phoi[gid]["expo"]
        if hk: hk.inputs['Saturation'].default_value = phoi[gid]["sat"]
        if ANH:
            dat_khung(fm)
            od = os.path.join(QUAY, "anh" if "--u" not in argv else f"anh_u{int(arg('--u', 0.5) * 100)}"); os.makedirs(od, exist_ok=True)
            t_ = time.time()
            _render(os.path.join(od, f"{gid}.png"), RES, MAU)
            print(f"@@ANH {gid} {time.time() - t_:.1f}s expo={phoi[gid]['expo']}", flush=True)
        if PHIM:
            od = os.path.join(QUAY, f"khung{RES}", gid); os.makedirs(od, exist_ok=True)
            t_ = time.time(); m = 0; t_dk = 0.0
            if "--hoat" in argv:                            # render cả góc một lệnh (giữ engine giữa các khung, nhanh hơn)
                m = sum(1 for F in range(f0, f1) if not os.path.exists(os.path.join(od, f"{F:05d}.png")))
                r_ = sc.render
                if RES: r_.resolution_x, r_.resolution_y = RES, RES * 16 // 9
                if MAU: sc.eevee.taa_render_samples = MAU
                r_.use_overwrite = False; r_.use_placeholder = False
                r_.filepath = os.path.join(od, "#####")
                sc.frame_start, sc.frame_end = f0, f1 - 1

                def _h(scene, *a_):
                    dat_khung(scene.frame_current)
                bpy.app.handlers.frame_change_pre.append(_h)
                try:
                    if m: bpy.ops.render.render(animation=True)
                finally:
                    bpy.app.handlers.frame_change_pre.remove(_h)
                so_khung += m
                print(f"@@PHIM {gid} {m} khung {time.time() - t_:.1f}s (một lệnh)", flush=True)
                SONG.ket_thuc()
                if g.get("sau"): g["sau"]()
                continue
            for F in range(f0, f1):
                out = os.path.join(od, f"{F:05d}.png")
                if os.path.exists(out): continue
                sc.frame_current = F
                ta_ = time.time(); dat_khung(F); t_dk += time.time() - ta_
                _render(out, RES, MAU); m += 1
            so_khung += m
            print(f"@@PHIM {gid} {m} khung {time.time() - t_:.1f}s (dựng {t_dk:.1f}s)", flush=True)
        SONG.ket_thuc()
        if g.get("sau"): g["sau"]()
    if NGUOI:
        json.dump(NGUOI, open(os.path.join(QUAY, "nguoi.json"), "w", encoding="utf-8"), indent=0)
    print(f"@@XONG {time.time() - t_bat:.0f}s {so_khung} khung", flush=True)
