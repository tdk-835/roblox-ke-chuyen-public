"""Soi LƠ LỬNG và CHÌM trong cảnh Blender trước khi render (bài học tập 5, 17–18/12/2026).

Anh xem bản 1080 tập 5 và bắt lỗi: "có nhiều người và vật bị lơ lửng". Tập đó đã qua hết
soi_xuyen, soi_khung_mat, do_nguoi_khung mà vẫn lọt, vì soi_xuyen cố ý bỏ qua chân chạm sàn
và không công cụ nào đo khe hở giữa người/vật với mặt đỡ bên dưới. Script này đo bằng số:

  NGƯỜI: lấy đáy từng bộ phận đỡ (ống chân + giày, đùi, thân), bắn tia thẳng xuống tìm mặt đỡ
         gần nhất không thuộc chính nhân vật (sàn, đất, bậc, mặt ghế, giường, bàn...).
         - Không bộ phận nào cách mặt đỡ trong ±2 cm      -> LO_LUNG (khe nhỏ nhất).
         - Đùi/thân nằm ngang (đang ngồi/nằm) có mặt đỡ ngay dưới ≤25 cm mà cả đùi lẫn thân
           đều hở >2 cm -> LO_LUNG "ngồi/nằm hở" (ngồi nổi trên ghế dù chân vẫn chạm đất,
           nằm nổi trên giường).
         - Bộ phận nào lún dưới mặt đỡ >2 cm               -> CHIM.
         Tóc, mũ, tay, đầu không tính (tóc dài rủ thấp hơn lưng là bài học "Mẹ nằm lơ lửng").
  VẬT:   đạo cụ chỉ định (--dao-cu) hoặc mọi object gốc trong khung (--moi-vat): lấy đáy cả
         cụm, bắn tia xuống, hở >2 cm -> LO_LUNG, lún >2 cm -> CHIM.
         Bỏ qua vật đang cầm: vật là con cháu của nhân vật, hoặc hộp bao chạm tay (Tay/CangTay) ≤3 cm.

Mặc định chỉ xét người/vật đang nằm trong khung máy (nếu có --cam / cam=...).
Vật cố ý không chạm (đang nhảy, đang rơi, đang bay, treo trên tường, đèn treo, mây, chim)
ghi vào --ngoai-le; mỗi dòng ngoại lệ phải ghi lý do trong bảng soát gửi anh.

Chạy độc lập (cảnh đã keyframe sẵn trong .blend):
  blender -b canh.blend --factory-startup -P soi_cham_san.py -- \
      --nhan-vat Kay,Me,DAN_ --dao-cu Ghe,Bao,Thung --khung 1,48,96 --cam \
      --bo-qua Khoi,Lua,HoiAm --ngoai-le Chim,May --json kq.json
    --nhan-vat  tên (hoặc tiền tố) object GỐC từng nhân vật (gốc = sàn giữa hai bàn chân)
    --dao-cu    tên (hoặc tiền tố) object GỐC từng đạo cụ cần soi
    --moi-vat   soi mọi object gốc đang hiện trong khung (dò lần đầu; nhiều vật treo sẽ báo, ghi ngoại lệ)
    --khung     các khung cần soi (lấy 15% / 50% / 85% mỗi góc máy)
    --bo-qua    mesh có tên chứa chuỗi này không được tính làm mặt đỡ (khói, lửa, hơi, vùng sáng...).
                CHỈ ghi khối không đỡ được ai. Đừng chép danh sách bo_qua của soi_xuyen vào đây:
                ở đó có cả mái, sàn được phép chạm; bỏ chúng thì tia xuyên qua và báo nhầm hở vài mét.
    --ngoai-le  người/vật có tên chứa chuỗi này được bỏ qua (cố ý bay, nhảy, rơi, treo)
    --dung-sai  khe hở cho phép, mét (mặc định 0.02)
  Thử nhanh không cần file: blender -b --factory-startup -P soi_cham_san.py -- --tu-thu

Dùng trong script quay (cảnh dựng bằng code), cạnh soi_xuyen (mau-tap-2 đã gọi sẵn trong --soi):
  import soi_cham_san
  kq = soi_cham_san.soi([kay_root, me_root], dao_cu=[ghe, bao], cam=scene.camera,
                        bo_qua=("Khoi", "Lua"), ngoai_le=("Chim",))
  # kq["lo_lung"] = [(tên, bộ phận, khe m), ...]   kq["chim"] = [(tên, bộ phận, độ lún m), ...]
  # kq["sua"] = {tên gốc: dz}  -> cộng dz vào root.location.z (hoặc keyframe z) để chạm đúng mặt đỡ

Soát nhiều góc liền trong một Blender: lỗi báo ra phải xác nhận bằng một tiến trình riêng cho góc đó
(--soi --chi <góc>). Tập 4 (17/12/2026) chạy liền thì góc sau báo lún giả 6–8 cm vì bộ máy của tập để sót
trạng thái từ góc trước; chạy riêng khác chạy liền nghĩa là bộ máy có lỗi, sửa bộ máy.

Cách sửa nhanh: cộng dz (âm = hạ xuống, dương = nâng lên) vào z của gốc nhân vật/vật ở góc đó.
Gốc có keyframe z thì sửa keyframe của góc đó, đừng sửa cả đường. Người ngồi/nằm: canh theo
đáy đùi/thân với mặt ghế/giường, không theo bbox cả người. Xong soi lại cả 3 khung của góc.
"""
import sys, json
import bpy
from mathutils import Vector

