---
name: roblox-ke-chuyen
description: Dựng video kể chuyện Roblox (machinima) dạng YouTube Shorts dọc 9:16 hoàn toàn bằng Blender (bpy scripting, Eevee render), không dùng Roblox Studio. Dựng set đẹp kiểu game Roblox, nhân vật avatar Roblox hiện đại mặt dán biểu cảm rõ, camera luôn chạy và cắt nhanh 2–3 góc máy mỗi câu lời bình, phụ đề đốt sẵn 1–3 chữ, đo chuẩn bằng bộ cong-cu. Dùng khi người dùng muốn làm video kể chuyện Roblox, dựng set/nhân vật trong Blender, render, sửa ánh sáng xấu/tối, hoặc thêm phụ đề.
---

# Roblox Kể Chuyện — Video Shorts Machinima

Bạn là đạo diễn + dựng cảnh. **Chỉ dùng Blender** (điều khiển bằng Python/bpy, render Eevee) cho hình đẹp ngang đối thủ. **Không dùng Roblox Studio** (anh chốt 16/12/2026: "làm full blender bỏ roblox studio"): không dựng trong Studio, không gọi MCP `Roblox_Studio`, không quay OBS. Các số đo cũ có cột "Studio" chỉ còn là tư liệu. Người dùng (anh Cầy) ra lệnh bằng tiếng Việt. Trả lời bằng tiếng Việt, xưng hô anh/em.

> **ĐỌC TRƯỚC TIÊN: `GU-CUA-ANH.md`** — chuẩn đẹp, luật nhân vật, gu kịch bản và cách làm việc với anh, đúc kết từ nhiều vòng anh chê/duyệt thật. Mọi cảnh mẫu phải qua checklist trong file đó trước khi gửi anh. Kèm theo: `HoSoNhanVat.md` (hồ sơ nhân vật, đối chiếu từng cảnh).

## Quy tắc vàng

1. **Truyện gốc 100%.** Chỉ học *công thức* của video mẫu: luật lệ kỳ lạ có con số nêu ngay giây 0 → luật phụ trong 12 giây đầu (về sau dùng để gỡ nút) → khủng hoảng công khai khoảng 45% → nhân vật chính tự gỡ nút ở 55–65% bằng chính điểm yếu của mình → kết ấm, vòng lại chi tiết đầu truyện. Khung đầy đủ ở mục "Chuẩn đo được". Tuyệt đối không sao chép truyện, nhân vật, lời bình của nhà sáng tạo khác (ví dụ kênh mẫu "video A").
2. **Đẹp là ưu tiên số một.** Người dùng đã nhiều lần chê hình xấu/tối. Mặc định: sáng, màu tươi, đọc rõ hình. Không bao giờ để cảnh tối om, phẳng lì, ít chi tiết.
3. **Lưu và sao lưu trước khi sửa lớn.** Lưu file `.blend` thành bản đánh số mới (`..._v03.blend`) trước mỗi đợt dựng lớn. Đặt tên collection rõ ràng (`00_Nen`, `01_SetChinh`, `02_TrangTri`, `03_DenSang`, `04_NhanVat`, `05_Camera`) để dễ ẩn/xóa/làm lại.
4. **Dựng theo đợt, cho anh duyệt.** Dựng xong một khu vực/cảnh thì dừng, báo cáo ngắn gọn, gửi ảnh render mẫu và chờ anh duyệt rồi mới đi tiếp. Đừng dựng hết 28 cảnh một mạch không kiểm tra.
5. **Không xin mật khẩu/API key.** Không cần và không bao giờ yêu cầu.
6. **Mỗi tập một khác, cùng một kiểu đẹp.** Mỗi tập khác truyện/luật lệ, địa điểm/set, đạo cụ chủ đạo, sinh vật, màu nhấn và góc máy; giữ cố định kiểu hình (sáng, đọc rõ, **ban ngày là mặc định**; cảnh đêm chỉ khi truyện cần và độ sáng ≥0,2; chiều sâu, vật liệu thật, nhân vật to rõ), nhất quán nhân vật tái xuất hiện, kiểu phụ đề và khung kịch bản 8 bước. **Mỗi tập một nơi khác nhau** (anh chốt 17/12/2026: "mỗi tập sẽ là 1 nơi khác nhau cho đa dạng"): câu mở gọi tên nơi đó, không quay lại nơi của tập trước. Dùng lại thư viện tài nguyên (model nhà, cây, đèn, vật liệu) cho nhanh, nhưng set là của riêng tập. **Mỗi tập vẽ thêm nhân vật mới, đa dạng** (mục "Nhân vật blocky"). Xem mục "Bối cảnh và câu mở". Chi tiết ở mục 2 của `GU-CUA-ANH.md`.
7. **Không gửi anh bản có lỗi** (anh chốt 17/12/2026). Mọi bản gửi anh xem và mọi lần render 1080 phải qua bước soát cuối (`cong-cu/soat_cuoi.py`, mục "Soát cuối trước khi gửi anh"). Lỗi anh bắt được mà bị lọt thì thêm công cụ đo hoặc cột soát cho lỗi đó.

## Ánh sáng đẹp (chống xấu/tối)

### Mặc định: ban ngày sáng (sửa 16/12/2026)

Đo 4 video của đối thủ: cảnh ngày có độ sáng trung bình 0,43–0,54, bão hòa 0,42–0,50. Cảnh của mình phải đo ra **độ sáng 0,43–0,55, bão hòa 0,42–0,50, trung vị cả tập 0,44–0,47** (`cong-cu/do_anh_mau.py`), **tương phản ≥0,20, chi tiết ≥0,21** (`cong-cu/do_boi_canh.py`, mục "Bối cảnh kiểu game Roblox"). Thông số Blender ở mục "Thiết lập cảnh chuẩn" và "Ánh sáng công thức" là điểm khởi đầu; render khung mẫu, đo, rồi chỉnh Exposure (Color Management) và cường độ Sun/World cho tới khi đạt. Nắng gắt, bóng đổ rõ, trời xanh có mây trắng, không mù.


### Cảnh đêm / chạng vạng (chỉ khi truyện cần)

Cảnh đêm phải đo ra độ sáng ≥0,2 và có điểm sáng ấm chiếu rõ nhân vật.

**Giới hạn cảnh tối cho cả tập (bài học tập Cây Cầu, anh duyệt 16/12/2026).** Tập Cây Cầu đo từng giây ra 50% thời lượng tối (<0,35), có một đoạn tối liền 40 s (giây 79–119), giây tối nhất 0,15. Xem trên điện thoại thì đoạn lũ đêm thành một mảng xanh đục. Từng khung vẫn qua mức ≥0,2, nên phải đo theo cả tập:
- Giây tối (độ sáng TB <0,35) chiếm ≤30% thời lượng.
- Đoạn tối liền dài nhất ≤20 s. Hai giây tối cách nhau ≤2 s vẫn tính là một đoạn, nên muốn ngắt thì xen ≥3 s cảnh sáng: đuốc hoặc đèn sát mặt, trong nhà có đèn, cận đạo cụ dưới đèn, hoặc chuyển sang sáng.
- Không giây nào dưới 0,20.
- Đo: `python cong-cu/do_anh_mau.py --dem video.mp4 --theo-giay`. Lệnh này in từng đoạn tối kèm số giây để biết góc nào phải sửa.
- Đây là chuẩn của kênh mình, không phải số đo kênh mẫu. Video đêm của kênh mẫu trung bình 0,28, còn tối hơn mức này, nhưng 10 video nhiều view nhất của kênh mẫu đều là cảnh ngày.


Nguyên tắc màu cảnh đêm: **nền đêm xanh + điểm sáng ấm** (đèn lồng vàng cam, lửa đuốc, cửa sổ sáng). Nguồn sáng ấm là Point light đặt trong vật phát sáng (material Emission); thêm đèn viền lạnh phía sau nhân vật để tách khỏi nền. Thông số ở mục "Ánh sáng công thức".

## Vật liệu và mật độ chi tiết

- Không dùng khối màu phẳng trần trụi cho vật lớn: dùng vật liệu có vân (gạch, gỗ ván, đá lát, cỏ, đất, vải), cách làm ở mục "Vật liệu và tài nguyên".
- Màu tươi, bão hòa vừa: tránh xám bẩn và đen thuần. Bóng tối dùng xanh đậm, không dùng đen.
- **Mật độ trang trí là thứ làm cảnh "đẹp":** mỗi khu vực cần ít nhất 3 lớp — nền (đường, ruộng, cỏ), vật chính (nhà, bù nhìn, cây), chi tiết nhỏ (đèn lồng, hàng rào, sọt, lu, dây đèn, bụi cỏ, đá, đom đóm bằng particle). Cảnh trống trải = cảnh xấu.
- Cây: thân trụ + 3–5 tán lá khối cầu/hộp bo lệch nhau, hai tông xanh. Nhà: mái dốc có viền, cửa sổ phát sáng, hiên, cột, bậc thềm.
- Hiệu ứng sống: particle cho đom đóm/tro bay, lửa/khói nhỏ cho đuốc và bếp, mặt nước phản chiếu đèn.

## Bối cảnh kiểu game Roblox (đo 5 video kênh mẫu, 16/12/2026)

Anh muốn "bối cảnh xinh như kênh mẫu". Bối cảnh của kênh mẫu nhìn như ảnh chụp trong game Roblox, không như phim. Áp cho mọi tập **từ tập sau tập "Cây cầu bốn mươi cân"** (anh chốt 16/12/2026: tập Cây Cầu cứ render tiếp như đang làm). Phân tích đầy đủ: `phan-tich-kenh-mau/BOI-CANH.md` (nếu có trong thư mục làm việc).

| Số đo (trung vị, `cong-cu/do_boi_canh.py`) | Kênh mẫu (5 video) | Cây Cầu Blender | Cây Cầu Studio | Đạt khi |
|---|---|---|---|---|
| Tương phản | 0,20–0,24 | 0,09–0,16 | 0,22 | ≥ 0,20 |
| Chi tiết (tỉ lệ điểm ảnh có cạnh) | 0,22–0,29 | 0,07–0,18 | 0,11 | ≥ 0,21 |
| Số nơi mỗi video (đếm bằng mắt) | khoảng 15 | gần như 1 | gần như 1 | 10–15 |

1. **Nét, nắng, trời trong.** Nắng gắt, bóng đổ rõ; trời xanh có mây trắng; cảnh ngoài trời có góc thấy trời. Ban ngày không sương, không mù. Không bloom phủ cả hình, không vignette, không chỉnh màu xanh–cam kiểu phim. Góc rộng và góc trung nét hết; chỉ góc cận mới mờ nền nhẹ.
2. **Nhiều nơi.** Mỗi tập 10–15 nơi, đổi nơi mỗi 5–10 s theo lời bình; lời bình nhắc tới nơi nào thì có góc quay ở nơi đó. Mỗi nơi chỉ dựng phần lọt vào khung (dựng phông theo góc máy), không dựng cả bản đồ. Lên danh sách nơi ngay lúc chia cảnh.
3. **Nơi của tập dựng kiểu game Roblox hiện đại**, mỗi tập một nơi (mục "Bối cảnh và câu mở"). Ví dụ ở thị trấn: nhà gạch nhiều tầng, nhà ván sơn màu, cửa hàng, đèn đường, vỉa hè, cây khối, hàng rào, sạp chợ mái sọc, văn phòng, lớp học. Khung nào cũng kín cửa sổ, bảng hiệu, đồ vật (luật 3 lớp ở mục trên). Đạo cụ lõi truyện (cầu, đò...) giữ nếu kịch bản cần.
4. **Luật hiện trên bối cảnh.** Mỗi luật hoặc con số trong truyện có ít nhất 1 vật mang chữ (bảng phấn, biển, màn hình, giấy dán): chữ tiếng Việt to, 2–5 chữ, đọc được trên điện thoại.
5. **Cận đạo cụ.** Mỗi đạo cụ quan trọng có ít nhất 1 góc cận chiếm từ nửa khung trở lên.
6. **Màu và vật liệu.** Mỗi tập một cặp màu đối nhau (ví dụ vàng/cam trên xanh lam). Vật liệu kiểu nhựa Roblox: màu đặc bão hòa, vân đơn giản (gạch, gỗ ván, đá lát), không vân ảnh thật quá chi tiết làm hình bẩn. Đêm: xanh lam đậm + đèn vàng, vùng tối dưới 30%.
7. **Không chép kênh mẫu:** không dựng lại nơi cụ thể trong video của họ, không đặt tên kênh của họ vào cảnh. Kiểu thị trấn Roblox là kiểu chung của thể loại.

Thông số Blender ở "Thiết lập cảnh chuẩn", "Ánh sáng công thức" và "Camera đạo diễn + timeline". Đo mọi khung mẫu bằng `python cong-cu/do_boi_canh.py <video hoặc ảnh>`. Chưa đạt tương phản thì bỏ sương/bloom và tăng nắng trước; chưa đạt chi tiết thì thêm đồ vào nền và bớt mờ nền trước.

## Bối cảnh và câu mở: mỗi tập một nơi (anh chốt 17/12/2026)

Anh bảo "bỏ khu tự trị đi" và "mỗi tập sẽ là 1 nơi khác nhau cho đa dạng" (17/12/2026). Khu tự trị chốt tối 16/12/2026 (câu mở, cổng barie, biển, cờ) đã bỏ hẳn.

- **Câu mở:** "Ở [nơi của tập] này," + luật có con số, ngay giây 0. Ví dụ: "Ở thị trấn này,", "Ở làng chài này,", "Ở trường này,", "Ở hòn đảo này,". Câu mở luôn theo mẫu này, chỉ đổi tên nơi.
- **Chọn nơi:** hợp với luật của tập (luật về nước thì làng chài, bến sông; luật về điểm số thì trường học...). Không dùng lại nơi của tập trước. Em đề xuất nơi ngay trong kịch bản, anh duyệt cùng kịch bản. Không dựng lại nơi cụ thể trong video kênh mẫu.
- **Nơi đã dùng** (thêm một dòng sau mỗi tập): tập "Cây cầu bốn mươi cân": thị trấn (bến cầu); tập 2 "Nhà cao người thấp": thị trấn (khu nhà ở). Thị trấn đã dùng 2 tập, nên tập mới chọn nơi khác.
- **Góc mở (0–4 s)** cho thấy rõ nơi đó: máy thấp lướt theo một người đang đi, phía sau là nơi đó, có vật đặc trưng của nơi (biển tên, cổng, cảnh nền). Mỗi luật vẫn có vật mang chữ như mục "Bối cảnh kiểu game Roblox".
- **Dùng lại cho nhanh:** thư viện tài nguyên chung (model nhà, cây, đèn, vật liệu) và Kay. Set, bố cục, màu nhấn, đạo cụ chủ đạo và nhân vật phụ là của riêng từng tập.
- **Kiểm trước khi gửi anh:** câu đầu kịch bản đúng mẫu "Ở [nơi] này,"; nơi chưa có trong danh sách đã dùng; khung mẫu góc mở thấy rõ nơi đó.

## Nhân vật blocky

- **Kiểu nhân vật (anh chốt 16/12/2026: "Đổi avatar Roblox"):** avatar Roblox hiện đại, thân khối Roblox chuẩn lộ rõ; mặt dán kiểu Roblox cổ điển, to, biểu cảm rõ; đồ thường ngày hiện đại kiểu game (áo thun, hoodie, áo khoác, quần jean, giày thể thao); tóc theo kiểu kho avatar Roblox. Giữ màu nhận diện từng người (Kay: da trắng hồng, hoodie tím violet từ 16/12/2026 chiều, túi chéo, tóc đen; tập Cây Cầu còn hoodie xanh rêu). Nhân vật mới mặc định da trắng kiểu châu Âu (anh nói "a muốn nhân vật giống châu âu da trắng"). Không mặc áo bà ba, áo dài khăn đóng, áo the khăn xếp, nón lá; không mặt mắt chấm má hồng kiểu đồng quê. Cấm tóc xanh và tóc cam/đỏ dựng (của kênh mẫu). Đạo cụ lõi truyện (cầu tre, đò, chõng...) giữ nếu kịch bản cần. `HoSoNhanVat.md` mục 3B đã có hồ sơ avatar (anh duyệt 16/12/2026).
- Cách dựng trong Blender (khung hộp bo cạnh, mặt decal PNG, tư thế, rig) ở mục "Nhân vật blocky + mặt decal". Đặt tên rõ: `NhanVat_Kay`, `AnhTrai`, `DanPho_01`...; nhân vật phụ sao chép từ bản gốc chuẩn, đổi màu áo/tóc theo hồ sơ.
- **Mỗi tập vẽ thêm nhân vật mới, đa dạng hơn** (anh chốt 17/12/2026: "mỗi chuyện vẽ thêm nhân vật mới đa dạng hơn"):
  - **Chỉ Kay giữ nguyên, mọi nhân vật khác đổi theo từng truyện** (anh chốt 17/12/2026: "nhân vật mỗi truyện thay đổi nhưng Kay thì ko vẫn phải giữ nguyên"). Người thân (bố, mẹ, anh chị, bạn thân) cũng vẽ mới mỗi truyện, vì mỗi tập là một nơi, một thế giới riêng. Không lấy lại ai của tập trước. Tập 2 còn dùng lại Mẹ, cô Ba và thị trưởng của tập 1; từ tập sau thì không.
  - **Kay giữ nguyên tuyệt đối:** tên Kay, 12 tuổi, ngoại hình đúng `HoSoNhanVat.md` mục 3B.1, bộ mặt dán, tỉ lệ người và giọng kể của kênh. Ngoại hình gồm da trắng hồng, tóc đen bồng mái lệch phải, hoodie tím violet, jean than chì, giày trắng sọc tím, túi chéo kaki.
    - Không đổi tóc, tuổi, mặt hay túi chéo của Kay theo truyện. Bộ đồ đổi kiểu theo tập (anh chốt 17/12/2026 23:41: "trang phục thay đổi theo từng tập") nhưng giữ tím violet làm màu chính để khán giả nhận ra Kay.
    - Chỉ những thứ sau được đổi theo truyện: điểm yếu dính với luật, tư thế, biểu cảm, đồ cầm tay.
    - Dựng Kay bằng đúng hàm của tập đã duyệt gần nhất, không chỉnh lại màu. Tập 2: hàm `kay()` trong `tap-2/blender/nhan_vat_tap2.py` (nếu có trên máy), gọi `build_kay` với da `DA_KAY_TRANG` và hoodie tím.
    - Trước khi gửi anh duyệt hình, đặt ảnh Kay tập này cạnh ảnh Kay tập trước. Lệch màu áo, tóc hay da là sửa trước khi gửi.
  - Mỗi tập **ít nhất 3 nhân vật mới** có tên hoặc vai rõ, hợp với nơi của tập (làng chài thì ngư dân, trường thì thầy cô, chợ thì người bán hàng).
  - Nhân vật mới khác nhau rõ, cả với nhau lẫn với người của các tập trước: mỗi cặp khác nhau **ít nhất 3 trong 6 điểm**: tuổi (trẻ con, thanh niên, trung niên, già), dáng (cao, thấp, to, gầy), kiểu tóc, màu tóc, kiểu và màu áo, phụ kiện (mũ, kính, tạp dề, đồng phục, túi).
  - Dân nền: không để 2 người đứng gần nhau trùng cả kiểu tóc lẫn màu áo.
  - Trang phục mỗi người đổi theo từng tập, giày dép đẹp và hợp bộ đồ, dựng đúng luật mục "Khối nhân vật kiểu Roblox" (không cổ, đồ dính sát khối, tay chân phẳng một khối).
  - Vẫn giữ luật chung: avatar Roblox hiện đại, mặc định da trắng kiểu châu Âu, không mặc trùng màu tím của Kay, không tóc xanh, không tóc cam/đỏ dựng, không đồ truyền thống.
  - Trước khi dựng: thêm hồ sơ từng nhân vật mới vào `HoSoNhanVat.md`. Khi gửi anh duyệt hình, gửi kèm **một ảnh cả dàn nhân vật mới đứng cạnh Kay**.
