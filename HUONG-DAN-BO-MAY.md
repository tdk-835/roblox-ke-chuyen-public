# Hướng dẫn bộ máy dựng Blender (theo tập 2 "Nhà cao người thấp")

Tài liệu này giúp làm một tập mới giống tập 2. Đọc tài liệu này rồi đọc code là đủ.
Trong repo skill, tập 2 nằm ở `mau-tap-2/`: mọi chỗ ghi `tap-2/` dưới đây là `mau-tap-2/`. Code nằm ở `mau-tap-2/blender/`, thư viện chung ở `mau-tap-2/blender/lib/`.
Tập mới tạo bằng `cong-cu/tao_tap_moi.py` thì tên file đổi `tap2` thành `tapN` (ví dụ `dong_co_tap3.py`). Lệnh chạy từng bước: `HUONG-DAN-LAM-TAP.md`.
Cách ghi chỗ trong code: `tên_file.py:dòng`. Nếu không ghi thư mục thì file nằm trong `tap-2/blender/`.
Chỗ nào ghi "chưa rõ" là chưa kiểm chứng được trong code.

---

## 0. Quy ước chung

- Blender 5.x, Eevee, chạy nền (không mở giao diện). Mỗi lần chạy dựng lại cả cảnh từ code.
- Đơn vị: mét. Góc trong các hàm của bộ máy: độ.
- Video dọc 9:16, 24 hình/giây (`dong_co_tap2.py:23`, `the_gioi_tap2.py:806-810`).
- Trục thế giới (phố tập 2):
  - Phố chạy dọc trục X. Lòng đường y từ -4 tới 4.
  - Vỉa hè |y| 4–7 cao 0,15 m. Dải cỏ |y| 7–9 cao 0,12 m (`dong_co_tap2.py:125-135`).
  - Dãy nhà bắc: mặt tiền ở y = 9, nhìn về -Y. Dãy nam: mặt tiền y = -9, xoay 180° (`the_gioi_tap2.py:530-538`).
  - Tầng trệt cao `H_TRET = 3.4`, mỗi tầng trên cao `FH = 3.0` (`the_gioi_tap2.py:25`).
- Nhân vật: gốc = sàn giữa hai bàn chân. `rz = 0` thì mặt nhìn về -Y (`nhan_vat_tap2.py:7`, `dong_co_tap2.py:138-140`).

---

## 1. Sơ đồ file

### 1.1 Các file và việc của từng file

| File | Việc |
|---|---|
| `quay_tap2.py` | Điểm chạy. Nạp bộ máy, nạp các file góc, gọi `DC.quay()` (`quay_tap2.py:6-8`). |
| `dong_co_tap2.py` | Bộ máy: dựng cảnh + nhân vật, lịch góc theo giọng, máy quay, lớp "sống", đi bộ, kiểm tra, render. |
| `goc_tap2_a.py` | Góc máy câu 1–21 + tiện ích dùng chung (`goc_tap2_a.py:1-157`). |
| `goc_tap2_b.py` | Góc máy câu 22–42 (`goc_tap2_b.py:1-24`). |
| `goc_tap2_sua.py` | Bản sửa: ghi đè một số góc cũ, kéo máy lại gần (`goc_tap2_sua.py:11-75`). |
| `dung_set_tap2.py` | Dựng phố ngoài trời: hai dãy nhà, tháp thị trưởng, nhà Kay, tiệm xôi (`dung_set_tap2.py:121-137`). |
| `the_gioi_tap2.py` | Thư viện "thế giới": vật liệu, biển chữ, đồ phố, nhà tháp, nắng, render, đo phơi sáng. |
| `canh_tap2.py` | Các nơi mới trong nhà/trên cao + đạo cụ + khói lửa + xe cứu hỏa (`canh_tap2.py:1137-1174`). |
| `nhan_vat_tap2.py` | Nhân vật của tập: Kay chuẩn, mẹ thu nhỏ, Tin, tên trộm, trẻ, lính cứu hỏa, ấm, chén. |
| `ghep_tap2.py` | Ghép khung hình thành MP4 bằng ffmpeg (chạy bằng python thường). |
| `bang_nhan_vat_tap2.py` | Ảnh xếp hàng nhân vật để duyệt, ghi `render/nhan_vat/chieu_cao.json`. |
| `khung_mau_tap2.py` | Ảnh mẫu bối cảnh + nhân vật (khung A–E) để duyệt. |
| `mau_canh_tap2.py` | Ảnh mẫu các nơi mới (khung F–N) để duyệt. |
| `lib/dung_set_cau40.py` | Bộ dựng lưới `MB`, kho vật liệu `M`, `text_obj`, thư mục ảnh `TEX = lib/tex`. |
| `lib/avatar_roblox.py` | Bộ avatar: thân, tay, chân, đầu, áo, tóc, mũ, Kay chuẩn, dân. |
| `lib/nhan_vat_cau40.py` | Vẽ mặt (`make_face`), đổi mặt (`set_face`), chớp mắt (`anh_chop`), tư thế Kay. |
| `lib/nhan_vat_phu_cau40.py` | Mẹ, cô Ba, thị trưởng (bản cũ), tư thế `pose_me`, `pose_co_ba`. |
| `lib/nhan_vat_dan_cau40.py` | Mặt `danong`/`danba`, `pose_dan`, `cam_tay`. |
| `lib/tex/` | Ảnh mặt PNG được tạo khi chạy (`mat_<who>_<kiểu>.png`). |
| `ban-da-dang/` | Bản code lúc đăng (không có `goc_tap2_sua.py`). Vai trò khác: chưa rõ. Không dùng để làm tập mới. |
| `tap2_set.blend` | File cảnh do `dung_set_tap2.py` lưu khi chạy riêng. Bộ quay không đọc file này. |

Công cụ đo nằm NGOÀI thư mục tập: `roblox-ke-chuyen/cong-cu/` (cùng cấp với `tap-2/`).
Bộ máy tìm nó ở `CONG_CU = TAP/../roblox-ke-chuyen/cong-cu` (`dong_co_tap2.py:675`).
Các file cần: `soi_xuyen.py`, `soi_cham_san.py`, `soi_dau_than.py`, `soi_doi_mat.py`, `soi_khung_mat.py`, `do_nguoi_khung.py`.

### 1.2 Đồ thị gọi

```
quay_tap2.py
 ├─ import dong_co_tap2 (DC)            # import là dựng cả cảnh ngay
 │    ├─ dung_set_tap2.dung(luu=False)  # the_gioi_tap2 (W): vật liệu, trời, nắng, phố, nhà, biển
 │    ├─ canh_tap2.dung_them()          # nơi trong nhà, đạo cụ, khói lửa, xe
 │    ├─ W.cai_render(RES, MAU)
 │    ├─ nhan_vat_tap2 (T) -> lib/avatar_roblox (AV), lib/nhan_vat_cau40 (NV), ...
 │    ├─ đọc am-thanh/moc-giong-ban6.json, am-thanh/moc-tu-ban6.json
 │    └─ dựng nhân vật, chụp tư thế gốc
 ├─ import goc_tap2_a, goc_tap2_b, goc_tap2_sua   # đăng ký góc vào GOC bằng @goc
 └─ DC.quay()                                      # chạy theo cờ dòng lệnh
```

Trích `dong_co_tap2.py:33-36`:

```python
RES, MAU = arg("--res", 540), arg("--mau", 16)
D.dung(luu=False)
C.dung_them()
W.cai_render(RES, MAU)
```

Thứ tự nạp file góc: `goc_tap2_a` → `goc_tap2_b` (import `goc_tap2_a`) → `goc_tap2_sua` (import `goc_tap2_b`).
File nạp sau ghi đè góc trùng tên của file trước.

### 1.3 Dữ liệu vào

1. `am-thanh/moc-giong-ban6.json` — mốc từng câu. Dùng khoá `moc`, mỗi phần tử có `cau`, `bat_dau` (giây), ngoài ra có `loi`, `ket_thuc`.
2. `am-thanh/moc-tu-ban6.json` — mốc từng chữ. Dùng khoá `tu`, mỗi phần tử có `cau`, `w` (chữ, giữ cả dấu câu), `t` (giây bắt đầu), `e` (giây kết thúc).

Trích `dong_co_tap2.py:49-51`:

```python
MOC = {m["cau"]: m for m in json.load(open(os.path.join(TAP, "am-thanh", "moc-giong-ban6.json"), encoding="utf-8"))["moc"]}
TU = json.load(open(os.path.join(TAP, "am-thanh", "moc-tu-ban6.json"), encoding="utf-8"))["tu"]
END = 155.65
```

Hai file này do công cụ ngoài Blender làm ra (trong `tap-2/cong-cu/`):
- `doc_giong_tap2.py`: đọc giọng từng câu, ghi mốc câu. Cần khoá dịch vụ giọng. Chi tiết: chưa rõ.
- `moc_tu.py`: Whisper nghe từng câu, gán mốc cho đúng chữ kịch bản → `moc-tu-ban6.json`.
- `phu_de_tap2.py`: làm phụ đề → `render/phu-de-ban6.ass`.
- `am-thanh/tieng_dong_tap2.py`: thêm tiếng động → `am-thanh/tap2-giong-nhac-dong.wav`.
- File trộn giọng + nhạc `tap2-giong-nhac.wav` làm bằng công cụ nào: chưa rõ.

### 1.4 Dữ liệu ra (thư mục `tap-2/render/quay/`)

| Đường dẫn | Ghi bởi |
|---|---|
| `lich.json` | Mọi lần chạy `quay()`: `[id, câu, t0, t1, f0, f1]` (`dong_co_tap2.py:727`). |
| `phoi.json` | Phơi sáng đo cho từng góc (`dong_co_tap2.py:1057-1063`). |
| `dich.json` | Chỗ đứng dịch thêm do `--giai` tìm ra (`dong_co_tap2.py:674`, `978`). |
| `nguoi.json` | Kết quả `--do-nguoi` (`dong_co_tap2.py:1106-1107`). |
| `anh/<id>.png`, `anh_uNN/<id>.png` | Ảnh tĩnh `--anh` (`dong_co_tap2.py:1066-1071`). |
| `khung<RES>/<id>/<khung 5 số>.png` | Đủ khung `--phim` (`dong_co_tap2.py:1072-1103`). |
| `_ghep<RES>/` | File tạm của `ghep_tap2.py`. |

### 1.5 Thứ tự làm

1. Duyệt nhân vật: `bang_nhan_vat_tap2.py`, `khung_mau_tap2.py`.
2. Duyệt nơi quay: `mau_canh_tap2.py`.
3. Lập lịch: `quay_tap2.py -- --liet-ke`.
4. Chạy thử: `--thu`. Soi: `--soi`, `--giai`, `--khung-mat`, `--do-nguoi`.
5. Ảnh tĩnh: `--anh`. Xem từng góc.
6. Render đủ khung: `--phim --res 1080`.
7. Ghép: `python ghep_tap2.py --res 1080 --ra ...`.

---

## 2. Dựng nơi quay

### 2.1 Bộ dựng lưới `MB`

`MB` ở `lib/dung_set_cau40.py:361-510`. Mỗi `MB(tên)` gom nhiều khối thành một vật.

