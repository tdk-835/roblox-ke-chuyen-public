# Làm một tập từ đầu tới video (dùng bản tải về git)

Tài liệu này để agent (Codex, Claude Code...) tải repo về là làm được video giống tập 2 "Nhà cao người thấp". Thứ tự đọc:
1. `SKILL.md`: luật và chuẩn đo, mục "Quy trình làm một tập".
2. `GU-CUA-ANH.md` và `HoSoNhanVat.md`.
3. File này: lệnh chạy từng bước.
4. `HUONG-DAN-BO-MAY.md`: cách dựng nơi quay, nhân vật, mặt, hành động, máy quay trong code.

`mau-tap-2/` là tập 2 đầy đủ code. Tải repo về là chạy lại được tập 2, rồi chép làm khung cho tập mới.

## 0. Cài một lần

| Thứ cần | Ghi chú |
|---|---|
| Windows | Chữ trong cảnh dùng phông có sẵn của Windows: Segoe UI Black, Segoe UI Bold, Candara. |
| Blender 5.3 | Lệnh dưới đây gọi `blender`. Trên Windows thường là `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`. |
| ffmpeg | Có trong PATH. |
| Python 3.12 | `pip install numpy scipy soundfile pillow faster-whisper` |
| Mô hình Whisper large-v3 | Tải một lần: `python -c "from faster_whisper import WhisperModel; WhisperModel('large-v3')"`. Các script sau chạy không cần mạng. |
| Khóa GenMax (đọc giọng) | Đặt biến `GENMAX_API_KEY`, hoặc `GENMAX_KEY_FILE` trỏ tới file chứa khóa, hoặc để khóa trong `~/.genmax_key.txt`. Không bao giờ in khóa ra, không chép khóa vào repo. Giọng kênh: đặt biến `GENMAX_VOICE_ID` = id giọng nhân bản của kênh trên GenMax (repo riêng có sẵn mặc định), tốc độ 1.15. Không đưa id này lên chỗ công khai. |
| Nhạc nền | File "TEMPOREX - Numbers" (bản có lời) do người dùng tự có. Đặt biến `NHAC_NUMBERS` trỏ tới file đó (`cong-cu/ghep_nhac_numbers.py`). Nhạc có bản quyền nên không có trong repo. |
| Card đồ họa | Render 1080 cần GPU. Mỗi lúc chỉ chạy một Blender render: hai Blender chạy cùng lúc sẽ hết bộ nhớ đồ họa và sập. |

Để thư mục tập cạnh thư mục skill, ví dụ `lam-video/roblox-ke-chuyen/` và `lam-video/tap-3/`. Bộ máy tìm công cụ soi ở `../roblox-ke-chuyen/cong-cu`.

## 1. Kiểm máy bằng tập 2

```
cd roblox-ke-chuyen/mau-tap-2
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap2.py -- --liet-ke
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap2.py -- --anh --chi 07a,22a,33a --res 540
python -X utf8 cong-cu/phu_de_tap2.py
```
- `--liet-ke` in danh sách góc máy và mốc giây.
- `--anh` ra ảnh mẫu ở `render/quay/anh/`. Mỗi lần chạy mất khoảng 1–2 phút để dựng thị trấn.
- `phu_de_tap2.py` ra `render/phu-de-ban6.ass`.

Cả video tập 2 (cần file giọng + nhạc + tiếng động `am-thanh/tap2-giong-nhac-dong.wav`, xem bước 4–5):
```
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap2.py -- --phim --hoat --res 1080 --mau 16
python -X utf8 blender/ghep_tap2.py --res 1080 --ra render/nha-cao-nguoi-thap.mp4
```
Khung đã có thì bỏ qua: chạy lại sẽ nối tiếp. Eevee hay sập sau 20–30 góc: cứ chạy lại lệnh, hoặc chia `--chi` theo nhóm.

## 2. Tạo thư mục tập mới

```
python roblox-ke-chuyen/cong-cu/tao_tap_moi.py tap-3 --so 3
```
- Lệnh này chép code của `mau-tap-2`. Tên file và tên trong code đổi `tap2` thành `tap3`, `ban6` thành `ban1`.
- Thêm `--giu-du-lieu` thì chép cả kịch bản và mốc giọng của tập 2, để chạy thử ngay.
- Giữ nguyên: Kay, thị trấn chung, bộ mặt, bộ máy góc máy, tiếng động.
- Viết lại theo truyện mới: nơi quay riêng (`canh_tap3.py`), vai phụ (`nhan_vat_tap3.py`), góc máy (`goc_tap3_*.py`), bảng tiếng động trong `am-thanh/tieng_dong_tap3.py`.

## 3. Kịch bản (SKILL.md bước 1)