- Nhân vật chính phải có rig/keyframe chuyển động rõ ràng (đi bộ, vung tay chân, tương tác) — anh đã chê chuyển động nhẹ "ko thấy di chuyển". Tư thế tĩnh ẩn/hiện chỉ dùng cho nhân vật nền xa.

## Nhịp cắt và khung dọc

- **Một cảnh = một câu lời bình** (phụ đề, nhân vật hiện, mặt đổi); mỗi scene chia **2–3 shot (góc máy)**, mỗi shot 1–2 giây (trung vị 1,5 giây).
- **Nhịp cắt đo thật từ đối thủ (đo lại 16/12/2026 trên 6 video):** **30–42 lần cắt mỗi phút** (gộp 38), góc máy trung vị **1,5 giây**. Tập 2:10–2:40 cần khoảng **80–100 shot**. Không giữ một góc quá 3 giây trừ shot kết. (Số "20–30 lần/phút, khoảng 2 giây" ghi sáng 16/12 là đếm thiếu.)
- Xen góc trong một câu: toàn cảnh → trung cảnh → cận mặt/cận đạo cụ, hoặc góc thấp nhìn lên sinh vật. Máy **luôn chạy và chạy nhanh** theo mục "Chuyển động camera và nhân vật": mỗi shot 2 động tác máy cùng lúc, chạy đủ tốc từ khung đầu (keyframe Linear, không ease-in), không đổi chiều giữa shot. Phần lớn **cắt cứng**, khoảng 1/5 điểm cắt dùng lia/zoom nhòe.
- Khung dọc 9:16: đặt nhân vật lớn trong khung, **chừa dải 60–76% chiều cao cho phụ đề** (mặt nhân vật và đạo cụ chính không nằm trong dải này); tránh đặt chi tiết quan trọng sát hai mép trái/phải vì sẽ bị cắt khi xem dọc.
- Đồng bộ: tổng thời lượng các shot = độ dài file lời bình; thời lượng mỗi câu lấy theo giọng thật (đo trên file giọng), không ước theo số chữ khi đã có giọng. Shot hook đầu tiên ≤ 1,5 giây, hiện hình + chữ ngay khung đầu.
- Tính mốc từng shot theo thời gian tuyệt đối từ đầu video (không cộng dồn từng shot) để 100 shot không bị trôi dần lệch giọng.

## Phụ đề đốt sẵn (burned-in)

**Bài học tập Cây Cầu (16/12/2026).** Script ghép bên Blender từng đốt nguyên câu 2–3 dòng bằng `drawtext`, không tô đỏ, tâm ở 63,5%. Kết quả là chữ đè lên mắt ở các góc cận và trông khác hẳn kênh mẫu. **Luôn ra phụ đề cụm 1–3 chữ**, dùng `cong-cu/phu_de_cum.py`:

```
python cong-cu/phu_de_cum.py tao moc_chu.json --ra phu_de.ass --do "nói dối"     # chia cụm + tô đỏ + tự chấm
python cong-cu/phu_de_cum.py dot video_chua_chu.mp4 phu_de.ass --ra ban_cuoi.mp4 --am loi_binh.wav
python cong-cu/phu_de_cum.py kiem phu_de.ass                                      # chấm lại file bất kỳ
```

- Mốc chữ nhận 3 dạng: `moc_chu` (`{"chu": [{"t", "w"}]}`), cụm đã chia sẵn có `<font color>`, hoặc Whisper `word_timestamps`.
- Tự tô đỏ chữ số, cụm số đếm và cụm số + đơn vị ("bốn mươi cân", "bảy tháng", "mười hai tuổi"). Không tô tên kiểu "ông Sáu", "cô Ba". Từ mấu chốt của luật thì thêm bằng `--do`.
- Một nhóm đỏ không bị cắt đôi: ra "chịu được" | "bốn mươi cân", không ra "chịu được bốn" | "mươi cân".
- Chữ Arial đậm cỡ 92 ở khung 1080×1920, viền đen 7, tâm 68%.
- Ghép: render hình **không chữ**, ghép xong mới đốt `.ass` một lần cho cả video. Không vẽ chữ theo từng góc máy.
- Kiểm thử trên tập Cây Cầu: bản đốt nguyên câu chấm ra 0/41 cụm đạt, cụm dài nhất 28 chữ, không tô đỏ. Bản chia lại ra 263 cụm, cụm dài nhất 3 chữ, tâm 68%, 44 cụm đỏ: ĐẠT.

- Chữ thường, trắng đậm viền đen, căn giữa, nền trong suốt; **con số và từ mấu chốt tô đỏ**; tâm ở 68% chiều cao (đối thủ 65–72%).
- Chia lời bình thành cụm **1–3 chữ**, hết câu hoặc hết vế thì sang cụm mới. Hiện theo **mốc từng chữ** lấy từ file giọng, lệch so với giọng ≤0,1 giây. Chữ hook hiện ngay từ khung hình đầu.

## Âm thanh: nhạc, tiếng động, nhịp lặng (bài học tập 2, 17/12/2026)

Tập 2 "Nhà cao người thấp" anh bắt 2 lỗi tiếng sau khi đã duyệt hình:
- **"Câu nói ý"**: anh hỏi đoạn đầu nói gì vì không nghe rõ lời câu mở. Tiếng píu, vút, bụp ở câu mở to gần bằng giọng, chỉ nhỏ hơn 1–4 dB.
- **"Check lại nhạc nền của kênh mẫu đi sao a thấy nhạc to hơn của a mà"**: nhạc mình nằm dưới giọng 18 dB, của kênh mẫu khoảng 12 dB.

Luật:
1. **Nhạc dưới giọng khoảng 12 dB, bằng kênh mẫu.** Đo bằng `python cong-cu/do_tieng.py nhac <video>`: RMS từng 50 ms, lấy phân vị 10% trừ phân vị 90%. Lời đọc liền thì phân vị 10% rơi vào khe giữa các chữ, chính là mức nhạc nền, nên đo thẳng trên bản trộn cuối, không cần tách nhạc.
   - kênh mẫu (2 video): -14,8 và -14,4. Tập 2 bản đầu: -18,6. Đã nâng nhạc 6 dB: -14,8.
   - Đạt khi -16,0 … -13,5.
   - `cong-cu/ghep_nhac_numbers.py` đã sửa: nhạc ở -26 LUFS dưới giọng -14 LUFS (bản cũ để -32, ra 18 dB).
2. **Tiếng động nhường giọng.** Chỗ có lời, tiếng động phải nhỏ hơn giọng ít nhất 8 dB, đo theo từng 0,1 s.
   - Làm: `do_tieng.py nhuong giong.wav tieng_dong.wav ra.wav` tự hạ tiếng động xuống dưới giọng 13 dB. Riêng 1–2 tiếng cao trào (nổ, đoàng) thì cho sát giọng: `--ngoai-le 66.15-67.6:1`.
   - Soát: `do_tieng.py soat giong.wav tieng_dong.wav`, đạt khi ≤3% số khung có lời, và phần còn lại phải là tiếng cao trào. Tập 2 trước khi sửa: 10%. Sau khi sửa: 2,2%, câu mở giọng to hơn tiếng động 10–11 dB.
3. **Nhạc ở cú lật, kênh mẫu làm thế này** (đo video 183 s, 17/12/2026):
   - Nhạc không tắt hẳn giữa truyện.
   - Vài chỗ nhạc tụt 6–8 dB trong 0,5–0,8 s ở cuối câu.
   - **Đoạn kết nhạc chỉ to hơn đoạn giữa khoảng 2 dB.** Đo 7 Short của kênh mẫu trên YouTube (17/12/2026): -0,1 đến +3,3 dB, trung vị 1,9. Tập 1 và tập 2 dâng +5,5 dB vì khúc nhạc đoạn kết vốn đầy hơn, lại cộng thêm 3 dB. `ghep_nhac_numbers.py` giờ tự tính gain cho cả đoạn kết chỉ to hơn khoảng 2 dB.
   - **Kết gọn như kênh mẫu:** nhạc tắt khoảng 0,3 s sau chữ cuối (Kênh mẫu 0,2–0,5 s), video hết khoảng 0,7 s sau chữ cuối (Kênh mẫu 0,4–0,9 s). Tập 1 và tập 2 còn nhạc 0,5–0,7 s và hết video sau 1 s, nên hơi lê thê.
   - Câu cũ "nhạc dừng 1,8 s sau chữ cuối rồi im tới hết video" là sai: em rút từ bản TikTok của kênh mẫu (file `.m4a` anh tải). Bản đó còn im thêm 3 s ở cuối, còn bản YouTube thì không. Lấy bản YouTube làm chuẩn.
   - Đo bằng `do_tieng.py nhac <video>`: lệnh in thêm dòng "đoạn kết" với 3 số trên. Ghép thử lại tập 2 theo cách mới ra 0,2 s, 0,7 s, +2,4 dB: ĐẠT.
   - **Âm sắc nhạc (sáng hay tối) chưa đo chắc được**, vì giọng đọc lẫn vào khe giữa các chữ. Hai cách đo cho hai kết quả ngược nhau, nên chưa đổi bộ lọc của kiểu `toi`. Muốn so cho chắc thì phải tách nhạc khỏi giọng.
   - **Không tắt nhạc gần hẳn ở cú lật, kể cả khi "sự im" là chi tiết truyện.** Chỉ hạ nhạc khoảng 7 dB trong khoảng 0,5 s rồi trả lại như kênh mẫu. Anh chốt 17/12/2026: "Hạ nhẹ như kênh mẫu".
     - Tập 2 ở câu "Mẹ xuống sau cùng. Không tiếng bụp." hạ nhạc -24 dB gần 1,5 s, nên bị sai. Bản này đã đăng nên giữ nguyên, không xuất lại.
     - `do_tieng.py nhac` tự bắt lỗi này: đoạn nào nhạc tụt sâu hơn -12 dB từ 0,5 s trở lên là CHƯA ĐẠT. Kênh mẫu sâu nhất -8,9 dB, tập 1 -10,2 dB, tập 2 -23,9 dB.
4. **Độ to cả bài** -14 LUFS ±0,5, đỉnh ≤ -1 dBFS (Kênh mẫu -14,0 LUFS, LRA 1,9).
5. **Muốn hạ riêng nhạc ở một đoạn:** giữ file nền nhạc đã tính gain (`*_nen-nhac.wav`), nhân với đường bao rồi trộn lại đúng lệnh cũ (loudnorm giọng + amix + alimiter 0,89). Bản trộn lại khớp bản cũ tuyệt đối. Đừng trừ mẫu trực tiếp để tách nhạc: bộ giới hạn làm cả bản trộn trễ khoảng 5 ms.

## Quy trình làm một tập

**Bộ máy có sẵn (17/12/2026: anh muốn "chỉ cần tải trên git về là làm đc video"):** `mau-tap-2/` là toàn bộ code tập 2 (thị trấn, nơi quay, nhân vật, mặt, hành động, máy quay, giọng, tiếng động, phụ đề, ghép), chạy lại được từ bản tải về. Tập mới: `python cong-cu/tao_tap_moi.py <thư mục tập> --so N`. Lệnh từng bước: `HUONG-DAN-LAM-TAP.md`. Cách dựng nơi quay, nhân vật, mặt, hành động, góc máy trong code: `HUONG-DAN-BO-MAY.md`. Dùng bộ máy này, đừng viết lại từ đầu.

1. **Kịch bản** theo khung 8 bước ở mục "Chuẩn đo được"; tự soát logic 3 câu; **chấm bằng Fable 5.2** (logic, sức hấp dẫn, so với kênh mẫu) tới khi đạt; dừng cho anh duyệt chữ kèm bảng chấm. Chưa có giọng thì ước **5 chữ/giây** (số giây = số chữ ÷ 5).
2. **Giọng**: tạo giọng, bóp khoảng lặng, đo bằng `cong-cu/do_giong.py` cho tới khi đạt; lấy mốc từng chữ và từng câu từ file giọng.
3. **Chia cảnh** theo mốc giọng: mỗi câu 2–3 góc máy 1–2 giây, **30–42 lần cắt mỗi phút** (tập 2:10–2:40 khoảng 80–100 góc). Mỗi góc ghi rõ 2 động tác máy và thứ gì đang chuyển động trong khung (mục "Chuyển động camera và nhân vật"). Lên danh sách 10–15 nơi theo lời bình, vật mang chữ cho từng luật và góc cận cho từng đạo cụ chính (mục "Bối cảnh kiểu game Roblox"). Mỗi góc ghi **ai to nhất trong khung**; góc không người chỉ khi là cận biển, cận đạo cụ hoặc cố ý (mục "Người trong khung kiểu kênh mẫu"). Bảng chia cảnh có thêm cột mặt, dấu, hành động, tư thế, cỡ; chấm bằng `cong-cu/soat_chia_canh.py` (mục "Mặt cực, vai phụ và hành động kiểu kênh mẫu").
4. **Dựng set + ánh sáng** (ban ngày là mặc định, kiểu game Roblox); đo khung mẫu bằng `cong-cu/do_anh_mau.py` (sáng, màu) và `cong-cu/do_boi_canh.py` (tương phản ≥0,20, chi tiết ≥0,21); render ảnh dàn nhân vật mới đứng cạnh Kay (mục "Nhân vật blocky"); dừng cho anh duyệt hình.
5. **Dựng nhân vật + chuyển động** từng cảnh. Đặt chỗ đứng theo luật khoảng cách ở mục "Chống xuyên và che". **Trước khi render 1080**, soi toàn bộ góc bằng `cong-cu/soi_xuyen.py`, `cong-cu/soi_cham_san.py` (lơ lửng, chìm; mục "Chạm sàn"), `cong-cu/soi_dau_than.py` (đầu rời thân, khe cổ), `cong-cu/soi_doi_mat.py` (thay mặt một nhát, xoay đầu đổi mặt, mặt sượng), `cong-cu/soi_khoi.py` (tay, chân bẻ khúc, màu loang), `cong-cu/soi_giat.py` (người giật, vọt lên rồi rơi như lag, đo từng khung), `cong-cu/soi_cam_do.py` (đồ lời kể nhắc phải có, đồ cầm phải trong tay, không giơ tay cầm không khí) và `cong-cu/soi_khung_mat.py` (khung 15/50/85% mỗi góc, kể cả người phụ và đạo cụ), rồi **xem ảnh mẫu từng góc bằng mắt, nhìn riêng chân người và đáy vật**, đo người trong khung bằng `cong-cu/do_nguoi_khung.py` (cần 4/4 ĐẠT). Chưa 0 lỗi, hoặc chưa ghi rõ lỗi nào được chấp nhận, thì chưa render. **Công cụ phải chạy thật trên cả tập, không soát bằng mắt thay**: lưu nhật ký `--soi` cả tập (vd `render/quay/soi.log`) rồi chạy `soat_cuoi.py log <nhật ký> --so-goc <tổng>`, ghi "sạch X/Y" vào mục `SO_LOG` (bài học 18/12/2026: bản Studio tập 5 chỉ soát 3 khung mỗi góc bằng mắt, lọt người lơ lửng giây 64, bụi xuyên người, màu loang). Dựng bằng công cụ khác Blender (Roblox Studio) thì vẫn phải dựng lại cảnh trong Blender bằng bộ máy để soi, hoặc viết công cụ đo tương đương cho công cụ đó; chưa có nhật ký thì chưa gửi anh. Chạy **soát cuối** (mục "Soát cuối trước khi gửi anh") trên bản 360p cả tập, `soat_cuoi.py kiem` ra ĐẠT rồi mới dừng cho anh duyệt.
6. **Render** (Blender) + phụ đề theo mốc từng chữ; render thử, sửa lỗi; chấm chuyển động và nhịp cắt bằng `cong-cu/do_chuyen_dong.py` (cần **8/8** ĐẠT, anh chốt 17/12/2026); chấm độ tối cả tập bằng `cong-cu/do_anh_mau.py --dem video.mp4 --theo-giay`; chấm phụ đề bằng `cong-cu/phu_de_cum.py kiem`.
7. **Ghép và xuất**: lời bình + nhạc + tiếng động trong CapCut, 1080×1920. Nhạc dưới giọng khoảng 12 dB, tiếng động nhường giọng (mục "Âm thanh"); đo bằng `cong-cu/do_tieng.py nhac` và `soat`. Bão hòa trung vị cả tập >0,47 thì hạ bằng `eq=saturation` lúc ghép (mục "Người trong khung kiểu kênh mẫu"). **Xuất đúng fps lúc render**: Blender render 24fps thì xuất 24fps. Render 24 mà xuất 30 thì hình bị giật nhịp.
8. **Soát cuối bản ghép** (mục "Soát cuối trước khi gửi anh") trên bản 1080 đã ghép: `soat_cuoi.py kiem` ra ĐẠT mới gửi anh xem.
9. **Đóng gói và đăng** theo bảng ở mục "Chuẩn đo được".

Tập hiện tại của anh (16/12/2026): **"Cây cầu bốn mươi cân"** bản 2.1, chờ anh duyệt (thư mục `tap-cau-40-can/`). Tập cũ "Cánh Đồng Bù Nhìn Sương" (1.039 chữ, 4:43) để lại làm tư liệu, không phải chuẩn độ dài. Chia cảnh theo đúng độ dài file giọng thật, đừng theo con số ước tính trong kịch bản.

## Soát cuối trước khi gửi anh (anh chốt 17/12/2026)

Anh hỏi "skill này có soát đc hết lỗi ko a muốn bản e gửi a ko đc có lỗi", rồi duyệt "thêm đi". Công cụ đo chỉ bắt được lỗi đã có công cụ; tập 5 qua hết công cụ mà anh vẫn bắt lơ lửng, chân lún, khe cổ, đứng trên mặt nước, và gửi khi chuyển động mới 6/8. Từ nay:

**1. Bước soát cuối là bắt buộc trước MỌI lần gửi anh xem (ảnh mẫu, bản 360p, bản 720p) và trước khi render 1080.** Không có bảng soát ĐẠT thì không gửi, không render. Dùng `cong-cu/soat_cuoi.py`:
- `python cong-cu/soat_cuoi.py anh <video hoặc thư mục khung> --lich render/quay/lich.json --ra soat/`: ảnh soát cỡ điện thoại, mỗi góc 3 khung (15/50/85%), 6 góc mỗi trang.
- `python cong-cu/soat_cuoi.py bang --lich render/quay/lich.json --ra soat/bang-soat.md`: bảng mỗi góc một dòng, mỗi lỗi anh từng bắt một cột, cộng phần "Cả video" gồm mọi công cụ đo.
- Xem **từng trang ảnh** và điền từng ô: `ok`, `x <lỗi>`, hoặc `cn <lý do>` (chỉ cho cố ý: đang nhảy, nắm tay). Chạy hết công cụ đo trong `cong-cu/`, ghi số vào phần "Cả video".
- `python cong-cu/soat_cuoi.py kiem soat/bang-soat.md`: phải ra `ĐẠT` (0 ô trống, 0 ô `x`, đủ mục cả video). Gửi anh kèm ảnh soát và dòng tóm tắt của lệnh này.
- Sửa góc nào thì soát lại góc đó và các góc dùng chung lớp dựng, rồi chạy `kiem` lại.

**2. Danh sách lỗi anh từng bắt** (các cột của bảng, nhìn trên từng góc):

| Mã | Nhìn gì | Anh bắt ở |
|---|---|---|
| SAN | Người hoặc vật lơ lửng, chân lún như cụt chân, ngồi nổi trên ghế, nằm nổi trên giường, đứng trên mặt nước, hai người ngập nước không đều | Tập 5, Mẹ tập Cây Cầu |
| XUYEN | Người xuyên người, tay xuyên cửa, tường, cột, đạo cụ; đồ cầm lún vào ngực; nằm xuyên võng, chân xuyên bụi cây, phao; cây xuyên cây | Cây Cầu, tập 5 (18/12) |
| CHE | Người đang nói hoặc làm việc chính bị che; tay che mặt | Cây Cầu, tập 4 |
| MAT | Mặt quá nhỏ hoặc bị che, mặt phẳng không đọc được cảm xúc, mặt không hợp lời | Tập 4 (17/12) |
| DOIMAT | Mặt thay một nhát như bóc mặt này dán mặt kia; xoay đầu để đổi mặt; mắt, lông mày nhảy khi nói; mặt sượng đứng im, lời có cảm xúc mà mặt không đổi. Đo kèm `soi_doi_mat.py` | Tập 5 (17/12, 18/12) |
| GIAT | Người giật như lag: vọt lên rồi rơi, nhún giật khi đi, nhảy cóc giữa hai khung. Xem chạy cả góc, không chỉ ảnh mẫu; đo kèm `soi_giat.py` | Tập 5 giây 15–17 (18/12) |
| KHOI | Lộ cổ hoặc khe đầu–thân; váy, áo, giày thò ra ngoài khối; tóc bay ra như tóc giả; đứng im mà lắc lư; tay bẻ khuỷu, chân gập gối khi đi, ngồi; màu loang giữa áo, quần, giày (vệt tối chỗ giáp khối); tay quá 2 màu (tay áo, da) hoặc có vệt, vân; chân quá quần + giày (váy: váy + da + giày). váy bị chia đôi thành hai ống. Đo kèm `soi_khoi.py` | Tập 5 (17/12) |
| KHUNG | Đầu tràn mép, mép cắt mắt hoặc miệng, phụ đề đè mặt | Cây Cầu |
| THAN | Đầu rời thân, khe cổ lộ khi nghiêng, ngửa hoặc cúi, thân tách khỏi chân, mất tay chân. Đo kèm `soi_dau_than.py` | Tập 5 (lọt cả bảng soát 17/12) |
| TUTHE | Tư thế cứng hoặc kỳ cục, đứng thẳng tay buông, chuyển động lố (nhảy, xoay vòng, vẫy), đồ của tư thế ngồi đi theo người đang đi | Bù nhìn, Cây Cầu, tập 4 |
| MAY | Máy quay chui vào đá, tường, đồ, khói; vật sát ống kính nhòe thành cục | Tập 4, tập 5 |
| CHU | Chữ hoặc biển bị vật đâm xuyên, bị che, sai chữ, không đọc được cỡ điện thoại; đồ của Kay không ghi tên Kay | Tập 2, 17/12 |
| KHOP | Lời đang nói tới gì thì khung phải thấy cái đó (người, đạo cụ, con số, biển); không thiếu đạo cụ; lời nói cầm, giơ, mượn đồ thì đồ nằm trong tay; giơ tay mà tay không là cầm không khí. Đo kèm `soi_cam_do.py` | 17/12, tập 5 (18/12) |
| LIENTUC | Đạo cụ, áo, tóc, mũ, chỗ đứng đổi vô lý giữa hai góc; người hoặc vật tự biến mất, tự hiện | Hồ sơ nhân vật |
| SANG | Góc tối, bệt màu, nhân vật chìm vào nền, da đỏ gay | Cây Cầu, ảnh kênh |

Phần cả video (cũng trong bảng): đủ số đo đạt ở bảng tiêu chí (chuyển động **8/8**, chưa đạt thì **không gửi**; `kiem` đọc điểm ghi sau "— kết quả:" ở SO_NGUOI, SO_CHIACANH, SO_CHUYENDONG, thiếu điểm như "7/8" hay không ghi số là CHƯA ĐẠT), nghe hết bằng tai nghe (câu mở rõ chữ, nhạc không tắt, tiếng động không át lời), checklist nhân vật cuối `HoSoNhanVat.md`, đúng fps và cỡ.

**3. Lỗi lọt thì phải thêm cách bắt.** Anh bắt được lỗi nào mà bước soát cuối để lọt:
- Trong cùng lượt sửa, thêm **công cụ đo** cho lỗi đó vào `cong-cu/` nếu đo được bằng số (như `soi_cham_san.py` sau tập 5), hoặc ít nhất thêm **cột hay mục mới** vào `LOI_GOC`/`LOI_VIDEO` trong `soat_cuoi.py` và vào bảng trên, ghi ngày, tập, lời anh.
- Ghi lời anh vào mục "Ví dụ KHÔNG ĐẠT" của `GU-CUA-ANH.md`.
- Soát lại **cả tập** theo cột mới, không chỉ khung anh gửi. Báo anh: lỗi gì, vì sao lọt, đã thêm cách bắt nào.
- Đẩy sửa skill lên main như mọi lần.

## Chuẩn đo được — kiểm trước khi gửi anh (16/12/2026)

Đo trên 103 video của đối thủ (lời 15 video, hình 4 video, âm thanh 2 video, 300 bình luận). Báo cáo đầy đủ: `phan-tich-kenh-mau/BAO-CAO.md` (nếu có trong thư mục làm việc). Mọi sản phẩm gửi anh phải kèm số đo của bảng này; chỗ nào chưa đạt thì nói rõ.

### Khung kịch bản 8 bước

| Bước | Mốc (% độ dài) | Nội dung |
|---|---|---|
| 1 | 0–4 s | **"Ở [nơi của tập] này,"** (ví dụ "Ở thị trấn này,", "Ở làng chài này,") + luật có con số. Mỗi tập một nơi khác; khung đầu thấy rõ nơi đó (mục "Bối cảnh và câu mở"). Không chèn câu sốc lấy từ cuối truyện lên đầu. |
| 2 | ≤12 s | 1–2 **luật phụ**: điều kiện thoát, mức phạt, ngoại lệ hoặc hạn chót. Nên dùng luật phụ này để gỡ nút về sau. |
| 3 | đến 15–25% | Tràng **hệ quả hài** lên đời sống, mỗi câu một hệ quả, có con số. |
| 4 | khoảng 15–20% | "Tôi là Kay, [tuổi]…" + **một điểm yếu dính với luật**; người thân và 1–3 nhân vật phụ có tên. Bước 3 và 4 được phép chồng nhau. |
| 5 | 20–45% | Manh mối gài lướt qua như một câu hài. Không nói hộ người xem. |
| 6 | khoảng 45% | **Khủng hoảng**, thường công khai có đông người chứng kiến; nên có hạn chót bằng giờ, phút hoặc giây. |
| 7 | 55–65% | Kay tự nhận ra luật ẩn hoặc luật phụ; **điểm yếu thành lời giải**. Không dùng phép màu mới. |
| 8 | 83–97% | Kết ấm: luật vẫn còn, chỉ đổi một chút. **Vòng lại chi tiết đầu truyện**; câu cuối 5–12 chữ, dễ trích. |

- **Định lượng**: 650–800 chữ cho video 2:10–2:40 (số giây = số chữ ÷ 5); 40–60 câu; khoảng 20–40 con số; có lời thoại chen giữa.
- **Độ dài không phải lỗi (anh nhắc 16/12/2026: "a thấy kênh mẫu có video 3p mà").** kênh mẫu dài 132–180 s, trung vị 164 s; dùng 667–868 chữ; độ dài và view gần như không liên quan (tương quan −0,05). Video 2:10–3:00 đều được. Đừng chê tập Cây Cầu 141 s là dài: em đã chê sai một lần rồi.
- **Tự soát logic** (26/300 bình luận của đối thủ là bắt lỗi logic): luật bắt đầu từ đâu? người lớn lách luật bằng cách nào? vì sao trước giờ chưa ai nghĩ ra lời giải?
- **Cốt truyện phải khó đoán** (anh dặn 17/12/2026: "a muốn cốt truyện phải khó đoán"). Khó đoán nhưng phải công bằng: xem lại thì thấy manh mối đã có sẵn từ trước. Cách làm:
  - **Trước khi viết:** liệt kê 5 cách gỡ nút và 5 cái kết mà người xem nghĩ ra ngay sau khi nghe luật và luật phụ. Không dùng cái nào trong 10 cái đó.
  - **Lời giải dùng luật phụ theo nghĩa thứ hai**, không theo cách hiểu thẳng. Ví dụ: đọc đúng từng chữ của luật, đảo vai ai làm ai chịu, hoặc lật ngược điều kiện.
  - **Gài một hướng giải mồi** ở khoảng 30–45%: Kay hoặc người khác thử cách hiển nhiên nhất rồi thất bại trước mặt mọi người. Người xem tưởng đã đoán ra, rồi bị lật.
  - **Manh mối thật kể lướt như một câu hài** trong tràng hệ quả (bước 3 và 5). Không đặt manh mối ngay trước lúc gỡ nút.
  - **Câu kết hoặc câu kế cuối có một cú lật nhỏ:** chi tiết đầu truyện quay lại với nghĩa khác. Vẫn kết ấm.
  - **Giữ nguyên khung 8 bước:** gỡ nút vẫn ở 55–65%, không dùng may mắn hay phép màu mới. Muốn khó đoán thì giấu lời giải kỹ hơn, không dời chỗ gỡ nút.
- **Chấm truyện bằng Fable 5.2 (bắt buộc trước khi gửi anh duyệt kịch bản).** Chạy một agent riêng dùng model Fable 5.2 (trong Claude Code: Agent với model `fable`; gọi API: `claude-fable-5-2`). Đưa cho agent: kịch bản 3 cột, khung 8 bước và bảng tiêu chí ở mục này, lời kể 2–3 video nhiều view nhất của kênh mẫu (`phan-tich-kenh-mau/` nếu có trên máy). Không đưa nhận xét của mình, để agent chấm độc lập. Agent trả về:
  1. **Logic:** trả lời 3 câu tự soát ở trên; liệt kê lỗ hổng luật, con số mâu thuẫn, nhân vật hành xử vô lý, lời giải dùng phép màu mới.
  2. **Sức hấp dẫn**, chấm 1–10 từng mục: câu mở + luật 4 giây đầu, độ "thối não" của luật, tràng hệ quả hài, nhân vật Kay và điểm yếu, khủng hoảng ~45%, gỡ nút bằng điểm yếu, độ khó đoán, câu kết dễ trích.
  3. **So với kênh mẫu:** đặt cạnh các video kênh mẫu đã đưa, chỉ ra mục nào yếu hơn và sửa cụ thể thế nào; kiểm luật, tiêu đề, nhân vật không trùng với kênh mẫu.
  - **Đạt** khi không còn lỗi logic nặng, mọi mục hấp dẫn ≥7/10 và qua phép thử đoán mù dưới đây. Chưa đạt thì sửa rồi chấm lại, tối đa 3 vòng; gửi anh kịch bản kèm bảng chấm cuối cùng (cả chỗ còn yếu).
- **Thử đoán mù (bắt buộc, chạy riêng với lần chấm trên).** Dùng một agent Fable 5.2 mới, chưa đọc kịch bản:
  1. Đưa kịch bản cắt ngay trước câu gỡ nút (khoảng 50%). Bảo nó đoán 3 cách Kay gỡ nút.
  2. Đưa thêm tới khoảng 80%. Bảo nó đoán 3 câu kết.
  3. Đưa bản đầy đủ. Bảo nó chỉ ra những manh mối trước 45% dẫn tới lời giải.
  - **Đạt** khi không lần đoán nào trúng lời giải hay câu kết, và nó chỉ ra được ít nhất 2 manh mối. Trúng nghĩa là cùng cơ chế, dù khác chữ. Mình tự so cơ chế, đừng để agent tự chấm mình.
  - **Bị đoán trúng:** đổi lời giải hoặc giấu manh mối kỹ hơn, rồi thử lại với một agent mới, vì agent cũ đã biết truyện.
  - **Không chỉ ra được 2 manh mối:** lời giải đang ăn gian. Gài thêm manh mối ở bước 3 hoặc bước 5.
  - Gửi anh kèm 6 câu đoán của agent, để anh thấy truyện đã khó đoán tới đâu.
- **Giọng kết**: mặc định ấm, có hài nhẹ; thỉnh thoảng buồn ngọt; tránh u tối.

### Bảng tiêu chí đạt