| Hàm | Chữ ký (`lib/dung_set_cau40.py`) |
|---|---|
| hộp | `box(c, s, mat, R=None, jitter_uv=True)` (`:372`) — tâm `c`, cỡ `s` |
| ống nhiều đoạn | `tube(pts, radii, mat, segs=10, cap=True, smooth=True, v0=None)` (`:404`) |
| trụ | `cyl(p1, p2, r, mat, segs=10, cap=True)` (`:450`) |
| tiện tròn | `lathe(profile, center, mat, segs=20, R=None, smooth=True)` (`:453`) — `profile` là các cặp (bán kính, z) |
| tứ giác | `quad(a, b, c, d, mat, uvs=..., smooth=True)` (`:476`) |
| dải | `strip(pts, widths, side, mat)` (`:482`) |
| xong | `done(coll_, bevel=0.0, recalc=True, loc=(0,0,0))` (`:497`) — trả object |

Xoay khối: `S.rotx`, `S.roty`, `S.rotz` (truyền vào `R=`). `mat` là vật liệu thật: `M["T2_Go"]`.

Ví dụ ngắn, đủ một món đồ (`canh_tap2.py:1124-1133`):

```python
def hang_rao_hang_xom(c):
    g = MB("HangRao_HX")
    for k in range(10):
        y = 7.2 + k * 0.2
        g.box((39.3, y, 0.62), (0.05, 0.1, 1.0), M["T2_Son_Trang"])
        g.lathe([(0.0, 0.0), (0.06, 0.0), (0.0, 0.08)], (39.3, y, 1.12), M["T2_Son_Trang"], segs=4)
    for z in (0.35, 0.9):
        g.box((39.28, 8.1, z), (0.04, 2.0, 0.07), M["T2_Son_Trang"])
    g.done(c, bevel=0.005)
```

### 2.2 Vật liệu có sẵn

Kho chung `M` (dict tên → vật liệu). Vật liệu chỉ có sau khi gọi hàm tạo.

- `W.vat_lieu()` (`the_gioi_tap2.py:218-279`) tạo: `T2_Gach_Cam/Do/Kem/Xam`, `T2_Van_BacHa/Vang/Hong/Lam/Tim/Trang/Cu/Cam`, `T2_Son_Kem/Trang/XanhNgoc/Hong/Vang`, `T2_Vien_Trang/Nau/Den`, `T2_Vang_Kim`, `T2_Mai_Xam/Do`, `T2_BeTong`, `T2_Duong`, `T2_Via`, `T2_Co`, `T2_La1/La2`, `T2_ThanCay`, `T2_SatDen`, `T2_Kim`, `T2_DoTuoi`, `T2_XanhLaCay`, `T2_Go`, `T2_Go_Sam`, `T2_Cua_XanhNgoc/Do/Vang/Lam`, `T2_May`, `T2_Chu_Trang/Den/Do`, `T2_Bang_Den/Kem/Xanh/Do/Vang`, `T2_Hoa_Do/Vang/Tim`, `T2_Dat`, `T2_CatTong`, `T2_Ga_Trang/Mao/Mo`, `T2_MangNhen`, `T2_Kinh`, `T2_Thuoc`, `T2_NenXa`, `T2_Den_Am`, `T2_Xa_*`.
- `C.vat_lieu_them()` (`canh_tap2.py:110-152`) tạo thêm: `T2_Mai_Cam`, `T2_San_Go`, `T2_San_Lop`, `T2_Tuong_Trong`, `T2_Tuong_Lop`, `T2_TranTrang`, `T2_Tran_Go`, `T2_Tran_Sanh`, `T2_San_Mai`, `T2_Bang_Phan`, `T2_Phan_Trang`, `T2_DaHoa`, `T2_San_Kho`, `T2_Tuong_Sanh`, `T2_Dong`, đèn phát sáng `T2_Den_Do`, `T2_Den_XanhLa`, `T2_ManHinh`, `T2_DenTran`, `T2_DenDay`, khói lửa `T2_Khoi`, `T2_Khoi2`, `T2_Lua`, `T2_Lua_Vang`, vải `T2_Vai_Trang/Do`, `T2_Tham`, `T2_Rem`, `T2_Giay`, `T2_Bia`, `T2_Vo_Xanh`, `T2_DienThoai`, `T2_Bong_Do/Vang/Lam/Trang/Hong/XanhLa`, `T2_Thung_Phao`.
- Bộ màu nhà `W.KIEU` (`the_gioi_tap2.py:434-444`): `cam`, `kem`, `bacha`, `vang`, `hong`, `lam`, `tim`, `thitruong`, `kay`. Mỗi bộ = (tường trên 1, tường trên 2, tường trệt, viền, cửa).

Tạo vật liệu mới (hàm trả lại cái cũ nếu tên đã có):
- Màu nhựa: `W.m_mau(nm, col, rough=0.5, coat=0.15, amt=0.05, metal=0.0)` (`the_gioi_tap2.py:60`).
- Phát sáng: `W.m_phat(nm, col, strength=3.0)` (`:71`).
- Gạch: `W.m_gach(nm, col, vua=None, sc_=2.6)` (`:81`). Ván: `W.m_van(nm, col, buoc=0.2)` (`:105`).
- Vải, nhựa, da cho nhân vật: xem mục 3.3.

### 2.3 Nhà phố (nhà tháp)

Hàm `W.nha_thap(name, x, n, w=8.0, d=7.0, kieu="cam", bac=True, mai="phang", coll_=None, seed=0, cs_dong=None, bien_noc=True, thuoc=True, ban_cong=False, quay=0.0, y_mat=9.0, do_noc=True)` (`the_gioi_tap2.py:530-636`).

- `bac=True`: dãy bắc. `False`: dãy nam (xoay 180°).
- `mai`: `"phang"` hoặc mái dốc (giá trị khác, tập 2 dùng `"doc"`).
- `thuoc=True`: dựng thước đo cạnh cửa + vạch đỏ + bảng luật "KHÁCH MỚI: -1 PHÂN · +1 TẦNG" (`:596`). Đây là luật riêng tập 2. Tập mới: tắt `thuoc` hoặc đổi chữ.
- Thông tin lưu ở `W.NHA[name]`: `root`, `n`, `w`, `d`, `kieu`, `thuoc`, `vach`, `bien_luat`, `bien_tang_bang`, `bien_tang`, `tangA`, `tangB`, `tang_moi`, `mai`, `bien_noc`.
- Đổi số tầng: `W.dat_tang(name, n)` (n lẻ = tầng đang mọc), `W.dat_so_tang(name, so)` đổi chữ biển (`:639-661`). Cao độ sàn tầng k: `W.z_tang(k)` (`:664`).

Khai báo hai dãy nhà bằng bảng (`dung_set_tap2.py:19-30`), rồi dựng trong `dung()` (`:126-131`):

```python
DAY_BAC = [("Nha_A", -66, 45, 8, "lam", "phang", True), ("Nha_Tin", -54, 120, 9, "kem", "phang", True), ...]
for k, (nm, x, n, w, kieu, mai, bc) in enumerate(DAY_BAC):
    d = 14.0 if nm == "ThapTT" else (7.0 if w <= 8 else 8.0)
    W.nha_thap(nm, x, n, w=w, d=d, kieu=kieu, bac=True, mai=mai, coll_=C, seed=10 + k, ban_cong=bc,
               do_noc=(nm != "Nha_Kay"))
```

Cửa mở được: `C.cua_mo(nha, coll_)` thêm ô cửa tối + lá cửa, lưu `info["la_cua"]` (`canh_tap2.py:220-232`). Trong góc máy mở bằng `cua(nha, goc_do)`.

### 2.4 Phòng trong nhà

Công cụ ở `canh_tap2.py:158-217`:
- `tuong_x(g, y, x0, x1, z0, z1, day, mat, lo=())`: tường song song trục X, khoét lỗ `(xa, xb, za, zb)`.
- `tuong_y(g, x, y0, y1, z0, z1, day, mat, lo=())`: tường song song trục Y, lỗ `(ya, yb, za, zb)`.
- `khung_cs(g, x, y, z, w, h, mat, truc='x', ra=-1, sau=0.12)`: khung cửa sổ (`mat` là TÊN vật liệu).
- `cua_la(name, coll_, w, h, mat, num_mat="T2_Vang_Kim", sau=0.05)`: lá cửa, gốc ở bản lề, mở bằng `rotation_euler.z`.
- `obj_rong(name, coll_, loc, parent)`: vật rỗng làm gốc.

Mẫu: nhà Kay có trong nhà (`canh_tap2.py:238-439`). Tường hai lớp, khoét cửa (`:247-256`):

```python
lo_t = [(-dw / 2, dw / 2, 0.0, dh)] + cs_truoc
tuong_x(g, -d / 2 + 0.035, -w / 2, w / 2, 0, HT, 0.07, VO, lo_t)          # da ngoài
tuong_x(g, -d / 2 + 0.11, -w / 2 + 0.15, w / 2 - 0.15, 0.2, HT - 0.24, 0.08, TR, lo_t)   # da trong
```

Quy tắc khi dựng phòng:
- Gắn mọi thứ vào gốc nhà: `vo.parent = root`. Khi nhà đổi chỗ, đồ đi theo.
- Lưu tay cầm vào `info[...]` để góc máy dùng (ví dụ `info["bien_trong"]`, `info["chen_up"]`, `info["hoi"]`, `:376-404`).
- Đồ ẩn lúc đầu (`hide_render = True`), góc nào cần thì bật (cầu thang xoắn `:416`).
- Trong nhà phải có đèn riêng (xem 2.8).

### 2.5 Nơi riêng xa phố

- Đặt ở chỗ trống của thế giới. Ví dụ lớp học `LOP = dict(x0=0.0, x1=10.0, y0=-37.0, y1=-30.0, z0=3.4, z1=6.6)` (`canh_tap2.py:582`).
- Dọn vật nền chắn chỗ: lớp học xoá các `ThapXa_` trong vùng (`canh_tap2.py:588-592`).
- Nơi trong tháp dùng collection riêng, tắt render mặc định: `T2_N3`, `T2_N11`, `T2_N13` (`canh_tap2.py:1164-1165`). Góc nào cần thì `coll_hien("T2_N3", True)` (`dong_co_tap2.py:113`).
- Quay bên trong tháp cao: `thap_rong(True)` bỏ mảng tầng tháp (`dong_co_tap2.py:581-583`).

### 2.6 Biển chữ tiếng Việt

- `W.bien(name, body, w, h, loc, rot_z, nen="T2_Bang_Xanh", mau_chu="T2_Chu_Trang", coll_=None, size=None, vien="T2_Vien_Trang", font=FONT, day=0.06, parent=None, tilt=0.0)` → trả `(bảng, chữ)` (`the_gioi_tap2.py:292-306`). Chữ hướng -Y khi `rot_z = 0`.
- `W.chu(name, body, size, loc, rot, mat="T2_Chu_Trang", coll_=None, font=FONT, extrude=0.01, align='CENTER', parent=None)` cho chữ rời (`:285-289`).
- Phông (`the_gioi_tap2.py:22-24`): `FONT` = Segoe UI Black (đủ dấu), `FONT_B` = Segoe UI Bold, `FONT_PHAN` = Candara (chữ kiểu viết tay; Segoe Print thiếu Ệ, Ờ, Ầ). Đường dẫn là `C:\Windows\Fonts\...`. Máy không phải Windows phải đổi. Phông thay thế: chưa rõ.
- Xuống dòng bằng `\n` (`the_gioi_tap2.py:737`).
- Đổi chữ khi quay: `t.data.body = "..."` (`goc_tap2_a.py:122`).

Ví dụ biển hiệu gắn vào nhà (`dung_set_tap2.py:116-117`):

```python
b, t = W.bien("CoBa_BienHieu", "XÔI CÔ BA", 3.6, 0.7, (0, -d / 2 - 0.2, W.H_TRET + 0.62), 0, nen="T2_Bang_Vang", mau_chu="T2_Chu_Do",
              coll_=c, size=0.42, vien="T2_Vien_Nau", parent=root)
```