DUNG_SAI = 0.02          # ±2 cm
TAM_NGOI = 0.25          # đùi/thân có mặt đỡ ngay dưới trong 25 cm -> coi là đang ngồi/nằm, phải chạm
NANG_TIA = 0.25          # bắn tia từ trên đáy 25 cm để bắt cả trường hợp chìm
DO_DO = ("OngChan", "Giay", "Foot", "Shoe")          # bộ phận đỡ khi đứng
DO_NGOI = ("Chan_T", "Chan_P", "Than", "Hong", "Mong", "Hip", "Torso")   # đùi, thân: đỡ khi ngồi/nằm
TAY = ("Tay", "CangTay", "Hand", "Arm")


def _con_chau(ob):
    out = [ob]
    for c in ob.children:
        out += _con_chau(c)
    return out


def _hien(o):
    return (o.type == 'MESH' and not o.hide_render and o.visible_get()
            and not any(c.hide_render for c in o.users_collection))


def _dinh(o, dg):
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    mw = oe.matrix_world
    vs = [mw @ v.co for v in me.vertices]
    oe.to_mesh_clear()
    return vs


def _mau_day(vs, day=0.015):
    """Các điểm mẫu ở đáy: đỉnh trong 1,5 cm từ điểm thấp nhất -> 4 góc + tâm."""
    if not vs:
        return []
    zmin = min(v.z for v in vs)
    d = [v for v in vs if v.z <= zmin + day]
    tam = sum(d, Vector()) / len(d)
    pick = [tam,
            min(d, key=lambda v: v.x + v.y), max(d, key=lambda v: v.x + v.y),
            min(d, key=lambda v: v.x - v.y), max(d, key=lambda v: v.x - v.y)]
    out = []
    for p in pick:                       # co vào tâm 2 cm để tia không trượt mép mặt đỡ
        q = p + (tam - p).normalized() * 0.02 if (tam - p).length > 0.03 else p
        out.append(Vector((q.x, q.y, p.z)))
    return out


def _mat_do(sc, dg, p, cua_minh, bo_qua, xa=50.0):
    """Bắn tia xuống từ trên điểm p NANG_TIA. Trả z mặt đỡ (bỏ qua chính mình + bo_qua), hoặc None."""
    goc = Vector((p.x, p.y, p.z + NANG_TIA))
    xuong = Vector((0, 0, -1))
    con = xa
    for _ in range(64):
        ok, loc, _n, _i, ob, _m = sc.ray_cast(dg, goc, xuong, distance=con)
        if not ok:
            return None
        if ob is not None and (ob.name in cua_minh or any(b in ob.name for b in bo_qua)):
            con -= (goc.z - loc.z) + 1e-4
            goc = Vector((loc.x, loc.y, loc.z - 1e-4))
            if con <= 0:
                return None
            continue
        return loc.z, (ob.name if ob else "?")
    return None


def _trong_khung(sc, cam, vs):
    if cam is None:
        return True
    from bpy_extras.object_utils import world_to_camera_view
    lo = Vector([min(v[j] for v in vs) for j in range(3)])
    hi = Vector([max(v[j] for v in vs) for j in range(3)])
    for x in (lo.x, hi.x):
        for y in (lo.y, hi.y):
            for z in (lo.z, hi.z):
                c = world_to_camera_view(sc, cam, Vector((x, y, z)))
                if 0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0:
                    return True
    return False