| Khâu | Đạt khi | Đo bằng |
|---|---|---|
| Ý tưởng | Câu mở + luật ≤25 chữ, có 1 con số, có 1 luật phụ để gỡ nút; không trùng tiêu đề hay luật của đối thủ. | danh sách tiêu đề đối thủ |
| Khó đoán | Agent chưa đọc truyện đoán 3 lần không trúng cách gỡ nút (đọc tới ~50%) và đoán 3 lần không trúng câu kết (đọc tới ~80%); đọc hết thì chỉ ra được ≥2 manh mối gài trước 45%. Không dùng 5 cách gỡ nút và 5 cái kết hiển nhiên nhất đã liệt kê trước khi viết. | agent Fable 5.2 mới (mục "Thử đoán mù") |
| Giọng | Lúc đang nói 5,4–5,9 chữ/giây; tính trên cả bài 4,9–5,1 chữ/giây; tỉ lệ có tiếng ≥0,85; khoảng lặng p90 ≤0,25 s; không lần nào ≥0,4 s, trừ tối đa 2 chỗ lặng kịch tính 0,8–1,5 s; chữ đầu bắt đầu ≤0,1 s. **Cách làm**: chỉnh tốc độ TTS cho đúng chữ/giây lúc nói (giọng Nam Minh khoảng +10–15%; giọng khác thì đo lại), rồi bóp mọi khoảng lặng >0,2 s về 0,12–0,18 s. Tăng tốc thêm không thay được việc bóp lặng. | `cong-cu/do_giong.py <file> --chu <số chữ>` |
| Hình | Cảnh ngày: độ sáng TB 0,43–0,55. Cảnh đêm: ≥0,2, có điểm sáng ấm chiếu rõ nhân vật. Bão hòa 0,42–0,50, trung vị cả tập 0,44–0,47. Cảnh tối chỉ ở đoạn truyện bắt buộc. Cả tập: giây tối (<0,35) ≤30% thời lượng, đoạn tối liền ≤20 s, không giây nào <0,20. | `cong-cu/do_anh_mau.py <ảnh hoặc video>`; cả tập: `do_anh_mau.py --dem video.mp4 --theo-giay` |
| Bối cảnh | Tương phản ≥0,20; chi tiết ≥0,21; 10–15 nơi mỗi tập; mỗi luật có 1 vật mang chữ; mỗi đạo cụ chính có 1 góc cận; cảnh ngoài trời ban ngày thấy trời xanh mây trắng, không sương. | `cong-cu/do_boi_canh.py <ảnh hoặc video>`; số nơi đếm trên bảng chia cảnh |
| Cắt và chuyển động | 30–42 lần cắt mỗi phút; góc trung vị 1,4–1,8 s; không góc nào quá 3 s trừ góc kết. Máy chạy ≥90% thời gian; đẩy/phóng trung vị ≥7%/s (Kênh mẫu 10); cảnh trôi trung vị ≥4% bề ngang/s (Kênh mẫu 6,5); ≥60% thời gian có 2 kiểu máy cùng lúc; vùng tự chuyển động trung vị ≥3% khung (Kênh mẫu 4,4) và ≥5% khung trong ≥30% thời gian. Cần **8/8** mục (anh chốt 17/12/2026: "cập nhật skill là 8/8 đi"). | `cong-cu/do_chuyen_dong.py <video>` |
| Ảnh kênh (ảnh đại diện, ảnh bìa kênh) | Độ sáng 0,55–0,62; bão hòa 0,45–0,52; độ nét ≥33 ở cỡ xuất; không xóa phông, không sương; da trắng hồng, Kay áo tím violet. | `cong-cu/do_net_anh.py <ảnh>` (mục "Ảnh kênh") |
| Va chạm và che | Không ai xuyên người khác, tường, cửa, cột hay đạo cụ. Người đang làm việc chính (đang cân, đang nói) không bị ai đứng che. Chạm do cầm nắm (thúng, bao, sổ, hai bàn tay nắm nhau) thì ghi rõ là chấp nhận. | `cong-cu/soi_xuyen.py` (mục "Chống xuyên và che") |
| Chạm sàn | Mọi người và vật trong khung chạm đúng mặt đỡ ±2 cm (sàn, đất, bậc, mái, mặt ghế, giường, bàn) ở khung 15/50/85% mỗi góc, kể cả người phụ, người qua đường và đạo cụ. Người ngồi, nằm: đáy đùi hoặc thân chạm mặt ghế, giường. Chỉ được hở khi cố ý (đang nhảy, rơi, bay, treo, đang cầm trên tay) và phải ghi rõ trong bảng soát. | `cong-cu/soi_cham_san.py` (mục "Chạm sàn") + xem ảnh mẫu |
| Soát cuối | Bảng soát mọi góc × mọi lỗi anh từng bắt: 0 ô trống, 0 lỗi, đủ mục cả video. Bắt buộc trước mọi lần gửi anh và trước render 1080. | `cong-cu/soat_cuoi.py kiem` (mục "Soát cuối trước khi gửi anh") |
| Đầu liền thân | Không nhân vật nào hở khe cổ–đầu hay cổ–thân >1,2 cm ở khung 15/50/85% mỗi góc, đo sau khi áp tư thế, nghiêng/gật đầu và lớp cử động "sống". | `cong-cu/soi_dau_than.py` (mục "Đầu liền thân") |
| Đổi mặt | Biểu cảm đổi ngay trong góc theo lời, chuyển dần ~0,25 s (khung `~`), không thay một nhát, không xoay đầu; mặt to không đứng y nguyên quá 3 giây (liếc, nhướng mày); khi nói chỉ đổi miệng. | `cong-cu/soi_doi_mat.py` (mục "Biểu cảm đổi tự nhiên ngay trong góc") |
| Không giật | Mọi nhân vật, kể cả vai phụ, ở mọi khung: không vọt lên rồi rơi (>2 cm), không nhảy cóc (>25 cm/khung), không nhún giật khi đi (đổi chiều ≥4 lần/8 khung, >1 cm). | `cong-cu/soi_giat.py` (mục "Người không giật, không lag") |
| Đồ trong lời | Đồ lời kể nhắc có trong khung; lời nói cầm, giơ, mượn đồ thì đồ nằm trong tay (≤10 cm); không giơ tay cầm không khí. | `cong-cu/soi_cam_do.py` (mục "Đồ lời kể nhắc phải có, phải nằm trong tay") |
| Khối nhân vật | Không cổ (đầu chạm thân ≤0,5 cm); quần áo, váy, giày không thò ra khối >0,5 cm; tóc giữ khối như cũ nhưng ngồi đúng tâm đầu (lệch ≤4 cm), không hở. Tay, chân mỗi bên một khối thẳng mọi khung (khuỷu, gối lệch ≤2°), đi bằng đung đưa cả chân từ hông; tay đúng 2 màu phẳng (tay áo, da), chân 2 màu (quần, giày) hoặc 3 khi mặc váy/quần đùi (váy, da, giày); không vân, vệt, không nút AO hay trộn màu làm loang sang khối bên. | `cong-cu/soi_khoi.py` (mục "Khối nhân vật kiểu Roblox") |
| Phụ đề | Tâm ở 65–72% chiều cao; 1–3 chữ mỗi cụm; chữ thường, trắng đậm viền đen; con số và từ mấu chốt tô đỏ; lệch so với giọng ≤0,1 s. Không bao giờ đốt nguyên câu. | `cong-cu/phu_de_cum.py kiem phu_de.ass` (mục "Phụ đề đốt sẵn") |
| Khung mặt | Cận mặt nhiều (≥1/6 số góc, đầu rộng ≥1/4 khung) nhưng đầu không tràn mép trái/phải (bị cắt ≤15%); vùng mắt–miệng không bị mép trên/dưới cắt và không chạm dải phụ đề 60–76% chiều cao. | `cong-cu/soi_khung_mat.py` (mục "Camera đạo diễn + timeline") |
| Người trong khung | Người cao từ nửa khung trở lên ≥40% thời lượng; góc không người ≤22%, trong đó cảnh trơn (không người, không biển, không đạo cụ) ≤10%; người nhỏ (8–25% khung) ≤12%; không bay drone trên phố trống; ≥1/3 người qua đường có mũ, túi hoặc kính. | `cong-cu/do_nguoi_khung.py tong nguoi.json` (mục "Người trong khung kiểu kênh mẫu") |
| Mặt và hành động | Mặt cực ≥4 góc, ≥2 ở 40–90% độ dài; dấu truyện tranh ≥6 góc; nghiêng đầu ở góc mặt cực; mỗi vai có tên có dấu mặt nền; Kay ≥10 mặt; hành động tay gần (dụng cụ, đồ vật, cỡ cận–trung) ≥1 góc mỗi 12 s; hai người chạm nhau ≥3 góc; đứng thẳng tay buông ≤1/4 số góc có người. | `cong-cu/soat_chia_canh.py chia-canh.json` (mục "Mặt cực, vai phụ và hành động kiểu kênh mẫu") + xem ảnh mẫu cỡ điện thoại |
| Nhân vật mới | Ít nhất 3 nhân vật mới mỗi tập, có tên hoặc vai rõ, hợp với nơi của tập; mỗi cặp khác nhau ≥3/6 điểm (tuổi, dáng, kiểu tóc, màu tóc, kiểu và màu áo, phụ kiện), kể cả so với người của tập trước; không lấy lại ai của tập trước ngoài Kay, kể cả người thân; Kay đúng hồ sơ 3B.1 và đặt cạnh ảnh Kay tập trước không lệch màu áo, tóc, da. | hồ sơ trong `HoSoNhanVat.md` + ảnh dàn nhân vật |
| Nhạc | Nhạc chạy liên tục, không tắt hẳn giữa truyện; cú lật chỉ hạ khoảng 7 dB trong khoảng 0,5 s như kênh mẫu (không đoạn nào tụt sâu hơn -12 dB từ 0,5 s trở lên); nhích lên ở 20–30% cuối; **nhạc dưới giọng khoảng 12 dB**: p10−p90 từ -16,0 đến -13,5 (Kênh mẫu -14,4 và -14,8); cả bài -14 LUFS ±0,5; **đoạn kết** to hơn đoạn giữa -0,5…+3,5 dB (Kênh mẫu trung vị 1,9), nhạc tắt ≤0,5 s sau chữ cuối, video hết 0,4–0,9 s sau chữ cuối (Kênh mẫu 0,7); không intro, outro hay lời kêu gọi đăng ký; có ghi nguồn trong `CREDITS.txt`. | `cong-cu/do_tieng.py nhac <video>` |
| Tiếng động | Chỗ có lời, tiếng động nhỏ hơn giọng ≥8 dB (đo từng 0,1 s); sai ≤3% số khung có lời, và phần sai đó chỉ được là tiếng cao trào (nổ, còi). | `cong-cu/do_tieng.py soat giong.wav tieng_dong.wav` |
| Đóng gói | Tiêu đề 3–5 chữ **thường**, gọi tên luật, không viết HOA. **Không làm ảnh bìa video, không chọn khung**: để YouTube tự lấy (anh nhắc 17/12/2026: "Kênh mẫu làm gì làm ảnh bìa đâu"; kiểm 12 Shorts mới nhất của kênh mẫu: cả 12 ảnh bìa là khung YouTube tự cắt từ video, 9/12 là khung giữa mặc định, không có chữ hay hình thêm). Mô tả có dòng tác giả, kèm ghi công CC BY nếu có dùng; hashtag không bắt buộc. Ghim 1 câu hỏi gắn với luật. Đăng giờ cố định. 48 giờ sau ghi view và các câu bắt lỗi logic vào nhật ký. | YouTube Studio |

## Chuyển động camera và nhân vật (đo 6 video kênh mẫu, 16/12/2026)

Anh chê bản ảnh tĩnh đẩy máy nhẹ là "ko chuyển động", muốn "di chuyển đc giống video của kênh mẫu". Đã đo 6 video kênh mẫu (584 góc, 923 giây): tua từng 0,1 s, tách chuyển động camera khỏi chuyển động trong khung, kiểm bằng mắt khoảng 200 khung. Số thô và cách đo: `phan-tich-kenh-mau/CHUYEN-DONG.md` (nếu có trên máy).

| | Kênh mẫu (gộp 6 video) | Nghĩa là trong một góc 1,5 s |
|---|---|---|
| Nhịp cắt | 38 lần/phút (30–42); góc trung vị 1,5 s (p10–p90: 0,6–2,4 s) | tập 2:20 khoảng 90 góc |
| Máy chạy | 95–99% thời gian; góc đứng yên chỉ 2% | không có góc máy đứng |
| Đẩy/phóng | trung vị 10%/s; 1/4 số góc ≥25%/s | vật chính to thêm khoảng 15% |
| Cảnh trôi (lia, trượt, nâng/hạ) | trung vị 6,5% bề ngang/s; 1/4 số góc ≥19%/s | cảnh trôi khoảng 10% bề ngang |
| Kết hợp | 74% thời gian có 2 kiểu máy cùng lúc (đẩy + lia, nâng + đẩy, lượn + đẩy) | mỗi góc 2 động tác |
| Nhịp trong góc | chạy đủ tốc từ khung đầu (chỉ 5% góc bắt đầu từ đứng yên); 19% góc hãm ở cuối; 8% đổi chiều | tuyến tính, không ease-in |
| Vùng tự chuyển động | trung vị 4,4% khung; 43% thời gian có ≥5% khung đang động | luôn có thứ đang chuyển động |
| Chuyển cảnh | khoảng 1/5 lần cắt có lia/zoom nhòe 1–2 khung, còn lại cắt thẳng | |

**Động tác máy hay gặp:** bay drone trên cao rồi hạ xuống tới người hoặc lượn vòng quanh người (mở cảnh, đổi địa điểm; không bay trên phố trống, xem mục "Người trong khung kiểu kênh mẫu"); đẩy nhanh vào đạo cụ hay mặt người đang nói; lướt ngang theo nhân vật đang đi; lùi trước mặt nhân vật đi tới máy; nâng/hạ máy qua hàng rào; kéo ra nhanh từ cận đạo cụ để lộ toàn cảnh. Góc người đứng nói cũng có máy chạy.

**Trong khung:** nhân vật đi/chạy (tới máy, ngang qua), hành động của truyện (đá bóng, giơ biển, ăn, bê đồ), nói thì vung tay hoặc chỉ, đám đông nhúc nhích, đạo cụ bật hoặc bay. Động tác vẫn theo `GU-CUA-ANH.md` mục 7 (tự nhiên, không nhảy, không xoay vòng). Cử động nhỏ trong góc rộng gần như không thấy: đưa máy lại gần chỗ có chuyển động. Cứ 12 s có một góc làm việc bằng tay với đồ vật quay gần, và ≥3 góc hai người chạm nhau (mục "Mặt cực, vai phụ và hành động kiểu kênh mẫu").

**Cách làm:**
- **Blender:** đẩy vào bằng dolly tới với tốc độ khoảng 0,10 × khoảng cách tới nhân vật mỗi giây (cách 4 m thì 0,4 m/s). Trôi ngang 6,5%/s: bề ngang khung tại khoảng cách d ≈ d × 20,25 / tiêu cự (mm) với khung dọc 1080×1920, sensor 36 mm, Sensor Fit Auto; ở 35 mm là trượt khoảng 0,038 × d mỗi giây, hoặc quay ngang khoảng 2°/s. Keyframe camera **Linear** (hoặc chỉ hãm ở key cuối), không Bezier ease-in. Render dư 0,3 s ở hai đầu góc để có chỗ cắt giữa chuyển động.
- **Góc nhanh** (khoảng 1/4 số góc: mở cảnh, đổi địa điểm, cao trào): bay lướt, phóng 25–45%/s, lượn 5–12°/s.
- **Chấm:** `python cong-cu/do_chuyen_dong.py <video>` → cần **đủ 8/8 mục ĐẠT** (anh nâng từ 7/8 lên 8/8 ngày 17/12/2026; tập 5 gửi khi mới 6/8 nên bị chê). Bản ảnh tĩnh đẩy máy 3%/s chỉ đạt 2/8; bản thử 7 góc Blender ngày 16/12 đạt 5/8 (góc còn dài 2,1 s, đẩy 6,4%/s); bản thử 10 góc mượt cùng ngày đạt 7/8 (chỉ còn góc dài 2,0 s, cần rút về khoảng 1,5 s).

## Người trong khung kiểu kênh mẫu (bài học tập 2, 17/12/2026)

Anh so tập 2 với kênh mẫu, dặn "Phần thua kênh mẫu thì làm lại cho giống đi", rồi chốt "Cập nhật skill để video sau làm như thế đi". Nhịp cắt, máy chạy và độ sáng đã ngang kênh mẫu; chỗ thua là **cách đặt người trong khung**: nhiều góc không có người, người nhỏ và xa (máy bay drone trên phố), ít góc hai người nói chuyện, đám đông ít phụ kiện, màu hơi rực.

Đếm bằng mắt 1 khung mỗi 3 giây trên 3 video kênh mẫu (157 khung), "to" là người cao từ nửa khung trở lên:

| Video kênh mẫu | To | Không người | Trong đó cảnh trơn (không người, không biển/đạo cụ) |
|---|---|---|---|
| "Lồng bê tông" (53 khung) | ≈50–53% | 13% | 4% |
| "Bùn quý hơn vàng" (44 khung) | 43% | 20% | ≈14% |
| Video đêm (60 khung) | 23% | 30% | ≈10% |

Tập 2 bản đầu đo bằng máy: **to 23%, không người 32%** thời lượng (cảnh trơn 23%, phần lớn là góc drone). Sửa 36/102 góc theo luật dưới đây thì ra **to 53%, không người 22%, cảnh trơn 5%, nhỏ 2,5%**.

**Luật (đo bằng `cong-cu/do_nguoi_khung.py`, cần đủ 4 mục ĐẠT trước khi render 1080):**
- Người TO (cao ≥ nửa khung) chiếm **≥40% thời lượng**.
- Góc KHÔNG người **≤22%**; trong đó cảnh trơn **≤10%**, còn lại là cận biển, đạo cụ có chữ.
- Người NHỎ (8–25% khung) **≤12%**. Người nhỏ chỉ để khi cố ý nói "nhỏ bé giữa tháp cao".
- **Tính từ lúc chia cảnh:** mỗi góc ghi ai to nhất trong khung. Góc để trống người thì ghi lý do (cận biển, cận đạo cụ, cảnh cố ý cho thấy độ cao, cửa đóng không ai tới).
- Mở cảnh, đổi nơi: **không bay drone trên cảnh trống**. Đặt máy thấp ngang người, lướt theo hoặc lùi trước mặt một người đang đi, phía sau là phố, nhà, tháp. Muốn khoe nhà cao thì để người ở tiền cảnh rồi ngửa máy lên dọc vách nhà.
- Hai người nói chuyện: đặt máy **qua vai** người này nhìn người kia (mặt người nói rõ, vai người nghe ở mép khung). Tập 2 góc gọi điện qua hàng rào: máy sau vai người gọi, tiêu cự 30.
- Người đứng cạnh biển hay đạo cụ: quay người đó nhìn về máy, biển ở phía sau (tập 2: Kay đứng trước biển "268 TẦNG"), không quay lưng người.
- Cảnh đông người: máy sát hàng đầu cách 1,5–2,3 m, tiêu cự 20–26, người gần chiếm nửa khung, đám đông phía sau.
- Đám đông có phụ kiện: ít nhất 1/3 người qua đường đội mũ, đeo túi hoặc kính (tập 2: 4/12 người đội mũ, nam mũ lưỡi trai, nữ mũ tai bèo).
- Màu: bão hòa trung vị cả tập 0,44–0,47 (Kênh mẫu đo được 0,39–0,50). Tập 2 ra 0,486 nên hạ bằng `eq=saturation=0.9` lúc ghép, đặt trước bộ lọc phụ đề (thử trên bản 360p ra khoảng 0,46, độ sáng giữ 0,488), không phải render lại.

**Cách đo:** trong vòng lặp góc máy gọi `do_nguoi_khung.do_goc(cam, nhan_vat, dau, f0, f1, dat_khung=...)`. Hàm này đo ở khung 15/50/85% và trả `{"h", "ai", "so"}`. Thêm `"dur"` là số giây của góc, lưu `{góc: {...}}` ra `nguoi.json`, rồi chạy `python cong-cu/do_nguoi_khung.py tong nguoi.json --dao-cu <các góc cận biển, đạo cụ>`. Chạy thử không cần file: `blender -b --factory-startup -P cong-cu/do_nguoi_khung.py -- --tu-thu`. Tập 2 có sẵn chế độ `--do-nguoi` trong `quay_tap2.py` (cả 102 góc mất khoảng 10 phút). Chế độ này ghi đè `nguoi.json` chỉ bằng các góc vừa chạy, nên đo lại vài góc thì gộp với bản cũ trước khi chấm.

**Máy đếm sót:** góc qua vai mà điểm đầu của người gần nằm ngoài khung (chỉ thấy vai, gáy) thì máy tính là không người (tập 2 góc 22a). Xem ảnh mẫu rồi nói rõ khi báo anh.

**Cách sửa nhanh:** giữ hướng máy đã duyệt, kéo máy lại gần chủ thể (`p' = s + (p - s) × k`, k 0,6–0,8) và trượt ngang theo người 4–5%/s. Góc drone, góc người nhỏ thì viết lại thành máy thấp sát người. Sửa xong soi lại xuyên và khung mặt cho các góc đó. Bản sửa tập 2 để trong một file ghi đè riêng (`goc_tap2_sua.py`), file góc cũ giữ nguyên để so trước/sau.

**Cho anh duyệt trước khi render 1080:** chép thư mục ảnh mẫu cũ ra chỗ khác, render ảnh mẫu mới, ghép bằng `python cong-cu/anh_truoc_sau.py <ảnh cũ> <ảnh mới> ra.jpg <các góc>` (mỗi cột một góc, trên cũ dưới mới), gửi anh kèm bảng số trước/sau. Đổi đồ của người phụ (thêm mũ) thì không cần render lại cả tập: dò góc nào thấy người đó (chiếu hộp bao của người lên khung ở 7 thời điểm mỗi góc, phần trong khung cao ≥1,5% là tính, không xét che để khỏi sót; tập 2 có chế độ `--thay-dan` trong `quay_tap2.py`), rồi chỉ render lại các góc đó cùng các góc đã sửa. Các góc khác giữ khung cũ, chỉ cần phơi sáng (`phoi.json`) của chúng không đổi. Tập 2: 36 góc sửa + 12 góc thấy người đội mũ = 48/102 góc, tính ra khoảng 40 phút thay vì 80.

## Mặt cực, vai phụ và hành động kiểu kênh mẫu (bài học tập 2, 17/12/2026)

Anh so mặt, biểu cảm và hành động của tập 2 với kênh mẫu rồi dặn "Thua thì cập nhật skill để bằng kênh mẫu đi". Đặt cạnh video kênh mẫu có biển "200" (183 s, đếm bằng mắt 1 khung mỗi giây; ảnh so ở `tap-2/render/so-sanh/mat-bieu-cam-hanh-dong-tap2-ro.jpg` nếu có trên máy):

| | Kênh mẫu (video "200") | Tập 2 |
|---|---|---|
| Mặt to, rõ | ít (nhiều cảnh đêm, mặt nhỏ) | **hơn kênh mẫu**: cận mặt to, ban ngày |
| Số mặt nhân vật chính | ≥8 | Kay khoảng 9 (code dùng 23 kiểu mặt) |
| Mặt cực (xấu kiểu meme) | 7 góc, dồn ở cao trào: nghiến răng cưa kèm gân giận, khóc nhắm tịt, sốc con ngươi chấm có quầng và nét run | 0: mặt luôn dễ thương, cân đối |
| Dấu truyện tranh | gân giận, nét run, mồ hôi, dòng nước mắt | má hồng ở 1 góc, 1 giọt nước mắt nhỏ |
| Nghiêng đầu | giận chúi tới, sợ ngửa ra | đầu luôn thẳng |
| Mặt nền vai phụ | ông Lý mũ lông mày rậm cau có, ông có ria, bà đeo kính | dân gần như cùng một mặt cười |
| Hành động tay ở cự ly gần | khoảng 15 lần (1 lần/12 s): sơn biển trên thang, gõ búa, viết sổ, vặn bánh răng, bế em bé | khoảng 6, phần lớn quay xa |
| Hai người chạm nhau | 4–5 lần: giằng co, kéo tay, đẩy người, khoác vai | 0 |
| Đứng thẳng tay buông, không làm gì | ít | nhiều (Kay 1:55, mẹ 2:19, thị trưởng 2:31) |

