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
    if who == "trom":
        T.dat_mat_trom(P[r.name], kind)
    else:
        NV.set_face(P[r.name], who, kind)


NOI_NOW = set()


def noi(r, t, seq=("noi_a", "thuong", "noi_o", "noi_a", "cuoi_nhe", "noi_a", "thuong")):
    mat(r, seq[int(t * 5.0) % len(seq)])
    NOI_NOW.add(P[r.name]["Dau"].name)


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

    def apply(self, T_):
        tau = 2 * math.pi
        for c in self.nv:
            p, ph, r = c["p"], c["ph"], c["r"]
            a = ph * tau
            dau_ob = p["Dau"]
            noi_ = dau_ob.name in NOI_NOW
            yaw = 5.0 * math.sin(tau * 0.11 * T_ + a) + 3.0 * math.sin(tau * 0.29 * T_ + 2.3 * a)
            pit = 2.5 * math.sin(tau * 0.19 * T_ + 1.7 * a)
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
                else:
                    self.add(ta, "rotation_euler", 0, R_(3.0 * math.sin(tau * 0.33 * T_ + a + (0 if sg > 0 else 1.9))))
            self.add(r, "rotation_euler", 2, R_(1.4 * math.sin(tau * 0.07 * T_ + a)))
            node = c["node"]
            if node is not None and node.image is not None:
                Pp = 2.6 + 1.8 * ph
                if ((T_ + ph * 7.0) % Pp) < 0.125:
                    wk = _who_kind(node.image.name)
                    if wk and wk[1].split("+")[0] not in KHONG_CHOP:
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
    SONG.add(parts["Chan_T"], "rotation_euler", 0, R_(-amp * a * w))
    SONG.add(parts["Chan_P"], "rotation_euler", 0, R_(amp * a * w))
    kT, kP = parts.get("OngChan_T"), parts.get("OngChan_P")
    if kT is not None and kT.type != 'EMPTY' and kP is not None:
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
    bob = 0.75 * nay * math.sin(ph) ** 2 * w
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

        def dat_khung(F, f0=f0, f1=f1, anim=anim, spec=spec, dich=dich, goc_dat=goc_dat):
            u = (F - f0 + 0.5) / (f1 - f0)
            SONG.undo()
            NOI_NOW.clear()
            for nm in dich: ROOT[nm].location = goc_dat[nm].copy()
            if anim: anim(u, (F - f0) / FPS)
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
                    kq = SX.soi([r for r in NHAN_VAT if not r.hide_render], cam=None, bo_qua=bq)
                    ds += [(a, b) for a, b, n in kq["xuyen"] if not _chap(a, b, chap)]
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
                                   bo_qua=tuple(g.get("bo_qua", ())) + ("Khoi", "Lua", "HoiAm"))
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
