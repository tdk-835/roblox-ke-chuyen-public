# Quy trình đối thủ — kênh kể chuyện Roblox "Ở thế giới này…"

Tổng hợp những gì đã quan sát và đo được từ đối thủ (Kênh mẫu) và loạt hướng dẫn của kênh Haros Short. **Chỉ học quy trình, kỹ thuật, nhịp dựng.** Truyện, nhân vật, lời bình và giọng của họ: không sao chép. Câu mở "Ở thị trấn này," thì anh đã chốt dùng cho kênh mình (16/12/2026).

Cập nhật lần cuối: 16/12/2026. Số đo đầy đủ 103 video (lời 15 video, hình 4 video, âm thanh 2 video, 300 bình luận): `phan-tich-kenh-mau/BAO-CAO.md` và `so-lieu.json`. Khung kịch bản và bảng tiêu chí rút ra: `SKILL.md` mục "Chuẩn đo được".

---

## 1. Đối thủ kênh mẫu — số đo thật

Video mẫu: **"video A"** (Shorts, 162 giây).

| Hạng mục | Số đo / quan sát | Cách lấy |
|---|---|---|
| Độ dài | 162 giây (2:42) | thông tin video |
| Số lần cắt | khoảng **67–97** lần | máy dò khác biệt khung hình mỗi 0,1 giây, 3 mức nhạy |
| Nhịp cắt | trung bình **1,7–2,4 giây/góc máy**; trung vị ~1,9 giây; ít góc giữ quá 3 giây | như trên |
| Kiểm tra | xem ảnh trước/sau từng điểm cắt đại diện: đều là cắt cứng thật; đoạn 65–77 giây đổi góc ~1,5 giây/lần | ảnh ghép khung hình |
| Nhân vật | trông như avatar Roblox (tóc/phụ kiện kiểu catalog, mặt Roblox) | nhìn khung hình |
| Màu/ánh sáng | đêm xanh, điểm sáng xanh ngọc phát sáng, sương; sinh vật đá chi tiết. **Riêng video này**: đo 4 video khác ngày 16/12 thì cảnh ngày sáng, độ sáng 0,43–0,54, bão hòa 0,42–0,50 | nhìn khung hình |
| Phụ đề | trắng viền đen, chữ thường, 1–3 chữ/cụm, tâm ở **65–72% chiều cao**, con số và từ mấu chốt tô đỏ (đo 16/12) | nhìn khung hình |
| Tài nguyên | Ghi chép 14/12 nói mô tả ghi công Sketchfab, Poly Haven, Mixkit…; rà 103 video ngày 16/12 thì mô tả chỉ có dòng tác giả, không có ghi công nào. **Chưa kiểm chứng** họ dùng tài nguyên gì hay dựng bằng gì | mô tả video |

**Kết luận nhịp:** một câu lời bình (3–6 giây) được cắt thành 2–3 góc máy. **Đo lại 16/12 trên 6 video** (tua từng 0,1 s, bù chuyển động camera, kiểm bằng mắt): **30–42 lần cắt mỗi phút**, góc máy trung vị 1,5 giây; tập 2:10–2:40 khoảng 80–100 góc máy. Số "20–30 lần/phút" ghi sáng 16/12 là đếm thiếu.

**Chuyển động (đo 16/12, 6 video):** máy chạy 95–99% thời gian; mỗi góc trung vị đẩy/phóng 10%/s và cảnh trôi 6,5% bề ngang/s; 74% thời gian có 2 kiểu máy cùng lúc; máy chạy đủ tốc từ khung đầu góc; trong khung luôn có nhân vật, đám đông hoặc đạo cụ đang chuyển động (trung vị 4,4% khung). Chi tiết và cách làm: `SKILL.md` mục "Chuyển động camera và nhân vật". Chuẩn cũ trong skill ("mỗi câu = 1 cú push-in 3–6 giây, 30–45 cảnh") là sai, đã sửa trong `SKILL.md`.

**Cách đo lại khi cần** (với video mới của đối thủ): mở video trong trình duyệt trong app, dán `cong-cu/do_chuyen_dong.js` vào trang rồi chạy `__CD.chupTua(0.1).then(S => window.__KQ = __CD.phanTich(S))`. Script tua từng 0,1 giây, chụp khung xám 72×128, tính chuyển động camera và điểm cắt giống hệt `do_chuyen_dong.py`. Xem ảnh trước/sau vài điểm cắt để chắc chắn. Không tải video của họ về máy. (Cách cũ chỉ so độ sáng khung 36×64 bị đếm thiếu điểm cắt.)