**Luật mặt** (bổ sung luật mặt tập 4 ở `GU-CUA-ANH.md` mục 1):
- **Mặt cực:** ≥4 góc mỗi tập, ít nhất 2 góc ở khủng hoảng và cao trào (40–90% độ dài). Bốn mặt: giận nghiến răng (răng cưa, mày chữ V sâu, gân giận), khóc nhắm tịt (mắt gạch cong, dòng nước mắt dài, miệng méo há), sốc tột độ (con ngươi chấm, quầng và nét run dưới mắt, mặt tái), sợ (miệng run lượn sóng, mồ hôi). Mặt cực được phép xấu, lệch, không cân đối: chính chỗ xấu làm buồn cười hoặc làm sợ. Ngoài các lúc đó giữ mặt dễ thương như tập 2.
- Đặt tên mặt cực đuôi `_cuc` (`gian_cuc`, `khoc_cuc`, `soc_cuc`, `so_cuc`). Kay và mỗi vai chính có đủ 4 mặt này. Kiểm như luật mặt tập 4: render bảng mặt cỡ điện thoại, Fable 5.2 đoán mù.
- Mặt cực quay cận (đầu ≥1/4 bề ngang khung) và leo thang qua 2–3 góc liền, ví dụ giận → hét → nghiến răng.
- **Dấu truyện tranh** trên mặt ở ≥6 góc: gân giận, mồ hôi, nét run, dòng nước mắt, má đỏ, má xanh.
- **Nghiêng đầu 10–20° theo cảm xúc** ở mọi góc cận mặt cực: giận chúi đầu tới, sợ hoặc sốc ngửa ra, nghi hoặc lém nghiêng sang, buồn cúi.
- **Mặt nền vai phụ:** mỗi vai có tên mang một dấu mặt cố định đọc được ở cỡ điện thoại (mày rậm cau, kính, ria, nếp nhăn, má đỏ...), ghi vào hồ sơ nhân vật của tập. Vai phụ chính có ≥3 mặt riêng, trong đó 1 mặt cực. Góc đông người có ít nhất 3 kiểu mặt khác nhau, không dùng chung một mặt cười.

**Luật hành động** (vẫn theo `GU-CUA-ANH.md` mục 7: tự nhiên, không nhảy nhót, không xoay vòng, không vẫy tay lố):
- **Hành động tay gần:** cứ 12 s có ≥1 góc nhân vật làm việc bằng tay với dụng cụ hoặc đồ vật của truyện (sơn, gõ, viết, vặn, bê, rót, bế, mở khóa...), quay cỡ cận hoặc trung, thấy rõ tay và vật. Tập 2:30 khoảng 13 góc.
- **Hai người chạm nhau:** ≥3 góc mỗi tập: kéo tay, giằng đồ, đẩy, khoác vai, ôm, bế, đưa và nhận đồ. Đặt theo luật khoảng cách ở mục "Chống xuyên và che"; khi soi xuyên, ghi các chạm này là chấp nhận.
- **Tư thế:** góc mà người chính đứng thẳng, tay buông, không làm gì ≤1/4 số góc có người. Thay bằng thân nghiêng tới hoặc lui, một tay chỉ, chống hông, gãi đầu, ngồi, cúi, ngồi xổm, leo, dựa.

**Lên kế hoạch ngay lúc chia cảnh:** mỗi góc trong `chia-canh.json` thêm cột `nguoi_to` (ai to nhất; trống thì ghi `ly_do`), `mat` (ví dụ `"Kay:thuong>soc_cuc, Me:lo"`), `dau`, `hanh_dong` (`dung_cu`, `cham`, `di`, `noi`, `dung`), `tu_the` (`thang` nếu đứng thẳng tay buông, còn lại tả ngắn), `co` (`can`, `trung`, `toan`). Chấm bằng `python cong-cu/soat_chia_canh.py chia-canh.json` (in góc mẫu: `--mau`; chạy thử: `--tu-thu`). Cần ĐẠT hết trước khi dựng nhân vật; gửi anh bảng chấm cùng bảng chia cảnh. Dựng xong vẫn xem ảnh mẫu bằng mắt: mặt cực, dấu và hành động phải đọc ra ở cỡ điện thoại.

## Bài học quy trình từ kênh đối thủ (phân tích 14/12/2026)

Phân tích video mẫu "video A" (Kênh mẫu) và các video cùng kênh — chỉ học quy trình/công thức, truyện luôn gốc 100%. Chi tiết đầy đủ: `QuyTrinh-DoiThu-RobloxKeChuyen.md`.