- Viết `y-tuong.md`, rồi `kich-ban.md` 3 cột: thời gian, lời, góc máy và biểu cảm. Xem `mau-tap-2/kich-ban.md` và `mau-tap-2/cong-cu/kich-ban-mau.md`.
- `loi-binh.txt`: mỗi dòng một câu lời bình, đúng chữ sẽ đọc.
- Chấm bằng agent Fable 5.2 theo SKILL.md, đoán mù nút gỡ và cái kết (GU-CUA-ANH.md). Dừng cho người dùng duyệt chữ.

## 4. Giọng và mốc chữ (SKILL.md bước 2)

```
cd tap-3
python -X utf8 cong-cu/doc_giong_tap3.py loi-binh.txt am-thanh giong-ban1 1.15
python -X utf8 cong-cu/soat_loi_giong.py am-thanh/giong-ban1.wav am-thanh/moc-giong-ban1.json am-thanh/soat-ban1.json
python -X utf8 cong-cu/doc_lai_cau.py am-thanh/tung-cau am-thanh/doc-lai.json
python ../roblox-ke-chuyen/cong-cu/do_giong.py am-thanh/giong-ban1.wav --chu <số chữ>
python -X utf8 cong-cu/moc_tu.py
```
1. `doc_giong` đọc từng câu bằng GenMax, ra `giong-ban1.wav`, `.mp3` và `moc-giong-ban1.json` (mốc từng câu). Tốn phí GenMax: chỉ chạy sau khi chữ đã duyệt.
2. `soat_loi_giong` cho Whisper nghe lại, in câu đọc lệch. Lệch thì đọc lại câu đó bằng `doc_lai_cau` (nhiều bản, chọn bản khớp).
3. `do_giong` phải ĐẠT tiêu chí "Giọng" trong SKILL.md. `doc_giong` đã bóp lặng trong câu; còn lặng dài thì bóp thêm: `python -X utf8 cong-cu/bop_lang.py am-thanh/giong-ban1.wav am-thanh/moc-giong-ban1.json am-thanh/giong-ban1-bop`, nghe lại rồi lấy bản bóp làm `giong-ban1.wav` (sửa mốc theo file mới).
4. `moc_tu` ra mốc từng chữ `moc-tu-ban1.json`, dùng cho chia góc và phụ đề.
- Dừng cho người dùng nghe duyệt giọng.

## 5. Nhạc, tiếng động, phụ đề

```
python -X utf8 ../roblox-ke-chuyen/cong-cu/ghep_nhac_numbers.py am-thanh/giong-ban1.wav am-thanh tap3-giong-nhac toi
python -X utf8 am-thanh/tieng_dong_tap3.py --mau
python -X utf8 am-thanh/tieng_dong_tap3.py
python -X utf8 cong-cu/phu_de_tap3.py
python ../roblox-ke-chuyen/cong-cu/phu_de_cum.py kiem render/phu-de-ban1.ass
```
- Nhạc: chỉ đoạn không lời, chậm 90% có vang (`toi`), dưới giọng 12 dB. Ra `tap3-giong-nhac.wav`.
- Tiếng động: tự tổng hợp bằng numpy, không tải file ngoài. `--mau` ra từng tiếng để nghe thử. Chạy không cờ ra `tap3-giong-nhac-dong.wav`, file âm thanh cuối cho bước ghép.
- Đo nhạc trên video: `python ../roblox-ke-chuyen/cong-cu/do_tieng.py nhac <video>`.

## 6. Chia cảnh, dựng nơi quay, nhân vật, góc máy (SKILL.md bước 3–5)

- Chia góc: mỗi câu 2–3 góc, cắt ngay trước một chữ. Bảng `chia-canh.json` có đủ cột và chấm bằng `python ../roblox-ke-chuyen/cong-cu/soat_chia_canh.py chia-canh.json` (mặt cực, hành động, người trong khung).
- Dựng nơi quay, vai phụ, góc máy theo `HUONG-DAN-BO-MAY.md`.
- Bảng nhân vật để duyệt: `blender -b --factory-startup -P blender/bang_nhan_vat_tap3.py`.
- Ảnh mẫu từng góc: `--anh --chi <các góc> --res 540`. Dừng cho người dùng duyệt hình.

## 7. Soi trước khi render 1080