### 2.7 Đồ phố và đạo cụ có sẵn

- Đồ phố (`the_gioi_tap2.py:312-430`): `cay(c, x, y, s=1.0, z=0.0)`, `den_duong(c, x, y, huong=1)`, `ghe(c, x, y, rz=0.0)`, `tru_cuu_hoa(c, x, y)`, `thung_rac(c, x, y)`, `xe(c, x, y, rz, mau)`, `bon_hoa(c, x, y, rz=0.0, w=1.0, hoa="T2_Hoa_Do")`, `may(c, x, y, z, s=1.0, seed=0)`, `ga(c, name, loc, rz=0.0)`.
- Phố, quảng trường, nền xa: `W.pho(c)`, `W.quang_truong(c)`, `W.thap_xa(c, n=70, seed=5)`, `W.may_troi(c)`. Đồng hồ quảng trường: `W.dat_dong_ho(gio, phut)`.
- Không trồng cây trước cửa có cảnh cận: `CHUA_CAY` (`the_gioi_tap2.py:26`).
- Đạo cụ (`canh_tap2.py:1014-1121`): `dien_thoai(name, c, chu=None, anh_thap=False)`, `bo_hoa(name, c)`, `am_nuoc(name, c)`, `vo_kay(c)`, `to_truy_na(c)`, `bia_cat_tong(c)`, `cua_cuon_co_ba(c)`.
- Đồ nhân vật (`nhan_vat_tap2.py:366-402`): `T.am_tra(name, coll, s=1.0)`, `T.chen(name, coll, up=True)`.
- Khói/lửa: lớp `Khoi(name, coll_, n, mat, r, seed, mats)` với `hien(v)`, `cot(t, goc, cao, rong, toc, r0, r1, lech, chu_ky)` (cột khói), `bung(t, goc, rr, toc)` (lửa bùng) (`canh_tap2.py:912-947`).

### 2.8 Đưa nơi mới vào thế giới

1. Viết hàm `ten_noi(c)` trong file cảnh của tập.
2. Gọi nó trong `dung()` (ngoài phố, `dung_set_tap2.py:121-137`) hoặc `dung_them()` (trong nhà, đạo cụ, `canh_tap2.py:1137-1174`).
3. Mỗi nơi một collection: `W.coll("T2_N8")`. Nơi khuất thì tắt render mặc định.
4. Lưu tay cầm vào `W.NHA[...]` hoặc `C.CANH[...]` để góc máy gọi.
5. Vật nào góc máy sẽ sửa: thêm trả lại trạng thái trong `tat_ca_lai()` hoặc đăng ký `giu(...)` (mục 5.1).

### 2.9 Ánh sáng và phơi sáng

- Nắng: `W.anh_sang()` tạo đèn SUN "T2_Nang", năng lượng 4.6, góc 2°, màu (1, 0.96, 0.9), xoay (42°, 0, -28°) (`the_gioi_tap2.py:797-803`).
- Trời: `W.m_troi()`, độ sáng `TROI = 0.5` (`:27`).
- Màu ảnh: `NHIN = ('Standard', 'High Contrast', -0.1)`, `BAO_HOA = 1.4`, `TUONG_PHAN = 4.0` (`:28-30`).
- `W.cai_render(res, mau)`: Eevee, raytracing SCREEN, fast GI, khung `res × res*16/9`, hậu kỳ "T2_HauKy" = Glare bloom → HueSat "BaoHoa" → BrightContrast "TuongPhan" (`:806-848`).
- Đèn trong nhà Kay: POINT 60 W ấm + AREA 140 W trên trần (`canh_tap2.py:422-426`).
- Đèn riêng cho một góc: tạo ở file góc, tắt mặc định, đăng ký `giu`, bật trong góc (`goc_tap2_b.py:937-940`):

```python
_dcd = bpy.data.lights.new("Tin_DenCua", 'AREA'); _dcd.energy = 320; _dcd.size = 4.0; _dcd.color = (1.0, 0.95, 0.9)
DEN_CUA_TIN = bpy.data.objects.new("Tin_DenCua", _dcd); bpy.context.scene.collection.objects.link(DEN_CUA_TIN)
DEN_CUA_TIN.location = (XT + 0.6, 5.4, 3.0); DEN_CUA_TIN.rotation_euler = (R_(72), 0, 0); DEN_CUA_TIN.hide_render = True
giu(DEN_CUA_TIN)
```

- Phơi sáng tự động: `W.tu_phoi_sang(muc=0.49, lan=4, res=144)` render nhỏ, đo độ sáng trung bình, chỉnh exposure tới gần `muc`, giữ bão hòa trong 0,43–0,53 (`the_gioi_tap2.py:856-884`).
- Bộ quay đo một lần mỗi góc ở khung `u_anh` (mặc định giữa góc), lưu `phoi.json`. Góc đã có số thì không đo lại. Muốn đo lại: `--do-lai` (`dong_co_tap2.py:1057-1065`).
- Mỗi góc có thể đặt mức riêng `muc=0.44` (`goc_tap2_a.py:204`) và đổi phơi sáng theo thời gian `phoi_doi=lambda u: ...` (stop, cộng vào mức đo, `goc_tap2_b.py:1020`, `dong_co_tap2.py:785-786`).

---

## 3. Nhân vật

### 3.1 Cấu trúc một nhân vật

- Hàm lõi: `AV.than_dung(name, who, face, coll, P, ao_fn, head_mat=None)` → `(root, parts)` (`lib/avatar_roblox.py:470-499`).
- `root` là vật rỗng. `parts` là dict bộ phận: `Chan_T`, `Chan_P`, `OngChan_T`, `OngChan_P`, `Than`, `Tay_T`, `Tay_P`, `CangTay_T`, `CangTay_P`, `Dau`. Thêm tay: `Toc`, `NonLa`, `BitMat`, `Tui`...
- Hậu tố `_T` / `_P` = trái / phải theo tên trong code. `_T` nằm ở phía x âm cục bộ của nhân vật (`lib/avatar_roblox.py:343`, `374`).
- Cuối hàm dựng PHẢI có (bộ máy đọc lại theo tên, `dong_co_tap2.py:265-275`):

```python
root["parts"] = [p.name for p in parts.values()]
root["who"] = "tin"            # khoá mặt trong NV.FACE_ARGS
```

### 3.2 Tham số thân `P`

Mẫu Tin (`nhan_vat_tap2.py:158-162`):

```python
P_TIN = dict(HIP=0.58, TH=0.53, TW=0.5, TD=0.26, AW=0.225, AD=0.245, EL=0.26, LA=0.24, KN=0.28,
             skin_mat="T2_Da_Tin", skin_rgb=(0.62, 0.4, 0.27), top_m="T2_BongChay_CoBan",
             bot=dict(m="T2_Jean_Xam", hem="T2_Jean_XamSang", kind="jean", cuff=False),
             shoe=dict(up="AV_Giay_Trang", sole="T2_De_CoBan", lace="AV_Day_Trang"),
             sleeve=dict(m="T2_BongChay_CoBan", cuff="T2_Gan_Trang", stripe="T2_Gan_Trang"))
```

| Khoá | Nghĩa (theo `lib/avatar_roblox.py:334-417`, `470-499`) |
|---|---|
| `HIP` | cao khớp hông = dài chân |
| `KN` | dài đùi (ống chân = `HIP - KN`) |
| `TH`, `TW`, `TD` | cao, rộng, dày thân |
| `AW`, `AD` | rộng, dày tay |
| `EL` | dài bắp tay; `LA` dài cẳng tay + bàn tay; `HAND` dài bàn tay (mặc định 0.1) |
| `SH_UP` | vai thấp hơn mặt trên thân (mặc định 0.075) |
| `HR`, `HH` | bán kính, chiều cao đầu (mặc định `NV.HEAD_R = 0.175`, `NV.HEAD_H = 0.34`) |
| `b` | độ mập (1.0 = chuẩn; > 1.3 bo tròn thân) |
| `LW`, `LD` | rộng, dày chân (tự tính nếu bỏ trống) |
| `skin_mat`, `skin_rgb` | vật liệu da, màu da đầu |
| `top_m` | vật liệu thân áo |
| `bot` | quần: `m`, `hem`, `kind` ("jean" có đường may), `cuff` (xắn gấu) |
| `shoe` | giày: `up`, `sole`, `acc`, `lace`, `kind` ("sneaker" mặc định, "da") |
| `sleeve` | tay áo: `m`, `cuff`, `stripe` (sọc), `short` (tay ngắn) |
| `vong` | vòng bạc cổ tay trái |

### 3.3 Vải, nhựa, da

- `AV._vai(nm, kieu, col, sc=10.0, dk=0.7, tone=0.25, bstr=0.25, rough=0.85, sheen=0.3, soc=None, coat=0.0, ao=0.38)` (`lib/avatar_roblox.py:139`). `kieu` dùng trong tập 2: `thun`, `gan`, `jean`, `bo`.
- `AV._pl(nm, col, rough=0.55, metal=0.0, coat=0.0)`: nhựa trơn (`:36`).
- `AV._da(nm, rgb)`: da (`:190`).
- Tạo trong một hàm `mats()` chạy một lần (`nhan_vat_tap2.py:60-98`). Ví dụ `:68-77`:

```python
AV._vai("T2_BongChay_CoBan", "thun", (0.02, 0.09, 0.42), sc=15, dk=0.75, tone=0.25)
AV._vai("T2_Gan_Trang", "gan", (0.85, 0.85, 0.83), sc=22, dk=0.6)
AV._pl("T2_Mu_Trang", (0.9, 0.9, 0.88), 0.5)
AV._da("T2_Da_Tin", (0.62, 0.4, 0.27))
```

### 3.4 Áo, tóc, mũ, phụ kiện

- Áo (`ao_fn(g, W, D, TH)` vẽ lên thân): `AV.ao_hoodie(g, W, D, TH, m, md, acc=None, chu=None)`, `AV.ao_thun(g, W, D, TH, m, md, in_hinh=None)`, `AV.ao_cardigan(g, W, D, TH, m, md, inner, nut, so_nut=5, vneck=0.2)`, `AV.ao_khoac(g, W, D, TH, m, md, inner, co=True)`, `AV.ao_vest(g, W, D, TH, m, mvien, mshirt, mtie, nut, no=False)`. Hoặc tự viết như `_ao_bong_chay` (`nhan_vat_tap2.py:165-183`).
- Tóc: `AV.toc_kay`, `AV.toc_me`, `AV.toc_ongsau`, `AV.toc_coba`, `AV.toc_tt`, `AV.toc_dan_nam(g, tm, v)` (v 0/1/2), `AV.toc_dan_nu(g, tm, v)` (v 0/1/2).
- Mũ: `AV.mu_luoi_trai(g, m, mvien)`, `AV.mu_luoi_trai_det(g, m, mnut, r=0.2)`, `AV.mu_bucket(g, m, mvien)`. Mũ tự dựng bằng `lathe`: mũ len (`nhan_vat_tap2.py:271-274`), mũ cứu hỏa (`:343-347`).
- Gắn phụ kiện: dựng bằng `MB`, rồi `finish(g, root, loc, coll, bevel=..., parent=parts["Dau"])` (gắn đầu) hoặc `parent=parts["Than"]` (gắn thân). Ví dụ túi đeo sau lưng (`nhan_vat_tap2.py:276-284`).

### 3.5 Nhân vật mới: các bước