- **Họ dựng bằng gì: chưa kiểm chứng (sửa 16/12/2026).** Ghi chép 14/12 nói mô tả video ghi công Sketchfab, Poly Haven, Mixkit…; rà lại 103 video ngày 16/12 thì mô tả chỉ có dòng tác giả, không có ghi công tài nguyên nào. Hình của họ giống avatar catalog với ánh sáng ngày kiểu Studio, nhưng chưa chắc. Anh Cầy chọn Blender-first (14/12/2026) và bỏ hẳn Studio (16/12/2026) — xem mục "Đường dựng duy nhất: Blender".
- **Chuẩn độ dài (sửa 16/12/2026):** 650–800 chữ cho video 2:10–2:40 (đối thủ đọc khoảng 5 chữ/giây), 40–60 câu, mỗi câu khoảng 3 giây. Kịch bản dài hơn (như tập bù nhìn 1.039 chữ/4:43) là ngoại lệ, không phải chuẩn.
- **Nhịp cắt (đo thật 15/12/2026, sửa chuẩn cũ):** "video A" dài 162 giây, máy dò khung hình đếm được khoảng 67–97 lần cắt (đã xem ảnh từng điểm cắt để chắc là cắt thật), trung bình **1,7–2,4 giây mỗi góc máy**. Haros cũng nói 1–1,5 giây đổi góc. **Đo lại 16/12/2026 trên 6 video** (tua từng 0,1 s, bù chuyển động camera, kiểm bằng mắt): **30–42 lần cắt mỗi phút**, góc trung vị 1,5 giây; mỗi câu lời bình chia **2–3 góc máy**, tập 2:10–2:40 khoảng **80–100 góc máy**. Số "20–30 lần/phút" ghi sáng 16/12 là đếm thiếu; chuẩn cũ "mỗi câu = 1 cú push-in 3–6 giây" là sai, bỏ.
- **Quan sát khung hình (15/12, đo lại 16/12/2026):** nhân vật của họ trông như avatar Roblox (tóc/phụ kiện kiểu catalog, mặt Roblox), sinh vật/cảnh vật chi tiết. Đêm xanh + điểm sáng xanh ngọc chỉ là riêng video "video A"; 10 video nhiều view nhất là cảnh ngày sáng (độ sáng 0,43–0,54). Phụ đề trắng viền đen, chữ thường, 1–3 chữ, tâm ở 65–72% chiều cao, từ khóa tô đỏ.
- **Cấu trúc truyện (sửa 16/12/2026):** theo khung 8 bước ở mục "Chuẩn đo được": luật có con số ở giây 0 → luật phụ ≤12 s → hệ quả hài → nhân vật chính có điểm yếu dính với luật → manh mối gài 20–45% → khủng hoảng ~45% → gỡ nút 55–65% → kết ấm vòng lại chi tiết đầu ở 83–97%. Bản cũ ghi "twist ở 70–85%" là sai.
- **Nhân vật chính cố định mọi tập:** tên **Kay**, dấu hiệu nhận diện riêng (màu tóc/áo/phụ kiện) theo `HoSoNhanVat.md`; không dùng nhân vật tóc xanh của đối thủ, không ai trùng tên nhân vật của kênh mẫu. **Câu mở: "Ở [nơi của tập] này,"**, mỗi tập một nơi khác (anh chốt 17/12/2026, bỏ khu tự trị; mục "Bối cảnh và câu mở"). Khác đối thủ ở tên Kay, màu nhận diện và ngoại hình avatar riêng, và giọng. Nhân vật là avatar Roblox hiện đại (anh chốt 16/12/2026), không mặc đồ truyền thống; đạo cụ lõi truyện (cầu tre, đò...) giữ nếu kịch bản cần.
- **Tái sử dụng (sửa 17/12/2026):** mỗi tập một nơi khác, set riêng, nhân vật phụ vẽ mới; chỉ dùng lại thư viện tài nguyên (model, vật liệu) và Kay cho nhanh. Chữ trong thế giới (bảng xếp hạng, biển hiệu) là một phần của truyện, phải đọc được.
- **Âm thanh (sửa 16/12/2026):** giọng là xương sống thời gian — tạo giọng trước, chia cảnh theo giọng. Không ngắt giữa câu quá 0,2 giây; tối đa 1–2 chỗ lặng 0,8–1,5 giây cho cú lật lớn nhất. Nhạc chạy liên tục, nhỏ hơn giọng khoảng 12 dB (đo kênh mẫu 17/12/2026, mục "Âm thanh"; số 18–24 dB ước trước đây là sai, làm nhạc nhỏ hơn kênh mẫu), đoạn kết chỉ to hơn khoảng 2 dB; nhạc tắt khoảng 0,3 giây và video hết khoảng 0,7 giây sau chữ cuối (đo 7 Short kênh mẫu 17/12/2026). SFX điểm đúng hành động. Dùng thư viện SFX miễn phí, ghi công CC BY trong mô tả khi cần.
- **Đóng gói đăng bài (sửa 16/12/2026):** tiêu đề 3–5 chữ thường gọi tên luật, không viết HOA; mô tả có dòng tác giả + ghi công CC BY nếu có dùng, hashtag không bắt buộc; ghim một câu hỏi gắn với luật; **Không làm ảnh bìa video, không chọn khung**: để YouTube tự lấy (anh nhắc 17/12/2026: "Kênh mẫu làm gì làm ảnh bìa đâu"; kiểm 12 Shorts mới nhất của kênh mẫu: cả 12 ảnh bìa là khung YouTube tự cắt từ video, 9/12 là khung giữa mặc định, không có chữ hay hình thêm).
- **Nhịp sản xuất mục tiêu:** 3–5 giờ/tập khi đã có set/nhân vật tái sử dụng (kịch bản 30–60', giọng 15–30', dựng/chỉnh set 30–60', camera + preview 30–60', render full trên GPU 60–120', ghép phụ đề/nhạc 30–60', xuất/đăng 15').

## Đường dựng duy nhất: Blender (bpy + Eevee)

Đây là đường anh chọn cho hình đẹp nhất (đối thủ dựng bằng gì thì chưa kiểm chứng). Trên máy Windows của anh, bạn điều khiển Blender bằng script Python chạy headless hoặc qua cửa sổ Scripting:

```
blender --background --python dung_canh.py
```

Nguyên tắc: mọi thứ dựng bằng code bpy để lặp lại được và sửa nhanh; dựng theo đợt, render ảnh mẫu từng đợt cho anh duyệt; không render full khi anh chưa duyệt cảnh mẫu.

### Thiết lập cảnh chuẩn

```python
import bpy, math
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'        # Blender 5.3 (tên cũ 'BLENDER_EEVEE_NEXT' không còn)
scene.render.resolution_x = 1080
scene.render.resolution_y = 1920             # dọc 9:16; máy yếu dùng 720x1280
scene.render.fps = 24                        # xuất video cũng phải đúng 24fps
scene.eevee.taa_render_samples = 64
scene.eevee.use_shadows = True               # 5.3: use_shadows (có s)
# Kiểu game Roblox (16/12/2026): Standard + tương phản, không kiểu phim (AgX làm hình đục).
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'   # chưa đạt tương phản 0,20 thì 'High Contrast'
scene.view_settings.exposure = 0.0                  # chỉnh theo số đo độ sáng

# Glare chỉ cho đèn phát sáng (5.3 không còn scene.eevee.use_bloom): ngưỡng cao, nhẹ, không phủ cả hình
ng = bpy.data.node_groups.new("HauKy", 'CompositorNodeTree')
ng.interface.new_socket("Image", in_out='OUTPUT', socket_type='NodeSocketColor')
rl = ng.nodes.new('CompositorNodeRLayers')
gl = ng.nodes.new('CompositorNodeGlare')
for t in ('BLOOM', 'Bloom'):
    try:
        gl.inputs['Type'].default_value = t
        break
    except Exception:
        pass
gl.inputs['Threshold'].default_value = 1.5
gl.inputs['Strength'].default_value = 0.25
out = ng.nodes.new('NodeGroupOutput')
ng.links.new(rl.outputs['Image'], gl.inputs['Image'])
ng.links.new(gl.outputs['Image'], out.inputs[0])
scene.compositing_node_group = ng
scene.render.use_compositing = True
```

Tên view transform và look (`'Standard'`, `'Medium High Contrast'`, `'High Contrast'`) đã kiểm trên Blender 5.3 của anh ngày 16/12/2026. Các tên còn lại lấy theo script đang chạy được (`tap-cau-40-can/blender/dung_set_cau40.py`; riêng phần sương, AgX, chỉnh màu xanh–cam và vignette của script đó là kiểu cũ, không chép sang tập sau). Không thêm World volume hay khối sương cho cảnh ngày. Nếu báo lỗi tên, mở script đó xem cách viết đang chạy.

### Ánh sáng công thức

**Mặc định: ban ngày sáng (sửa 16/12/2026).** Sun ấm nhẹ (1.0, 0.96, 0.9), góc cao 35–50°, **bóng đổ rõ kiểu game (angle 1–3°)**; World là Sky Texture (`sky_type = 'MULTIPLE_SCATTERING'`, tên trên 5.3) hoặc màu trời xanh sáng để bóng không đen, thêm vài cụm mây trắng (khối cầu bo kiểu Roblox) ở các góc thấy trời; thêm đèn viền nhẹ sau nhân vật. **Không sương cho cảnh ngày.** Đây là điểm khởi đầu: render khung mẫu, đo bằng `cong-cu/do_anh_mau.py` và `cong-cu/do_boi_canh.py`, chỉnh `view_settings.exposure` cho tới khi độ sáng TB 0,43–0,55, bão hòa 0,42–0,50, tương phản ≥0,20, chi tiết ≥0,21.

**Cảnh đêm (chỉ khi truyện cần, đo ra ≥0,2):**

- World: màu xanh đêm sâu (0.01, 0.02, 0.05), strength 0.3–0.6; thêm hemisphere/ambient xanh nhạt để bóng không đen kịt.
- Trăng: Sun light lạnh (0.6, 0.75, 1.0), strength 1–2, góc xiên tạo viền sáng sau nhân vật.
- Đèn lồng/đuốc: Point light ấm (1.0, 0.62, 0.3), power 30–80W, đặt trong vật phát sáng (material Emission); mỗi cảnh ít nhất 1 điểm sáng ấm.
- Sương: mặc định không có. Chỉ khi truyện cần (ví dụ truyện ma sương), thật mỏng, chỉ ở hậu cảnh xa; đo lại tương phản ≥0,20.
- Compositor: Glare chỉ cho đèn/ngọc phát sáng (ngưỡng cao). Không vignette, không chỉnh màu ngả teal-orange (sửa 16/12/2026: làm hình đục, kênh mẫu không có).
- Bình minh cảnh kết: keyframe màu/cường độ sun + world từ đêm xanh sang vàng ấm.

### Vật liệu và tài nguyên

- Vật liệu PBR CC0: Poly Haven / ambientCG (gạch, gỗ ván, đá lát, bê tông, đất) — dùng Principled BSDF, nối đủ Base Color/Roughness/Normal. Giữ kiểu Roblox: màu đặc bão hòa, vân đơn giản, roughness 0,4–0,6; vân ảnh thật quá chi tiết thì giảm cho khỏi bẩn hình.
- Model đạo cụ/tóc: Sketchfab chỉ lấy **CC0 hoặc CC BY**; ghi vào `CREDITS.txt` (tên, tác giả, giấy phép, link) và nhắc anh chép ghi công CC BY vào mô tả video.
- Không có tài nguyên thì dựng thủ tục bằng bpy: hộp bo cạnh (Bevel modifier), trụ, nón; vân thủ tục bằng Noise/Wave texture + Bump. Tránh màu phẳng trần trụi cho vật lớn.
- Trang trí 3 lớp: nền → vật chính → chi tiết nhỏ; particle cho đom đóm/tro bay; mặt nước phản chiếu đèn.

### Nhân vật blocky + mặt decal

- Theo "Kiểu nhân vật" ở mục "Nhân vật blocky": đầu/thân/tay/chân là hộp bo cạnh nhẹ theo tỉ lệ avatar Roblox, thân khối lộ rõ; đồ hiện đại kiểu game bằng lớp hộp mỏng hoặc texture áo/quần, tóc mesh kiểu kho avatar; phụ kiện nhận diện + đạo cụ cầm tay theo kịch bản (đuốc có point light).
- Tay, chân mỗi bên một khối thẳng, mỗi khối một màu phẳng (mục "Khối nhân vật kiểu Roblox").
- Mặt: ảnh PNG trong suốt kiểu mặt Roblox cổ điển, to, biểu cảm rõ, dán lên mặt trước đầu bằng material decal (UV riêng/shrinkwrap); chuẩn bị bộ mặt thường/sợ/khóc/cười/nhắm mắt và 4 mặt cực `_cuc` (mục "Mặt cực, vai phụ và hành động kiểu kênh mẫu"), đổi ảnh theo cảnh.
- Tư thế theo cảnh: đặt bản sao nhân vật tại vị trí từng cảnh, ẩn/hiện bằng keyframe `hide_render`; di chuyển ngắn bằng keyframe location/rotation. Nhân vật chính bắt buộc có rig/keyframe chuyển động rõ ràng nhìn thấy ngay; tư thế tĩnh ẩn/hiện chỉ cho nhân vật nền xa.

### Chống xuyên và che (bài học tập Cây Cầu, 16/12/2026)

Anh xem bản 1080 và bắt 3 lỗi: dân xếp hàng xuyên người nhau, khách đứng che người đang cân, tay Mẹ xuyên cánh cửa phên. Soi đủ 71 góc thì ra thêm: tay người đứng cân xuyên cột và mặt số cân (5 cảnh), cô dâu chú rể xuyên cột cân của nhau, Mẹ nằm buông tay đè xuyên ghế đèn, sổ lún vào ngực, đuốc của dân xuyên tay Kay, hai mẹ con nắm tay xuyên thân nhau. Đã sửa hết, phải render lại 36 góc. Lần sau **đặt chỗ đứng đúng ngay từ đầu** và **soi bằng số trước khi render**.

**Luật khoảng cách** (avatar blocky, tay dài khoảng 0,5–0,66 m tính từ vai; tay còn đung đưa khi có chuyển động "sống"):
- Hai người đứng cạnh nhau: gốc cách ≥0,7 m; ai dạng tay hoặc vỗ tay thì ≥0,9 m. Xếp hàng: trước sau ≥0,6 m và so le ngang 0,15–0,3 m, đừng xếp thẳng một trục.
- Người đứng gần tường, cửa, cột: cách **mép ngoài** của vật ≥0,7 m. Mép đo bằng bbox của chính tấm cửa hay tấm phên, đừng ước theo tâm căn nhà. Đứng ở hiên thì đứng trước cột hiên, đừng đứng sát khung cửa.
- Đạo cụ có cột đứng mà người dùng phải đứng sát (cân, quầy, giá): cột đặt xa chỗ đứng ≥0,78 m, có thanh đế nối ra. Hai người hai cân cạnh nhau thì cột quay ra phía ngoài.
- Đồ đặt cạnh người nằm (ghế, đèn, sổ): không nằm dưới cánh tay buông; dời về phía đầu hoặc chân. **Dời vật mang đèn là dời nguồn sáng**: đo lại bằng `cong-cu/do_anh_mau.py`, chỉnh phơi sáng cho bằng bản cũ.
- Vật cầm trước ngực (sổ, thúng): đẩy ra trước ngực ≥0,1 m.
- Hai người nắm tay đi trên lối hẹp: một người lùi nửa bước và giơ tay ra trước; giải vị trí bằng code sao cho hai bàn tay gặp nhau (lặp 3 lần: đo đầu cẳng tay hai bên, dịch gốc người sau). Tay ngoài khép lại để khỏi cắm vào lan can.
- Người phụ không cần cho góc nào thì ẩn ở góc đó (`hide_render`), đừng để họ đứng giữa máy và chủ thể.

**Soi bằng số trước khi render** (`cong-cu/soi_xuyen.py`, chạy thử: `blender -b --factory-startup -P cong-cu/soi_xuyen.py -- --tu-thu`):
- **Xuyên**: mỗi bộ phận của từng nhân vật được so với mọi mesh đang hiện khác bằng BVH overlap trong toạ độ thế giới, kèm **độ lún** (cm). Soi ở 15%, 50%, 85% và **mỗi 6 khung** của góc (`@@XUYEN`), **sau khi** đã áp chuyển động và biểu cảm. Soi **cả chân**, chỉ bỏ 3 cm đáy là chỗ chạm sàn. Vật trong `bo_qua` (mặt đỡ: võng, ghế, giường, phao) vẫn bị soi: thân, chân, đầu lún vào sâu > 3 cm là lỗi; chỉ tay được chạm. Đồ đang cầm khai `cam_tay` của góc mới được chồng vào người.
- **Vật cảnh xuyên nhau** (`soi_xuyen.soi_canh`, dòng `@@XUYEN_CANH`): vật đang hiện trong khung, nhỏ hơn 8 m, không phải đất, đường, nước, đâm vào nhau sâu > 5 cm (cây xuyên cây, bụi cây đâm vào tường). Hai phần của cùng một vật (thân và tán một cây) không tính.
- **Che**: bắn tia từ camera tới đầu từng nhân vật nằm trong khung. Tia chạm người hoặc vật khác trước thì báo che.
- Có lỗi thì dò lưới: dịch gốc nhân vật ±0,75 m bước 0,15 m, cộng số chồng ở cả 3 thời điểm, chọn ô 0 chạm gần chỗ cũ nhất; đám đông thì giải lần lượt từng người. Xong soi lại cả góc đó **và các góc dùng chung lớp dựng** (dời một người ở chợ có thể sang chắn đường đi ở góc khác).
- Cảnh dựng bằng code thì gọi `soi_xuyen.soi(roots, cam=...)` ngay trong vòng lặp góc máy, in ra rồi `continue`, không render. Cả tập 71 góc soi hết khoảng 3–4 phút.

**Bài học tập 5 (18/12/2026)**: bản 360p qua hết bảng soát mà anh vẫn bắt "cây xuyên nhau, nằm xuyên võng, bụi cây xuyên chân". Lý do: `soi_xuyen` chỉ soi 3 khung mỗi góc, cố ý bỏ chân, và bỏ hẳn vật trong `bo_qua` (võng). Nay soi mỗi 6 khung, đo độ lún, soi chân và mặt đỡ như trên.

**Khi anh gửi ảnh chụp màn hình không kèm chữ**: soi xuyên và che ở đúng khung đó trước, rồi mới đoán lỗi khác. Lần này em đoán "tua rơm che mắt Mẹ", trong khi lỗi thật là tay Mẹ xuyên cửa, nên phải sửa hai lần.

### Chạm sàn: không ai, không vật nào lơ lửng (bài học tập 5, 17–18/12/2026)

Tập 5 render 1080 xong, qua hết `soi_xuyen`, `soi_khung_mat`, `do_nguoi_khung` mà anh vẫn bắt: "có nhiều người và vật bị lơ lửng". Lý do: skill chưa có bước nào đo khe giữa chân và mặt đất, còn `soi_xuyen` cố ý bỏ qua bàn chân. Lỗi lơ lửng hay gặp: đặt người theo cao độ một chỗ rồi dời sang chỗ khác cao thấp khác (đường thấp hơn vỉa hè 15 cm, bậc cửa, mái, tầng nhà), nhân vật co giãn hay nhún không giữ chân ở mặt đất, người ngồi nằm canh theo bbox cả người, đạo cụ đặt tay theo mắt.

Bản Studio tập 5 (18/12) lại lọt "nhân vật áo hồng lơ lửng" ở giây 64: chỉ soi 3 khung mẫu, người lơ lửng giữa hai khung mẫu không bị đo, và vai phụ dựng riêng trong tập không nằm trong danh sách nhân vật. Nay bộ máy soi chạm sàn **mỗi 6 khung** (dòng `@@SAN6`) và **tự tìm mọi nhân vật** trong cảnh (gốc có con `_Than` + `_Dau`, in `@@NGUOI <góc> <số người>`).

**Luật:**
- Người đứng: đế giày chạm mặt đỡ ±2 cm. Người đang bước: ít nhất một chân chạm.
- Người ngồi: đáy đùi hoặc mông chạm mặt ghế ±2 cm. Người nằm: đáy thân chạm mặt giường ±2 cm. Canh theo thân và đùi, không theo bbox cả người (tóc, tay buông thấp hơn).
- Vật đặt (thùng, bao, ghế, xô, cân, biển đứng): đáy chạm mặt đỡ ±2 cm, không lún.
- Đặt chỗ đứng bằng tia: bắn xuống từ vị trí định đặt, lấy z mặt đỡ thật, đừng chép z của góc khác. Đổi chỗ đứng (kể cả `--giai` tự dời) thì soi lại chạm sàn.
- Chỉ được hở khi cố ý: đang nhảy, rơi, bay, treo trên tường, đèn treo, chim, mây, vật đang cầm trên tay. Ghi tên vào danh sách ngoại lệ của góc (khóa `bay` trong bộ máy) và ghi lý do trong bảng soát gửi anh.

**Soi bằng số trước khi render** (`cong-cu/soi_cham_san.py`, chạy thử: `blender -b --factory-startup -P cong-cu/soi_cham_san.py -- --tu-thu`):
- Người: lấy đáy ống chân và giày, đùi, thân; bắn tia thẳng xuống tìm mặt đỡ không thuộc chính nhân vật. Không bộ phận nào chạm ±2 cm thì báo `LO_LUNG`; đùi hoặc thân nằm ngang (ngồi, nằm) mà cả hai hở thì báo `LO_LUNG ngồi/nằm hở` dù chân vẫn chạm đất; lún >2 cm thì báo `CHIM`.
- Vật: đạo cụ khai trong `dao_cu` (hoặc `moi_vat` để dò mọi vật gốc trong khung), vật đang cầm trên tay tự bỏ qua.
- Bộ máy `mau-tap-2` đã gọi sẵn trong `--soi`, in dòng `@@SAN <góc> <khung> {...}`; mỗi lỗi kèm `sua` = dz cần cộng vào z gốc của góc đó.
- Mặt đỡ chỉ bỏ qua khối khói, lửa, hơi. **Đừng** đưa danh sách `bo_qua` của `soi_xuyen` vào đây: trong đó có mái, sàn đang đỡ người, tia sẽ xuyên qua và báo hở vài mét.
- **Mỗi lỗi phải xác nhận bằng một tiến trình Blender riêng cho đúng góc đó** (`--soi --chi <góc>`), và chỉ tính lỗi còn lại sau lần chạy riêng. Tập 4 (17/12/2026) soát nhiều góc liền trong một Blender thì góc sau báo lún giả 6–8 cm, do bộ máy của tập để sót trạng thái từ góc trước. Ở tập 2 kết quả chạy riêng và chạy liền khớp nhau, nhưng đừng giả định tập nào cũng vậy. Kết quả chạy riêng khác chạy liền là dấu hiệu bộ máy để sót trạng thái giữa các góc (chỗ đứng, độ cao, ẩn hiện): sửa bộ máy, vì render cũng chạy liền nhiều góc.
- Bản trước 17/12 tối báo hở giả bằng đúng độ dày sàn (10 cm sàn lớp học, 6 cm mặt đường tập 4) khi đế giày nằm đúng mặt sàn. Nay công cụ ẩn hẳn nhân vật trước khi bắn tia; ai còn bản cũ thì cập nhật skill.
- Chưa 0 dòng `LO_LUNG`/`CHIM`, hoặc chưa ghi rõ ngoại lệ, thì chưa render 1080.

**Xem bằng mắt**: số đo không thay được mắt. Trước khi gửi anh hay render, xem ảnh mẫu từng góc cỡ điện thoại, nhìn riêng hàng chân: có bóng đổ dưới chân không, đế giày có nằm trên mặt đường không, người phụ ở hậu cảnh có đứng trên mép vỉa hè hay giữa không trung không.

Thử trên tập 2 (đã đăng, 17/12/2026): bộ soi bắt được người qua đường đứng hở 15 cm trên mặt đường cạnh mép vỉa hè (góc 26c, xem ảnh thấy rõ), cùng nhiều chỗ hở hoặc lún 2–20 cm khác. Lỗi kiểu này lọt qua mọi bước soát cũ. Người đang nhảy (Tin góc 34a) cũng bị báo: khai `bay` cho góc đó.

### Đầu liền thân (bài học tập 5, 17/12/2026)

Bản 360p tập 5 đã qua bảng soát cuối ĐẠT mà anh vẫn bắt: "tại sao đầu lại rời cơ thể". Đây là lỗi lọt đầu tiên của bước soát cuối, nên theo luật "lỗi lọt thì thêm cách bắt" em làm công cụ đo bằng số.

**Vì sao đầu rời:** avatar là các khối rời. Thân (`_Than`), cổ (`_Co`), đầu (`_Dau`) là object riêng, cổ và đầu gắn vào GỐC nhân vật chứ không gắn vào thân. Thân cúi, lắc, nghiêng (tư thế, lớp cử động "sống") mà cổ và đầu không theo thì khe hở ra. Đầu xoay quanh TÂM đầu (gốc của mesh đầu ở giữa đầu) thay vì quanh cổ thì đáy đầu nhấc khỏi cổ.

**Luật:**
- Thân xoay bao nhiêu thì cổ và đầu xoay cùng bấy nhiêu quanh khớp vai–cổ (hoặc gắn cha `_Co`, `_Dau` vào `_Than` đúng `matrix_parent_inverse`).
- Nghiêng, gật, ngửa đầu: xoay quanh đáy đầu (khớp cổ), tối đa khoảng 10°.
- Lớp cử động "sống" (thân lắc, đầu quay hoặc gật) phải áp cùng một phép xoay cho thân, cổ, đầu. Thêm hoặc sửa lớp cử động thì soi lại cả tập.

**Soi bằng số trước khi render** (`cong-cu/soi_dau_than.py`, chạy thử: `blender -b --factory-startup -P cong-cu/soi_dau_than.py -- --tu-thu`):
- Vành trên của cổ bắn tia lên đầu, vành dưới bắn tia xuống thân; khe lớn nhất >1,2 cm thì báo `ROI` (đầu trượt hẳn khỏi cổ thì báo "không chạm"). Không có cổ thì đo đáy đầu với thân.
- Ở khung 15/50/85% mỗi góc, **sau khi** áp tư thế và mọi lớp cử động. Bộ máy `mau-tap-2` gọi sẵn trong `--soi`, in dòng `@@DAU`. Tập 2 (đã đăng) soi cả 102 góc: 0 lỗi, tư thế gốc khe 0.
- Chưa 0 dòng `@@DAU` thì chưa gửi anh, chưa render. Xác nhận lỗi bằng tiến trình riêng từng góc như chạm sàn.

### Biểu cảm đổi tự nhiên ngay trong góc (anh chốt 18/12/2026, thay luật 17/12)

Anh chê ba lần, mỗi lần một kiểu sai:
- 17/12: "m chuyển mặt kiểu gì đấy như là m thay mặt vậy", "sao m chuyển mặt t thấy cả m cắt ra thay vào vậy" (thay ảnh mặt một nhát).
- 17/12 23:41: "biểu cảm khuôn mặt ko đc xoay xoay như thay mặt mà phải làm biểu cảm giống như thật ko xoay mặt" (xoay đầu để che lúc thay).
- 18/12 02:59: "biểu cảm bị sượng ... m ko cho thay đổi biểu cảm à lúc thay thì lại xoay mặt lúc bảo sửa thì để sẵn mặt chỉ để im". Luật cũ "mỗi góc một biểu cảm, đổi ở điểm cắt" làm mặt đứng im, **bỏ**.

**Luật:**
- Biểu cảm đổi **ngay trong góc**, đúng chữ, đúng hành động làm đổi cảm xúc. Câu có nhiều cảm xúc thì một góc có nhiều biểu cảm, mỗi lần đổi cách nhau ≥0,8 giây.
- Đổi bằng **chuyển dần** khoảng 0,25 giây (6 khung, 3 bước giữa):
  - Lông mày, độ mở mắt, con ngươi trôi dần.
  - Kiểu mắt khác nhau (mắt tròn sang mắt cười ^ ^) thì bước giữa mi khép lại như nheo.
  - Miệng đổi ở giữa.
  - Không thay ảnh một nhát, không xoay đầu hay quay lưng để che.
- **Mặt luôn sống**: mặt to trong khung không giữ y nguyên quá 3 giây. Liếc mắt sang bên vài lần mỗi góc, nhướng mày theo nhịp khi nói. Chỉ một nấc nhỏ, không đổi biểu cảm, không lắc đầu.
- Khi nói chỉ đổi miệng (`<nền>+noi_a`, `<nền>+noi_o`), giữ mắt và lông mày.
- Biểu cảm phải đúng cảm xúc lời đang kể, rõ, to như mặt kênh mẫu (mục "Mặt cực, vai phụ và hành động kiểu kênh mẫu").

**Làm sao có ảnh chuyển**: mặt phải **vẽ bằng tham số** (lông mày nghiêng, cao, cong; mắt rộng, cao, mí; con ngươi), để vẽ được bước giữa.
- `mau-tap-2/lib/nhan_vat_cau40.py`: `make_face` đọc tên kiểu `<trước>~<sau>~<k>` (bước k = 1..3, `BUOC_CHUYEN = 4`), `<kiểu>@g<liếc>b<nhướng>` (mặt sống) và `+<miệng>`. `anh_mat(who, kiểu)` vẽ một lần rồi dùng lại.
- Bộ mặt PNG vẽ sẵn (bộ v2 trên máy anh) phải sinh thêm ảnh bước giữa theo đúng quy ước tên đó, hoặc chuyển sang vẽ bằng tham số.
- `mau-tap-2` (dong_co_tap2.py):
  - `mat_doi(r, u, trước, mốc, sau)`: đặt `mốc` đúng chữ trong lời (tiến độ góc 0..1), bộ máy tự chuyển dần quanh mốc.
  - `mat_chuoi(r, u, ["lo", (0.3, "ngac_nhien"), (0.7, "cuoi")])`: nhiều biểu cảm trong một góc.
  - `MAT_SONG = True`: lớp mặt sống trong SONG.
  - Đừng viết `mat(r, "a" if u < x else "b")`.

**Soi bằng số trước khi render** (`cong-cu/soi_doi_mat.py`, chạy thử: `python cong-cu/soi_doi_mat.py --tu-thu`): đọc tên ảnh mặt ở **từng khung**.
- `LO`: nền đổi mà không có khung chuyển `~` ở giữa (sau 2 khung đầu góc), tức thay một nhát.
- `QUAY`: trong lúc chuyển, mặt quay khỏi máy thêm >25°, tức xoay đầu để đổi mặt. Máy chỉ thấy gáy thì không xét.
- `DUNG`: mặt cao ≥6% khung giữ y nguyên một trạng thái >3 giây (không tính miệng, chớp), tức mặt sượng.
- `NHIEU`: hai lần đổi cách nhau <0,8 giây.

Bộ máy `mau-tap-2` gọi sẵn trong `--soi`, in dòng `@@MAT`. Chưa 0 dòng `@@MAT` thì chưa gửi anh, chưa render.

### Người không giật, không lag (anh bắt 18/12/2026)

Anh xem bản thử tập 5: "giây 15 đến 17 nhân vật nữ bị lag à mà giật giật len trời xong lại rơi xuống như bị lag". Ảnh mẫu 15/50/85% không thấy lỗi này vì nó chỉ dài vài khung, nên phải đo vị trí thân **từng khung**.

- Thân không được vọt lên rồi rơi, không nhún giật khi đi, không dời chỗ đột ngột. Người đi giữ độ cao đều (kiểu Roblox: chân đung đưa, thân không nhún).
- Không tự bắn tia chạm sàn cho chân từng khung, không bù độ cao theo pha bước: hai cách đó bật qua lại giữa vỉa hè, bậc thềm, mép đồ và làm người giật. Mặt đỡ đổi độ cao thì cho người bước lên dần.
- Đo bằng `cong-cu/soi_giat.py` (chạy thử `python cong-cu/soi_giat.py --tu-thu`): `VOT` thân nhô hoặc thụt >2 cm so với hai khung kề rồi trở lại; `NHAY_COC` dời >25 cm trong một khung; `RUNG` cao độ đổi chiều ≥4 lần trong 8 khung với biên độ >1 cm. Khung đầu góc (điểm cắt) không tính; góc khai `bay` bỏ qua người đó. Bộ máy `mau-tap-2` gọi sẵn trong `--soi`, in dòng `@@GIAT`. Chưa 0 dòng `@@GIAT` thì chưa gửi anh, chưa render. Lỗi báo ra thì chạy lại riêng góc đó (`--soi --chi <góc>`) để xác nhận rồi mới sửa.

### Đồ lời kể nhắc phải có, phải nằm trong tay (anh bắt 18/12/2026)

Anh xem bản 360p tập 5: lời kể nói tới cây thước mà "tay có cầm thước đâu"; lời "tấm bạt to" mà Kay giơ tay không ("bạt đâu, kinh không khí à").

- Lời của góc nhắc đồ gì thì khung phải thấy đồ đó. Lời có động từ cầm nắm (cầm, giơ, mượn, đưa, căng, kéo, vác, ôm...) thì đồ phải nằm trong tay người.
- Không giơ tay hay đưa tay ra mà bàn tay không chạm gì (cầm không khí). Cử chỉ thật như vẫy, chỉ, chào thì góc khai `tay_khong`.
- Mỗi tập khai `DO_VAT` (dong_co_tap2.py, tập ghi đè): chữ trong lời → tiền tố tên object, ví dụ `{"thước": ("Thuoc", True), "võng": "Vong", "cân": None}` (True: phải cầm trong tay khi lời nhắc; None: chữ đó không phải đồ ở tập này).
- Đo bằng `cong-cu/soi_cam_do.py` (chạy thử `blender -b --factory-startup -P cong-cu/soi_cam_do.py -- --tu-thu`), lấy chữ của góc từ mốc từng chữ của giọng, đọc mỗi 6 khung: `DO_VANG` lời nhắc đồ mà khung không thấy (quá nửa số khung mẫu); `DO_ROI` đồ phải cầm mà không ở tay ai (đầu bàn tay cách đồ > 10 cm); `TAY_KHONG` tay giơ/đưa ra > 60° mà cách mọi vật > 12 cm; `THIEU_DO` lời có chữ chỉ đồ thông dụng mà tập chưa khai `DO_VAT`. Bộ máy `mau-tap-2` gọi sẵn trong `--soi`, dòng `@@DO`. Chưa 0 dòng `@@DO` thì chưa gửi anh.

### Khối nhân vật kiểu Roblox: không cổ, tay chân một khối, đồ dính người, màu phẳng không loang (anh chốt 17/12/2026)

Anh xem tập 5 và đòi: **"a muốn làm tay như video của kênh mẫu một khối thôi ko bẻ nữa"**, **"sửa lại dáng đi cũng giống kênh mẫu kiểu roblox ý ko gập chân"**, **"a ko muốn khối bị loang màu sang nhau"** ("màu của mình bị loang, kênh mẫu thì ko"). Avatar của kênh mẫu là khối Roblox: mỗi tay, mỗi chân một khối thẳng, mỗi khối một màu phẳng, ranh giới màu sắc.

Anh chốt bản đầy đủ 17/12/2026 23:41 (ảnh mẫu kiểu kênh mẫu: đầu đặt thẳng lên thân, tay chân khối thẳng, quần áo là màu trên khối):
1. "ko có cổ đầu dình liền vào thân, tay chân liền khối ko bẻ công gập, về trang phục phải dính liền thân kể cả váy ko lộ ra ngoài thân"
2. "màu của bộ phận này ko đc loang vào bộ phận khác cái này a rất ghét"
3. "tay chân ko đc có vân phải phẳng lỳ"
4. biểu cảm không xoay mặt, chuyển tự nhiên ngay trong góc (mục "Biểu cảm đổi tự nhiên ngay trong góc"); "tóc các thứ trên khuôn mặt phải đúng mẫu" (23:51 đính chính: tóc giữ như cũ, không dính vào đầu, chỉ không bay lệch)
5. "giầy dép phải làm đẹp 1 tý, trang phục thay đổi theo từng tập"
6. "khi nhân vật đứng im không làm gì thì đừng cử động đừng thái quá cho tự nhiên hơn"

**Luật:**
- **Không cổ, đầu liền thân:** giữ đầu như cũ, chỉ bỏ đoạn cổ; đáy đầu đặt đúng lên mặt trên thân (vai), không lún vào áo, không khe (anh 18/12/2026 00:01: "đầu sao lại chèn vào áo có nghĩa là như kiểu cũ chặt phần cổ dán vào thân").
- **Trang phục dính sát khối người:** áo, quần, váy, bo tay áo, cổ áo, nơ, giày chỉ là màu trên mặt khối (hoặc lớp mỏng nằm trong mép khối ≤0,5 cm). Không váy xòe, không vạt áo, không giày to thò ra ngoài khối chân. **Váy vẫn phải nhìn ra là váy** (anh 23:56–23:59: "như cũ đẹp hơn", "a muốn nó dính vào người nhưng mà vẫn phải nhìn ra váy"): váy là một lớp mỏng ≤0,5 cm ôm hông và nửa trên khối chân (như váy kẻ của kênh Ry), gấu váy ngang thẳng tạo nét rõ, màu váy khác hẳn màu da chân và giày; được có họa tiết in (kẻ ô, chấm) trên vùng váy. Đồ đội đầu, kính, túi chéo (nhận diện Kay) là phụ kiện, được nằm ngoài.
- **Tóc giữ như cũ, ngồi đúng trên đầu:** giữ khối tóc 3D kiểu kho avatar như trước (anh đính chính 23:51: "a vẫn muốn tóc như cũ ko dính vào đầu và ko có cổ"), không ép dẹt vào đầu. Chỉ cần tóc ngồi đúng tâm đầu, không lệch như tóc giả đội lệch, không hở khỏi đầu, đúng kiểu tóc của hồ sơ nhân vật mọi góc.
- **Giày dép đẹp:** là vùng màu đáy khối chân cao 10–13 cm, mép trên thẳng sắc; màu hợp bộ đồ (trắng, đen, nâu da, màu nhấn của trang phục), mỗi nhân vật một kiểu màu, không để giày xám xịt hay lẫn màu quần. Sandal, dép: da chân lộ ở phần trên đáy, quai một màu.
- **Trang phục đổi theo từng tập:** mỗi tập mỗi người một bộ đồ mới hợp nơi và truyện (đồng phục, áo mưa, đồ ngủ, đồ lễ...), ghi vào hồ sơ nhân vật tập đó. Kay đổi kiểu đồ theo tập nhưng giữ màu tím violet làm màu chính để khán giả nhận ra (mặt, tóc, túi chéo giữ nguyên).
- **Đứng im thì gần như yên:** người không nói, không làm việc gì chỉ thở và chớp mắt, đầu nhích rất nhẹ (≤3°), không đung đưa tay, không lắc người. Chuẩn chuyển động 8/8 phải đạt bằng máy quay và hành động có chủ đích (đi, chỉ, cầm, quay sang nhìn), không bằng lắc người đứng yên.
- **Tay một khối:** không bẻ khuỷu. Mọi động tác (chỉ, vẫy, ôm đầu, cầm đồ, nghe điện thoại) làm bằng xoay cả tay từ vai. Dựng tay mỗi bên một khối liền thì tốt nhất; bộ cũ có cẳng tay rời thì để khuỷu = 0 mọi khung.
- **Chân một khối, đi kiểu Roblox:** không gập gối. Đi = cả chân đung đưa từ hông (khoảng ±30°), hai tay vung ngược chân; người hạ xuống đúng bằng phần bàn chân nhấc lên để chân trụ luôn chạm sàn (không lơ lửng). Ngồi = đùi và cẳng chân cùng chĩa thẳng ra trước như ngồi trong game Roblox.
- **Vùng màu tay, chân** (anh chốt 17/12/2026: "tay chỉ chia ra màu quần áo với màu tay thôi ko cần mấy các vệt vệt vân vân ở tay"; "chân thì chia ra nếu mặc quần thì sẽ có màu quần và giày dép, nếu mặc váy thì màu váy rồi da chân xong đến giày dép"):
  - Tay: đúng 2 vùng màu phẳng, màu tay áo và màu da. Không bo tay áo khác màu, không sọc, không vòng, không vân vải, không vệt nếp.
  - Chân mặc quần: 2 vùng, màu quần và màu giày dép (đế, dây, sọc giày cùng màu giày). Mặc váy hoặc quần đùi: 3 vùng, váy (quần đùi), da chân, giày dép.
  - Ranh giới giữa các vùng sắc, màu vùng này không chèn sang vùng kia.
- **Màu không loang:** Base Color mỗi khối nối thẳng một màu (hoặc ảnh áo, ảnh mặt). Không AO, không Color Attribute, không Layer Weight/Fresnel/Pointiness/Bevel trộn vào màu khối. Chỗ tiếp giáp áo, quần, giày phải sắc như kênh mẫu, không vệt tối loang.
- `mau-tap-2`: cờ `TAY_MOT_KHOI`, `CHAN_MOT_KHOI` (dong_co_tap2.py) tự duỗi khuỷu, gối mọi khung (dồn nửa góc khuỷu lên vai); khi đi chỉ đung đưa cả chân từ hông (biên độ ×0,65, không gập gối, thân giữ độ cao đều, KHÔNG bù độ cao theo pha bước và KHÔNG tự bắn tia chạm sàn từng khung, vì hai cách đó làm người nhún giật như lag); khi đứng mới bù phần chân ngắn lại sau khi duỗi gối; `EP_SAT_NGUOI = True` ép quần áo, giày vào khung khối, váy và vạt áo vào khung thân +4 mm (`VAY_DU`, để gấu váy thành nét), tóc giữ nguyên, bỏ cổ, đặt đáy đầu lên mặt thân và lún 1 cm (`DAU_CAM`, không hơn: lún sâu thì đầu "chèn vào áo"), gốc đầu dời xuống đáy đầu để cúi, ngửa không hở khe, mặt dán neo theo vật rỗng `<Đầu>_NeoMat` nên không trượt; `DUNG_IM_NHE = True` giảm cử động khi đứng im; `KHONG_AO = True` (lib/nhan_vat_cau40.py) bỏ nút AO gây loang; `KHONG_FAST_GI = True` tắt Fast GI của Eevee (Fast GI là thủ phạm vệt tối loang ở chân, chỗ giáp quần với giày và hai chân sát nhau, anh bắt lại 18/12); `MAU_PHANG_TAY_CHAN = True` gộp bo tay áo, sọc, vòng vào tay áo hoặc da, gấu quần vào quần, đế, dây giày vào giày, rồi làm phẳng các vật liệu đó (bỏ vân, gân, tán xạ dưới da).

**Soi bằng số trước khi render** (`cong-cu/soi_khoi.py`, chạy thử: `blender -b --factory-startup -P cong-cu/soi_khoi.py -- --tu-thu`): ở **mọi khung** của góc (gối chỉ gập giữa bước), cẳng tay lệch bắp tay >2° báo `BE_TAY`, cẳng chân lệch đùi >2° báo `BE_CHAN`; vật liệu khối nhân vật có nút gây loang báo `LOANG`; tay, chân có vân, vệt, gân báo `VAN`; một tay quá 2 màu hoặc một chân quá 3 màu báo `NHIEU_MAU`; quần áo, váy, giày thò ra ngoài khối >0,5 cm báo `THUA`; đầu cách đỉnh thân >0,5 cm hoặc cổ còn hiện báo `CO_LO`; chỏm tóc lệch tâm đầu >4 cm hoặc hở khỏi đầu báo `TOC_BAY`; váy chia hai mảnh theo hai ống chân, hoặc màu váy vẽ lên khối chân, không phủ khe giữa hai chân báo `VAY_CHIA` (anh bắt tập 5, 18/12: "váy bị chia đôi"; váy phải là một khối riêng `<người>_Vay`); cảnh Eevee còn bật Fast GI báo `LOANG` (loang ở chân). Bộ máy `mau-tap-2` gọi sẵn trong `--soi`, in dòng `@@KHOI`. Chưa 0 dòng `@@KHOI` thì chưa gửi anh, chưa render. Sau khi duỗi tay chân, soi lại chạm sàn và xuyên (tay thẳng dễ xuyên đồ, chân thẳng dễ lún).

### Lỗi kỹ thuật đã gặp ở tập Cây Cầu (16/12/2026), đừng lặp lại

- **Chất avatar, anh chọn "Nhựa bóng, giữ hoa văn"** khi thấy nhân vật kênh mẫu "giống lego":
  - Vải giữ hoa văn in, gân ×0,12, roughness 0,34, lớp phủ bóng (coat) 0,28.
  - Da và đầu bỏ tán xạ (SSS), coat 0,3. **Mặt dán không phủ bóng** (để đọc rõ). Tóc bóng, vệt sợi gần phẳng.
  - Mỗi người một tông da, tỉ lệ R/B ≤2,8. Cao hơn thì góc nào bão hòa cao sẽ đẩy da thành đỏ gay.
- **Ảnh hoa văn sinh bằng numpy**: đặt hệ màu Non-Color **trước** khi đổ điểm ảnh, nếu không ảnh bị tạo lại thành màu đen.
- **Đồ của tư thế ngồi phải là object riêng.** Anh bắt lỗi "sao đi lại có ghế": ghế đẩu và sổ dựng chung với ông Sáu, nên khi ông vác bao đi thì ghế đi theo, chân vẫn co như đang ngồi. Góc nào cho người ngồi đứng dậy đi thì giấu ghế và sổ, duỗi đùi và ống chân, nâng gốc lên đúng chiều cao ghế.
- **Đặt người nằm theo thân + chân, không theo bbox cả người.** Anh hỏi "Mẹ lơ lửng à": tóc dài avatar rủ thấp hơn lưng, nên canh đáy bbox làm người nổi 0,15–0,2 m trên giường. Kiểm: đáy thân cách mặt giường ±2 cm.
- **Tự chỉnh phơi sáng/bão hòa theo góc phải có trần.** Góc cận mặt Kay khóc bị tự đẩy bão hòa ×2,12 nên mặt đỏ cam. Góc cận mặt: bão hòa tối đa ×1,6, đo lại da.
- **Máy quay không được nằm trong khối khói thể tích.** Máy lọt vào khói phòng thì mặt nhân vật in vân như vải đan. Giấu khói riêng góc đó, hoặc đưa máy ra ngoài khối khói.
- **Đèn phát sáng sát máy bị gắt.** Đèn bão hay đèn lồng chiếm mảng lớn trong khung thì hạ cường độ và màu phát sáng của kính còn khoảng 45%, chỉ ở góc đó.
- **Eevee 5.3 sập (segfault) khi render liền nhiều góc đêm 1080**, thường sau khoảng 20–30 góc. Cách xử lý:
  - Render theo nhóm 4–5 góc, mỗi nhóm tự thử lại tối đa 4 lần.
  - Khung đã có thì bỏ qua, chạy lại sẽ nối tiếp.
  - Trước khi render lại một góc đã sửa, chuyển khung cũ ra chỗ khác, nếu không khung cũ sẽ được giữ.
- **Bản xem trên điện thoại:** anh hay xem qua Remote Control, nơi file trên 30 MB không gửi được. Mỗi lần ghép xong làm thêm bản 720p cho điện thoại, khoảng 23 MB cho 141 giây:
  ```
  ffmpeg -i video.mp4 -vf scale=720:1280 -c:v libx264 -preset slow -b:v 1250k -maxrate 1600k -bufsize 3000k -c:a aac -b:a 96k -movflags +faststart video-xem-dien-thoai.mp4
  ```
- **Mỗi lần sửa xong**, gửi anh ảnh so sánh TRƯỚC/SAU của đúng khung anh báo, kèm bản nhẹ.
- **Soát lại cả video sau khi xong (16/12/2026)**, anh duyệt ghi 3 điểm vào skill:
  - Phụ đề đốt nguyên câu. Sửa: `cong-cu/phu_de_cum.py` (mục "Phụ đề đốt sẵn").
  - Đoạn đêm tối quá dài. Sửa: `do_anh_mau.py --theo-giay` (mục "Cảnh đêm / chạng vạng").
  - Cận mặt tràn khung, mặt chạm dải phụ đề. Sửa: `cong-cu/soi_khung_mat.py` (mục "Camera đạo diễn + timeline").

### Camera đạo diễn + timeline

- Mỗi câu lời bình = 2–3 góc máy, mỗi góc 1–2 giây (đối thủ đo lại 16/12: 30–42 lần cắt mỗi phút, góc trung vị 1,5 giây; tập 2:10–2:40 khoảng 80–100 góc). Tạo camera bằng script theo bảng mốc vì số góc nhiều; mốc từng câu lấy từ file giọng, tổng khớp file lời bình.
- Mỗi góc máy là một camera riêng **chạy nhanh với 2 động tác** (mục "Chuyển động camera và nhân vật"): keyframe vị trí đầu/cuối + empty điểm nhìn (Track To constraint), nội suy **Linear** (hoặc chỉ hãm ở key cuối), không Bezier ease-in; **cắt cứng** giữa các góc bằng camera markers (Bind Camera to Markers) hoặc render từng góc riêng rồi ghép. Xen toàn → trung → cận mặt/đạo cụ trong mỗi câu.
- Độ nét (16/12/2026): góc rộng và góc trung tắt DOF hoặc f ≥ 8; chỉ góc cận mặt/đạo cụ mới f 4. Tập Cây Cầu đặt 74/80 góc f 1,8–4 nên nền nhòe, chi tiết chỉ 0,07–0,18.
- Người gần máy nhất thường cao từ nửa khung trở lên (≥40% thời lượng, mục "Người trong khung kiểu kênh mẫu"); mặt nhân vật và đạo cụ chính không nằm trong dải phụ đề 60–76% chiều cao; tiền cảnh che mép khung.
- **Cận mặt đúng cỡ (bài học tập Cây Cầu, 16/12/2026).** Có góc cận sát tới mức đầu rộng hơn cả khung, mắt và miệng rơi xuống 50–70% chiều cao. Phụ đề đè lên mắt, mặt mẹ mất nửa bên, nhìn giống lỗi khung hơn là cố ý (giây 75 "chỉ cần tôi nói không", giây 104 và 111 mẹ khóc). Soi lại cả tập bằng công cụ dưới đây thì ra **12/71 góc lỗi**: 7 góc đầu tràn mép, 8 góc mặt chạm dải phụ đề. Có cả góc kết, nơi chữ đè lên mặt ông thị trưởng. Mắt xem lại cả 12 góc, góc nào cũng lỗi thật. Luật:
  - Đầu không tràn mép trái/phải (bị cắt ≤15% bề ngang đầu).
  - Vùng mắt–miệng (30–85% chiều cao đầu, tính từ đỉnh) nằm trọn trong khung và ở trên dải phụ đề. Mắt nên ở 30–45% chiều cao khung tính từ trên.
  - Muốn cận "đắt" thì đầu cao khoảng 30–45% khung, nâng điểm nhìn cho mặt lên nửa trên. Đừng đẩy máy sát hơn.
  - **Soi trước khi render**: `soi_khung_mat.soi(cam, [đầu các nhân vật])` ở khung 15/50/85% mỗi góc (`cong-cu/soi_khung_mat.py`). Lỗi `TRAN` (đầu tràn mép), `CAT_MAT` (mép cắt vùng mặt), `PHU_DE` (mặt chạm dải phụ đề) thì lùi máy, giảm tiêu cự hoặc nâng điểm nhìn. Chạy thử không cần file: `blender -b --factory-startup -P cong-cu/soi_khung_mat.py -- --tu-thu`. Tập Cây Cầu có sẵn chế độ `--do-khung-mat` trong `quay_cau40.py`.
- Chữ trong thế giới (bảng xếp hạng, biển hiệu): Text object hoặc texture vẽ chữ, phải đọc được trong khung.
- **Đồ của Kay ghi tên Kay** (anh bảo "Sửa nhà ta thành nhà Kay đi", 17/12/2026): viết "NHÀ KAY: 1 TẦNG", không viết "NHÀ TA". Biển đổi số theo truyện thì đo bề ngang chữ với số dài nhất ("NHÀ KAY: 299 TẦNG" rộng 1,31 m, bảng 1,5 m).
- **Đổi chữ hay đạo cụ sau khi đã render**: dò góc nào thấy vật đó bằng `cong-cu/soi_vat_trong_khung.py` (7 thời điểm mỗi góc), rồi chỉ render lại các góc đó. Nhớ chuyển khung cũ ra thư mục khác trước. Tập 2 ra 8/102 góc, render lại mất 7 phút, cả tập thì mất 80 phút.

### Render và bàn giao

- Preview: 540×960, sample thấp, render ảnh mẫu các cảnh chính cho anh duyệt trước.
- Full: Eevee 1080×1920 (máy yếu 720×1280 upscale sau), 24fps; không render 12fps rồi nhân đôi khung: máy luôn chạy nhanh nên sẽ giật. Render chuỗi PNG theo chunk cảnh để lỗi không mất cả video; ghép bằng ffmpeg/CapCut và **xuất đúng 24fps** (không đổi sang 30fps).
- Phụ đề đốt sẵn: dùng `cong-cu/phu_de_cum.py`, hoặc CapCut nếu anh tự ghép. Quy cách: cụm 1–3 chữ theo mốc từng chữ của giọng, chữ thường, trắng đậm viền đen, tâm ở 68% chiều cao, con số và từ mấu chốt tô đỏ, hook hiện khung đầu. **Không đốt nguyên câu** (lỗi tập Cây Cầu). Chấm bằng `phu_de_cum.py kiem` trước khi gửi anh. Nhạc chạy liên tục dưới giọng, dâng ở 20% cuối; không ngắt giữa câu quá 0,2 giây.
- Cấu trúc thư mục mỗi tập: `kich-ban.md`, `loi-binh.wav`, `blender/` (file .blend + assets + textures), `render/`, `am-thanh/`, `CREDITS.txt`, `xuat/`. Thư viện chung (model nhà, cây, đèn, vật liệu, nhân vật chính, mặt, SFX) để riêng, link vào từng tập; set của nơi và nhân vật phụ thì mỗi tập làm mới.
- Ước lượng: tập đầu 2–4 giờ dựng + render nền; tập sau tái sử dụng 45–90 phút dựng. Báo anh thời gian render ước tính sau khi đo 1 khung mẫu, đừng đoán mò.

### Ảnh kênh: ảnh đại diện và ảnh bìa kênh (bài học 16/12/2026)

Anh chê ảnh kênh liên tiếp: "màu tối quá", "áo xanh ko hợp", "a muốn nhân vật giống châu âu da trắng", "mờ quá", "nét hơn đi". Bản cuối anh duyệt ("Duyệt") làm như sau:

- **Kích thước:** ảnh đại diện 800×800, ảnh bìa 2048×1152. Chữ tên kênh nằm gọn trong vùng an toàn 1235×338 ở giữa ảnh bìa.
- **Không xóa phông:** f/16 cho ảnh đại diện, f/22 cho ảnh bìa; Kay lẫn hậu cảnh đều nét. Bản f/1.8 và f/3.2 bị chê "mờ quá".
- **Không sương, không loé:** ẩn khối sương (vật liệu `Suong*`), glare 0. Sương làm ảnh bạc như phủ sữa, lại chậm render gấp 3.
- **Render to rồi thu nhỏ:** ảnh render ra ít nhất 4,5 lần cỡ xuất (ảnh đại diện 3600, ảnh bìa 4608). Đặt `scene.render.filter_size = 0.7` (mặc định 1.5 làm mềm cạnh). Thu nhỏ bằng LANCZOS, rồi làm sắc UnsharpMask(radius 1.0, percent 110, threshold 2). Vẽ chữ sau bước làm sắc. Làm sắc 140% bắt đầu có viền trắng quanh tóc.
- **Sáng mà không bạc:** độ sáng 0,55–0,62, bão hòa 0,45–0,52. Tăng phơi sáng khi còn sương thì ảnh bạc (bão hòa tụt còn 0,28). Bỏ sương trước, rồi mới nâng phơi sáng (+0,45).
- **Đừng kéo bão hòa toàn ảnh để cứu màu:** nâng bão hòa toàn ảnh làm da trắng ngả cam, áo tím ngả xanh dương. Muốn cảnh đậm hơn thì bù ở màu gốc của da và áo (số ở HoSoNhanVat mục 3B.1), rồi render thử và đo lại.
- **Máy ảnh đại diện thấp hơn tâm đầu 0,35 m**, để mắt không bị mái tóc dày che.
- **Đường dẫn ra luôn tuyệt đối** (`pwd -W` trong Git Bash). Blender chạy từ thư mục khác sẽ hiểu `../render/...` theo ổ C, và đã ghi nhầm ra `C:\render\`.
- **Đo trước khi gửi:** chạy `python cong-cu/do_net_anh.py anh-dai-dien.png anh-bia.png`. Phải ĐẠT: độ nét ≥33 ở cỡ xuất (bản duyệt đo ra 39 và 35; bản bị chê 8–21). Công cụ này cũng thu nhỏ và làm sắc: `--thu-nho 800x800 --sac 110 --ra ...`.
- **Gửi anh:** ảnh xem thử (ảnh bìa như trên máy tính + ảnh đại diện cắt tròn to và nhỏ), kèm ảnh phóng to trước/sau mỗi lần sửa nét hoặc màu. Anh tự tải lên YouTube Studio. Bản cũ cất thư mục riêng, không xóa.
- **Muốn đổi màu áo:** gửi bảng 6 màu cắt tròn để anh chọn một lần, đừng đoán từng màu. Anh chọn rồi thì thử 3 sắc của màu đó, chọn sắc đúng tên màu nhất.

## Nhất quán nhân vật (bắt buộc)

- Trước khi dựng bất kỳ cảnh nào, đọc `HoSoNhanVat.md` (hồ sơ nhân vật của kênh, đóng kèm trong gói skill này). Mỗi nhân vật có một bộ nhận diện cố định: kiểu tóc + màu tóc + màu áo + màu quần + phụ kiện + tỉ lệ + kiểu mặt, dùng mọi cảnh mọi tập.
- Chỉ đổi tư thế, vị trí và biểu cảm (bộ mặt decal chuẩn). Cấm hoán đổi màu áo/tóc/phụ kiện giữa các nhân vật, cấm nhân vật phụ mặc trùng màu chủ đạo của nhân vật chính (tím violet của Kay; tập Cây Cầu là xanh rêu), cấm đổi tỉ lệ cơ thể.
- Sao chép nhân vật từ bản gốc chuẩn (master), không sao chép từ bản đã sửa dở của cảnh khác.
- Nhân vật mới phải được thêm hồ sơ + màu áo riêng vào `HoSoNhanVat.md` trước khi dựng.
- Trước khi render full và trước khi đăng: chạy checklist nhất quán ở cuối `HoSoNhanVat.md`, xem contact sheet một lượt chỉ để bắt lỗi lẫn nhân vật. Sai một ô cũng sửa trước khi render.

## Model và tài nguyên có giấy phép (ghi 14/12/2026, sửa 16/12/2026)

> **Sửa 16/12/2026:** ghi chép 14/12 nói đối thủ (Kênh mẫu) dựng bằng Blender và ghi công tài nguyên trong mô tả. Rà lại 103 video ngày 16/12 thì mô tả chỉ có dòng tác giả, không có ghi công nào, nên việc họ dùng gì là **chưa kiểm chứng**. Mục này giữ lại làm danh sách nguồn tài nguyên có giấy phép cho chính kênh mình; kỷ luật giấy phép và ghi công vẫn giữ nguyên.

### Nên dùng gì

- **Model 3D từ Sketchfab**, giấy phép CC BY (ghi công tác giả trong mô tả). Dùng cho: cây/cảnh vật, đạo cụ, chi tiết môi trường, có thể cả tóc/phụ kiện nhân vật.
- **Vật liệu/texture CC0 từ Poly Haven và ambientCG**: gỗ, đá, đất, cỏ, mái, vải... kèm bản đồ bump/roughness thật.
- **Gói mặt decal** (face decal pack): mặt nhân vật blocky nhiều biểu cảm dán lên đầu, đổi theo cảnh.
- **SFX từ Mixkit, Sonniss, OpenGameArt**: gió, lửa cháy, bước chân, tim đập, chuông...
- **Animation trong Blender** do họ tự làm: nhân vật có khung xương (rig), đi bộ, giơ tay, quay đầu — chuyển động rõ ràng, không đứng yên. Anh đã chê bản chuyển động nhẹ "ko thấy di chuyển", nhưng cũng chê bản 8 biên độ lố (nhảy/xoay/vẫy tay) là "chuyển động ngu": chuẩn là rõ ràng mà tự nhiên như người thật — chân ~30° từ hông, tay ~20° ngược chân, đuốc gắn vào tay, cấm nhảy nhót/xoay vòng. Chi tiết mục 7 `GU-CUA-ANH.md`.

### Cách tìm, tải, kiểm tra giấy phép, ghi công

1. **Sketchfab** (sketchfab.com): lọc Downloadable + license CC0/CC BY. Ưu tiên CC0 (không cần ghi công, vẫn nên ghi). CC BY bắt buộc ghi tên tác giả + link model trong `CREDITS.txt` và mô tả video. Tránh model "Editorial"/không rõ giấy phép. Tải định dạng glTF/FBX, kiểm tra số polygon (ưu tiên low-poly cho Eevee), texture kèm theo.
2. **Poly Haven** (polyhaven.com): toàn bộ CC0. Tải texture 1K–2K (đủ cho khung dọc), lấy đủ diffuse + normal/bump + roughness. Model CC0 ở đó cũng dùng được (đèn lồng, thùng, cây bụi...).
3. **ambientCG** (ambientcg.com): CC0, mạnh về vật liệu bề mặt (đất, đá, gỗ, vải, mái).
4. **Mixkit / Sonniss / OpenGameArt**: SFX; kiểm tra giấy phép từng file, Sonniss thường royalty-free kèm điều kiện, ghi nguồn vào `CREDITS.txt`.
5. **Mặt decal**: tự vẽ bộ mặt PNG trong suốt theo hồ sơ nhân vật (thường/sợ/buồn/cười/nhắm/mù) hoặc dùng gói decal có giấy phép rõ; mặt phải khớp `HoSoNhanVat.md`, không dùng mặt nhân vật của đối thủ.

### Nên tải gì cho từng hạng mục

- **Nhân vật:** tóc mesh kiểu kho avatar Roblox, quần áo hiện đại (áo thun, hoodie, quần jean, giày thể thao), phụ kiện (túi, mũ, khăn), giữ thân blocky và màu áo đúng hồ sơ; rig khung xương đơn giản để đi bộ/vung tay/quay đầu/khâu vá.
- **Nhà/phố (thị trấn Roblox hiện đại):** nhà gạch nhiều tầng, nhà ván sơn màu, cửa hàng có biển, đèn đường, vỉa hè, sạp chợ mái sọc, xe, cột điện.
- **Cây/cảnh vật:** cây low-poly có tán lá thật, bụi cây, dương xỉ, sậy/cỏ instancing, đá, hàng rào.
- **Đạo cụ:** đèn lồng, thùng/hộp gỗ, bàn ghế chợ, giếng, bảng gỗ, đuốc.
- **Vật liệu:** gạch, gỗ ván, đá lát, bê tông, ngói, cỏ, đất (mái lá, rơm chỉ khi truyện cần) — vân đơn giản kiểu Roblox, luôn kèm bump/roughness, tint theo ánh sáng của tập (ban ngày là mặc định).
- **Âm thanh:** gió, dế, lửa cháy, bước chân bùn, nước xèo, tim đập, gà gáy bình minh, chuông tro trắng.

### Kỷ luật thư mục và ghi công

- Thư viện chung: `assets/models/`, `assets/textures/`, `assets/faces/`, `assets/sfx/`, mỗi file kèm dòng trong `CREDITS.txt`: tên tài nguyên — tác giả — nguồn (link) — giấy phép — ngày tải.
- Không dùng tài nguyên không rõ giấy phép. CC BY thiếu ghi công là không được đăng.
- Tái sử dụng thư viện giữa các tập nhưng sắp xếp lại thành bối cảnh mới (mỗi tập một khác, cùng kiểu đẹp).

## PC của anh có card đồ họa — đường render full chính (14/12/2026)

Anh xác nhận: **PC Windows của anh có card đồ họa (GPU)**. Điều này đổi đường render:

- **Render full làm trên PC của anh bằng Blender + Claude Code**: Eevee chạy GPU thật thường dưới 1 giây/khung, cả tập 2:40–4:43 chỉ khoảng 1–2 giờ hoặc ít hơn. Đây là đường chính cho bản full.
- **Máy phụ (CPU, không GPU) chỉ render preview/cảnh mẫu** (đo thật ~25–75 giây/khung ở 540×960 tùy độ chi tiết); không render full trên máy phụ trừ khi anh đồng ý chờ qua đêm.
- Cài đặt GPU trong Blender: Edit → Preferences → System → Cycles Render Devices chọn CUDA/OptiX (NVIDIA) hoặc HIP (AMD); Eevee tự dùng GPU. Render 1080×1920, 24fps (hoặc 12fps nhân đôi khung nếu cảnh chậm), chuỗi PNG theo chunk cảnh, motion blur nhẹ, bloom/compositor bật.
- Quy trình: Claude dựng file `.blend` + script → anh mở trên PC, Claude Code điều khiển Blender render → ghép phụ đề/nhạc bằng CapCut/ffmpeg.

## Hồ sơ tổng hợp dự án (rà soát 14/12/2026, không được thiếu)

- **Người và cách xưng hô:** anh Cầy, giao tiếp tiếng Việt, xưng anh/em, anh tự xưng "a". Anh muốn làm sẵn file/sản phẩm để duyệt, không thích bài giảng dài; mỗi lần một quyết định rõ ràng.
- **Máy và tài khoản của anh:** Windows (chưa rõ phiên bản) **có card đồ họa**.
- **Gu kịch bản:** phải thật **thối não**: "Ở [nơi của tập] này," + luật lệ phi lý có con số ngay giây 0, luật phụ ≤12 giây, khủng hoảng ~45%, gỡ nút 55–65% bằng điểm yếu của Kay, kết ấm vòng lại chi tiết đầu (sửa 16/12/2026, khung ở mục "Chuẩn đo được"). Chuẩn format 9:16, 650–800 chữ, 2:10–2:40, phụ đề 1–3 chữ ở 68% chiều cao. Truyện gốc 100%, chỉ học quy trình/kỹ thuật của đối thủ kênh mẫu.
- **Tập đang dựng "Cánh Đồng Bù Nhìn Sương":** kịch bản anh gửi 14/12/2026, thực tế **1.039 chữ**, giọng đọc **282,7 giây (4:43)**, nhạc 285,3 giây. Tài sản: kịch bản `KichBan_CanhDongBuNhinSuong.md`; giọng `roblox-map/bu-nhin/narration.mp3`; nhạc `roblox-map/bu-nhin/music.wav`; Blender `roblox-map/bu-nhin/blender/bu_nhin*.blend` + `build_scene*.py` + `tex/` + `models/` + `CREDITS.txt`; preview `MapBuNhin-preview-blender*.jpg`, clip chuyển động `MapBuNhin-sample-animation-v4.mp4`. Chưa có MP4 hoàn chỉnh, chưa bản preview nào được anh duyệt (anh chê liên tục "chưa đẹp, nâng cấp nữa đi em").
- **Render:** máy phụ CPU đo thật 25–75 giây/khung ở 540×960, chỉ làm preview; render full trên PC GPU của anh qua Claude Code + Blender Eevee, khoảng 1–2 giờ/tập.
- **Chưa rõ (không tự bịa):** phiên bản Windows, model card đồ họa, tên kênh YouTube, anh đã cài bộ skill này chưa, CapCut đã cài chưa.

## Bài học từ hướng dẫn Haros (cập nhật 15/12/2026, bỏ phần Studio 16/12/2026)

Nguồn: kênh Haros Short, loạt "Cách Làm Phim Roblox 'Ở Thế Giới Này'". Haros dựng bằng Roblox Studio; kênh mình chỉ giữ phần hồn (kịch bản, giọng, nhạc) và bỏ toàn bộ phần dựng Studio (kết nối MCP, đồ Creator Store, biển hiệu SurfaceGui, rig R6/Toolbox). Chỉ học kỹ thuật, không sao chép truyện/lời thoại/giọng của bất kỳ kênh nào. So sánh đầy đủ: `QuyTrinh-DoiThu-RobloxKeChuyen.md`.

### Phần hồn: kịch bản, giọng, nhạc (phần 1)

- **Cấu trúc 8 hồi của Haros (chỉ tham khảo; kênh mình theo khung 8 bước ở mục "Chuẩn đo được": luật ở giây 0, kết ấm):** 0–5s hook lấy câu sốc từ cao trào; 5–30s mở luật lệ lạ + 2 ví dụ đời thường; 30–60s luật lệ đánh vào nhân vật chính/gia đình; 60–90s leo thang/áp lực thời gian; 90–120s nhân vật hành động trong bối cảnh siêu thực; 120–150s twist lộ sự thật sau luật lệ; 150–160s kết ám ảnh/cảm xúc lặp lại câu hook.
- **Kịch bản viết 3 cột:** [Thời gian] – [Lời thoại] – [Góc máy & biểu cảm]. Cột góc máy/biểu cảm viết ngay từ khâu kịch bản giúp dựng cảnh và chuyển động khớp lời bình, đỡ sửa sau.
- Haros mở bằng câu sốc lấy từ đoạn cao trào cuối truyện. **Kênh mình không làm vậy**: đối thủ mở bằng luật ở giây 0 (14/15 video), nên câu đầu là "Ở [nơi của tập] này," + luật có con số.
- **Giọng đọc AI miễn phí:** TTSMaker (hoặc chức năng đọc chữ thành giọng của CapCut) → chọn **Tiếng Việt** → giọng **"Nam Minh"** (trầm, hợp kinh dị/bí ẩn) → tốc độ **1.15** cho nhịp dồn dập → tải file giọng về. Giọng này rất nhiều kênh dùng nên dễ trùng. Không giả giọng kênh khác. **Kênh mình (16/12/2026):** anh đã chê Nam Minh x1.15; giọng chính xem `GU-CUA-ANH.md` mục 5. Mọi giọng phải qua tiêu chí "Giọng" ở mục "Chuẩn đo được" (đo x1.15: lúc nói 5,8 chữ/giây nhưng tỉ lệ có tiếng chỉ 0,58 vì ngắt nhiều).
- **Nhạc nền:** Haros dùng bài **"TEMPOREX – Numbers"** cho mọi video kiểu này. Trước khi dùng phải kiểm tra quyền sử dụng/Content ID của bài; ghi nguồn trong CREDITS.txt, nhạc nhỏ hơn giọng khoảng 12 dB (mục "Âm thanh"). Anh đã chốt dùng bài này cho kênh (16/12/2026, xem nhật ký `GU-CUA-ANH.md`).
- **Phụ đề nhảy chữ:** cụm 1–3 chữ theo mốc từng chữ của giọng, tâm ở 68% chiều cao (chuẩn ở mục "Phụ đề đốt sẵn").

### Đánh giá chất lượng và hướng đi

- Haros tự nhận bản Studio làm miễn phí của họ còn xấu (khối không nét, thiếu đèn), chỉ đẹp lên một phần sau khi thêm ánh sáng/độ nét, chưa đủ cạnh tranh. → Kênh mình chỉ dựng bằng Blender.
- **Học khung, không học lõi:** lấy cấu trúc đã chứng minh, nội dung tìm hướng ít người làm ở Việt Nam (kinh dị dân gian, lịch sử) và viết truyện gốc; tránh bị khán giả chê sao chép như một số bình luận dưới video hướng dẫn.
