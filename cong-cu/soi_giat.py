"""Soi NHÂN VẬT GIẬT (lag, vọt lên rồi rơi, nhảy cóc) theo TỪNG khung của góc máy (bài học tập 5, 18/12/2026).

Anh xem bản thử tập 5: "giây 15 đến 17 nhân vật nữ bị lag à mà giật giật len trời xong lại rơi xuống như bị lag".
Ảnh mẫu 15/50/85% không thấy được lỗi này (nó chỉ kéo dài vài khung), nên đo vị trí thân từng khung:

  - VOT: thân nhô lên (hoặc thụt xuống) so với trung bình hai khung kề > 2 cm rồi trở lại ngay
         (gai nhọn trên đường cao độ: lag, chạm sàn tự động bật qua lại giữa hai mặt đỡ, khóa khung sai).
  - NHAY_COC: thân dời > 25 cm giữa 2 khung liền (≈ 6 m/s ở 24 khung/giây) — dịch chỗ đột ngột.
  - RUNG: cao độ đổi chiều ≥ 4 lần trong 8 khung với biên độ > 1 cm (giật giật liên tục).
  Góc khai "bay" (đang nhảy, rơi, bay) được bỏ qua cho nhân vật đó. Khung đầu góc (điểm cắt) không tính.

Dùng trong script quay (mau-tap-2 gọi sẵn trong --soi, dòng @@GIAT):
  import soi_giat
  chuoi = []
  for F in range(f0, f1):
      dat_khung(F)
      chuoi.append(soi_giat.doc_vi_tri(roots))      # {tên nhân vật: (x, y, z) tâm thân}
  loi = soi_giat.kiem(chuoi)                        # [(tên, khung thứ mấy trong góc, loại, chi tiết)]

Chạy độc lập trên .blend đã keyframe:
  blender -b canh.blend --factory-startup -P soi_giat.py -- --nhan-vat Kay,Me --tu 1 --den 480
Thử nhanh (không cần Blender): python soi_giat.py --tu-thu

Cách sửa: tìm thứ đặt vị trí người ở khung đó (chạm sàn tự động bắn trúng mép bậc/vỉa hè, nhảy giữa hai mặt đỡ;
keyframe thừa; anim đặt location tuyệt đối ở một nhánh if). Mặt đỡ đổi độ cao thì cho người bước lên dần,
không để chân trụ tự bật lên mặt cao.
"""
import sys

VOT = 0.02
NHAY = 0.25
RUNG_BIEN, RUNG_LAN, RUNG_CUA_SO = 0.01, 4, 8


def doc_vi_tri(roots):
    out = {}
    for r in roots:
        if getattr(r, "hide_render", False):
            continue
        than = next((o for o in r.children_recursive if o.name.endswith(("_Than", "_Torso"))), None)
        p = (than or r).matrix_world.translation
        out[r.name] = (p.x, p.y, p.z)
    return out


def kiem(chuoi, bo_qua=(), vot=VOT, nhay=NHAY):
    loi = []
    ten_ds = sorted({t for d in chuoi for t in d})
    for t in ten_ds:
        if any(t.startswith(b) for b in bo_qua):
            continue
        doan, cur = [], []
        for i, d in enumerate(chuoi):                # các đoạn khung liền nhau có mặt nhân vật
            if t in d:
                cur.append((i, d[t]))
            elif cur:
                doan.append(cur); cur = []
        if cur:
            doan.append(cur)
        for ds in doan:
            for k in range(1, len(ds)):
                i, p = ds[k]
                q = ds[k - 1][1]
                dd = sum((a - b) ** 2 for a, b in zip(p, q)) ** 0.5
                if dd > nhay:
                    loi.append((t, i, "NHAY_COC", f"dời {dd * 100:.0f} cm trong 1 khung"))
            for k in range(1, len(ds) - 1):
                i = ds[k][0]
                z0, z1, z2 = ds[k - 1][1][2], ds[k][1][2], ds[k + 1][1][2]
                gai = z1 - (z0 + z2) / 2
                if abs(gai) > vot and (z1 - z0) * (z2 - z1) < 0:
                    loi.append((t, i, "VOT", f"thân {'vọt lên' if gai > 0 else 'thụt xuống'} {abs(gai) * 100:.1f} cm rồi trở lại"))
            zs = [p[2] for _, p in ds]
            for k in range(0, max(0, len(zs) - RUNG_CUA_SO) + 1):
                w = zs[k:k + RUNG_CUA_SO]
                dz = [b - a for a, b in zip(w, w[1:]) if abs(b - a) > 1e-4]
                doi = sum(1 for a, b in zip(dz, dz[1:]) if a * b < 0)
                if doi >= RUNG_LAN and max(w) - min(w) > RUNG_BIEN:
                    loi.append((t, ds[k][0], "RUNG", f"cao độ đổi chiều {doi} lần trong {RUNG_CUA_SO} khung, biên độ {(max(w) - min(w)) * 100:.1f} cm"))
                    break
    # gộp: mỗi (người, loại) báo khung đầu + số lần
    gop = {}
    for t, i, loai, ct in loi:
        gop.setdefault((t, loai), [i, 0, ct])[1] += 1
    return [(t, i, loai, ct + (f" (+{n - 1} lần)" if n > 1 else "")) for (t, loai), (i, n, ct) in gop.items()]