def _hop(vs):
    return (Vector([min(v[j] for v in vs) for j in range(3)]),
            Vector([max(v[j] for v in vs) for j in range(3)]))


def _gan(a, b, kc):
    return all(a[0][j] - kc <= b[1][j] and b[0][j] - kc <= a[1][j] for j in range(3))


def _tam_an(objs):
    """Tạm ẩn (hide_viewport) các object đang hiện; trả danh sách đã ẩn để bật lại.
    Phải ẩn hẳn vật của chính nhân vật trước khi bắn tia: đế giày nằm ĐÚNG mặt sàn thì tia trúng đế trước,
    bỏ qua đế rồi bắn tiếp từ thấp hơn 0,1 mm là đã ở trong lòng sàn, nên báo "hở" bằng độ dày sàn
    (luồng tập 4 bắt, 17/12/2026: sàn lớp học 10 cm, mặt đường 6 cm)."""
    an = [o for o in objs if not o.hide_viewport]
    for o in an:
        o.hide_viewport = True
    bpy.context.view_layer.update()
    return an


def _bat_lai(an):
    for o in an:
        o.hide_viewport = False
    bpy.context.view_layer.update()


def _khe(sc, dg, vs, cua_minh, bo_qua):
    """Khe nhỏ nhất (m) giữa đáy vs và mặt đỡ bên dưới; âm = lún. None nếu không có mặt đỡ."""
    best = None
    for p in _mau_day(vs):
        r = _mat_do(sc, dg, p, cua_minh, bo_qua)
        if r is None:
            continue
        g = (p.z - r[0], r[1])
        if best is None or g[0] < best[0]:
            best = g
    return best


def soi(roots, dao_cu=(), cam=None, bo_qua=(), ngoai_le=(), moi_vat=False, dung_sai=DUNG_SAI):
    """Soi khung hiện tại. roots: object gốc từng nhân vật; dao_cu: object gốc đạo cụ.
    Trả {"lo_lung": [(tên, bộ phận, khe)], "chim": [(tên, bộ phận, lún)], "sua": {tên: dz}}."""
    sc = bpy.context.scene
    # vật đang ẩn khỏi ảnh render vẫn chặn tia ray_cast: tạm ẩn cả trong viewport
    an_tam = [o for o in sc.objects if not o.hide_viewport and
              (o.hide_render or any(c.hide_render for c in o.users_collection)
               or (o.type == 'MESH' and any(b in o.name for b in bo_qua)))]   # khói, lửa: không đỡ ai
    for o in an_tam:
        o.hide_viewport = True
    try:
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        return _soi(sc, dg, roots, dao_cu, cam, bo_qua, ngoai_le, moi_vat, dung_sai)
    finally:
        for o in an_tam:
            o.hide_viewport = False
        bpy.context.view_layer.update()


