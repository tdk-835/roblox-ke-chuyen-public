"""Soi KHỐI NHÂN VẬT kiểu Roblox/kênh mẫu trước khi render (anh chốt 17/12/2026 sau tập 5).

Anh xem tập 5 và đòi ba điều, mắt soát dễ bỏ sót ở cỡ điện thoại nên đo bằng số:
  1. "a muốn làm tay như video của kênh mẫu một khối thôi ko bẻ nữa"
     -> BE_TAY: cẳng tay (CangTay / ForeArm / LowerArm) lệch hướng so với bắp tay (Tay / UpperArm) > 2°.
  2. "sửa lại dáng đi cũng giống kênh mẫu kiểu roblox ý ko gập chân"
     -> BE_CHAN: cẳng chân (OngChan / LowerLeg / Shin) lệch hướng so với đùi (Chan / UpperLeg) > 2°.
     Đi kiểu Roblox = cả chân đung đưa từ hông, gối luôn thẳng; ngồi = đùi và cẳng chân cùng chĩa ra trước.
  3. "a ko muốn khối bị loang màu sang nhau" / "màu của mình bị loang kênh mẫu thì ko"
     -> LOANG: vật liệu khối nhân vật có nút làm màu loang giữa các khối: Ambient Occlusion, Vertex/Color
        Attribute, Layer Weight, Fresnel, Geometry (Pointiness), Bevel… nằm trên đường dẫn tới Material Output.
        Mỗi khối Roblox một màu phẳng; ranh giới màu giữa áo, quần, giày phải sắc như kênh mẫu.
        (Ảnh mặt dán trên đầu và họa tiết áo bằng ảnh thì được: chỉ báo các nút kể trên.)
        Vật liệu phẳng rồi mà ảnh vẫn loang tối ở chân, dưới gấu váy (tập 5, 18/12/2026 00:12) = bóng gián tiếp
        Eevee Fast GI: cũng báo LOANG khi scene.eevee.use_fast_gi còn bật.
  5. "trang phục chỉ nằm trong khoảng người ko thừa ra ngoài ... kể cả mặc váy" -> THUA: quần áo, váy, bo tay áo,
     giày thò ra ngoài khối thân/bắp tay/đùi > 0,5 cm (đồ đội đầu, kính, túi không tính).
     "cho đầu dính hẳn vào thân đi ko đc thừa cổ ra" -> CO_LO: đầu cách đỉnh thân > 0,5 cm, hoặc cổ còn hiện.
     Tóc giữ khối 3D như cũ ("a vẫn muốn tóc như cũ ko dính vào đầu", 23:51), chỉ không được bay lệch như
     tóc giả -> TOC_BAY: chỏm tóc lệch tâm trái/phải > 4 cm so với đầu, hoặc hở khỏi đầu.
  4. "tay chỉ chia ra màu quần áo với màu tay thôi ko cần mấy các vệt vệt vân vân ở tay";
     "chân ... mặc quần thì sẽ có màu quần và giày dép, nếu mặc váy thì màu váy rồi da chân xong đến giày dép"
     -> VAN: tay/chân có Base Color hoặc Normal nối từ nút (ảnh, nhiễu, sóng...) thay vì một màu.
     -> NHIEU_MAU: một tay quá 2 màu (tay áo + da), một chân quá 3 màu (quần + giày; váy/quần đùi + da + giày).

Chạy độc lập (cảnh đã keyframe sẵn trong .blend):
  blender -b canh.blend --factory-startup -P soi_khoi.py -- --nhan-vat Kay,Me,DAN_ --khung 1,48,96
    --nhan-vat  tên (hoặc tiền tố) object GỐC từng nhân vật
    --khung     các khung cần soi (nên soi MỌI khung có đi/động tác: gập gối thường chỉ lộ giữa bước)
    --nguong    góc lệch cho phép, độ (mặc định 2)
  Thử nhanh không cần file: blender -b --factory-startup -P soi_khoi.py -- --tu-thu

Dùng trong script quay (mau-tap-2 đã gọi sẵn trong --soi, dòng @@KHOI):
  import soi_khoi
  kq = soi_khoi.soi([kay_root, me_root])          # gọi ở từng khung
  # kq = [(tên nhân vật, "BE_TAY" | "BE_CHAN" | "LOANG" | "VAN" | "NHIEU_MAU" | "THUA" | "CO_LO" | "TOC_BAY", chi tiết), ...]

Cách sửa:
  BE_TAY / BE_CHAN: để khớp khuỷu, gối = 0 mọi khung; động tác dồn lên vai, hông. Bộ máy mau-tap-2 có cờ
    TAY_MOT_KHOI, CHAN_MOT_KHOI (dong_co_tap2.py) tự làm việc này (đi không gập gối, thân giữ độ cao đều).
    Tốt nhất dựng tay, chân mỗi bên MỘT khối liền (không tách cẳng).
  LOANG: bỏ nút đó khỏi vật liệu (mau-tap-2: KHONG_AO = True trong lib/nhan_vat_cau40.py), Base Color nối
    thẳng một màu. Xong soi lại.
"""
import sys
import bpy
from mathutils import Vector