1. Đăng ký thông số mặt cho `who` mới TRƯỚC khi dựng (`nhan_vat_tap2.py:28-32`). Nếu thiếu, `AV.dau` lỗi vì đọc `NV.FACE_ARGS[who]` (`lib/avatar_roblox.py:411`).
2. Tạo vải/da trong `mats()`.
3. Viết `P` + hàm áo.
4. Gọi `AV.than_dung`, thêm tóc/mũ, ghi `root["parts"]`, `root["who"]`.
5. Muốn chiều cao cố định: đo rồi co giãn cả người, ghi `root["ti_le"]` (`nhan_vat_tap2.py:287-290`).

Mẫu thật: Tin (`nhan_vat_tap2.py:195-205`):

```python
def tin(name="NV_Tin", face="tu_dac", coll=None):
    mats()
    coll = coll or S.C_NV
    root, parts = AV.than_dung(name, "tin", face, coll, P_TIN, _ao_bong_chay)
    g = MB(f"{name}_Toc")
    AV.toc_dan_nam(g, M["AV_Toc_Den"], 2)
    parts["Toc"] = finish(g, root, (0, 0, 0), coll, bevel=0, parent=parts["Dau"], subsurf=1)
    parts["NonLa"] = _mu_nguoc(name, root, coll, parts)
    root["parts"] = [p.name for p in parts.values()]
    root["who"] = "tin"
    return root, parts
```

Khoá mặt (`NV.FACE_ARGS[who]`, `lib/nhan_vat_cau40.py:72-74`): `brow_col`, `eye_col`, `brow_thick`, `eye_w`, `eye_h`, `eye_dx`, `eye_y`, `mouth_dy`, `mouth_s`, `lashes`, `lip_col`, `blush`, `nep`. Ví dụ (`nhan_vat_tap2.py:28`):

```python
NV.FACE_ARGS["tin"] = dict(brow_thick=0.034, eye_w=0.13, eye_h=0.128, eye_dx=0.19, eye_y=0.49, mouth_s=1.3)
```

Thu nhỏ theo chiều cao đích (`nhan_vat_tap2.py:128-137`, `ME_CAO = 0.54`):

```python
root, parts = AV.build_me(name, face, coll or S.C_NV)
bpy.context.view_layer.update()
h = _cao(root)
s = ME_CAO / h
root.scale = (s, s, s)
root["ti_le"] = s
```

### 3.6 Kay bản chuẩn (KHÔNG sửa)

- Gọi `T.kay(name, face, coll)` (`nhan_vat_tap2.py:108-125`).
- `KAY_AO = "tim"`, `DA_KAY_TRANG = (0.8, 0.55, 0.45)` (`:104-105`).
- Hoodie tím `T2_Hoodie_Tim` màu (0.26, 0.045, 0.4), bo `T2_Hoodie_TimDam` (`:116-117`). Hàm thay vật liệu hoodie xanh rêu gốc sang tím (`:119-124`).
- Thân dựng bằng `AV.build_kay` + `AV.P_KAY` (cao hông 0,62), túi đeo chéo, tóc `toc_kay` (`lib/avatar_roblox.py:630-662`).
- Không đổi `P_KAY`, `KAY_AO`, `DA_KAY_TRANG`, màu hoodie, túi, tóc.
- Nhân vật khác tránh màu tím của Kay. Danh sách màu tránh cho trẻ: `nhan_vat_tap2.py:85`.

### 3.7 Dân và trẻ con

Dân: `T.dan(name, **kw)` → `AV.build_dan(name, gioi="nam", ao="nau", quan="den", face="thuong", coll=None, b=1.0, da=0, non=False, khan=None, tadai=False, toc="den", tapde=False)` (`lib/avatar_roblox.py:998-1087`).
- `gioi`: `"nam"` / `"nu"` (mặt `danong` / `danba`).
- `ao`: `nau`, `xamtro`, `xanhxam`, `nauden`, `do` (cô dâu), `xanhduong` (chú rể vest).
- `quan`: `den`, `nausam`, `trang`, `xamden` (`QUAN_DAN`, `:873`).
- `da`: số thứ tự màu da trong `DA_DAN`. `non=True`: đội mũ. `toc="bac"`: tóc bạc. `tapde=True`: tạp dề.
- `khan`, `tadai` có trong chữ ký nhưng thân hàm không dùng.

Danh sách dân của tập 2 (`dong_co_tap2.py:293-296`):

```python
_AO = ("nau", "xanhxam", "xamtro", "nauden")
DAN = [T.dan(f"Dan{k}", gioi=("nam", "nu")[k % 2], ao=_AO[k % 4], quan="den", face="thuong", coll=CNV, da=k,
             non=(k in (1, 4, 6, 9))) for k in range(12)]
TRE = [T.tre(f"Tre{k}", k, "cuoi", CNV) for k in range(10)]
```

Trẻ: `T.tre(name, k=0, face="thuong", coll=None, nu=None)` (`nhan_vat_tap2.py:300-326`).
- `k` lẻ là nữ (mặc định). Chiều cao đổi theo `k`. Áo theo `_MAU_TRE` (8 màu). Da theo `DA_TRE` (4 màu).
- `k % 3 == 0` mặc hoodie, còn lại áo thun.
- `who` = `"tre"` hoặc `"tre_nu"`.

Mỗi người dùng chung một mặt trong nhiều góc. Bộ máy nhân bản vật liệu đầu cho từng người (`_rieng_mat`, `dong_co_tap2.py:278-282`), nên đổi mặt người này không lây sang người kia. Tên trộm không nhân bản (mặt vẽ riêng).

### 3.8 Đăng ký nhân vật vào bộ máy

Trong `dong_co_tap2.py:285-306`:
1. Dựng: `tin, tp = T.tin("Tin", "tu_dac", CNV)`.
2. Thêm vào vòng lặp `P` (dòng `:299`). Thêm vào `BASE` và `NHAN_VAT` (`:305-306`).
3. Nếu `root["who"]` chưa có thì thêm vào `WHO` (`:298`).
4. Đặt tư thế gốc trước khi chụp (`:663-670`), ví dụ `NV.pose_cay(kp, "dung")`.
5. Thứ tự ưu tiên khi tự dịch chỗ (`_hang`, `:683-686`): dân/trẻ dịch trước, Kay sau cùng.

### 3.9 Đồ cầm tay

| Việc | Hàm |
|---|---|
| Gắn đồ vào cẳng tay | `cam_vat(vat, r, ben="P", lech=(0.0, -0.12, -0.26))` (`dong_co_tap2.py:636-645`) |
| Bó hoa thẳng đứng | `hoa_cam(hoa, r, ben="P")` (`goc_tap2_a.py:57-61`) |
| Chén đứng thẳng (gọi mỗi khung) | `chen_tay(chen, r, lech=(0.0, -0.06, -0.3))` (`goc_tap2_b.py:39-45`) |
| Bìa cầm trước ngực | `bia_truoc(r, lat=0.0, ra=0.36)` (`goc_tap2_a.py:137-148`) |
| Mẹ ôm ấm | `me_xach_am(nghieng=-20)` (`dong_co_tap2.py:384-386`), xoay ấm `am_rot(nghieng, tilt)` (`goc_tap2_a.py:44-46`) |
| Thư viện cũ | `ND.cam_tay(obj, parts, side="P", off=(0, 0, -0.31), tilt=...)` (`lib/nhan_vat_dan_cau40.py:302`) |

Đồ nào đã gắn cha phải được gỡ ở `tat_ca_lai()` (`dong_co_tap2.py:626-631`) hoặc đăng ký `giu(...)`.

### 3.10 Duyệt nhân vật

- `blender -b --factory-startup --python-exit-code 1 -P bang_nhan_vat_tap2.py [-- --res 1800 --mau 48]` → `render/nhan_vat/hang_truoc.png`, `hang_ba-phan-tu.png`, `kay_canh_me.png`, `chieu_cao.json` (`bang_nhan_vat_tap2.py:2-5`, `97-115`).
- `khung_mau_tap2.py` khung E: cả dàn đứng giữa phố, in `@@CAO` (`khung_mau_tap2.py:127-147`).

---

## 4. Mặt

### 4.1 Cơ chế

- Mặt là ảnh PNG dán lên vật liệu đầu. Tên ảnh `mat_<who>_<kiểu>`.
- `NV.set_face(parts, who, kind)` lấy ảnh đã có, chưa có thì vẽ bằng `make_face` và lưu vào `lib/tex` (`lib/nhan_vat_cau40.py:408-413`).
- Trong góc máy dùng `mat(r, kind)` (`dong_co_tap2.py:309-314`). Tên trộm đi đường riêng `T.dat_mat_trom` (mặt có băng bịt mắt).
- Đặt mặt lúc đặt chỗ: `dat(r, loc, rz, "cuoi")`.

### 4.2 Danh sách kiểu mặt

Phần mắt + lông mày: `lib/nhan_vat_cau40.py:83-169`. Phần miệng: `:294-377`. Mọi kiểu dưới đây có cả mắt và miệng.

| Kiểu | Nghĩa (theo chú thích code) |
|---|---|
| `thuong` | bình thường |
| `lo` | lo/sợ nhẹ: lông mày đầu trong nâng, miệng mím lượn sóng nhỏ |
| `nghiem` | nghiêm: lông mày chữ V |
| `ngac_nhien` | ngạc nhiên |
| `noi_a` | đang nói, miệng mở "a" |
| `noi_o` | đang nói, miệng tròn "o" |
| `nham` | nhắm mắt (mệt) |
| `buon` | buồn |
| `khoc` | khóc, há miệng mếu |
| `cuoi_nhe` | cười nhẹ |
| `cuoi` | cười tươi, mắt cong, miệng chữ D |
| `cuoi_nguong` | cười ngượng, má đỏ gạch chéo, giọt mồ hôi |
| `cuoi_guong` | cười gượng, nhe răng, mồ hôi |
| `do_gay` | mặt đỏ gay, miệng mím run |
| `hoang` | hoảng: mắt trắng to, há to |
| `so` | sợ: mắt trắng con ngươi bé, mồ hôi |
| `het` | la hét: mắt nhắm tịt > < |
| `nghi` | nghi ngờ: liếc ngang, nhếch mép |
| `tu_dac` | tự đắc: lim dim, nhếch mép |
| `gian` | giận: lông mày V đậm |
| `cuoi_lon` | cười lớn |
| `kinh_ngac` | thán phục: mắt đen to lấp lánh, miệng chữ o |
| `khoc_lon` | khóc to, hai dòng nước mắt |
| `quyet_tam` | quyết tâm: mày hạ, miệng mím |
| `xuc_dong` | xúc động: mắt long lanh, cười mếu |
| `ngo` | ngơ ngác: mắt tròn, miệng gạch ngang |
| `chan` | chán: mí sụp, miệng gạch ngang |
| `nguong_lon` | ngượng chín mặt: mắt > <, miệng lượn sóng to |

Ghép mắt của kiểu này với miệng của kiểu kia bằng dấu `+`: `"so+noi_a"` (`lib/nhan_vat_cau40.py:79`). Nếu phần mắt thuộc `KIEU_RO` thì miệng to thêm 1,2 lần (`:80`, `:390`). Tập 2 không dùng cách ghép này.

Tên kiểu không có trong bảng: rơi vào nhánh mặc định. Hình vẽ ra: chưa rõ.
`"cuoi_bo"` nằm trong `KHONG_CHOP` (`dong_co_tap2.py:443`) nhưng không có nhánh vẽ riêng: chưa rõ.

### 4.3 Chớp mắt tự động