### Công thức truyện (phân tích 14/12/2026)

- **Sửa 16/12/2026 theo số đo 15 video:** "Ở [nơi] này," + luật có con số ở giây 0 (14/15 video) → luật phụ ≤12 giây (9/13) → hệ quả hài đến khoảng 20% → "tôi" 8–12 tuổi có điểm yếu dính với luật → manh mối 20–45% → khủng hoảng khoảng 46% → gỡ nút khoảng 58% → kết ấm vòng lại chi tiết đầu ở 83–97% (13/13). Bản cũ ghi "twist ở 70–85%" là sai.
- **Độ dài (sửa 16/12/2026):** các video đo được dùng 667–868 chữ cho 133–175 giây, tức khoảng 5 chữ/giây. Chuẩn kênh mình: 650–800 chữ, 2:10–2:40, 40–60 câu.
- **Chất kể (đọc lời kể 15/12/2026, tên kênh hiển thị: "Kênh mẫu"):** các Shorts gần đây đều 2–8 triệu view, tiêu đề ngắn gọi tên điều kỳ lạ (kiểu "Thị trấn không có màu đỏ" 8,3 triệu, "Bốn mùa đứng yên" 7,8 triệu, "Tường hoá kính" 7,5 triệu). Đo lại 16/12: hai video đầu xếp thứ 26 và 32 của kênh; 10 video top đều từ 10,9 triệu view trở lên. Khung chung:
  1. Câu đầu là luật thế giới.
  2. Một tràng hệ quả đời thường rất cụ thể.
  3. "Tôi" khoảng 12 tuổi, có một điểm đặc biệt dính với luật.
  4. Một người thân hoặc hàng xóm có tên, khổ vì luật.
  5. Điểm yếu của "tôi" (dính với luật) về sau thành lời giải; thấy rõ ở 4 video top (đo 16/12). Mô thức "làm một việc tốt nhỏ thì vô tình phát hiện luật ngầm" ít gặp hơn.
  6. Biến cố mà luật làm cho không ai cứu được.
  7. Luật ngầm gỡ nút; manh mối cũ được giải thích lại.
  8. Kết ấm: thế giới giữ luật nhưng đổi một chút, khép bằng một hình ảnh.
  - Không có cảnh kinh dị hay chết chóc. Kể dày, có lời thoại chen giữa câu kể. Áp dụng: `GU-CUA-ANH.md` mục 4B.
- Chữ trong thế giới (bảng luật lệ, bảng xếp hạng, biển hiệu) là một phần của truyện, phải đọc được.
- Âm thanh (sửa 16/12/2026): giọng là xương sống thời gian; giọng kênh mẫu liền mạch, lúc nói khoảng 5,5–5,8 chữ/giây, gần như không ngắt; nhạc chạy liên tục, nhỏ hơn giọng rõ rệt (mức dB chưa đo được), dâng ở 20% cuối; video tắt 0,5–1 giây sau chữ cuối; SFX đúng hành động.
- Đóng gói (sửa 16/12/2026): tiêu đề 3–5 chữ thường gọi tên luật, không viết HOA; mô tả chỉ có dòng tác giả (47 video), hashtag không bắt buộc; ảnh bìa là khung YouTube tự cắt từ video (kiểm 17/12/2026: 12/12 Shorts mới nhất, 9/12 khung giữa mặc định), kênh mẫu không làm ảnh bìa riêng.

---

## 2. Haros Short — hướng dẫn phần 1 (kịch bản, giọng, nhạc, kết nối)