NGUONG = 2.0
CAP = {  # khúc dưới -> các tên khúc trên (theo HẬU TỐ tên, bỏ _T/_P/_L/_R)
    "BE_TAY": (("CangTay", "ForeArm", "LowerArm"), ("Tay", "UpperArm", "Arm")),
    "BE_CHAN": (("OngChan", "LowerLeg", "Shin"), ("Chan", "UpperLeg", "Thigh", "Leg")),
}
BEN = ("_T", "_P", "_L", "_R", "Left", "Right")
NUT_LOANG = {
    "AMBIENT_OCCLUSION": "Ambient Occlusion", "VERTEX_COLOR": "Color Attribute", "ATTRIBUTE": "Attribute",
    "LAYER_WEIGHT": "Layer Weight", "FRESNEL": "Fresnel", "NEW_GEOMETRY": "Geometry", "BEVEL": "Bevel",
}


def _con_chau(ob):
    out = [ob]
    for c in ob.children:
        out += _con_chau(c)
    return out


def _cua(r):
    """mọi object của nhân vật: con cháu của gốc + object mang tên gốc làm tiền tố (OngChan có khi không gắn cha)"""
    s = {o.name: o for o in _con_chau(r)}
    pre = r.name + "_"
    for o in bpy.data.objects:
        if o.name.startswith(pre):
            s.setdefault(o.name, o)
    return list(s.values())


def _hau_to(r, o):
    h = o.name[len(r.name):].lstrip("_.") if o.name.startswith(r.name) else o.name
    return h


def _tach_ben(h):
    for b in BEN:
        if h.endswith(b):
            return h[: -len(b)], b
    return h, ""


def _lech(a, b):
    qa = a.matrix_world.to_3x3().normalized().to_quaternion()
    qb = b.matrix_world.to_3x3().normalized().to_quaternion()
    import math
    return math.degrees(qa.rotation_difference(qb).angle)


def _hien(o):
    return not o.hide_render and o.visible_get() and not any(c.hide_render for c in o.users_collection)


def soi_be(roots, nguong=NGUONG):
    out = []
    for r in roots:
        obs = [o for o in _cua(r) if _hien(o) or o.type == 'EMPTY']
        theo = {}
        for o in obs:
            goc, ben = _tach_ben(_hau_to(r, o))
            theo[(goc, ben)] = o
        for loai, (duoi, tren) in CAP.items():
            for (goc, ben), o in theo.items():
                if goc not in duoi:
                    continue
                cha = next((theo[(t, ben)] for t in tren if (t, ben) in theo), None)
                if cha is None:
                    continue
                g = _lech(cha, o)
                if g > nguong:
                    out.append((r.name, loai, f"{o.name} lệch {g:.0f}° so với {cha.name}"))
    return out


def _nguoc(node, tree, seen):
    for inp in node.inputs:
        for l in inp.links:
            n = l.from_node
            if n.name in seen:
                continue
            seen.add(n.name)
            yield n
            if n.type == 'GROUP' and n.node_tree is not None:
                for m in n.node_tree.nodes:
                    yield m
            yield from _nguoc(n, tree, seen)