def _tu_thu():
    import math
    def g(zs, xs=None):
        return [{"Lan": ((xs[i] if xs else 0.0), 0.0, z)} for i, z in enumerate(zs)]
    # đứng yên, thở nhẹ: đúng
    assert kiem(g([1.0 + 0.002 * math.sin(i / 3) for i in range(48)])) == []
    # đi đều, nhún 1 cm theo bước: đúng
    assert kiem(g([1.0 + 0.01 * abs(math.sin(i * math.pi / 12)) for i in range(48)], [0.06 * i for i in range(48)])) == []
    # bước lên bậc 12 cm dần trong 6 khung: đúng
    assert kiem(g([1.0] * 20 + [1.0 + 0.02 * k for k in range(1, 7)] + [1.12] * 20)) == []
    # vọt lên 15 cm một khung rồi rơi (lag giây 15–17 tập 5): lỗi
    l = kiem(g([1.0] * 20 + [1.15] + [1.0] * 20))
    assert [x[2] for x in l] == ["VOT"], l
    # nhảy cóc 1 m giữa 2 khung: lỗi
    l = kiem(g([1.0] * 40, [0.0] * 20 + [1.0] * 20))
    assert [x[2] for x in l] == ["NHAY_COC"], l
    # rung: lên xuống 2 cm mỗi khung: lỗi
    l = kiem(g([1.0 + (0.02 if i % 2 else 0.0) for i in range(30)]))
    assert "RUNG" in [x[2] for x in l], l
    # góc khai bay: bỏ qua
    assert kiem(g([1.0] * 20 + [1.15] + [1.0] * 20), bo_qua=("Lan",)) == []
    # nhân vật khuất rồi hiện lại chỗ khác (ra khỏi khung): không tính nhảy cóc
    d = g([1.0] * 10, [0.0] * 10) + [{}] * 3 + g([1.0] * 10, [3.0] * 10)
    assert kiem(d) == [], kiem(d)
    print("@@TU_THU OK", flush=True)


if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]

    def lay(k, mac=None):
        return av[av.index(k) + 1] if k in av else mac
    if "--tu-thu" in av:
        _tu_thu()
    else:
        import bpy
        sc = bpy.context.scene
        ten = [s for s in (lay("--nhan-vat", "") or "").split(",") if s]
        roots = [o for o in bpy.data.objects if any(o.name == t or (o.name.startswith(t) and o.parent is None) for t in ten)]
        f0, f1 = int(lay("--tu", sc.frame_start)), int(lay("--den", sc.frame_end))
        chuoi = []
        for F in range(f0, f1 + 1):
            sc.frame_set(F)
            chuoi.append(doc_vi_tri(roots))
        loi = kiem(chuoi)
        for t, i, loai, ct in loi:
            print(f"@@GIAT {loai} khung {f0 + i}: {t} {ct}", flush=True)
        print(f"@@TONG {len(roots)} nhân vật, {len(chuoi)} khung, {len(loi)} lỗi giật", flush=True)
        sys.exit(1 if loi else 0)