1. **Kịch bản:** dùng chatbot AI với một prompt khung 8 hồi theo mốc giây cho video ~2:30, trình bày 3 cột [Thời gian] – [Lời thoại] – [Góc máy & biểu cảm]. Khung: 0–5s câu sốc lấy từ cao trào → 5–30s "Ở thế giới này…" + luật lệ lạ + 2 ví dụ đời thường hài hước → 30–60s luật lệ đánh vào nhân vật chính/gia đình → 60–90s leo thang, áp lực thời gian → 90–120s nhân vật dấn thân vào bối cảnh siêu thực → 120–150s twist lộ sự thật → 150–160s kết ám ảnh/xúc động lặp câu hook. Bản prompt của mình: `PROMPT-MAU.md` mục C1.
2. **Giọng:** TTSMaker (hoặc đọc chữ thành giọng trong CapCut), tiếng Việt, giọng "Nam Minh", tốc độ 1.15, tải file về. (Kênh mình không dùng: anh đã chê Nam Minh x1.15; xem `GU-CUA-ANH.md` mục 5.)
3. **Nhạc nền:** "TEMPOREX – Numbers" (kiểm tra quyền sử dụng trước khi dùng).
4. **Phụ đề nhảy chữ** cụm ngắn theo giọng.
5. **Kết nối AI với Studio:** Studio → Assistant → cài đặt → thẻ MCP Servers → bật "Enable Studio as MCP server" → Quick connect bật app đang dùng → hiện "connected".
6. **Sân khấu:** place trống, nhân vật R6 cổ điển, kéo vài model nhà/đường làm bối cảnh; ra lệnh tiếng Việt dựng khu phố Việt Nam, rồi ra lệnh nâng cấp ánh sáng/đổ bóng/độ nét.

## 3. Haros Short — hướng dẫn phần 2 (map, chuyển động, biểu cảm)

"Ba vũ khí" họ nêu để giống đối thủ:
1. **Map không bao giờ trống:** đầy nhà cửa, cây, xe, và **biển hiệu tiếng Việt ghi luật lệ của truyện**.
2. **Nhân vật R6 khối vuông, mặt biểu cảm rõ, tay chân cử động liên tục theo từng câu thoại.**
3. **Nhịp cắt siêu nhanh:** 1–1,5 giây đổi góc máy; video 2 phút gần 100 góc.

Các bước:
- **Map:** không tải map có sẵn (xấu, sai kịch bản, chứa script virus). Cho AI tìm model lẻ miễn phí trên Creator Store, **quét xóa 100% script độc**, tính tọa độ mặt đất, trải đường, vỉa hè, xếp nhà quay mặt ra đường, trồng cây, cột điện, cờ; biển hiệu tiếng Việt bằng **SurfaceGui chữ đậm**.
- **Chuyển động:** cho AI tìm gói animation miễn phí trên Roblox (đi, chạy, vẫy chào…) rồi gắn vào nhân vật theo lời thoại; hoặc tự chọn animation đưa AI chạy.
- **Biểu cảm:** Toolbox → tìm "Face" → chuột phải "Copy Asset ID" → gửi AI gắn mặt đúng câu thoại.
- **Nhân vật:** cung cấp đủ mô tả để AI tìm đồ/phụ kiện phù hợp, AI gửi ảnh để kiểm tra.
- **Tự đánh giá của Haros:** bản miễn phí còn xấu, chỉ đẹp lên một phần sau khi thêm đèn và độ nét; chưa đủ sức cạnh tranh với kênh làm đẹp.

Kênh mình bỏ đường Studio (16/12/2026): chỉ giữ phần hồn ở `SKILL.md` mục "Bài học từ hướng dẫn Haros" và prompt `PROMPT-MAU.md` mục C1; phần dựng Studio ở trên chỉ còn là tư liệu.

## 4. Khán giả hỏi gì dưới video hướng dẫn (cơ hội)

Bình luận dưới phần 2 hỏi nhiều nhất: **làm sao quay lại/ghép thành video, làm sao đặt góc camera, làm sao điều khiển nhân vật** — Haros chưa dạy phần này. Kênh mình dựng camera và render trong Blender (`SKILL.md` mục "Nhịp cắt và khung dọc", "Camera đạo diễn + timeline"): đây là lợi thế của mình.

## 5. Khác biệt có chủ đích (không phải thiếu)

- Câu mở "Ở [nơi của tập] này,", mỗi tập một nơi khác (anh chốt 17/12/2026, bỏ khu tự trị); mỗi tập vẽ thêm ít nhất 3 nhân vật mới. Khác đối thủ ở nhân vật chính Kay (không tóc xanh, không trùng tên nhân vật của kênh mẫu), màu nhận diện và ngoại hình avatar riêng, và giọng. Nhân vật là avatar Roblox hiện đại (anh chốt 16/12/2026), không mặc áo bà ba/áo dài/nón lá.
- Chỉ dựng bằng Blender (anh bỏ Studio ngày 16/12/2026).