def soi_loang(roots):
    out, xong = [], set()
    for r in roots:
        for o in _cua(r):
            if o.type != 'MESH' or not _hien(o):
                continue
            for sl in o.material_slots:
                m = sl.material
                if m is None or m.node_tree is None or m.name in xong:
                    continue
                xong.add(m.name)
                ra = [n for n in m.node_tree.nodes if n.type == 'OUTPUT_MATERIAL']
                gap = set()
                for n0 in ra:
                    for n in _nguoc(n0, m.node_tree, set()):
                        if n.type in NUT_LOANG:
                            gap.add(NUT_LOANG[n.type])
                if gap:
                    out.append((r.name, "LOANG", f"vật liệu {m.name} ({o.name}) có nút {', '.join(sorted(gap))}"))
    return out


def _mau_vl(m):
    """(màu phẳng, có vân?) của vật liệu: vân = Base Color hay Normal nối từ nút khác (ảnh, nhiễu, sóng, trộn...)"""
    if m.node_tree is None:
        return tuple(round(x, 2) for x in m.diffuse_color[:3]), False
    b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        return None, True
    van = b.inputs['Base Color'].is_linked or b.inputs['Normal'].is_linked
    return tuple(round(x, 2) for x in b.inputs['Base Color'].default_value[:3]), van


def soi_mau(roots, toi_da_tay=2, toi_da_chan=3):
    """VAN: tay/chân có vệt, vân, gân (Base Color/Normal không phẳng).
    NHIEU_MAU: một tay quá 2 màu (tay áo + da), một chân quá 3 màu (quần + giày; váy/quần đùi: + da chân).
    Anh chốt 17/12/2026: "tay chỉ chia ra màu quần áo với màu tay thôi ko cần mấy các vệt vệt vân vân ở tay";
    "chân ... mặc quần thì sẽ có màu quần và giày dép, nếu mặc váy thì màu váy rồi da chân xong đến giày dép"."""
    out = []
    for r in roots:
        obs = [o for o in _cua(r) if o.type == 'MESH' and _hien(o)]
        theo = {}
        for o in obs:
            goc, ben = _tach_ben(_hau_to(r, o).split(".")[0])
            theo.setdefault((goc, ben), []).append(o)
        for loai, (duoi, tren) in CAP.items():
            chan = loai == "BE_CHAN"
            for ben in BEN:
                nhom = []
                for t in duoi + tren:
                    for o in theo.get((t, ben), []):
                        nhom += [x for x in [o] + list(o.children_recursive)
                                 if x.type == 'MESH' and _hien(x) and x.name.startswith(r.name)]
                if not nhom:
                    continue
                mau, van = set(), set()
                for o in {x.name: x for x in nhom}.values():
                    dung = {pg.material_index for pg in o.data.polygons}
                    for i in dung:
                        if i >= len(o.material_slots) or o.material_slots[i].material is None:
                            continue
                        m = o.material_slots[i].material
                        c, v = _mau_vl(m)
                        if v:
                            van.add(m.name)
                        if c is not None and not any(max(abs(a - b) for a, b in zip(c, c2)) <= 0.02 for c2 in mau):
                            mau.add(c)
                ten = ("chân" if chan else "tay") + ben
                if van:
                    out.append((r.name, "VAN", f"{ten} có vệt/vân: {', '.join(sorted(van))}"))
                if len(mau) > (toi_da_chan if chan else toi_da_tay):
                    out.append((r.name, "NHIEU_MAU", f"{ten} có {len(mau)} màu (tối đa {toi_da_chan if chan else toi_da_tay})"))
    return out


TOC_LECH = 0.04      # tóc lệch tâm sang trái/phải quá 4 cm (tóc rẽ ngôi lệch vẫn được) so với đầu = đội lệch như tóc giả
PHU_KIEN = ("Toc", "Hair", "Mu", "Non", "Hat", "Kinh", "Cam", "BitMat", "Tui", "Bag")
THUA_CHO_PHEP = 0.005


def _hop_chinh(o):
    me = o.data
    dt = {}
    for pg in me.polygons:
        dt[pg.material_index] = dt.get(pg.material_index, 0.0) + pg.area
    if not dt:
        return None
    ch = max(dt, key=dt.get)
    vs = {i for pg in me.polygons if pg.material_index == ch for i in pg.vertices}
    xs = [me.vertices[i].co.x for i in vs]
    ys = [me.vertices[i].co.y for i in vs]
    return min(xs), max(xs), min(ys), max(ys)


def _thua(o, hop, M_=None):
    x0, x1, y0, y1 = hop
    t = 0.0
    for v in o.data.vertices:
        c = M_ @ v.co if M_ is not None else v.co
        t = max(t, x0 - c.x, c.x - x1, y0 - c.y, c.y - y1)
    return t


