# Prompt mẫu — copy dán vào Claude Code

Anh chỉ cần copy từng khối, sửa chỗ trong ngoặc vuông nếu cần, rồi dán vào Claude Code. Skill chỉ dùng Blender (anh bỏ Roblox Studio ngày 16/12/2026).

---

# A. Blender

## A1. Dựng set trong Blender từ kịch bản

> Dùng skill roblox-ke-chuyen. Đây là kịch bản tập này: [dán kịch bản hoặc đường dẫn file]. Chia kịch bản thành các cảnh theo đoạn lời bình, tính thời lượng từng cảnh theo mốc file giọng (chưa có giọng thì ước 5 chữ/giây). Sau đó viết script bpy dựng set chính trước: [mô tả bối cảnh, ví dụ: phố chợ, bảng giá, ngân hàng, cây cầu] và danh sách 10–15 nơi theo lời bình. Kiểu game Roblox theo mục "Bối cảnh kiểu game Roblox": nét, nắng gắt, trời xanh mây trắng, không sương, không vignette, góc rộng không xóa phông; mỗi luật có 1 vật mang chữ. Vật liệu PBR CC0 kiểu Roblox, trang trí 3 lớp, ánh sáng ban ngày sáng (mặc định; cảnh đêm chỉ khi truyện cần), đo khung mẫu ra độ sáng 0,43–0,55, bão hòa 0,42–0,55, tương phản ≥0,20, chi tiết ≥0,21 (`cong-cu/do_boi_canh.py`). Render ảnh mẫu 540×960 vài góc chính cho anh duyệt, chưa render full.

## A2. Nhân vật + mặt decal trong Blender

> Dùng skill roblox-ke-chuyen. Dựng nhân vật avatar Roblox hiện đại cho tập này: [liệt kê nhân vật + đặc điểm]. Thân khối Roblox chuẩn lộ rõ, đồ thường ngày kiểu game, tóc kiểu kho avatar, không áo bà ba/áo dài/nón lá. Mặt dán kiểu Roblox cổ điển, to, biểu cảm rõ, chuẩn bị sẵn mặt thường/sợ/khóc/cười/nhắm mắt, mỗi người một màu áo và phụ kiện nhận diện riêng. Đặt nhân vật trong set, render ảnh mẫu cho anh duyệt tỉ lệ và màu sắc.

## A3. Camera + timeline theo lời bình

> Dùng skill roblox-ke-chuyen. Đặt camera theo từng câu lời bình: mỗi câu 2–3 góc máy (toàn/trung/cận), mỗi góc 1–2 giây, máy chạy nhanh với 2 động tác cùng lúc (đẩy khoảng 10%/giây + lia, nâng/hạ hoặc lượn), keyframe Linear chạy đủ tốc từ khung đầu, trong khung luôn có nhân vật hoặc đạo cụ đang chuyển động, 30–42 lần cắt mỗi phút, mốc từng câu khớp file giọng [tổng thời lượng]. Nhân vật to rõ trong khung dọc 9:16; mặt nhân vật và đạo cụ chính không nằm trong dải phụ đề 60–76% chiều cao; tiền cảnh che mép khung. Render preview thấp toàn bộ để anh xem nhịp trước.

## A4. Sửa ánh sáng xấu / tối trong Blender

> Cảnh đang xấu và tối. Dùng skill roblox-ke-chuyen sửa ánh sáng Blender: chuyển về ban ngày sáng (mặc định), kiểu game Roblox (bỏ sương, bloom, vignette; Standard + Medium High Contrast; góc rộng f ≥ 8), đo khung ra độ sáng 0,43–0,55, bão hòa 0,42–0,55, tương phản ≥0,20, chi tiết ≥0,21. Nếu truyện bắt buộc cảnh đêm: nền đêm xanh không đen kịt, đèn lồng ấm chiếu rõ nhân vật, viền sáng sau nhân vật, độ sáng ≥0,2. Không đổi bố cục set. Đo bằng `cong-cu/do_anh_mau.py`, render lại ảnh mẫu cho anh xem kèm số đo.

## A5. Render full + kiểm tra

> Dùng skill roblox-ke-chuyen. Đo thời gian render 1 khung 1080×1920 Eevee rồi báo anh ước tính tổng thời gian. Anh duyệt xong thì render full theo chunk từng cảnh ra chuỗi PNG, kiểm tra không cảnh nào tối/xấu, nhân vật không bị cắt khỏi khung dọc, tổng thời lượng khớp lời bình, chấm `cong-cu/do_chuyen_dong.py` đạt đủ 8/8. Ghi đủ tài nguyên CC BY vào CREDITS.txt.