- Lớp "sống" `Song.apply` tự chớp mắt định kỳ bằng ảnh `mat_<who>_<kiểu>__chop` (`dong_co_tap2.py:513-524`, `lib/nhan_vat_cau40.py:403-406`).
- Không chớp với các kiểu mắt đã nhắm/cong: `KHONG_CHOP = {"nham", "cuoi", "cuoi_nguong", "khoc", "het", "cuoi_lon", "khoc_lon", "nguong_lon", "cuoi_bo"}` (`dong_co_tap2.py:443`).
- Tên trộm không chớp (`_who_kind` bỏ qua, `:436`).

### 4.4 Đổi mặt đúng chữ

- Bộ máy không có hàm tự đổi mặt theo chữ. Tập 2 đặt tay theo tiến độ `u` (0..1) của góc.
- Tính `u` của một chữ: `u = (t_chữ - t0_góc) / (t1_góc - t0_góc)`.
  - `t0_góc`, `t1_góc`: in ra bởi `--liet-ke` (dòng `@@GOC`).
  - `t_chữ`: khoá `t` trong `moc-tu-ban6.json`.
- Ví dụ chữ "thấp" rơi vào 28% góc 01b (`goc_tap2_a.py:187-202`):

```python
def anim(u, t):
    ...
    mat_doi(k, u, "thuong", 0.27, "ngac_nhien")    # đúng chữ "thấp": mày, mắt chuyển dần ~0,25 s quanh u = 0,27
```

- Đổi biểu cảm giữa góc PHẢI dùng `mat_doi(r, u, cu, moc, moi)` hoặc `mat_chuoi(r, u, [nen, (moc, kieu), ...])`, không viết `mat(r, "a" if u < x else "b")` (đổi một nhát trông như "cắt ra thay vào", anh chê tập 5). Anh chốt 18/12/2026: biểu cảm đổi ngay trong góc theo lời, chuyển dần như thật, không xoay mặt, không để mặt im. `mat_doi` chuyển dần trong `CHUYEN_GIAY = 0.25` quanh mốc bằng ảnh `<trước>~<sau>~k` (lib `make_face` vẽ bằng tham số, `BUOC_CHUYEN = 4`). `MAT_SONG = True`: SONG thêm liếc mắt, nhướng mày khi nói (ảnh `<kiểu>@g<liếc>b<nhướng>`). `--soi` báo `@@MAT` (`cong-cu/soi_doi_mat.py`: `LO`, `QUAY`, `DUNG`, `NHIEU`).

- Gợi ý (CHƯA có trong code): khi hàm góc chạy, `T0[0]` và `DUR[0]` đã được đặt (`dong_co_tap2.py:757-758`). Có thể tự tính:

```python
def u_chu(n, chu, lan=1):      # gợi ý, tự thêm vào file góc
    t = [w["t"] for w in TU if w["cau"] == n and w["w"] == chu][lan - 1]
    return (t - T0[0]) / DUR[0]
```

### 4.5 Mặt đang nói

- `noi(r, t, seq=("noi_a", "thuong", "noi_o", "noi_a", "thuong"))` (`dong_co_tap2.py`).
- Đổi **miệng** 5 lần/giây theo `seq`, giữ mắt và lông mày của biểu cảm nền đang dán (ảnh `<nền>+<miệng>`). Muốn nói với mặt buồn thì gọi `mat(r, "buon")` trước, rồi `noi(r, t)`. Phải gọi mỗi khung trong `anim`. (Bản trước 17/12/2026 đổi cả mặt nên mắt, lông mày nhảy liên tục: anh chê "như là m thay mặt vậy".)
- `noi` còn đánh dấu người đang nói. Lớp "sống" thêm gật đầu và vung tay cho người đó (`dong_co_tap2.py:496-509`).
- Đổi chuỗi miệng cho hợp cảm xúc (`goc_tap2_sua.py:134`, `goc_tap2_b.py:926`); mỗi phần tử chỉ là hình MIỆNG, mắt vẫn theo nền:

```python
noi(me, t, seq=("cuoi", "noi_a", "cuoi_nhe", "noi_o"))
noi(tin, t, seq=("noi_a", "cuoi", "noi_o", "cuoi_lon", "noi_a"))
```

- Hai người nói lần lượt: `noi(a if u < 0.5 else b, t)` (`goc_tap2_sua.py:103`).

### 4.6 Thêm kiểu mặt mới

1. Trong `make_face` (`lib/nhan_vat_cau40.py:72`) thêm `elif ek == "ten_moi":` ở phần mắt (sau `:166`).
2. Thêm `elif mk == "ten_moi":` ở phần miệng (sau `:375`).
3. Cách nhanh: chép một nhánh gần giống rồi sửa số. Ý nghĩa từng biến nội bộ trong nhánh: chưa rõ, đọc nhánh mẫu.
4. Mắt đã nhắm/cong thì thêm tên vào `KHONG_CHOP` (`dong_co_tap2.py:443`).
5. Biểu cảm mạnh cần miệng to khi nói ghép: thêm vào `KIEU_RO` (`lib/nhan_vat_cau40.py:390`).
6. Chạy `--anh --chi <góc>` để xem.

---

### 4.7 Tay, chân một khối, màu phẳng (anh chốt 17/12/2026)

- Anh đòi tay, chân như kênh mẫu: mỗi bên một khối thẳng, không bẻ khuỷu, không gập gối; đi kiểu Roblox; màu khối không loang.
- `TAY_MOT_KHOI = True` (`dong_co_tap2.py`): `tay_mot_khoi()` chạy sau `anim` mỗi khung, đưa `CangTay` về 0 và dồn nửa góc khuỷu lên `Tay` (tư thế cũ gần như giữ nguyên).
- `CHAN_MOT_KHOI = True`: `chan_mot_khoi()` đưa `OngChan` về 0 mỗi khung; `buoc_cong` đung đưa cả chân từ hông (biên độ ×0,65), không gập gối, ghi góc vào `Chan_*["_vung"]`. Đang bước thì KHÔNG bù độ cao (bù theo pha làm người nhún giật, đo ra `RUNG` 2,4 cm ở Kay 08a); chỉ khi đứng mới nâng/hạ người bằng phần chân ngắn lại sau khi duỗi gối. Không bắn tia chạm sàn từng khung (bật qua lại giữa vỉa hè và đường, gây `VOT` 7 cm). `di()` bỏ nảy người khi cờ bật.
- `KHONG_FAST_GI = True`: tắt `scene.eevee.use_fast_gi` sau `cai_render` (Fast GI làm tối chỗ giáp quần/giày và giữa hai chân, nhìn như loang màu).
- Đầu: `ep_sat_nguoi()` xóa `_Co`, đặt đáy đầu lên mặt thân (tia lên thân đã tính modifier) lún `DAU_CAM = 0.01`, dời gốc đầu xuống đáy đầu, tạo vật rỗng `<Đầu>_NeoMat` ở tâm cũ và đặt nút Texture Coordinate của vật liệu đầu theo vật đó để mặt dán không trượt.
- `EP_SAT_NGUOI = True`: `ep_sat_nguoi()` chạy một lần sau khi dựng nhân vật. Kéo mọi đỉnh thò ra ngoài khung x, y của vật liệu chính (thân, bắp tay, đùi; cẳng tay, cẳng chân, giày dùng khung khúc trên) về mép khung; đồ gắn vào thân (`AoChiTiet`, váy) ép vào khung thân +4 mm (`VAY_DU`: gấu váy vẫn thành nét, anh muốn "dính vào người nhưng mà vẫn phải nhìn ra váy"); tóc GIỮ NGUYÊN (anh 23:51: "tóc như cũ ko dính vào đầu"); xóa `<tên>_Co` và dời đầu để đáy đầu nằm đúng trên mặt thân ngay dưới tâm đầu (bắn tia vào lưới thân đã bo cạnh): không lún vào áo, không hở. Đồ cầm, đạo cụ (tên không mang tiền tố nhân vật), mũ, nón, kính, túi không ép.
- `DUNG_IM_NHE = True` (lớp `Song.apply`): người không nói thì đầu nhích 30% (≤2,4°), không đung đưa tay, thân xoay ≤0,4°.
- `KHONG_AO = True` (`lib/nhan_vat_cau40.py`): `add_ao` không thêm nút AO (nút này làm tối loang chỗ giáp áo, quần, giày).
- `MAU_PHANG_TAY_CHAN = True`: `mau_phang_tay_chan()` chạy một lần sau khi dựng nhân vật. Da = vật liệu của `<tên>_Co`. Tay: mặt không phải da gộp về màu tay áo (vật liệu chiếm nhiều diện tích nhất), vòng trên cẳng tay trần gộp về da. Chân: phần đáy 13 cm (giày) gộp về màu giày, phần trên gộp về màu quần (vật liệu chính của đùi). Rồi `_lam_phang` sửa tại chỗ mọi vật liệu còn lại trên tay, chân: Base Color = `mau_goc` (m_cloth, _vai ghi lúc tạo), bỏ Normal (vân, gân), bỏ tán xạ dưới da. Vật liệu dùng chung với thân áo cũng phẳng theo, nên vai và thân cùng màu.
- Tư thế ngồi: đùi và cẳng chân cùng chĩa ra trước (gối thẳng). Tư thế cũ có gối gập sẽ thành chân duỗi: xem ảnh, chỉnh `Chan` và chỗ ngồi cho đáy đùi chạm ghế.
- `--soi` in `@@XUYEN` (soi_xuyen mỗi 6 khung, có độ lún; soi cả chân, mặt đỡ trong `bo_qua` khi lún > 3 cm), `@@XUYEN_CANH` (vật cảnh xuyên nhau > 5 cm, đo ở khung đầu góc) và `@@DO` (`cong-cu/soi_cam_do.py`: `DO_VANG`, `DO_ROI`, `TAY_KHONG`, `THIEU_DO`). Góc khai `cam_tay` (đồ đang cầm, được chồng vào người) và `tay_khong` (giơ tay không là cố ý: vẫy, chỉ). Tập khai `DO_VAT` (chữ trong lời → tiền tố tên object).
- `--soi` in `@@NGUOI <góc> <số người>` (tự tìm cả vai phụ dựng riêng: gốc có con `_Than` + `_Dau`) và `@@SAN6` (chạm sàn mỗi 6 khung). Lưu nhật ký cả tập rồi `cong-cu/soat_cuoi.py log <nhật ký> --so-goc <tổng>` (mục `SO_LOG`).
- `--soi` in `@@GIAT` (`cong-cu/soi_giat.py`, vị trí thân từng khung): `VOT`, `NHAY_COC`, `RUNG`; người trong `bay` của góc được bỏ qua.
- `--soi` in `@@KHOI` (`cong-cu/soi_khoi.py`, soi mọi khung): `THUA`, `CO_LO`, `TOC_BAY`, `VAN`, `NHIEU_MAU`, `BE_TAY`, `BE_CHAN` (lệch >2°), `LOANG` (nút AO, Color Attribute, Layer Weight, Fresnel, Geometry, Bevel trong vật liệu khối).

## 5. Hành động

### 5.1 Vòng đời một góc (`dong_co_tap2.py:754-787`)

1. `tat_ca_lai()`: ẩn hết nhân vật, trả nhà, cửa, đạo cụ về gốc (`:598-633`).
2. Gọi hàm góc `GOC[gid]()`: đặt người, mặt, tư thế, đạo cụ. Trả dict.
3. Mỗi khung (`dat_khung`, `:773-786`):
   - `SONG.undo()` gỡ lớp "sống" của khung trước.
   - `anim(u, t)`: `u` = tiến độ 0..1 của góc, `t` = giây từ đầu góc.
   - Cộng chỗ dịch từ `dich.json`.
   - `SONG.apply(...)`: thở, đầu nhìn quanh, tay đung đưa, chớp mắt (`:490-524`).
   - Đặt máy (`dat_cam`), rung tay máy (`rung_cam`).