def _soi(sc, dg, roots, dao_cu, cam, bo_qua, ngoai_le, moi_vat, dung_sai):
    lo_lung, chim, sua = [], [], {}
    tay_hop = []
    cua_nv = set()
    for r in roots:
        for o in _con_chau(r):
            cua_nv.add(o.name)
            if _hien(o) and any(k in o.name for k in TAY):
                vs = _dinh(o, dg)
                if vs:
                    tay_hop.append(_hop(vs))

    # ---- người
    for r in roots:
        if r.hide_render or any(n in r.name for n in ngoai_le):
            continue
        ms = [o for o in _con_chau(r) if _hien(o)]
        if not ms:
            continue
        minh = {o.name for o in _con_chau(r)}
        tat_ca = [v for o in ms for v in _dinh(o, dg)]
        if not tat_ca or not _trong_khung(sc, cam, tat_ca):
            continue
        cham, cham_ngoi, ho_, lun = False, False, [], []
        bo_phan = []
        for o in ms:
            ten = o.name[len(r.name):].lstrip("_.") or o.name
            dung = any(k in ten for k in DO_DO)             # so theo tên bộ phận, không theo tên người
            # đùi/thân chỉ là bộ phận đỡ khi nằm ngang (ngồi, nằm): bề ngang ≥1,3 lần bề cao.
            # Người đứng hay đang bước thì đùi dựng đứng: bỏ, kẻo đầu gối trẻ con thấp bị báo nhầm "ngồi hở".
            vs_o = _dinh(o, dg)
            if not vs_o:
                continue
            lo_, hi_ = _hop(vs_o)
            ngang = max(hi_.x - lo_.x, hi_.y - lo_.y) >= 1.3 * (hi_.z - lo_.z)
            ngoi = (not dung) and any(k in ten for k in DO_NGOI) and ngang
            if not (dung or ngoi):
                continue
            bo_phan.append((ten, ngoi, vs_o))
        an = _tam_an(_con_chau(r))                    # ẩn cả nhân vật rồi mới bắn tia (xem _tam_an)
        try:
            dg2 = bpy.context.evaluated_depsgraph_get()
            kq_bp = [(ten, ngoi, _khe(sc, dg2, vs_o, minh, bo_qua)) for ten, ngoi, vs_o in bo_phan]
        finally:
            _bat_lai(an)
        for ten, ngoi, g in kq_bp:
            if g is None:
                continue
            k, mat = g
            if k < -dung_sai:
                lun.append((ten, k, mat))
            elif k <= dung_sai:
                cham = True
                cham_ngoi = cham_ngoi or ngoi
            elif ngoi and k <= TAM_NGOI:
                ho_.append((ten, k, mat, True))        # đang ngồi/nằm mà hở: lỗi dù chân chạm
            else:
                ho_.append((ten, k, mat, False))
        ngoi_ho = [] if cham_ngoi else [h for h in ho_ if h[3]]   # ngồi/nằm: đùi HOẶC thân chạm là đủ
        if ngoi_ho:
            h = min(ngoi_ho, key=lambda x: x[1])
            lo_lung.append((r.name, f"{h[0]} (ngồi/nằm hở trên {h[2]})", round(h[1], 3)))
            sua[r.name] = round(-h[1], 3)
        elif not cham and not lun and ho_:
            h = min(ho_, key=lambda x: x[1])
            lo_lung.append((r.name, f"{h[0]} (trên {h[2]})", round(h[1], 3)))
            sua[r.name] = round(-h[1], 3)
        if lun:
            h = min(lun, key=lambda x: x[1])
            chim.append((r.name, f"{h[0]} (trong {h[2]})", round(h[1], 3)))
            sua.setdefault(r.name, round(-h[1], 3))

    # ---- vật
    vat = list(dao_cu)
    if moi_vat:
        vat += [o for o in sc.objects if o.parent is None and o not in roots and o.type in ('MESH', 'EMPTY')]
    da = set()
    for v in vat:
        if v.name in da or v.name in cua_nv or v.hide_render:
            continue
        da.add(v.name)
        if any(n in v.name for n in ngoai_le) or any(b in v.name for b in bo_qua):
            continue
        ms = [o for o in _con_chau(v) if _hien(o)]
        vs = [p for o in ms for p in _dinh(o, dg)]
        if not vs or not _trong_khung(sc, cam, vs):
            continue
        hv = _hop(vs)
        if any(_gan(hv, t, 0.03) for t in tay_hop):
            continue                                  # đang cầm trong tay
        an = _tam_an(_con_chau(v))
        try:
            g = _khe(sc, bpy.context.evaluated_depsgraph_get(), vs, {o.name for o in _con_chau(v)}, bo_qua)
        finally:
            _bat_lai(an)
        if g is None:
            if moi_vat and v not in dao_cu:
                continue                              # vật nền không có gì bên dưới (trời, mây): bỏ
            lo_lung.append((v.name, "cả vật (không có mặt đỡ bên dưới)", None))
            continue
        k, mat = g
        if k > dung_sai:
            lo_lung.append((v.name, f"cả vật (trên {mat})", round(k, 3)))
            sua[v.name] = round(-k, 3)
        elif k < -dung_sai:
            chim.append((v.name, f"cả vật (trong {mat})", round(k, 3)))
            sua[v.name] = round(-k, 3)
    return {"lo_lung": lo_lung, "chim": chim, "sua": sua}


def _lay_goc(ten_ds):
    out = []
    for t in ten_ds:
        if t in bpy.data.objects:
            out.append(bpy.data.objects[t])
        else:
            out += [o for o in bpy.data.objects if o.name.startswith(t) and o.parent is None]
    return list(dict.fromkeys(out))