def soi_thua(roots, cho_phep=THUA_CHO_PHEP):
    """THUA: quần áo, váy, bo tay áo, giày thò ra ngoài khối người (thân, bắp tay, đùi) > 0,5 cm. Anh chốt 17/12/2026:
    "trang phcuj chỉ nằm trong khoảng người ko thừa ra ngoài có nghĩa kể cả mặc vãy cũng như mặc quần áo nó chỉ dính
    vào người thôi". Khung = mặt x, y của vật liệu chính khối trên (thân, bắp tay, đùi); cẳng tay, cẳng chân, giày đo
    bằng khung khúc trên. Đồ đội đầu, kính, túi không tính.
    CO_LO: đầu cách đỉnh thân > 0,5 cm hoặc cổ còn hiện ("cho đầu dính hẳn vào thân đi ko đc thừa cổ ra")."""
    out = []
    for r in roots:
        con = [o for o in _con_chau(r) if o.type == 'MESH' and _hien(o)]
        theo = {}
        for o in con:
            goc, ben = _tach_ben(_hau_to(r, o))
            theo[(goc, ben)] = o
        than = next((theo[(t, "")] for t in ("Than", "Torso") if (t, "") in theo), None)
        loi = []
        for (goc, ben), up in theo.items():
            for duoi, tren in CAP.values():
                if goc not in tren:
                    continue
                hop = _hop_chinh(up)
                if hop is None:
                    continue
                loi.append((up.name, _thua(up, hop)))
                for d in duoi:
                    dw = theo.get((d, ben))
                    if dw is not None:
                        loi.append((dw.name, _thua(dw, hop)))
        if than is not None:
            hop = _hop_chinh(than)
            if hop is not None:
                loi.append((than.name, _thua(than, hop)))
                loi_ = {n for d_, t_ in CAP.values() for n in d_ + t_}
                ban = {id(o) for (g_, _b), o in theo.items() if g_ in loi_}
                for o in con:
                    h = _hau_to(r, o)
                    if (id(o) in ban and o is not than) or o is than or any(t in h for t in PHU_KIEN) \
                            or _tach_ben(h)[0] in ("Co", "Neck", "Dau", "Head") or (o.parent is not than and not (o.parent is r and any(t in h for t in ("Vay", "Ao", "Quan", "Skirt", "Dress")))) \
                            or not o.name.startswith(r.name):          # đồ cầm, đạo cụ gắn vào người: không tính
                        continue
                    loi.append((o.name, _thua(o, hop, than.matrix_world.inverted() @ o.matrix_world)))
        for ten, t in loi:
            if t > cho_phep:
                out.append((r.name, "THUA", f"{ten} thò ra ngoài khối người {t * 100:.1f} cm"))
        dau = next((theo[(t, "")] for t in ("Dau", "Head") if (t, "") in theo), None)
        if dau is not None:          # TOC_BAY: tóc lệch khỏi đầu như tóc giả đội lệch, hoặc hở khỏi đầu
            bb = [Vector(c) for c in dau.bound_box]
            hx0, hx1 = min(v.x for v in bb), max(v.x for v in bb)
            hy0, hy1 = min(v.y for v in bb), max(v.y for v in bb)
            hz1 = max(v.z for v in bb)
            for o in con:
                if not any(t in _hau_to(r, o) for t in ("Toc", "Hair")):
                    continue
                M_ = dau.matrix_world.inverted() @ o.matrix_world
                vs = [M_ @ v.co for v in o.data.vertices]
                if not vs:
                    continue
                vt = [v for v in vs if v.z > hz1 - 0.02] or vs        # phần chỏm tóc trên đầu
                lx = (min(v.x for v in vt) + max(v.x for v in vt)) / 2 - (hx0 + hx1) / 2
                ly = (min(v.y for v in vt) + max(v.y for v in vt)) / 2 - (hy0 + hy1) / 2
                if abs(lx) > TOC_LECH:
                    out.append((r.name, "TOC_BAY", f"{o.name} lệch sang bên {abs(lx) * 100:.1f} cm so với đầu"))
                if min(v.z for v in vs) > hz1 + 0.005:
                    out.append((r.name, "TOC_BAY", f"{o.name} hở khỏi đầu (lơ lửng trên đỉnh)"))
        co = next((theo[(t, "")] for t in ("Co", "Neck") if (t, "") in theo), None)
        if dau is not None and than is not None and (than.matrix_world.to_3x3() @ Vector((0, 0, 1))).normalized().z > 0.7:
            day = min((dau.matrix_world @ Vector(c)).z for c in dau.bound_box)
            dinh = max((than.matrix_world @ Vector(c)).z for c in than.bound_box)
            if day - dinh > cho_phep:
                out.append((r.name, "CO_LO", f"đầu cách đỉnh thân {(day - dinh) * 100:.1f} cm (lộ cổ)"))
            elif co is not None:
                out.append((r.name, "CO_LO", f"cổ {co.name} còn hiện"))
    return out