---

## Checklist render và xuất video

**Blender:**
- Render Eevee **1080×1920** (máy yếu 720×1280), 24fps, chuỗi PNG theo chunk cảnh. Ghép và xuất cũng đúng **24fps**.
- Duyệt ảnh mẫu trước khi render full; đo 1 khung để ước tính thời gian.
- `CREDITS.txt` đầy đủ; ghi công CC BY vào mô tả khi đăng.

**CapCut (ghép và xuất):**
- Tạo dự án tỉ lệ **9:16**, đưa video render Blender + file lời bình + nhạc nền vào.
- Phụ đề đốt sẵn cụm 1–3 chữ theo mốc từng chữ, chữ thường, trắng đậm viền đen, tâm ở 68% chiều cao, con số và từ mấu chốt tô đỏ, hook hiện khung hình đầu.
- Căn tiếng khớp hình: câu đầu lời bình khớp cảnh đầu.
- Nhạc nền chạy liên tục, nhỏ hơn giọng khoảng 12 dB như kênh mẫu (đo bằng `cong-cu/do_tieng.py nhac`), đoạn kết (20% cuối) chỉ to hơn khoảng 2 dB. Cú lật chỉ hạ nhạc khoảng 7 dB trong khoảng 0,5 s, không tắt gần hẳn. Không ngắt giữa câu quá 0,2 giây; tối đa 1–2 chỗ lặng 0,8–1,5 giây cho cú lật lớn nhất. Nhạc tắt khoảng 0,3 giây, video hết khoảng 0,7 giây sau chữ cuối (như kênh mẫu).
- Xuất **1080×1920**, bitrate cao, **đúng fps lúc render**: Blender 24fps thì xuất 24fps.

**Đăng YouTube Shorts:**
- Tiêu đề 3–5 chữ thường, gọi tên luật, không viết HOA, ví dụ: "Cây cầu bốn mươi cân".
- Ảnh bìa: chọn một khung giữa video, cận mặt + phụ đề con số.
- Mô tả: dòng tác giả, kèm ghi công CC BY nếu có dùng; hashtag không bắt buộc.
- Ghim một câu hỏi gắn với luật để kéo bình luận.
- Đăng vào giờ cố định. 48 giờ sau ghi view và các câu bắt lỗi logic vào nhật ký.

## Prompt bổ sung 14/12/2026

**Chuyển động rõ ràng:** "Gắn khung xương và làm nhân vật hoạt động rõ ràng như video mẫu: bước đi qua khung hình, tay chân vung, giơ đuốc, quay đầu, khâu vá, bù nhìn đung đưa mạnh. Chuyển động nhẹ nhìn như đứng yên là không đạt. Gửi clip thử 15–30 giây cho anh duyệt trước."

**Nhất quán nhân vật:** "Đọc HoSoNhanVat.md và GU-CUA-ANH.md trước. Mỗi nhân vật một model cố định, chỉ đổi tư thế/biểu cảm, cấm hoán đổi màu áo/tóc/phụ kiện. Đối chiếu từng cảnh với hồ sơ trước khi gửi anh."

**Render full trên PC GPU:** "Render full bằng Blender Eevee GPU 1080×1920 theo chunk cảnh, ghép giọng đọc, nhạc và phụ đề cụm 1–3 chữ theo mốc từng chữ, xuất đúng 24fps. Báo tiến độ theo số khung đã đo thật, không hứa thời gian khi chưa đo."

**Chuyển động tự nhiên (15/12/2026):** "Đọc mục 7 GU-CUA-ANH.md trước khi animate. Nhân vật đi/ngoái nhìn/giơ đuốc soi/trao đồ/quỳ khâu như người thật: chân vung ~30° từ khớp hông, tay ~20° ngược chân, đuốc gắn vào tay, thân nhún theo bước, easing đầu/cuối. Cấm nhảy, xoay 360°, vẫy hai tay trên đầu. Trích dải khung kiểm tra ở kích thước điện thoại rồi mới gửi clip mẫu cho anh duyệt; chưa duyệt mẫu thì không render full."

---

# C. Quy trình kiểu Haros (bổ sung 15/12/2026)

Bản prompt mình tự viết theo gu của anh, học khung từ hướng dẫn phần 1 + 2 của Haros. Phần dựng Studio của Haros đã bỏ; chỉ còn C1 (kịch bản) và cách làm giọng. Dựng, quay, render theo mục A.