def run(nhan_vat, dao_cu=(), khung=None, cam=False, bo_qua=(), ngoai_le=(), moi_vat=False, dung_sai=DUNG_SAI):
    sc = bpy.context.scene
    roots, dc = _lay_goc(nhan_vat), _lay_goc(dao_cu)
    kq = {}
    for f in (khung or [sc.frame_current]):
        sc.frame_set(f)
        r = soi(roots, dc, sc.camera if cam else None, bo_qua, ngoai_le, moi_vat, dung_sai)
        kq[f] = r
        for a, b, k in r["lo_lung"]:
            kk = "?" if k is None else f"{k * 100:.1f} cm"
            print(f"@@LO_LUNG khung {f}: {a} {b} hở {kk} -> sửa dz {r['sua'].get(a, '?')}", flush=True)
        for a, b, k in r["chim"]:
            print(f"@@CHIM khung {f}: {a} {b} lún {-k * 100:.1f} cm -> sửa dz {r['sua'].get(a, '?')}", flush=True)
    tong = sum(len(r["lo_lung"]) + len(r["chim"]) for r in kq.values())
    print(f"@@TONG {len(roots)} nhân vật, {len(dc)} đạo cụ, {len(kq)} khung, {tong} lỗi chạm sàn", flush=True)
    return kq