VAY_TEN = ("Vay", "Skirt", "Dress", "Dam")


def _la_vay(ten):
    return any(t in ten for t in VAY_TEN) or any(t in ten.lower() for t in ("vay", "skirt"))


def soi_vay(roots):
    """VAY_CHIA: váy bị chia đôi (anh bắt tập 5, 18/12/2026: "lỗi vãy bị chia đôi kìa"). Váy dán thành hai mảnh trên
    hai ống chân (hoặc vẽ màu váy lên khối chân) thì giữa hai chân lộ khe tối, nhìn như hai ống quần.
    Váy phải là MỘT khối riêng tên <người>_Vay phủ kín khe giữa hai chân (vẫn mỏng, sát người, có gấu)."""
    out = []
    for r in roots:
        con = [o for o in _cua(r) if o.type == 'MESH' and _hien(o)]
        theo = {}
        for o in con:
            theo[_tach_ben(_hau_to(r, o))] = o
        than = next((theo[(t, "")] for t in ("Than", "Torso") if (t, "") in theo), None)
        chan = [o for (g, b), o in theo.items() if g in ("Chan", "UpperLeg", "Thigh", "Leg") and b]
        vay = [o for o in con if _la_vay(_hau_to(r, o)) and o not in chan]
        ve = [o.name for o in chan + [o for (g, b), o in theo.items() if g in ("OngChan", "LowerLeg", "Shin")]
              if any(m is not None and _la_vay(m.name) for m in o.data.materials)]
        if not vay and not ve:
            continue
        if not vay:
            out.append((r.name, "VAY_CHIA", f"váy vẽ trên khối chân ({', '.join(ve)}): giữa hai chân hở, nhìn như váy chia đôi; "
                                            f"làm váy một khối riêng {r.name}_Vay phủ cả hai chân"))
            continue
        if than is None or len(chan) < 2:
            continue
        M = than.matrix_world.inverted()

        def xs(o):
            Mo = M @ o.matrix_world
            return [(Mo @ v.co).x for v in o.data.vertices]
        c = sorted(chan, key=lambda o: sum(xs(o)) / max(1, len(o.data.vertices)))
        trong_t, trong_p = max(xs(c[0])), min(xs(c[-1]))
        xc = (trong_t + trong_p) / 2
        phu = False
        for o in vay:
            Mo = M @ o.matrix_world
            vs = [Mo @ v.co for v in o.data.vertices]
            for pg in o.data.polygons:
                px = [vs[i].x for i in pg.vertices]
                if min(px) <= xc <= max(px):
                    phu = True
                    break
            if phu:
                break
        if not phu:
            out.append((r.name, "VAY_CHIA", f"váy {', '.join(o.name for o in vay)} không phủ khe giữa hai chân "
                                            f"(hở {max(0.0, trong_p - trong_t) * 100:.1f} cm): váy bị chia đôi"))
    return out


def soi_den(scene=None):
    """LOANG do ÁNH SÁNG (anh 18/12/2026: "chân vẫn bị loang màu"): vật liệu đã phẳng mà ảnh vẫn có vệt tối loang
    dưới gấu váy, giữa hai chân, chỗ giáp khối = bóng gián tiếp màn hình của Eevee (Fast GI / horizon scan).
    Báo khi cảnh render bằng Eevee mà Fast GI còn bật."""
    sc = scene or bpy.context.scene
    e = getattr(sc, "eevee", None)
    if sc.render.engine.startswith("BLENDER_EEVEE") and e is not None and getattr(e, "use_fast_gi", False):
        return [("(cảnh)", "LOANG", "Eevee Fast GI đang bật: tối loang chỗ giáp khối (gấu váy, giữa hai chân); tắt scene.eevee.use_fast_gi")]
    return []


