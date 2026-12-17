"""Soát BẢNG CHIA CẢNH trước khi dựng nhân vật: người trong khung, mặt cực, dấu truyện tranh, hành động, tư thế
(bài học tập 2, 17/12/2026: anh so mặt, biểu cảm và hành động với kênh mẫu rồi dặn "Thua thì cập nhật skill để bằng kênh mẫu đi").

Đặt cạnh video kênh mẫu biển "200" (183 s, đếm bằng mắt 1 khung mỗi giây), tập 2 thua ở:
  mặt cực (xấu kiểu meme ở cao trào): Kênh mẫu 7 góc, tập 2 0
  dấu truyện tranh trên mặt (gân giận, nét run, mồ hôi, dòng nước mắt): Kênh mẫu nhiều, tập 2 gần như không
  hành động tay ở cự ly gần (dụng cụ, đồ vật): Kênh mẫu khoảng 15 lần (1 lần/12 s), tập 2 khoảng 6, phần lớn quay xa
  hai người chạm nhau (giằng, kéo tay, đẩy, khoác vai, bế): Kênh mẫu 4–5, tập 2 0
  đứng thẳng tay buông không làm gì: tập 2 nhiều

chia-canh.json là danh sách góc; mỗi góc ngoài goc/cau/bat_dau/ket_thuc/kieu/noi thêm các cột:
  "nguoi_to":  ai to nhất trong khung; "" nếu không người, khi đó ghi "ly_do" (cận biển, cận đạo cụ, cố ý)
  "mat":       mặt đầu>mặt sau của từng người, cách bằng dấu phẩy: "Kay:thuong>soc_cuc, Me:lo"
               mặt cực đặt tên đuôi _cuc (gian_cuc, khoc_cuc, soc_cuc, so_cuc)
  "dau":       dấu truyện tranh nếu có: "gan_gian", "mo_hoi", "nuoc_mat", "net_run", "ma_do", "ma_xanh" (cách bằng phẩy)
  "hanh_dong": "dung_cu" (làm việc bằng tay với dụng cụ/đồ vật) | "cham" (hai người chạm nhau) | "di" | "noi" | "dung" | ""
  "tu_the":    "thang" nếu người chính đứng thẳng tay buông không làm gì; còn lại tả ngắn ("nghiêng tới chỉ tay")
  "co":        cỡ người chính: "can" | "trung" | "toan" (hành động gần chỉ tính khi "can" hoặc "trung")

  python soat_chia_canh.py chia-canh.json [--chinh Kay]     chấm, thoát 0 khi ĐẠT hết
  python soat_chia_canh.py --mau                           in một góc mẫu
  python soat_chia_canh.py --tu-thu                        chạy thử với bảng giả
"""
import sys, json, math

DAT = dict(khong=0.22, cuc=4, cuc_cao_trao=2, dau=6, giay_moi_hd=12.0, cham=3, thang=0.25, mat_chinh=10)
COT = ("nguoi_to", "mat", "hanh_dong", "tu_the", "co")
MAU = {"goc": "24b", "cau": 24, "bat_dau": 60.1, "ket_thuc": 61.6, "kieu": "cận (đẩy vào + nghiêng)", "noi": "Sân thượng",
       "nguoi_to": "Kay", "mat": "Kay:lo>soc_cuc, ThiTruong:gian_cuc", "dau": "net_run", "hanh_dong": "cham",
       "tu_the": "chúi tới giằng tấm biển", "co": "can"}


def _mat(s):
    """'Kay:thuong>soc_cuc, Me:lo' -> {'Kay': ['thuong', 'soc_cuc'], 'Me': ['lo']}"""
    out = {}
    for phan in (s or "").split(","):
        if ":" not in phan: continue
        ai, ds = phan.split(":", 1)
        out.setdefault(ai.strip(), []).extend(m.strip() for m in ds.split(">") if m.strip())
    return out