## C1. Viết kịch bản (dán vào Claude) — khung 8 bước đo từ kênh mẫu (sửa 16/12/2026)

> Dùng skill roblox-ke-chuyen. Viết kịch bản tập mới, truyện gốc 100%, đúng gu "thối não" trong GU-CUA-ANH.md (mục 4 và 4B) và khung 8 bước ở mục "Chuẩn đo được" của SKILL.md. Ý tưởng: [luật lệ kỳ lạ / khu vực của thị trấn / đạo cụ chính]. Video dọc 9:16 dài 2:10–2:40, 650–800 chữ (số giây = số chữ ÷ 5), 40–60 câu, khoảng 20–40 con số, có lời thoại chen giữa câu kể:
> 1. 0–4s: "Ở [nơi của tập] này," (mỗi tập một nơi khác, chưa dùng ở tập trước) + luật có con số. Ghi rõ nơi đó và góc mở cho thấy nơi đó. Không chèn câu sốc lấy từ cuối truyện lên đầu.
> 2. ≤12s: 1–2 luật phụ (điều kiện thoát, mức phạt, ngoại lệ hoặc hạn chót), về sau dùng để gỡ nút.
> 3. Đến 15–25%: tràng hệ quả hài lên đời sống, mỗi câu một hệ quả, có con số.
> 4. Khoảng 15–20%: "Tôi là Kay, [tuổi]…" + một điểm yếu dính với luật; người thân và 1–3 nhân vật phụ có tên.
> 5. 20–45%: manh mối gài lướt qua như một câu hài, không nói hộ người xem.
> 6. Khoảng 45%: khủng hoảng, thường công khai có đông người chứng kiến, nên có hạn chót bằng giờ, phút hoặc giây.
> 7. 55–65%: Kay tự nhận ra luật ẩn hoặc luật phụ; điểm yếu thành lời giải; không dùng phép màu mới.
> 8. 83–97%: kết ấm, luật vẫn còn chỉ đổi một chút; vòng lại chi tiết đầu truyện; câu cuối 5–12 chữ dễ trích.
> 9. Cốt truyện khó đoán: trước khi viết, liệt kê 5 cách gỡ nút và 5 cái kết người xem nghĩ ra ngay sau khi nghe luật, rồi không dùng cái nào. Gỡ nút bằng nghĩa thứ hai của luật phụ; có một hướng giải mồi thất bại ở 30–45%; câu kết lật nhẹ chi tiết đầu truyện. Viết xong chạy phép thử đoán mù trong SKILL.md.
> 10. Nhân vật: chỉ Kay giữ nguyên (12 tuổi, hoodie tím, đúng HoSoNhanVat mục 3B.1). Mọi người khác, kể cả người thân, đều là người mới hợp với nơi của tập.
>
> Trình bày bảng 3 cột: [Thời gian] – [Lời bình] – [Góc máy & biểu cảm]. Mỗi câu ghi 2–3 góc máy (toàn/trung/cận/góc thấp) và mặt của từng nhân vật. Kèm theo: nội dung chữ của các biển hiệu/bảng luật lệ trong truyện, tiêu đề 3–5 chữ thường gọi tên luật, một câu hỏi để ghim bình luận. Trước khi gửi, tự trả lời 3 câu: luật bắt đầu từ đâu? người lớn lách luật bằng cách nào? vì sao trước giờ chưa ai nghĩ ra lời giải? Nhân vật cũ đối chiếu HoSoNhanVat.md; nhân vật mới thì đề xuất hồ sơ + màu áo riêng cho anh duyệt. Xong thì chấm bằng Fable 5.2 theo mục "Chuẩn đo được" của SKILL.md (logic, sức hấp dẫn, so với kênh mẫu), sửa tới khi đạt rồi gửi anh kèm bảng chấm.

**Làm giọng:** dùng giọng chính của kênh (`GU-CUA-ANH.md` mục 5); chưa có thì dùng giọng tạm anh đã chọn. Chỉnh tốc độ cho lúc đang nói 5,4–5,9 chữ/giây, rồi bóp mọi khoảng lặng >0,2 giây về 0,12–0,18 giây. Đo bằng `cong-cu/do_giong.py <file> --chu <số chữ>` cho tới khi đạt tiêu chí "Giọng" trong `SKILL.md`. Gửi file giọng cho Claude để lấy mốc từng chữ.