def soi(roots, nguong=NGUONG, vat_lieu=True):
    return soi_be(roots, nguong) + ((soi_loang(roots) + soi_mau(roots) + soi_thua(roots) + soi_vay(roots) + soi_den())
                                    if vat_lieu else [])


# ---------------------------------------------------------------- chạy độc lập
def _args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    d = {}
    i = 0
    while i < len(a):
        if a[i].startswith("--"):
            k = a[i][2:]
            if i + 1 < len(a) and not a[i + 1].startswith("--"):
                d[k] = a[i + 1]; i += 2
            else:
                d[k] = True; i += 1
        else:
            i += 1
    return d


def _tim_goc(ten):
    out = []
    for t in ten.split(","):
        t = t.strip()
        if not t:
            continue
        o = bpy.data.objects.get(t)
        if o is not None:
            out.append(o); continue
        out += [o for o in bpy.data.objects if o.name.startswith(t) and (o.parent is None or not o.parent.name.startswith(t))]
    return out


def _khoi(ten, size, loc, parent=None, mat=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    o = bpy.context.active_object
    o.name = ten
    o.scale = size
    bpy.ops.object.transform_apply(scale=True)
    o.location = loc
    if parent is not None:
        o.parent = parent
    if mat is not None:
        o.data.materials.append(mat)
    return o


def _mat(ten, ao=False):
    m = bpy.data.materials.new(ten)
    m.use_nodes = True
    nt = m.node_tree
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    if ao:
        a = nt.nodes.new("ShaderNodeAmbientOcclusion")
        mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
        nt.links.new(a.outputs["AO"], mx.inputs[0])
        nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    return m


def _avatar(ten, x, mat):
    import math
    r = bpy.data.objects.new(ten, None); bpy.context.collection.objects.link(r)
    r.location = (x, 0, 0)
    _khoi(ten + "_Than", (0.6, 0.3, 0.6), (0, 0, 1.2), r, mat)
    for b, sx in (("T", -0.4), ("P", 0.4)):
        t = _khoi(ten + "_Tay_" + b, (0.2, 0.2, 0.35), (sx, 0, 1.3), r, mat)
        _khoi(ten + "_CangTay_" + b, (0.2, 0.2, 0.3), (0, 0, -0.3), t, mat)
        c = _khoi(ten + "_Chan_" + b, (0.25, 0.25, 0.4), (sx / 2, 0, 0.7), r, mat)
        _khoi(ten + "_OngChan_" + b, (0.25, 0.25, 0.4), (0, 0, -0.4), c, mat)
    return r


def tu_thu():
    import math
    bpy.ops.wm.read_factory_settings(use_empty=True)
    phang, ao = _mat("Phang"), _mat("CoAO", ao=True)
    tot = _avatar("Tot", 0, phang)                      # tư thế gốc, màu phẳng
    di = _avatar("DiThang", 3, phang)                    # đi kiểu Roblox: cả chân xoay từ hông, gối thẳng
    bpy.data.objects["DiThang_Chan_T"].rotation_euler[0] = math.radians(30)
    bpy.data.objects["DiThang_Tay_P"].rotation_euler[0] = math.radians(-40)
    be = _avatar("BeTay", 6, phang)
    bpy.data.objects["BeTay_CangTay_P"].rotation_euler[0] = math.radians(-60)
    gap = _avatar("GapGoi", 9, phang)
    bpy.data.objects["GapGoi_Chan_T"].rotation_euler[0] = math.radians(-25)
    bpy.data.objects["GapGoi_OngChan_T"].rotation_euler[0] = math.radians(35)
    loang = _avatar("Loang", 12, ao)
    van = _avatar("VanTay", 15, phang)
    mv = _mat("Van")
    nt = mv.node_tree
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nt.links.new(nz.outputs["Color"], next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"])
    bpy.data.objects["VanTay_CangTay_T"].data.materials[0] = mv
    ba = _avatar("BaMau", 18, phang)
    for i, cc in enumerate(((1, 0, 0), (0, 1, 0))):
        mm = _mat(f"Mau{i}")
        next(n for n in mm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].default_value = (*cc, 1)
        bpy.data.objects[("BaMau_CangTay_P", "BaMau_Tay_P")[i]].data.materials[0] = mm
    vay = _avatar("Vay", 21, phang)
    _khoi("Vay_Vay", (0.9, 0.45, 0.3), (0, 0, 0.8), vay, phang)          # váy xòe rộng hơn thân 0,6 m
    co = _avatar("CoLo", 24, phang)
    _khoi("CoLo_Co", (0.15, 0.15, 0.1), (0, 0, 1.55), co, phang)
    _khoi("CoLo_Dau", (0.4, 0.4, 0.4), (0, 0, 1.85), co, phang)          # đáy đầu 1,65; đỉnh thân 1,5
    tb = _avatar("TocBay", 27, phang)
    d_ = _khoi("TocBay_Dau", (0.4, 0.4, 0.4), (0, 0, 1.7), tb, phang)
    _khoi("TocBay_Toc", (0.45, 0.45, 0.15), (0.08, 0, 0.22), d_, phang)    # tóc đội lệch 8 cm, hở khỏi đầu
    vh = _avatar("VayHai", 30, phang)                    # váy hai mảnh, mỗi mảnh ôm một chân: chia đôi
    _khoi("VayHai_Vay_T", (0.24, 0.26, 0.25), (-0.17, 0, 0.8), vh, phang)
    _khoi("VayHai_Vay_P", (0.24, 0.26, 0.25), (0.17, 0, 0.8), vh, phang)
    vv = _avatar("VayVe", 33, phang)                     # váy vẽ lên khối chân
    mvay = _mat("VayCaro")
    for b in ("T", "P"):
        bpy.data.objects[f"VayVe_Chan_{b}"].data.materials.append(mvay)
    vm = _avatar("VayMot", 36, phang)                    # váy một khối mỏng sát người: đúng
    _khoi("VayMot_Vay", (0.6, 0.3, 0.25), (0, 0, 0.8), vm, phang)
    mx = _mat("Mau2")
    next(n for n in mx.node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs["Base Color"].default_value = (0, 0, 1, 1)
    _khoi("BaMau_BanTay_P", (0.18, 0.18, 0.1), (0, 0, -0.2), bpy.data.objects["BaMau_CangTay_P"], mx)
    bpy.context.view_layer.update()
    sc_ = bpy.context.scene
    sc_.render.engine = 'BLENDER_EEVEE'
    sc_.eevee.use_fast_gi = True
    assert soi_den() and soi_den()[0][1] == "LOANG"
    print("ĐÚNG Fast GI bật -> LOANG")
    sc_.eevee.use_fast_gi = False
    ok = True
    for r, mong in ((tot, set()), (di, set()), (be, {"BE_TAY"}), (gap, {"BE_CHAN"}), (loang, {"LOANG", "VAN"}), (van, {"VAN"}), (ba, {"NHIEU_MAU"}), (vay, {"THUA"}), (co, {"CO_LO"}), (tb, {"TOC_BAY"}),
                     (vh, {"VAY_CHIA"}), (vv, {"VAY_CHIA"}), (vm, set())):
        kq = soi([r])
        co = {k[1] for k in kq}
        dung = co == mong
        ok &= dung
        print(("ĐÚNG " if dung else "SAI  ") + r.name, kq)
    print("TỰ THỬ:", "ĐẠT" if ok else "HỎNG")
    return ok


def main():
    a = _args()
    if a.get("tu-thu"):
        sys.exit(0 if tu_thu() else 1)
    roots = _tim_goc(a.get("nhan-vat", ""))
    if not roots:
        print("Không thấy nhân vật: --nhan-vat Kay,Me,..."); sys.exit(2)
    sc = bpy.context.scene
    khung = [int(x) for x in str(a.get("khung", sc.frame_current)).split(",") if x]
    ng = float(a.get("nguong", NGUONG))
    loi = 0
    for i, f in enumerate(khung):
        sc.frame_set(f)
        for t, loai, ct in soi(roots, ng, vat_lieu=(i == 0)):
            print(f"khung {f}: {t} {loai} {ct}"); loi += 1
    print("SOI KHỐI:", "SẠCH" if not loi else f"{loi} LỖI")
    sys.exit(0 if not loi else 1)


if __name__ == "__main__":
    main()