def cham(ds, chinh="Kay", in_ra=True):
    T = max(g["ket_thuc"] for g in ds) - min(g["bat_dau"] for g in ds)
    p = print if in_ra else (lambda *a, **k: None)
    thieu = [g["goc"] for g in ds if any(c not in g for c in COT)]
    khong = [g for g in ds if not g.get("nguoi_to")]
    khong_ly_do = [g["goc"] for g in khong if not g.get("ly_do")]
    t_khong = sum(g["ket_thuc"] - g["bat_dau"] for g in khong) / T
    cuc, cuc_ct, dau, hd, ch, mat_chinh = [], [], [], [], [], set()
    co_nguoi = [g for g in ds if g.get("nguoi_to")]
    thang = [g["goc"] for g in co_nguoi if g.get("tu_the", "").strip() == "thang"]
    t0 = min(g["bat_dau"] for g in ds)
    for g in ds:
        m = _mat(g.get("mat"))
        mat_chinh.update(m.get(chinh, []))
        if any(x.endswith("_cuc") for v in m.values() for x in v):
            cuc.append(g["goc"])
            if 0.40 <= (g["bat_dau"] - t0) / T <= 0.90: cuc_ct.append(g["goc"])
        if g.get("dau"): dau.append(g["goc"])
        if g.get("hanh_dong") in ("dung_cu", "cham") and g.get("co") in ("can", "trung"): hd.append(g["goc"])
        if g.get("hanh_dong") == "cham": ch.append(g["goc"])
    can_hd = math.ceil(T / DAT["giay_moi_hd"])
    kq = [
        (f"đủ cột {'/'.join(COT)} ở mọi góc" + (f" (thiếu: {','.join(thieu)})" if thieu else ""), not thieu),
        (f"KHÔNG người {t_khong*100:.1f}% ≤ 22%" + (f" (thiếu lý do: {','.join(khong_ly_do)})" if khong_ly_do else ""),
         t_khong <= DAT["khong"] and not khong_ly_do),
        (f"mặt cực {len(cuc)} góc ≥ {DAT['cuc']} ({','.join(cuc) or '-'})", len(cuc) >= DAT["cuc"]),
        (f"mặt cực ở khủng hoảng/cao trào (40–90%) {len(cuc_ct)} ≥ {DAT['cuc_cao_trao']}", len(cuc_ct) >= DAT["cuc_cao_trao"]),
        (f"dấu truyện tranh {len(dau)} góc ≥ {DAT['dau']}", len(dau) >= DAT["dau"]),
        (f"hành động tay gần (dụng cụ/chạm, cỡ cận-trung) {len(hd)} ≥ {can_hd} (1 lần/12 s)", len(hd) >= can_hd),
        (f"hai người chạm nhau {len(ch)} ≥ {DAT['cham']} ({','.join(ch) or '-'})", len(ch) >= DAT["cham"]),
        (f"đứng thẳng tay buông {len(thang)}/{len(co_nguoi)} góc có người ≤ 25%" + (f" ({','.join(thang)})" if thang else ""),
         len(thang) <= DAT["thang"] * max(1, len(co_nguoi))),
        (f"số mặt của {chinh} {len(mat_chinh)} ≥ {DAT['mat_chinh']}", len(mat_chinh) >= DAT["mat_chinh"]),
    ]
    p(f"{len(ds)} góc, {T:.1f} s")
    for t, ok in kq:
        p(f"  {'ĐẠT ' if ok else 'CHƯA'} {t}")
    return all(ok for _, ok in kq)


def _tu_thu():
    ds = []
    for i in range(20):
        g = dict(goc=f"{i:02d}a", cau=i, bat_dau=i * 6.0, ket_thuc=i * 6.0 + 6.0, kieu="trung", noi="Phố",
                 nguoi_to="Kay", mat=f"Kay:m{i}", dau="", hanh_dong="di", tu_the="đi tới", co="trung")
        ds.append(g)
    assert not cham(ds, in_ra=False)                       # chưa có mặt cực, dấu, hành động, chạm
    for i in (9, 12, 14, 16):
        ds[i]["mat"] = f"Kay:m{i}>soc_cuc"; ds[i]["dau"] = "net_run"
    for i in (1, 3, 5, 7, 9, 11, 13, 15, 17, 19):
        ds[i]["hanh_dong"] = "dung_cu"
    for i in (4, 10, 18):
        ds[i]["hanh_dong"] = "cham"; ds[i]["dau"] = "mo_hoi"
    ds[2]["nguoi_to"] = ""; ds[2]["ly_do"] = "cận biển luật"
    ds[6]["tu_the"] = "thang"
    ok = cham(ds)
    assert ok, "bảng mẫu đủ chuẩn phải ĐẠT"
    print("TU_THU OK")


if __name__ == "__main__":
    a = sys.argv[1:]
    if "--tu-thu" in a:
        _tu_thu()
    elif "--mau" in a:
        print(json.dumps(MAU, ensure_ascii=False, indent=1))
    elif a:
        chinh = a[a.index("--chinh") + 1] if "--chinh" in a else "Kay"
        sys.exit(0 if cham(json.load(open(a[0], encoding="utf-8")), chinh) else 1)
    else:
        print(__doc__)