Quy tắc:
- Trong `anim`, gán giá trị TUYỆT ĐỐI (`=`), không cộng dồn (`+=`), vì mỗi khung không tự trả về gốc.
- `dat()` đưa người về tư thế gốc. Gọi `tay_the` SAU `dat()` (`:357-358`).
- Vật ngoài nhân vật mà góc sẽ sửa: gọi `giu(ob1, ob2, ...)` lúc nạp file góc (`:589-595`). `tat_ca_lai()` trả chúng về như cũ. Ví dụ `goc_tap2_a.py:111-113`.

### 5.2 Đặt chỗ

| Hàm | Việc |
|---|---|
| `dat(r, loc, rz=0.0, mat_=None)` | đặt ở toạ độ, xoay `rz` độ, hiện người, về tư thế gốc (`dong_co_tap2.py:367-376`) |
| `dat_dat(r, x, y, rz=0.0, mat_=None)` | đặt ngoài phố, tự lấy cao độ mặt đất `zf` (`:379-381`) |
| `tg(root_nha, lx, ly, lz=0.0)` | toạ độ trong một nhà → thế giới (`:117-119`) |
| `huong(x, y, tx, ty)` | góc `rz` để nhìn về điểm (tx, ty) (`:138-140`) |
| `nk(x, y, z)` | toạ độ trong nhà Kay (`goc_tap2_a.py:30-32`) |
| `mg(x, y, dz)` | toạ độ trên sân thượng tháp (`goc_tap2_a.py:24-27`) |
| `mk(x, y, dz)` | toạ độ trên mái nhà Kay (`goc_tap2_a.py:128-131`) |
| `cao(r)`, `dau(r, dz=0.0)` | chiều cao người, vị trí đầu (`dong_co_tap2.py:389-396`) |

### 5.3 Tư thế tay `TU_THE` (`dong_co_tap2.py:339-354`)

| Tên | Dáng |
|---|---|
| `dung` | để nguyên tư thế gốc |
| `vo_tay` | vỗ tay trước ngực |
| `chi` | tay phải chỉ ra trước |
| `chi_len` | tay phải chỉ lên cao (tập 2 chưa dùng) |
| `khum_tay` | hai tay khum quanh miệng (tập 2 chưa dùng) |
| `om_dau` | hai tay ôm đầu |
| `nghe_dt` | tay phải áp điện thoại lên tai |
| `cam_truoc` | tay phải cầm đồ trước người |
| `hai_tay_truoc` | hai tay đưa ra trước (bê, kéo, cầm bìa) |
| `gio_hai_tay` | giơ hai tay lên cao |
| `voi` | hai tay với lên |
| `vay` | tay phải vẫy |
| `uong` | tay phải đưa chén lên miệng |
| `nam_quai` | tay phải nắm quai (tập 2 chưa dùng) |

- `tay_the(r, ten, k=1.0)`: trộn `k` từ tư thế gốc tới tư thế (`:357-364`).
- Cử động: cho `k` dao động theo `t`. Ví dụ vỗ tay (`goc_tap2_sua.py:166`):

```python
tay_the(r_, "vo_tay", 0.7 + 0.3 * math.sin(t * 12 + i))
```

- Tay tự do: `tay(r, ben, x=0.0, y=0.0, z=0.0, cang=None)`, `ben` = "T"/"P", `x` âm = giơ ra trước (`:399-404`). Ví dụ `tay(tin, "P", -150, 0, 10, cang=-10)` (`goc_tap2_a.py:496`).
- Thêm tư thế mới: thêm một dòng vào `TU_THE`: `"ten": {"Tay_P": (x, y, z), "CangTay_P": (x, y, z)}` (độ).
- Tư thế gốc lúc khởi động (`:663-668`): `NV.pose_cay(parts, "dung"/"di")`, `NP.pose_me(parts, "dung"/"phinh")`, `AV.pose_thi_truong(parts)`, `NP.pose_co_ba(root, parts)`, `ND.pose_dan(parts, kind)` với `kind` = `dung`, `vo_tay`, `chi`, `cam_duoc`, `khum_tay`, `om_bung`, `hua`.

### 5.4 Đi, chạy

`di(r, p0, p1, k, buoc_dai=0.34, amp=30.0, tay_=True, rz_cuoi=None, nay=0.022, mat_dat=True, deu=False)` (`dong_co_tap2.py:549-570`).
- `k`: tiến độ 0..1 (thường là `u` hoặc `doan(u, a, b)`).
- Bước chân khớp quãng đường, không trượt. Tự quay mặt theo hướng đi.
- `deu=False`: tăng tốc 20% đầu, hãm 20% cuối. `deu=True`: đã đi sẵn từ trước, đi đều.
- `rz_cuoi`: hướng quay mặt khi tới nơi.
- `mat_dat=True`: z theo mặt phố `zf`. Trong nhà, trên mái: `mat_dat=False` (z lấy từ p0/p1).
- `tay_=False` khi tay đang cầm đồ.
- Người nhỏ bước ngắn: mẹ `buoc_dai=0.12`, trộm `0.16`.
- `chay(...)`: như `di` nhưng `buoc_dai=0.5`, `amp=42`, `nay=0.05` (`:573-575`).
- Đi trong nhà Kay: `di_k(...)` tự đặt z sàn (`goc_tap2_b.py:31-36`).

Ví dụ (`goc_tap2_sua.py:294`, `goc_tap2_a.py:386`):

```python
di(me, (2.6, 5.7, 0), (3.9, 5.7, 0), u, buoc_dai=0.12, amp=34, tay_=False, deu=True)
di(tr, (-44.2, 6.5, 0), (-42.9, 6.55, 0), u, buoc_dai=0.16, amp=22, tay_=False, deu=True, nay=0.03)
```

### 5.5 Chia thời gian trong góc

- `doan(u, a, b)`: tiến độ 0..1 của `u` trong đoạn [a, b] (`dong_co_tap2.py:153-155`).
- `ss(x)`: làm mượt đầu cuối. `lin(a, b, x)`: nội suy thẳng (`:143-150`).
- Ví dụ: đi trong 80% đầu, nhún ở cuối (`goc_tap2_a.py:341-343`):

```python
def anim(u, t):
    di(k, (xb - 2.0, 6.2, 0), p1, doan(u, 0, 0.8), tay_=False, rz_cuoi=156)
    nhun(k, doan(u, 0.72, 1.0))
```

### 5.6 Nhún, lún, đầu, quay người

- `lun(r, k)`: dẹt 4% rồi về 99% (`dong_co_tap2.py:407-411`).
- `nhun(r, k, a=0.07)`: dẹt mạnh hơn (`goc_tap2_a.py:49-54`).
- Cúi/ngẩng đầu: `P[r.name]["Dau"].rotation_euler.x = R_(16 * kk)` (`goc_tap2_a.py:361`).
- Quay người dần: `kay.rotation_euler.z = _goc_lerp(R_(180), R_(0), ss(doan(u, 0.0, 0.35)))` (`goc_tap2_b.py:1006`).
- Kiễng chân nảy: đổi `r.location.z` theo `sin` (`goc_tap2_a.py:398-400`).

### 5.7 Hành động ghép sẵn của tập 2

- `vao_cua(r, nha, u, p0, h, di_=(0.0, 0.5), cua_=(0.25, 0.6), lun_=(0.5, 0.92), ...)`: khách đi lên bậc cửa, cửa mở, vạch thước hạ chạm đầu, khách nhún (`goc_tap2_a.py:64-75`).
- `hang_doi(u, ds, buoc=0.0, ...)`: hàng người nối đuôi tiến lên (`goc_tap2_b.py:60-79`).
- Vật cảnh động: `moc_tang(nha, n0, k)` tầng trồi lên, `dat_nha(nha, n)`, `cua(nha, goc_do, sau=False)`, `vach(nha, z)` (`dong_co_tap2.py:162-195`), `hoi_bay(goc_fn, t)` hơi trà (`goc_tap2_a.py:91-102`), `mat_troi_khoi(muc, t)` khói cháy (`dong_co_tap2.py:648-657`).

### 5.8 Cầm đồ (ví dụ thật)

Nghe điện thoại (`goc_tap2_sua.py:97-104`):

```python
dat_dat(a, 38.4, 8.1, 75, "cuoi"); dat_dat(b, 40.2, 8.15, -80, "cuoi")
tay_the(a, "nghe_dt"); tay_the(b, "nghe_dt")
cam_vat(C.CANH["dt_hx1"], a); cam_vat(C.CANH["dt_hx2"], b)
```

Ôm hoa rồi buông dần (`goc_tap2_a.py:353-360`):

```python
tay_the(k, "cam_truoc"); hoa_cam(C.CANH["hoa"][1], k)
...
tay_the(k, "cam_truoc", 1 - 0.6 * kk)
```

Uống trà (`goc_tap2_b.py:472-473`):

```python
tay_the(c, "uong", 0.6 + 0.4 * ss(doan(u, 0.1, 0.45)) - 0.3 * ss(doan(u, 0.75, 1.0)))
chen_tay(CHEN_TAY[0], c)
```

Chỉ tay khi nói (`goc_tap2_b.py:926-927`):

```python
noi(tin, t, seq=("noi_a", "cuoi", "noi_o", "cuoi_lon", "noi_a"))
tay_the(tin, "chi", 0.5 + 0.2 * math.sin(t * 5))
```

### 5.9 Hai người chạm nhau

- Không có hàm chạm tay riêng. Làm bằng: đặt chỗ sát nhau + tư thế tay + khai báo chạm cố ý.
- Ví dụ Kay và Tin kéo thị trưởng kẹt ở cửa sổ (`goc_tap2_b.py:662-682`):

```python
dat(kay, mk(-2.4, 0.25), -90, "quyet_tam")
dat(tin, mk(-2.4, -1.25), -90, "quyet_tam")
for r_ in (kay, tin):
    r_.rotation_euler.x = R_(-9)                  # ngả người ra sau
...
tay_the(kay, "hai_tay_truoc", 0.9); tay_the(tin, "hai_tay_truoc", 0.8)
return dict(..., chap_nhan=(("ThiTruong", "ThapTT_TangB"),), co_dinh=("ThiTruong",))
```

- `chap_nhan`: cặp tên vật được phép chạm (bộ soi không báo lỗi).
- `co_dinh`: người không được tự dịch chỗ khi `--giai`.
- Tay chạm đúng tay người kia: chưa có mẫu trong tập 2 (chưa rõ cách làm chuẩn).

### 5.10 Đám đông

- Danh sách chỗ đứng + vòng lặp, mặt xen kẽ (`goc_tap2_sua.py:174-178`, `goc_tap2_b.py:875-879`).
- Thu nhỏ đám đông xa: nhân `BASE[...]` (`goc_tap2_b.py:702-703`).
- Có 12 dân + 10 trẻ dựng sẵn. Cần nhiều hơn thì tăng `range(...)` ở `dong_co_tap2.py:294-296`.

### 5.11 Làm hành động mới

1. Viết hàm trợ giúp trong file góc, nhận `(r, u, ...)`, như `vao_cua`.
2. Chia đoạn bằng `doan(u, a, b)`, làm mượt bằng `ss`.
3. Chỉ gán giá trị tuyệt đối.
4. Đạo cụ mới: dựng trong file cảnh, đăng ký `giu` hoặc trả về trong `tat_ca_lai`.
5. Thử: `--thu --chi <góc>`, rồi `--anh --chi <góc> --u 0.2` (xem nhiều thời điểm).

---

## 6. Máy quay và góc máy

### 6.1 Khai báo góc