def _tu_thu():
    """Cảnh thử: người đứng đúng, người nổi, người lún, người ngồi nổi trên ghế (chân vẫn chạm),
    người nằm có tóc rủ (canh đúng theo thân), vật nổi, vật cầm tay, vật ngoại lệ, khối khói."""
    import bmesh
    sc = bpy.context.scene
    for o in list(sc.objects):
        bpy.data.objects.remove(o)

    def hop(ten, loc, kich, cha=None):
        me = bpy.data.meshes.new(ten)
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
        o = bpy.data.objects.new(ten, me); sc.collection.objects.link(o)
        o.location = loc; o.scale = kich
        if cha:
            o.parent = cha
        return o

    def nguoi(ten, x, y, z=0.0, toc_dai=False):
        r = bpy.data.objects.new(ten, None); sc.collection.objects.link(r); r.location = (x, y, z)
        hop(ten + "_Than", (0, 0, 1.2), (0.5, 0.3, 0.7), r)
        hop(ten + "_Dau", (0, 0, 1.85), (0.4, 0.4, 0.4), r)
        hop(ten + "_Tay_P", (0.35, 0, 1.2), (0.2, 0.2, 0.7), r)
        for sx, s in ((-1, "T"), (1, "P")):
            hop(f"{ten}_Chan_{s}", (sx * 0.12, 0, 0.65), (0.22, 0.25, 0.4), r)
            hop(f"{ten}_OngChan_{s}", (sx * 0.12, 0, 0.225), (0.22, 0.25, 0.45), r)
        if toc_dai:
            hop(ten + "_Toc", (0, -0.2, 1.0), (0.4, 0.1, 1.3), r)
        return r

    def ngoi(ten, x, y, z_ghe, ho=0.0):
        """người ngồi: đáy đùi/thân ở mặt ghế (+hở), ống chân thả xuống đất"""
        r = bpy.data.objects.new(ten, None); sc.collection.objects.link(r); r.location = (x, y, 0)
        h = z_ghe + ho
        hop(ten + "_Than", (0, 0, h + 0.35), (0.5, 0.3, 0.7), r)
        hop(ten + "_Dau", (0, 0, h + 0.95), (0.4, 0.4, 0.4), r)
        for sx, s in ((-1, "T"), (1, "P")):
            hop(f"{ten}_Chan_{s}", (sx * 0.12, -0.25, h + 0.1), (0.22, 0.45, 0.2), r)
            hop(f"{ten}_OngChan_{s}", (sx * 0.12, -0.45, z_ghe / 2), (0.22, 0.22, z_ghe), r)
        return r

    hop("San", (0, 0, -0.05), (40, 40, 0.1))
    hop("SanLop", (0, -3, 0.05), (2, 2, 0.1))        # sàn lớp học dày 10 cm, mặt ở z 0.10
    nguoi("G_DungSanDay", 0, -3, 0.10005)           # đế giày nằm đúng mặt sàn dày (hở 0,05 mm): luồng tập 4 bắt báo hở giả 10 cm
    nguoi("A_Dung", 0, 0)                          # đúng
    nguoi("B_Noi", 1.5, 0, 0.15)                   # nổi 15 cm
    nguoi("C_Lun", 3.0, 0, -0.06)                  # lún 6 cm
    hop("Ghe", (5.0, 0, 0.225), (0.6, 0.6, 0.45))
    ngoi("D_NgoiNoi", 5.0, 0.0, 0.45, ho=0.12)     # ngồi nổi 12 cm trên ghế, chân vẫn chạm đất
    hop("Ghe2", (7.0, 0, 0.225), (0.6, 0.6, 0.45))
    ngoi("E_NgoiDung", 7.0, 0.0, 0.45)             # ngồi đúng
    hop("Giuong", (0, 4, 0.25), (1.2, 2.2, 0.5))   # mặt giường z 0.5
    r = nguoi("F_Nam", 0, 4, 0.5 + 0.15, toc_dai=True)   # nằm (dựng đứng 90°): thân ở mặt giường, tóc rủ
    r.rotation_euler = (1.5708, 0, 0); r.location = (0, 4.9, 0.5 + 0.15)
    hop("Khoi", (3.0, 4, 0.5), (2, 2, 1))          # khối khói dưới vật nổi: phải xuyên qua
    hop("Bao_Noi", (3.0, 4, 0.35), (0.4, 0.4, 0.5))        # đáy 0.10: nổi 10 cm
    hop("Thung_Dung", (4.5, 4, 0.2), (0.4, 0.4, 0.4))      # đúng
    hop("Chim_Bay", (6.0, 4, 2.0), (0.3, 0.3, 0.2))        # ngoại lệ
    so = hop("So_Cam", (0.45, -0.12, 1.2), (0.25, 0.05, 0.3))   # sổ cầm trong tay A (không là con)
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam)
    cam.location = (3.5, -14, 3.0); cam.rotation_euler = (1.45, 0, 0); cam.data.lens = 18; sc.camera = cam

    # nằm: xoay quanh gốc làm thân nằm ngang; canh lại để đáy THÂN đúng mặt giường, tóc rủ thấp hơn
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    than = bpy.data.objects["F_Nam_Than"]
    z_than = min(v.z for v in _dinh(than, dg))
    r.location.z += 0.5 - z_than
    bpy.context.view_layer.update()
    toc = bpy.data.objects["F_Nam_Toc"]
    assert min(v.z for v in _dinh(toc, bpy.context.evaluated_depsgraph_get())) < 0.5 - 0.05, "tóc phải rủ thấp hơn mặt giường"

    kq = run(["A_", "B_", "C_", "D_", "E_", "F_", "G_"], ["Bao", "Thung", "Chim", "So"], cam=True,
             bo_qua=("Khoi",), ngoai_le=("Chim",))
    r_ = kq[sc.frame_current]
    ll = {a: k for a, _, k in r_["lo_lung"]}
    ch = {a: k for a, _, k in r_["chim"]}
    assert "A_Dung" not in ll and "A_Dung" not in ch, r_
    assert "G_DungSanDay" not in ll and "G_DungSanDay" not in ch, r_
    assert abs(ll.get("B_Noi", 0) - 0.15) < 0.005, r_
    assert abs(ch.get("C_Lun", 0) + 0.06) < 0.005, r_
    assert abs(ll.get("D_NgoiNoi", 0) - 0.12) < 0.005, r_
    assert "E_NgoiDung" not in ll and "E_NgoiDung" not in ch, r_
    assert "F_Nam" not in ll and "F_Nam" not in ch, r_
    assert abs(ll.get("Bao_Noi", 0) - 0.10) < 0.005, r_
    assert "Thung_Dung" not in ll and "Chim_Bay" not in ll and "So_Cam" not in ll, r_
    assert abs(r_["sua"]["B_Noi"] + 0.15) < 0.005, r_
    # nằm nổi 18 cm (như Mẹ tập Cây Cầu) thì phải báo
    r.location.z += 0.18
    r2 = soi(_lay_goc(["F_"]), (), sc.camera)
    assert r2["lo_lung"] and abs(r2["lo_lung"][0][2] - 0.18) < 0.005, r2
    print("@@TU_THU OK", flush=True)


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []

    def lay(k, mac=None):
        return av[av.index(k) + 1] if k in av else mac

    def ds(k):
        return tuple(s for s in (lay(k, "") or "").split(",") if s)
    if "--tu-thu" in av:
        _tu_thu()
    else:
        nv, dc = ds("--nhan-vat"), ds("--dao-cu")
        if not nv and not dc and "--moi-vat" not in av:
            sys.exit("Thiếu --nhan-vat / --dao-cu / --moi-vat")
        kh = [int(s) for s in ds("--khung")] or None
        kq = run(nv, dc, kh, "--cam" in av, ds("--bo-qua"), ds("--ngoai-le"), "--moi-vat" in av,
                 float(lay("--dung-sai", DUNG_SAI)))
        if lay("--json"):
            json.dump({str(k): v for k, v in kq.items()}, open(lay("--json"), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