```
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap3.py -- --soi
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap3.py -- --soi --giai
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap3.py -- --khung-mat
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap3.py -- --do-nguoi
python ../roblox-ke-chuyen/cong-cu/do_nguoi_khung.py tong render/quay/nguoi.json --dao-cu <góc cận biển/đạo cụ>
```
- `--soi` (lưu nhật ký cả tập: `... --soi > render/quay/soi.log`, rồi `python cong-cu/soat_cuoi.py log render/quay/soi.log --so-goc <tổng>`, mục `SO_LOG`): `@@NGUOI` số người được soi mỗi góc (tự tìm cả vai phụ), chạm sàn mỗi 6 khung `@@SAN6`, xuyên, che, chạm sàn (dòng `@@SAN`: người/vật lơ lửng hoặc chìm >2 cm) đầu rời thân (dòng `@@DAU`: khe cổ >1,2 cm) đổi mặt lộ (dòng `@@MAT`: đổi biểu cảm giữa góc; quay đầu, chớp mắt không tính là che) và khối nhân vật (dòng `@@KHOI`: lộ cổ, đồ thò ra ngoài khối, tóc bay, tay bẻ khuỷu, chân gập gối, vật liệu gây loang màu, tay/chân có vân hoặc quá số màu) xuyên ở mỗi 6 khung kể cả chân và võng, ghế (dòng `@@XUYEN`, vật cảnh xuyên nhau `@@XUYEN_CANH`), đồ lời kể nhắc (dòng `@@DO`: đồ không có trong khung, đồ phải cầm mà không trong tay, giơ tay cầm không khí, chữ đồ vật chưa khai `DO_VAT`) và người giật (dòng `@@GIAT`: vọt lên rồi rơi, nhảy cóc, nhún giật khi đi, đo từng khung). `--giai` tự dời chỗ đứng, ghi `render/quay/dich.json`; dời xong chạy lại `--soi` để soát chạm sàn. Góc nào báo `@@SAN` thì chạy lại riêng góc đó (`--soi --chi <góc>`) để xác nhận trước khi sửa.
- `--khung-mat`: đầu tràn mép, mặt chạm dải phụ đề.
- `--do-nguoi`: người trong khung, ra `nguoi.json`.
- Chưa 0 lỗi (hoặc chưa ghi rõ lỗi chấp nhận) thì chưa render. Ý nghĩa từng cờ ở `HUONG-DAN-BO-MAY.md` mục "Chạy".
- **Soát cuối** trước khi gửi người dùng hay render 1080:
```
python ../roblox-ke-chuyen/cong-cu/soat_cuoi.py anh <bản 360p.mp4> --lich render/quay/lich.json --ra soat/
python ../roblox-ke-chuyen/cong-cu/soat_cuoi.py bang --lich render/quay/lich.json --ra soat/bang-soat.md
python ../roblox-ke-chuyen/cong-cu/soat_cuoi.py kiem soat/bang-soat.md
```
  Xem từng trang ảnh, điền từng ô. `kiem` phải ra ĐẠT mới gửi.

## 8. Render, ghép, đo

```
blender -b --factory-startup --python-exit-code 1 -P blender/quay_tap3.py -- --phim --hoat --res 1080 --mau 16
python -X utf8 blender/ghep_tap3.py --res 1080 --ra render/<ten-tap>.mp4
python ../roblox-ke-chuyen/cong-cu/do_chuyen_dong.py render/<ten-tap>.mp4
python ../roblox-ke-chuyen/cong-cu/do_anh_mau.py --dem render/<ten-tap>.mp4 --theo-giay
ffmpeg -i render/<ten-tap>.mp4 -vf scale=720:1280 -c:v libx264 -preset slow -b:v 1250k -maxrate 1600k -bufsize 3000k -c:a aac -b:a 96k -movflags +faststart render/<ten-tap>-dien-thoai.mp4
```
- Ghép xuất đúng 24 fps, đốt phụ đề `.ass` một lần, hạ bão hòa bằng `eq=saturation` trước bộ lọc phụ đề nếu trung vị cao hơn 0,47.
- `do_chuyen_dong` cần đủ 8/8 ĐẠT (dòng cuối `=> ĐẠT CHUẨN`). Độ tối cả tập theo SKILL.md.
- Bản 720p để người dùng xem trên điện thoại.
- Đăng: người dùng tự đăng (YouTube riêng tư, TikTok "Only you", Facebook bản nháp). Không đăng qua API.

## Lỗi hay gặp

- **Blender sập "Malloc returns null" / EXCEPTION_ACCESS_VIOLATION:** hết bộ nhớ đồ họa (đang chạy Blender khác) hoặc Eevee sập sau nhiều góc. Tắt Blender khác, chạy lại lệnh.
- **`--soi` báo không thấy `soi_xuyen`:** thư mục tập không nằm cạnh `roblox-ke-chuyen/`.
- **Sửa góc đã render 1080:** chuyển khung cũ của góc đó ra thư mục khác trước, nếu không khung cũ được giữ.
- **Ảnh hoa văn, mặt dán:** sinh lại bằng code mỗi lần chạy (`blender/lib/tex/`), không cần tải.