```python
@goc("05b")
def _():
    """mô tả góc"""
    ...                       # đặt người, mặt, tay, đạo cụ
    def anim(u, t):
        ...
    return dict(cam=Q(...), anim=anim)
```

- Tên góc: 2 chữ số câu + chữ cái (`"05b"`). Bộ máy đọc `int(g[:2])` làm số câu (`dong_co_tap2.py:77`).
- Góc trong một câu chạy theo thứ tự tên.
- Câu nào không có góc → dừng với lỗi "câu N chưa có góc" (`:78-79`).
- Bỏ một góc: bỏ dòng `@goc(...)` (ví dụ `goc_tap2_b.py:503`).

Khoá trong dict trả về:

| Khoá | Việc |
|---|---|
| `cam` | bắt buộc. `Q(...)`, `P2(...)` hoặc dict tự viết |
| `anim` | hàm `anim(u, t)` chạy mỗi khung |
| `muc` | độ sáng đích khi đo phơi sáng (mặc định 0.49) |
| `phoi_doi` | `fn(u)` đổi exposure (stop) trong góc |
| `chap_nhan` | cặp chạm cố ý, bỏ qua khi soi |
| `bo_qua` | tên vật bỏ qua khi soi (luôn cộng thêm "Khoi", "Lua", "HoiAm") |
| `co_dinh` | người không tự dịch chỗ khi `--giai` |
| `bay` | tên người/vật cố ý không chạm đất ở góc này (đang nhảy, rơi, bay, treo), bộ soi chạm sàn bỏ qua |
| `dao_cu` | tiền tố tên object gốc đạo cụ cần soi chạm sàn |
| `moi_vat` | `True`: soi chạm sàn mọi vật gốc trong khung (dò lần đầu, vật treo sẽ báo) |
| `u_anh` | thời điểm chụp `--anh` và đo phơi sáng (tập 2 chưa dùng) |
| `sau` | hàm chạy sau góc (tập 2 chưa dùng) |

### 6.2 `Q`: máy nhìn một chủ thể (`dong_co_tap2.py:206-221`)

`Q(s, yaw=0.0, pitch=5.0, dist=2.5, lens=30, frac=0.4, vp=0.12, vx=0.0, vz=0.0, vo=0.0, vpit=0.0, s1=None, ham=False, lens1=None, rung=1.0)`

| Tham số | Nghĩa |
|---|---|
| `s` | chủ thể: toạ độ, hoặc hàm trả toạ độ (vd `lambda: dau(k)` bám đầu người đang đi) |
| `yaw` | hướng đặt máy (độ). 0 = máy ở phía -Y nhìn sang +Y |
| `pitch` | độ cao góc nhìn. Dương = máy cao nhìn xuống. Âm = máy thấp ngửa lên |
| `dist` | khoảng cách tới chủ thể (m) |
| `lens` | tiêu cự (mm). `lens1`: tiêu cự cuối góc (zoom dần) |
| `frac` | chủ thể nằm ở bao nhiêu phần chiều cao khung, tính từ trên xuống (0.4 = 40%) |
| `vp` | mỗi giây đẩy vào `vp × dist` (âm = lùi ra) |
| `vx` | mỗi giây trượt ngang `vx × dist` (dương = sang phải khung) |
| `vz` | mỗi giây nâng `vz × dist` |
| `vo` | mỗi giây lượn quanh `vo` độ |
| `vpit` | mỗi giây ngẩng `vpit` độ |
| `s1` | chủ thể cuối góc (máy chuyển dần từ `s` sang `s1`) |
| `ham` | hãm chậm ở 30% cuối |
| `rung` | độ rung tay máy (1.0 thường; > 1.5 thêm nghiêng, dùng khi hoảng loạn) |

Cách chọn `yaw` để thấy mặt: người xoay `rz` thì máy `yaw = rz` là đối diện mặt. Lệch 20–35° cho mặt ba phần tư. Ví dụ Tin `yaw=RZ_TIN_LOP + 28` (`goc_tap2_b.py:929`), khách `rz=180`, `yaw=205` (`goc_tap2_b.py:469`, `476`).
Đặt máy sao cho B nằm ngay sau lưng A: `yaw_sau(a, b)` (`goc_tap2_sua.py:49-52`).

### 6.3 `P2` và máy tự viết

- `P2(p0, p1, s0, s1=None, lens=30, frac=0.4, ham=False, lens1=None, rung=1.0)`: máy chạy thẳng `p0 → p1`, nhìn `s0 → s1` (`dong_co_tap2.py:224-229`).
- Tự viết: `dict(theo=theo, lens=24, lens1=None, frac=0.42, ham=False, rung=1.0)` với `theo(e)` trả `(vị_trí_máy, điểm_nhìn)`, `e` 0..1 (`goc_tap2_sua.py:324-328`, `goc_tap2_b.py:1011-1019`).
- Sửa góc cũ mà giữ hướng: `gan(gid, k=1.0, lens=None, frac=None, ngang=0.0, dz=0.0)` kéo máy lại gần (`goc_tap2_sua.py:14-46`). Ví dụ `gan("05b", k=0.72, ngang=0.05)`.

Mọi kiểu máy đều chạy tuyến tính từ khung đầu, cộng rung tay nhẹ (`rung_cam`, `dong_co_tap2.py:254-259`).

### 6.4 Chia góc theo chữ (`CAT`)

- `CAT[n]` = danh sách chữ. Góc mới bắt đầu 0,04 s trước chữ đó (`dong_co_tap2.py:83-89`).
- `"cả#2"` = lần xuất hiện thứ 2 của chữ "cả" trong câu.
- Chữ phải khớp đúng khoá `w` trong `moc-tu-ban6.json`, kể cả hoa/thường và dấu câu (`"Bụp."`, `"Bụp,"`, `goc_tap2_b.py:9-10`).
- Số chữ trong `CAT[n]` = số góc của câu − 1. Sai thì dừng với lỗi "N góc nhưng M đoạn" (`dong_co_tap2.py:94-95`).
- Câu không có trong `CAT` → chia đều (`:90-92`). Câu một góc ghi `[]`.
- `TY` (`dong_co_tap2.py:53`) được khai báo nhưng không dùng ở đâu.

Trích `goc_tap2_a.py:159-164`:

```python
CAT.update({
    1: ["mình", "còn"], 2: ["Là"], 3: ["Tầng", "nên"], 4: ["Sáng", "cả#2"], 5: ["Anh", "chưa"],
    ...
    11: ["ấm", "thấp"], 12: ["Nhà", "Còn"], 13: [], 14: ["cũng"], 15: ["phòng"],
})
```

- Nhịp cắt: tập 2 nhắm trung vị khoảng 1,4 s mỗi góc (chú thích `goc_tap2_b.py:503`). `--liet-ke` in số cắt/phút và trung vị (`dong_co_tap2.py:737-744`).

### 6.5 Năm kiểu góc mẫu

1. Cận mặt người nói (`goc_tap2_b.py:918-929`):

```python
dat(tin, (9.3, -34.6, z0), RZ_TIN_LOP, "cuoi")
def anim(u, t):
    noi(tin, t, seq=("noi_a", "cuoi", "noi_o", "cuoi_lon", "noi_a"))
    tay_the(tin, "chi", 0.5 + 0.2 * math.sin(t * 5))
return dict(cam=Q(lambda: dau(tin), yaw=RZ_TIN_LOP + 28, pitch=4, dist=1.15, lens=24, frac=0.4, vp=0.1, vo=-5), anim=anim)
```

2. Qua vai (`goc_tap2_sua.py:331-340`): máy sát sau vai Kay, nhìn nhà bên kia phố, tiêu cự dài.

```python
dat_dat(kay, KQ[0], KQ[1], RZ_KQ, "buon")
return dict(cam=P2((11.25, -2.8, 1.68), (11.2, -2.3, 1.66), (11.9, 9.0, 2.2), (11.9, 9.0, 2.05), lens=36, frac=0.42), anim=anim)
```

3. Theo người đi, máy thấp lùi trước mặt (`goc_tap2_sua.py:81-91`):

```python
dat_dat(k, XC + 2.7, 7.25, -90)
def anim(u, t):
    di(k, (XC + 2.7, 7.25, 0), (XC + 0.7, 7.55, 0), u, deu=True)
return dict(cam=Q(lambda: dau(k), yaw=-72, pitch=-7, dist=2.0, lens=26, frac=0.36, vp=0.06, vo=6), anim=anim)
```

4. Đẩy nhanh vào đạo cụ/biển (`goc_tap2_a.py:369-377`, tờ truy nã):

```python
return dict(cam=Q(V(-40.0, 4.48, 2.1), yaw=10, pitch=-3, dist=1.7, lens=30, frac=0.42, vp=0.35, vx=0.03), anim=anim)
```

Nhìn từ trên xuống bàn trà (`goc_tap2_b.py:116`): `Q(nk(-0.45, 0.3, 0.6), yaw=15, pitch=40, dist=1.1, lens=24, frac=0.45, vp=0.25, vo=8)`.

5. Đám đông hoảng loạn, rung mạnh (`goc_tap2_sua.py:170-190`):

```python
for k, (x_, y_, rz_) in enumerate(cho):
    dat(TRE[k][0], mg(x_, y_), rz_, mats_[k])
...
def anim(u, t):
    for r_, a, b in run:
        chay(r_, a, b, u, deu=True, mat_dat=False)
return dict(cam=Q(lambda: dau(TRE[3][0]), yaw=yw, pitch=4, dist=1.7, lens=26, frac=0.4, vp=0.05, vo=6, rung=1.6), anim=anim)
```

Lướt ngang qua hàng mặt người (`goc_tap2_b.py:880`): `P2((13.5, 1.4, 1.3), (10.5, 1.6, 1.35), (12.5, 6.2, 1.9), (9.5, 6.2, 2.0), lens=22, frac=0.45)`.

6. Thêm: máy bám sau vai rồi ngửa lên (`goc_tap2_sua.py:312-328`), máy lùi rồi bay lên cao (`goc_tap2_b.py:994-1021`).

### 6.6 Khung mặt và phụ đề

- Phụ đề nằm ở dải 60–76% chiều cao khung (tính từ trên). Mặt không được nằm trong dải này (`roblox-ke-chuyen/cong-cu/soi_khung_mat.py`, docstring).
- `frac` quyết định chỗ chủ thể theo chiều dọc. Các góc tập 2 dùng `frac` 0.36–0.48 (`goc_tap2_sua.py:91`, `124`).
- Kiểm bằng `--khung-mat` (mục 7).

---

## 7. Chạy

### 7.1 Lệnh

Chạy trong `tap-2/blender/`:

```
blender -b --factory-startup --python-exit-code 1 -P quay_tap2.py -- <cờ>
```

| Cờ | Việc | Dòng in ra |
|---|---|---|
| `--liet-ke` | in lịch góc, số cắt/phút | `@@GOC`, `@@TONG` |
| `--chi 01a,05` | chỉ chạy góc này, hoặc cả câu (2 chữ số) | |
| `--tu 10 --den 20` | chỉ chạy câu 10–20 | |
| `--thu` | chạy thử 5 thời điểm, không render | `@@OK`, `@@LOI` |
| `--soi` | soi xuyên và che ở 15/50/85% góc | `@@SOI`, `@@CHAPNHAN` |
| `--giai` | tự dịch người đang xuyên, ghi `dich.json` | `@@DICH`, `@@GIAI` |
| `--khung-mat` | soi đầu tràn mép, mép cắt mặt, mặt chạm phụ đề | `@@KM` |
| `--do-nguoi` | đo người to nhất trong khung, ghi `nguoi.json` | `@@NGUOI` |
| `--tia` | bắn tia lưới 5×9: vật nào chiếm khung | `@@TIA` |
| `--thay-chu <tên vật chữ>` | góc nào thấy vật chữ đó (đổi chữ thì render lại góc nào) | `@@TC`, `@@TCGOC` |
| `--thay-dan` (`--thay-dan-ten Dan1,...`) | góc nào thấy các dân đã đổi đồ | `@@DAN` |
| `--py "<code>"` | chạy một đoạn Python sau khi dựng cảnh (gỡ lỗi) | |
| `--anh` (`--u 0.2`) | ảnh tĩnh mỗi góc → `anh/` hoặc `anh_u20/` | `@@ANH` |
| `--phim` (`--hoat`) | đủ khung → `khung<RES>/<id>/`; `--hoat` render cả góc một lệnh | `@@PHIM` |
| `--do-lai` | đo lại phơi sáng | |
| `--res N`, `--mau N` | bề ngang khung (mặc định 540), số mẫu Eevee (mặc định 16) | |

Kết thúc in `@@XONG` (`dong_co_tap2.py:1108`).

### 7.2 Kiểm trước khi render

1. `--liet-ke`: đủ góc mỗi câu, nhịp cắt hợp lý.
2. `--thu`: không góc nào `@@LOI`.
3. `--soi`: không xuyên người/tường, không bị che, không ai lơ lửng hay chìm (`@@SAN`). Chạm cố ý thì ghi `chap_nhan`; cố ý không chạm đất thì ghi `bay`.
4. `--giai`: để máy tự dịch chỗ. Người chính ghi vào `co_dinh`.
5. `--khung-mat`: không có `@@KM` (TRAN, CAT_MAT, PHU_DE).
6. `--do-nguoi`, rồi chấm điểm:

```
python roblox-ke-chuyen/cong-cu/do_nguoi_khung.py tong tap-2/render/quay/nguoi.json
```

Mục tiêu ghi trong `goc_tap2_sua.py:3-4`: người TO (cao ≥ nửa khung) chiếm 23–53% thời lượng; cảnh trơn (không người, không biển) 4–14%.

### 7.3 Ảnh mẫu và render khung

- Ảnh tĩnh: `-- --anh --res 540`. Xem nhiều thời điểm: `-- --anh --chi 05b --u 0.2`.
- Render đủ khung: `-- --phim --hoat --res 1080`. Số mẫu dùng cho bản cuối: chưa rõ (mặc định 16).
- `--phim` bỏ qua khung đã có. Sửa góc nào thì xoá thư mục `render/quay/khung<RES>/<id>/` của góc đó.
- Sửa góc nào thì cũng chạy `--do-lai --chi <id>` (phơi sáng) và `--giai --chi <id>` (chỗ đứng) nếu cần.
- Chạy song song nhiều tiến trình bằng `--chi`/`--tu`/`--den`: chưa rõ đã làm hay chưa. Lưu ý `phoi.json` và `dich.json` bị ghi đè bởi tiến trình nào ghi sau.

### 7.4 Ghép video

Chạy trong `tap-2/blender/` (cần `ffmpeg` có `libass`):

```
python ghep_tap2.py --res 540 --kiem                                   # đếm khung còn thiếu
python ghep_tap2.py --res 540 --ra ../render/tap2-xem-thu-540.mp4      # bản xem thử
python ghep_tap2.py --res 1080 --ra ../render/nha-cao-nguoi-thap.mp4   # bản cuối
```

- Đọc `render/quay/lich.json` (do lần chạy quay gần nhất ghi).
- Mỗi góc → một đoạn MP4 1080×1920, libx264 crf 17 (`ghep_tap2.py:44-51`).
- Nối đoạn, gắn tiếng `--am` (mặc định `am-thanh/tap2-giong-nhac-dong.wav`), giảm bão hòa ×0,9, đốt phụ đề `render/phu-de-ban6.ass`, AAC 192k (`:56-62`).
- Thiếu khung thì dừng và in danh sách (`:37-41`).

---

## 8. Làm tập mới từ tập 2

### 8.1 Thư mục

```
<gốc>/roblox-ke-chuyen/cong-cu/      # công cụ đo dùng chung (giữ nguyên chỗ)
<gốc>/tap-N/blender/                 # code tập mới
<gốc>/tap-N/blender/lib/             # chép nguyên từ tập 2 (cả lib/tex)
<gốc>/tap-N/am-thanh/                # moc-giong-*.json, moc-tu-*.json, wav
<gốc>/tap-N/render/                  # phụ đề .ass, ảnh, khung, mp4
<gốc>/tap-N/cong-cu/                 # công cụ giọng, mốc chữ, phụ đề của tập
```

### 8.2 Chép nguyên, chỉ đổi tên

- `lib/` (toàn bộ).
- `the_gioi_tap2.py` → `the_gioi_tapN.py`. Sửa: chữ luật trong `nha_thap` (`:596`), `quang_truong` (`:709-748`), `CHUA_CAY` (`:26`), phông nếu không phải Windows (`:22-24`).
- `dong_co_tap2.py` → `dong_co_tapN.py`. Sửa các chỗ ở 8.4.
- `quay_tap2.py` → `quay_tapN.py`. Sửa tên import (`:6-7`).
- `ghep_tap2.py` → `ghep_tapN.py`. Sửa tên file tiếng (`:26`), tên phụ đề `phu-de-ban6.ass` (`:60`), tên ra mặc định (`:25`).
- Phần dùng chung của `goc_tap2_sua.py`: `gan`, `yaw_sau` (`:14-52`).

### 8.3 Viết lại

- `dung_set_tapN.py`: bảng `DAY_BAC`, `DAY_NAM`, các nhà đặc biệt (thay `thap_thi_truong`, `nha_kay`, `tiem_xoi`).
- `canh_tapN.py`: các nơi riêng của truyện, đạo cụ, `CANH`, `dung_them()`. Giữ các hàm tiện ích `tuong_x`, `tuong_y`, `khung_cs`, `obj_rong`, `cua_la`, `cua_mo`, `Khoi`, `vat_lieu_them` (bỏ món không dùng).
- `nhan_vat_tapN.py`: giữ `mats()` phần chung và `kay()` NGUYÊN VẸN. Viết nhân vật mới. Bỏ mẹ thu nhỏ, Tin, trộm, cứu hỏa nếu truyện không cần.
- `goc_tapN_a.py`, `goc_tapN_b.py`: toàn bộ góc + `CAT`.
- `bang_nhan_vat_tapN.py`, `khung_mau_tapN.py`, `mau_canh_tapN.py`: đổi danh sách nhân vật/khung.

Quy ước nhân vật (theo yêu cầu kênh, không nằm trong code): chỉ Kay giữ nguyên mọi tập. Mọi người khác, kể cả người thân, dựng mới mỗi truyện. Mỗi tập ít nhất 3 nhân vật mới, khác nhau rõ ở nhiều điểm (dáng, da, áo, quần, tóc, mũ...). Tiêu chí "6 điểm" cụ thể: chưa rõ.

### 8.4 Chỗ riêng tập 2 trong `dong_co_tap2.py` phải sửa

| Dòng | Nội dung riêng tập 2 |
|---|---|
| `:17-19` | import `dung_set_tap2`, `nhan_vat_tap2`, `canh_tap2` |
| `:42-44` | `TT = W.NHA["ThapTT"]`, `NK = W.NHA["Nha_Kay"]`, `NK_ROOT`, `Z_SAN_KAY = 0.2` |
| `:49-51` | tên file `moc-giong-ban6.json`, `moc-tu-ban6.json`; `END = 155.65` (đặt bằng độ dài giọng thật của tập mới; vì sao khác `tong_giay` 155.51: chưa rõ) |
| `:122-135` | `CUA_BAC`, `zf`: cao độ đất theo bố cục phố tập 2 |
| `:285-306` | dàn nhân vật, `WHO`, `BASE`, `NHAN_VAT` |
| `:581-583` | `thap_rong` dùng tháp thị trưởng |
| `:598-633` | `tat_ca_lai`: biển trong nhà Kay, `T2_N3/N11/N13`, `T2_XeCH`, khói lửa, `Nha_CoBa`, cửa cuốn, cửa sổ 268, chén, ấm, hơi, `dt_*`, hoa, vở, bìa, `dat_dong_ho(9, 5)` |
| `:648-657` | `mat_troi_khoi` (cháy tầng 150) |
| `:663-668` | tư thế gốc của dàn nhân vật |
| `:683-686` | `_hang`: tên nhân vật |

Trong `nhan_vat_tap2.py`: `ME_CAO`, `TROM_CAO` (`:34-35`), `FACE_ARGS` của `tin`, `trom`, `tre`, `tre_nu` (`:28-32`), `me_nho`, `trom`, `tin`, `cuu_hoa`, `me_om_am`.

Trong file góc tập 2 (bỏ hoặc thay): `XC`, `ST`, `CHO_ST`, `QT`, `DAN_QT`, `me_co`, `am_rot`, `vao_cua`, `thang_gap`, `dau_xe`, `hoi_bay`, `GA`, `BIA`, `CHEN_TAY`, `nha_kay`, `mk`, `bia_truoc` (`goc_tap2_a.py`); `TAG79`, `XK`, `KQ`, `RZ_KQ`, `KP`, `CS`, `ZC`, `Y0`, `Z269`, `G150`, `trong_nha_kay`, `kay_canh_cua`, `hang_doi`, `DEN_CUA_TIN`, `BQ_MAI`, `CHO_MAI`, `mai_dong_nguoi` (`goc_tap2_b.py`).
Tiện ích chung nên giữ: `V`, `X`, `zm`, `nhun`, `hoa_cam`, `di_k` (sửa vùng trong nhà), `chen_tay`.

### 8.5 Các bước làm tập mới

1. Có giọng + `moc-giong-*.json` + `moc-tu-*.json` của tập mới.
2. Chép thư mục, đổi tên file `tap2` → `tapN`, sửa mọi dòng import.
3. Sửa phần riêng ở 8.4. Chạy thử dựng cảnh trước (dòng `--liet-ke` sẽ báo câu thiếu góc).
4. Dựng nhân vật mới, duyệt bằng `bang_nhan_vat_tapN.py`.
5. Dựng nơi quay, duyệt bằng `mau_canh_tapN.py`.
6. Viết góc từng câu + `CAT`.
7. Kiểm theo mục 7.2, ảnh tĩnh, render, ghép.
8. Tên vật liệu/collection tiền tố `T2_` có thể giữ. Đổi sang `T3_`: chưa rõ có chỗ nào phụ thuộc tên cứng ngoài các file trên, nên tìm hết bằng grep trước khi đổi.

---

## 9. Những chỗ chưa rõ

- `TY` khai báo nhưng không dùng.
- `"cuoi_bo"` có trong `KHONG_CHOP` nhưng không có nhánh vẽ trong `make_face`.
- Tên kiểu mặt lạ rơi vào nhánh mặc định: vẽ ra gì chưa kiểm.
- Ý nghĩa từng biến nội bộ trong một nhánh `make_face`.
- `END = 155.65` khác `tong_giay = 155.51` trong `moc-giong-ban6.json`: lý do chưa rõ.
- Số mẫu (`--mau`) dùng cho bản 1080 cuối.
- Có chạy song song nhiều tiến trình hay không.
- Công cụ trộn giọng + nhạc ra `tap2-giong-nhac.wav`.
- Chi tiết `doc_giong_tap2.py`.
- Phông thay thế khi không chạy trên Windows.
- Vai trò đầy đủ của thư mục `ban-da-dang/`.
- Cách làm tay chạm đúng tay người khác (chưa có mẫu).
