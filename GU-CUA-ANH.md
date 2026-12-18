# Gu của anh Cầy — đọc file này TRƯỚC khi làm bất cứ việc gì

File này ghi lại chuẩn "đẹp" và cách làm việc mà anh Cầy đã thể hiện qua nhiều vòng duyệt/chê thật (14/12/2026). Anh đã chê "chưa đẹp" ít nhất 7 lần liên tiếp với các bản preview khác nhau. Đừng lặp lại những lỗi đó. Khi phân vân giữa "nhanh" và "đẹp", chọn **đẹp**. Khi phân vân giữa "tự quyết" và "hỏi anh", gửi cảnh mẫu cho anh duyệt.

## 1. Chuẩn đẹp của anh (checklist bắt buộc trước khi gửi cảnh mẫu)

Mỗi cảnh mẫu gửi anh phải đạt TẤT CẢ các điểm sau. Thiếu một điểm = chưa gửi, tự sửa trước.

- [ ] **Sáng và đọc rõ:** nhân vật, mặt, đạo cụ chính nhìn rõ ngay ở kích thước điện thoại. Không tối om, không bệt màu.
- [ ] **Nhân vật to trong khung:** nhân vật chính chiếm phần lớn khung hình dọc, mặt rõ, không bị mái nhà/cổng/cột che mất nửa khung.
- [ ] **Ban ngày là mặc định (sửa 16/12/2026):** cảnh ngày nắng sáng, bóng mềm, độ sáng trung bình 0,43–0,55 (10 video nhiều view nhất của kênh mẫu đều là cảnh ngày sáng). Cảnh đêm chỉ khi truyện cần: đèn lồng/đuốc vàng ấm chiếu rõ nhân vật trên nền đêm xanh, độ sáng ≥0,2.
- [ ] **Chiều sâu, không sương (sửa 16/12/2026):** có tiền cảnh – trung cảnh – hậu cảnh bằng đồ vật, không phẳng lì như tranh dán. Ban ngày không sương; sương chỉ khi truyện cần, thật mỏng, ở hậu cảnh xa.
- [ ] **Vật liệu thật:** gỗ, mái lá, rơm, đất, cỏ có vân và độ nhám; không màu trơn phẳng kiểu hộp sơn.
- [ ] **Chi tiết dày:** nhà có hiên/cột/viền mái/cửa sổ sáng, đường có đá lát/đèn, ruộng có sậy/cỏ. Cảnh trống trơn = xấu.
- [ ] **Màu sâu nhưng tự nhiên:** đèn ấm rõ, nền đêm xanh teal nhẹ; độ bão hòa trung bình 0,42–0,50, trung vị cả tập 0,44–0,47 (Kênh mẫu đo được 0,39–0,50; tập 2 ra 0,486 bị thấy rực hơn kênh mẫu). Không phủ xanh dương đặc toàn khung (set đợt 1 tập Cây cầu bão hòa 0,85–0,9 bị chê). Không màu cát bệt, không nắng vàng chói rửa hình.
- [ ] **Khung hình như trong video:** ảnh mẫu gửi anh phải là khung sẽ có trong video: cận hoặc trung cảnh, nhân vật hoặc đạo cụ chính chiếm 1/2–2/3 khung, ống kính 50–85 mm; góc cận mới mờ nền nhẹ, góc rộng và góc trung nét hết (sửa 16/12/2026). Tối đa 1 ảnh toàn cảnh mỗi đợt, và toàn cảnh cũng phải có nhân vật. Cảnh đêm: độ sáng trung bình từ 0,2 trở lên, phần gần đen dưới 35% khung.
- [ ] **Kiểu game Roblox, không kiểu phim (sửa 16/12/2026):** nét, nắng gắt, bóng đổ rõ, trời xanh mây trắng; không bloom phủ hình, không vignette, không chỉnh màu xanh–cam. Giữ góc máy thấp, khung tiền cảnh; không góc máy phẳng ngang tầm mắt kiểu chụp kiểm tra.
- [ ] **Bối cảnh xinh như kênh mẫu (16/12/2026):** đo bằng `cong-cu/do_boi_canh.py` ra tương phản ≥0,20, chi tiết ≥0,21; tập có 10–15 nơi; mỗi luật có 1 vật mang chữ; mỗi đạo cụ chính có 1 góc cận (mục "Bối cảnh kiểu game Roblox" trong SKILL.md).
- [ ] **Không xuyên, không che (16/12/2026):** không ai xuyên người khác, tường, cửa, cột hay đạo cụ; người đang làm việc chính không bị ai đứng che. Soi bằng `cong-cu/soi_xuyen.py` trước khi render 1080 (mục "Chống xuyên và che" trong SKILL.md).

- [ ] **Ảnh tĩnh phải nét (16/12/2026):** ảnh kênh, thumbnail, ảnh mẫu đều nét từ nhân vật tới hậu cảnh, sáng, màu trong. Đo bằng `cong-cu/do_net_anh.py`: sáng 0,55–0,62, nét ≥33 (mục "Ảnh kênh" trong SKILL.md).
- [ ] **Nhân vật da trắng (16/12/2026):** da trắng hồng kiểu châu Âu, không ngả cam. Kay mặc hoodie tím violet (HoSoNhanVat mục 3B.1).

### Ví dụ KHÔNG ĐẠT (anh đã chê thật, cấm lặp lại)
- Tập 4 "Cái ghế đi theo" (17/12/2026): "Tập 4 nhân vật chưa biểu lộ cảm xúc lúc nói mặt bị đơ ra", rồi nói rõ "mặt ko biểu lộ đc cảm xúc". Mặt cũ: miệng là vạch nhỏ, mắt nhỏ so với đầu, mái tóc che lông mày, ở cỡ điện thoại mọi mặt gần như giống nhau. Luật: **mặt decal phải tự biểu lộ cảm xúc rõ ở cỡ điện thoại (lông mày góc rõ, mắt và miệng đổi hình, dấu phụ), mặt phẳng đơ là lỗi.**
  - Lông mày dày, nằm dưới mép mái tóc, góc rõ: giận chụm xuống chữ V, buồn nâng đầu trong, ngạc nhiên nâng cao, quyết tâm phẳng thấp.
  - Mắt đổi hình: tròn to khi sợ hoặc ngạc nhiên, cong khi cười, khép nửa khi nghi; luôn có lòng trắng và đốm sáng.
  - Miệng to (bộ v2 phóng 2,4 lần): chữ O, cười há có răng, trễ xuống, mím thẳng, lượn sóng.
  - Dấu phụ: má hồng, giọt mồ hôi, nước mắt, dấu giận, vạch đỏ ngượng.
  - Kiểm: render bảng mặt cỡ điện thoại, đưa Fable 5.2 đoán mù từng mặt; mặt nào đoán sai thì vẽ lại. Bộ v2 tập 4: 21/24 đúng lượt đầu, sửa "quyết tâm" (bị đọc thành giận) cho khác hẳn. Mặt "thường" đọc thành "cười" là chấp nhận (mặt Roblox mặc định là cười).
  - Khi nói: miệng mấp máy theo giọng, chớp mắt 3–5 s một lần, đầu nghiêng hoặc gật nhẹ.
- Tập 5 (17–18/12/2026), bản 1080 đã qua hết công cụ đo: "có nhiều người và vật bị lơ lửng", "m đéo dùng quy trình check soát à". Bốn khung anh gửi: Na cúi người chân lún 27 cm như cụt chân; chú Tâm chân lún 16 cm vào sàn thuyền, thân như tách khỏi chân; Kay hét đầu nghiêng ngửa lộ khe cổ; Na ngập tới đầu mà Kay chỉ ngập mắt cá, như đứng trên mặt nước. Còn gửi khi chuyển động mới 6/8. Luật: `soi_cham_san.py` + bước soát cuối `soat_cuoi.py` (SKILL.md).
- Tập 5 bản xem (17/12/2026 khuya): "m chuyển mặt kiểu gì đấy như là m thay mặt vậy", "sao m chuyển mặt t thấy cả m cắt ra thay vào vậy". Mắt, lông mày nhảy khi nói và đổi biểu cảm một nhát giữa góc; thêm `soi_doi_mat.py` (SKILL.md mục "Đổi mặt không lộ"). Anh chê tiếp: "còn biểu cảm khuôn mặt kênh mẫu làm rất tự nhiên ko như em thay mặt", chớp mắt che cũng "ko phải", mà "lúc đổi biểu cảm như kiểu xoay mặt ý". Em thử đổi ảnh ở đỉnh cú quay đầu, anh lại bỏ (23:41): "biểu cảm khuôn mặt ko đc xoay xoay như thay mặt mà phải làm biểu cảm giống như thật ko xoay mặt". Chốt (17/12): mỗi góc một biểu cảm, đổi ở điểm cắt, giữa góc chỉ đổi miệng. 18/12 02:59 anh bỏ luật đó: "biểu cảm bị sượng ... m ko cho thay đổi biểu cảm à lúc thay thì lại xoay mặt lúc bảo sửa thì để sẵn mặt chỉ để im". Chốt mới: biểu cảm đổi ngay trong góc theo lời, chuyển dần như thật (không thay một nhát, không xoay đầu), mặt luôn có chút sống (SKILL.md mục "Biểu cảm đổi tự nhiên ngay trong góc"). Cùng lúc anh bắt lại ở bản Studio: "giây 64 nhân vật áo hồng lơ lửng, màu vẫn bị loang, bụi xuyên người": công cụ phải chạy thật trên cả tập, nộp nhật ký soi.
- Bản yêu cầu nhân vật anh chốt 17/12/2026 23:41 (ảnh mẫu kiểu kênh mẫu): không cổ, đầu dính liền thân; tay chân liền khối không gập; trang phục kể cả váy dính liền thân không lộ ra ngoài; "màu của bộ phận này ko đc loang vào bộ phận khác cái này a rất ghét"; tay chân phẳng lì không vân; tóc đúng mẫu, không bay lệch như tóc giả (23:51 anh đính chính: "a vẫn muốn tóc như cũ ko dính vào đầu và ko có cổ", tức giữ khối tóc 3D như cũ); giày dép đẹp hơn; trang phục đổi theo từng tập; "khi nhân vật đứng im không làm gì thì đừng cử động đừng thái quá". SKILL.md mục "Khối nhân vật kiểu Roblox".
- Tập 5 (17/12/2026 khuya), so với kênh mẫu: "a muốn làm tay như video của kênh mẫu một khối thôi ko bẻ nữa", "a ko muốn khối bị loang màu sang nhau" ("màu của mình bị loang, kênh mẫu thì ko"), "sửa lại dáng đi cũng giống kênh mẫu kiểu roblox ý ko gập chân". Tay, chân mỗi bên một khối thẳng; đi bằng đung đưa cả chân từ hông; mỗi khối một màu phẳng, ranh giới sắc. Anh nói rõ thêm: "tay chỉ chia ra màu quần áo với màu tay thôi ko cần mấy các vệt vệt vân vân ở tay"; "chân thì chia ra nếu mặc quần thì sẽ có màu quần và giày dép, nếu mặc váy thì màu váy rồi da chân xong đến giày dép"; "màu của từng bộ phận ko đc chèn sang nhau". Thêm `soi_khoi.py` (SKILL.md mục "Khối nhân vật kiểu Roblox").
- 18/12/2026, bản thử tập 5: "quần áo dính liền thân nó như là chân vẫn bị loang màu giây 15 đến 17 nhân vật nữ bị lag à mà giật giật len trời xong lại rơi xuống như bị lag". Người không được giật dù chỉ vài khung (đo từng khung bằng `soi_giat.py`, SKILL.md mục "Người không giật, không lag"); vệt loang ở chân do Fast GI của Eevee, tắt đi. Anh cũng dặn váy dính người nhưng vẫn nhìn ra váy, đầu không chèn vào áo ("như kiểu cũ chặt phần cổ dán vào thân").
- 18/12/2026, bản 360p tập 5 (qua hết bảng soát mà vẫn lọt): "cay xuyên nhau nằm xuyên võng budi xuyên chân tây có cầm thước đâu, bạt đau kinh không khí à lỗi vãy bị chia đôi kìa". Không ai, không vật nào xuyên nhau, kể cả nằm trên võng và đứng giữa bụi cây; lời nhắc đồ gì thì đồ phải có và nằm trong tay, không giơ tay cầm không khí; váy là một khối, không chia đôi theo hai ống chân. Đo bằng `soi_xuyen.py` (mỗi 6 khung), `soi_cam_do.py`, `soi_khoi.py` (`VAY_CHIA`).
- Tập 5 bản 360p (17/12/2026 tối), sau khi bảng soát cuối đã ĐẠT: "tại sao đầu lại rời cơ thể", "m có check lối ko". Lỗi lọt đầu tiên của bước soát cuối; thêm `soi_dau_than.py` (SKILL.md mục "Đầu liền thân").
- Tập 2 "Nhà cao người thấp" (17/12/2026), sau khi anh đã duyệt hình:
  - "Câu nói ý": anh hỏi câu mở nói gì vì không nghe rõ lời; píu/vút/bụp to gần bằng giọng (chỉ nhỏ hơn 1–4 dB). Luật: tiếng động nhường giọng ≥8 dB (SKILL.md mục "Âm thanh").
  - "Check lại nhạc nền của kênh mẫu đi sao a thấy nhạc to hơn của a mà", "Nhạc nền của kênh mẫu to hơn a": nhạc mình dưới giọng 18 dB, kênh mẫu khoảng 12 dB. Luật: nhạc dưới giọng khoảng 12 dB, đo bằng `do_tieng.py nhac`.
  - "Sửa nhà ta thành nhà Kay đi": biển trong nhà ghi "NHÀ TA: 1 TẦNG". Luật: đồ của Kay ghi tên Kay.
  - "so sánh khuôn mặt của a và các biểu cảm luôn mặt và các hành động nhân vật", rồi "Thua thì cập nhật skill để bằng kênh mẫu đi": mặt mình to rõ hơn kênh mẫu nhưng không có mặt cực ở cao trào (Kênh mẫu 7 góc), gần như không có dấu truyện tranh, đầu luôn thẳng, dân chung một mặt cười, hành động tay gần ít, không góc nào hai người chạm nhau, nhiều góc đứng thẳng tay buông. Luật ở SKILL.md mục "Mặt cực, vai phụ và hành động kiểu kênh mẫu"; chấm bảng chia cảnh bằng `cong-cu/soat_chia_canh.py`.
- Ảnh kênh làm lại với Kay avatar (16/12/2026 chiều), anh chê 5 lần liền:
  - "màu tối quá": đo ra sáng 0,52;
  - "a muốn nhân vật giống châu âu da trắng": da đang màu cam;
  - "áo xanh ko hợp": hoodie rêu ô liu;
  - "mờ quá": xóa phông f/1.8 + sương + loé, đo ra nét 12–16;
  - "nét hơn đi": sau khi bỏ sương mới được nét 18–21.
  Bản anh duyệt: sáng 0,58, nét 35–39, da trắng hồng, áo tím (chi tiết ở mục "Ảnh kênh" trong SKILL.md).

- Người xuyên người, tay xuyên cửa, khách đứng che người đang cân. Anh chê: "Người xuyên người, đang cân sao lại che, mẹ xuyên cửa à… Tay mẹ sao xuyên đc cửa" (tập Cây Cầu bản 2.1, 16/12/2026).
- Ông Sáu vác bao đi mà ghế đẩu đi theo, chân vẫn co như đang ngồi. Anh hỏi: "Sao đi lại có ghế". Mẹ nằm nổi trên giường; anh hỏi: "Mẹ lơ lửng à". Cả hai ở tập Cây Cầu, 16/12/2026; cách tránh ghi ở mục "Lỗi kỹ thuật đã gặp ở tập Cây Cầu" trong SKILL.md.
- Cảnh tối om, nhân vật chìm vào nền → anh chê "map hơi xấu và tối".
- Tự soát tập Cây Cầu sau khi xong (16/12/2026); anh duyệt ghi vào skill ("Ghi vào skill"):
  - phụ đề đốt nguyên câu 2–3 dòng, không tô đỏ;
  - đoạn lũ đêm tối liền 40 s, cả tập tối 50% thời lượng;
  - cận mặt sát tới mức đầu tràn khung, phụ đề đè lên mắt (giây 75, 104, 111; soi cả tập ra 12/71 góc lỗi, kể cả góc kết đè lên mặt ông thị trưởng).
  Cách tránh và công cụ đo: SKILL.md mục "Phụ đề đốt sẵn", "Cảnh đêm / chạng vạng", "Camera đạo diễn + timeline".
- Hình phẳng, khối hộp trơn, không vân vật liệu → "sao xấu thế mà nó đẹp thế e".
- Nắng chiều vàng chói làm cả cảnh bệt màu cát; vân vải kẻ ô hiện rõ trên áo/da.
- Bù nhìn mặt người dễ thương má hồng, mắt khâu X + miệng răng trông như đầu lâu; mũ bù nhìn to màu cam chói.
- Mặt nhân vật rối: lông mày + mũi + miệng chồng nhau trông như ria mép, mắt đóng khung trắng.
- Nhân vật nhỏ trong khung, cảnh bị mái cổng/cột che nửa khung hình.
- Set đợt 1 tập "Cây cầu bốn mươi cân" (16/12/2026) → anh chê "chưa đẹp": 5 ảnh toàn cảnh rộng, không người (trừ một cậu bé khối thô), phủ xanh dương đặc, vật liệu thủ tục. Đo được: độ sáng trung bình 0,12–0,2; góc giữa cầu/nhà mẹ 40–58% khung gần đen; bão hòa 0,85–0,9; quả cân gần ống kính nhòe thành cục.
- Màu nhân vật phụ/bù nhìn nền trùng màu nhận diện của nhân vật chính (tím/đỏ/teal lẫn nhau).
- Cây "kẹo mút", lửa là nón/khối phát sáng đơn giản, sậy/cỏ phình thành khối hộp.

### Ví dụ ĐẠT (hướng anh muốn, tiệm cận video mẫu)

- Cảnh đêm (khi truyện cần): đêm xanh sâu + đèn lồng ấm + đom đóm/tro bay; sương chỉ khi truyện cần, mỏng (sửa 16/12/2026).
- ~~Nhân vật blocky mặt đơn giản dễ thương (mắt oval đen + điểm sáng, miệng cười nhỏ)~~ (thay 16/12/2026: avatar Roblox hiện đại, mặt Roblox cổ điển to, biểu cảm rõ — xem mục 3), to rõ trong khung, viền sáng tách nền.
- Bù nhìn mặt rơm khâu chỉ ma mị (mắt nút, miệng khâu), áo tơi nâu rơm, nón lá trầm.
- Set chi tiết: đình, bảng xếp hạng, nhà mái lá cửa sổ sáng, dây đèn, ruộng nước phản chiếu.
- Khung hình kênh mẫu (đo 16/12/2026): phần lớn là cận/trung cảnh. Nhân vật kiểu avatar Roblox (tóc mesh, lông mày biểu cảm, áo có nếp) chiếm nửa khung, đứng cạnh đèn dầu ấm; gỗ có vân thật, nền xóa phông. *(Đo lại 16/12/2026: góc rộng và góc trung của kênh mẫu nét hết, chỉ một số góc cận mờ nền nhẹ.)* Cảnh ngày sáng 0,36–0,57, bão hòa 0,4–0,58. Cảnh đêm của họ vẫn tối (0,11–0,27) nhưng luôn có nhân vật hoặc đạo cụ to được đèn ấm chiếu rõ.
- Chuẩn so sánh duy nhất: video mẫu của đối thủ. Chưa tiệm cận thì nói thẳng còn thiếu gì, không tự khen "đẹp rồi".

## 2. Mỗi tập một khác, cùng một kiểu đẹp

Anh chốt ngày 14/12/2026: **"mỗi lần 1 khác nhưng mà kiểu đẹp"**. Mỗi tập phải khác tập trước để người xem không nhàm, nhưng chất hình phải giữ nguyên một kiểu đẹp để nhìn là nhận ra kênh của anh. Khác ở nội dung và bối cảnh, không khác ở chuẩn đẹp.

### Cố định mọi tập (không được đổi)

- **Kiểu hình:** sáng, đọc rõ, **ban ngày là mặc định** (độ sáng 0,43–0,55, bão hòa 0,42–0,50); người to trong khung ≥40% thời lượng (mục "Người trong khung kiểu kênh mẫu" của SKILL.md); cảnh đêm chỉ khi truyện cần, đèn ấm trên nền đêm xanh, độ sáng ≥0,2. Không tập đẹp tập xấu, không hạ chuẩn.
- **Kiểu game Roblox và chiều sâu (sửa 16/12/2026):** nét, nắng, trời xanh mây, không sương ban ngày; tiền cảnh – trung cảnh – hậu cảnh bằng đồ vật; tương phản ≥0,20, chi tiết ≥0,21 (mục "Bối cảnh kiểu game Roblox" trong SKILL.md).
- **Vật liệu thật, chi tiết dày:** vân gỗ/đất/vải/rơm, set có lớp trang trí, không khối hộp trơn phẳng.
- **Nhân vật to, đọc rõ** trong khung dọc, mặt rõ, không bị vật tiền cảnh che.
- **Nhất quán nhân vật tái xuất hiện:** nhân vật quen thuộc giữ nguyên model, tóc, màu áo, phụ kiện mọi tập (xem mục 3 và `HoSoNhanVat.md`). Mỗi tập vẽ thêm ít nhất 3 nhân vật mới, khác hẳn nhau và khác người của tập trước (anh chốt 17/12/2026, chi tiết `SKILL.md` mục "Nhân vật blocky"); nhân vật mới vẫn cùng phong cách avatar Roblox hiện đại, mặt dán kiểu Roblox cổ điển to, biểu cảm rõ (mục 3).
- **Phụ đề một kiểu:** chữ trắng đậm viền đen, chữ thường, cụm 1–3 chữ, tâm ở 65–72% chiều cao, con số và từ mấu chốt tô đỏ, khớp mốc từng chữ của giọng, hook hiện từ khung đầu.
- **Cấu trúc truyện một công thức:** khung 8 bước ở mục "Chuẩn đo được" của `SKILL.md`: "Ở [nơi của tập] này," + luật ở giây 0 → luật phụ ≤12 giây → khủng hoảng ~45% → gỡ nút 55–65% → kết ấm vòng lại chi tiết đầu truyện.

### Thay đổi mỗi tập (bắt buộc khác)

- **Truyện và luật lệ kỳ lạ:** luật mới, con số/điều kiện mới, twist mới. Không kể lại truyện cũ đổi tên.
- **Địa điểm/set (sửa 17/12/2026):** **mỗi tập một nơi khác nhau** (anh: "mỗi tập sẽ là 1 nơi khác nhau cho đa dạng"); mỗi tập đi qua 10–15 góc, khu vực trong nơi đó. Không quay lại nơi của tập trước. Danh sách nơi đã dùng ở `SKILL.md` mục "Bối cảnh và câu mở".
- **Đạo cụ gài và vật chủ đạo:** mỗi tập một đạo cụ trung tâm riêng (kim chỉ, đèn lồng, vé tàu, chiếc gương...).
- **Sinh vật/đối thủ của tập:** bù nhìn, người đá, bóng ma, tượng... hình dáng và cách hù dọa khác nhau.
- **Màu nhấn (accent):** một màu chủ đạo riêng cho tập (vàng rơm, xanh ngọc, đỏ đèn lồng, tím sương...) để phân biệt tập, nhưng vẫn nằm trong kiểu hình chung của kênh.
- **Góc máy và bố cục:** đổi điểm nhìn, tiền cảnh, cách mở cảnh; không dùng lại đúng khung hình tập trước.

### Cấm sao chép chính mình

- Dùng lại **thư viện tài nguyên** (model nhà, cây, đèn, vật liệu) thì được và nên làm cho nhanh, nhưng không quay lại nơi và bố cục tập trước: mỗi tập đổi nơi, đạo cụ chủ đạo, màu nhấn, điểm sáng, góc máy và nhân vật phụ.
- Kiểm tra trước khi gửi cảnh mẫu: đặt cạnh ảnh tập trước, nếu nhìn như cùng một cảnh thì chưa đạt — sửa bố cục/màu nhấn/đạo cụ chủ đạo trước.
- Khác nhưng vẫn đẹp: tập mới lạ đến đâu cũng phải qua đủ checklist chuẩn đẹp ở mục 1. "Khác" không phải lý do để tối, phẳng hay sai nhân vật.

## 3. Luật nhân vật nhất quán (không được sai người)

Chi tiết đầy đủ ở `HoSoNhanVat.md` — đọc và đối chiếu từng cảnh trước khi gửi. Tóm tắt luật cứng:

- **Kiểu nhân vật (anh chốt 16/12/2026: "Đổi avatar Roblox"):** avatar Roblox hiện đại, thân khối Roblox chuẩn lộ rõ; mặt dán kiểu Roblox cổ điển, to, biểu cảm rõ; đồ thường ngày hiện đại kiểu game (áo thun, hoodie, áo khoác, quần jean, giày thể thao); tóc theo kiểu kho avatar Roblox. Giữ màu nhận diện từng người (Kay: da trắng hồng, hoodie tím violet từ 16/12/2026 chiều, túi chéo, tóc đen; tập Cây Cầu còn hoodie xanh rêu). Nhân vật mới mặc định da trắng kiểu châu Âu (anh nói "a muốn nhân vật giống châu âu da trắng"). Không mặc áo bà ba, áo dài khăn đóng, áo the khăn xếp, nón lá; không mặt mắt chấm má hồng kiểu đồng quê. Cấm tóc xanh và tóc cam/đỏ dựng (của kênh mẫu). Đạo cụ lõi truyện (cầu tre, đò, chõng...) giữ nếu kịch bản cần. `HoSoNhanVat.md` mục 3B đã có hồ sơ avatar (anh duyệt 16/12/2026).
- Mỗi nhân vật **một model duy nhất**, một bộ nhận diện cố định: kiểu tóc + màu tóc + màu áo + quần + phụ kiện + tỉ lệ + kiểu mặt. Dùng nguyên vẹn mọi cảnh, mọi tập.
- Chỉ được đổi **tư thế và biểu cảm**. Cấm đổi áo/tóc/màu, cấm hoán đổi phụ kiện giữa các nhân vật.
- Mỗi nhân vật chính một màu riêng; nhân vật phụ/bù nhìn nền cấm mặc trùng màu nhận diện của nhân vật chính.
- Chi tiết nhận diện cốt lõi phải khớp tuyệt đối: bù nhìn nhỏ mặc **đúng vật liệu áo chàm của thằng Tí**; bà Tư mù tóc bạc búi, áo tím trầm, mặt mù mọi cảnh; cậu bé áo xanh rêu, dây đeo chéo + túi vải hông phải, đuốc + ống tre (tập bù nhìn; từ 16/12/2026 chiều Kay mặc hoodie tím violet); anh trai áo đỏ gạch, cao hơn em một đầu, tay phải mất ba ngón.
- Sao chép nhân vật phải từ bản gốc chuẩn, không dựng lại "gần giống" mỗi cảnh.
- Trước khi gửi preview: kiểm tra từng khung hình đối chiếu hồ sơ. Sai màu/thiếu phụ kiện/lẫn người thì sửa trong bản dựng, không ghi chú xin lỗi dưới ảnh.

## 4. Gu kịch bản "thối não"

Anh chê kịch bản hiền lành là "chưa hay chưa thối não". Kịch bản đạt chuẩn của anh:

- **Câu đầu (0–4 giây) là "Ở [nơi của tập] này," + luật lệ kỳ lạ** có con số đo được hoặc điều kiện kiểm chứng được.
- **Luật lệ phi lý nhưng nhất quán:** càng vô lý càng tốt, nhưng phải trả bài được ở cuối.
- **Khủng hoảng và gỡ nút:** khủng hoảng ở khoảng 45% (thường công khai, có hạn chót), gỡ nút ở 55–65%; không để đoạn giữa ì.
- **Đạo cụ gài ở 1/3 đầu**, dùng lại ở cao trào.
- **Kết vòng lại chi tiết đầu truyện**, câu cuối 5–12 chữ dễ trích.
- Nhân vật chính (Kay) là người thiệt thòi nhất dưới luật lệ đó và có **một điểm yếu dính với luật**; về sau điểm yếu đó thành lời giải.
- Độ dài chuẩn: 650–800 chữ, video 2:10–2:40 (số giây = số chữ ÷ 5). Kịch bản dài hơn phải báo anh trước, đề xuất rút gọn, không tự render bản dài.
- **Truyện gốc 100%:** chỉ học công thức/quy trình của đối thủ, không sao chép truyện, lời thoại, nhân vật của họ.

### 4B. Anh muốn truyện có chất kênh mẫu (anh nói 15/12/2026: "a muốn chuyện giống kênh mẫu")

Từ nay viết kịch bản theo chất này (rút từ 2 video 8,3 và 7,8 triệu view của họ; đo lại 16/12 thì hai video này xếp thứ 26 và 32 của kênh, số liệu 10 video top ở `phan-tich-kenh-mau/BAO-CAO.md`; truyện vẫn gốc 100%):

1. **Câu đầu là luật thế giới**, nói thẳng, không rào đón: **"Ở [nơi của tập] này," + luật** (anh chốt 17/12/2026: mỗi tập một nơi khác, bỏ khu tự trị). Ví dụ "Ở thị trấn này,", "Ở làng chài này,", "Ở trường này,".
2. **Trong 12 giây đầu nêu 1–2 luật phụ** (điều kiện thoát, mức phạt, ngoại lệ hoặc hạn chót; nên dùng làm chìa khóa gỡ nút). **Rồi kể hệ quả khéo của luật, kéo đến 15–25% độ dài,** lên đời sống thường ngày: giá cả, giao thông, chợ búa, bầu bán, nghề nghiệp. Mỗi hệ quả một câu, càng cụ thể càng tốt, có chút hài. Đây là chỗ "thối não": người xem thấy luật vô lý mà thế giới vận hành rất logic.
3. **"Tôi" có tên, tuổi, con số**, và có một điểm đặc biệt dính với luật. Người phụ có tên riêng (ông Sáu, cô Ba…).
4. **Manh mối gài lặt vặt**, kể lướt như chi tiết đời thường, để người xem dễ bỏ qua.
5. **Twist là một luật ngầm của thế giới**, nhân vật tự phát hiện. Twist vừa giải thích lại các manh mối ("hóa ra…", "lúc ấy tôi mới hiểu…") vừa gỡ nút cao trào. Không giải nút bằng may mắn hay phép màu mới.
6. **Kết ấm, có hài nhẹ:** luật thế giới vẫn còn, chỉ đổi một chút; một hình ảnh cuối gọi lại chi tiết đầu truyện. Không kết bằng câu lửng ám ảnh. Câu cuối 5–12 chữ, dễ trích làm bình luận.
7. **Kể dày, câu ngắn, có lời thoại chen giữa câu kể.** 650–800 chữ, 2:10–2:40, 40–60 câu, khoảng 20–40 con số.
8. **Tiêu đề ngắn**, 3–5 chữ thường, gọi đúng tên điều kỳ lạ, không viết HOA (ví dụ kiểu "Cây cầu bốn mươi cân").
9. **Khủng hoảng ở khoảng 45%**, thường công khai có đông người chứng kiến, nên có hạn chót bằng giờ, phút hoặc giây.
10. **Tự soát logic trước khi gửi anh**: luật bắt đầu từ đâu? người lớn lách luật bằng cách nào? vì sao trước giờ chưa ai nghĩ ra lời giải? (26/300 bình luận của kênh mẫu là bắt lỗi logic.)
11. **Cốt truyện phải khó đoán** (anh dặn 17/12/2026): không dùng 5 cách gỡ nút và 5 cái kết hiển nhiên nhất; gỡ nút bằng nghĩa thứ hai của luật phụ; có một hướng giải mồi thất bại ở 30–45%; câu kết lật nhẹ chi tiết đầu truyện. Phải qua phép thử đoán mù ở SKILL.md (mục "Chuẩn đo được").

## 5. Cách làm việc với anh

- **Anh muốn sản phẩm, không muốn bài giảng.** Trả lời ngắn, tiếng Việt, xưng anh/em. Đưa ảnh/file/cảnh mẫu lên trước, giải thích sau và ngắn.
- **Tự làm sẵn cho anh:** tự tạo file, tự dựng, tự render, gửi kết quả. Không đẩy việc quay/dựng tay sang anh trừ khi anh chọn đường đó.
- **Duyệt cảnh mẫu trước khi render full:** không bao giờ render toàn bộ video khi anh chưa duyệt hình. Anh đã đổi ý sau khi duyệt nhiều lần — một lần duyệt không phải chốt cứng nếu anh nói lại.
- **Một quyết định mỗi lần:** khi cần anh chọn, đưa lựa chọn rõ ràng, dễ bấm, không hỏi mở nhiều ý.
- **Nói thẳng khoảng cách còn lại:** hình chưa bằng đối thủ thì nói rõ thiếu gì (model, rig, vật liệu, GPU...), không hứa chất lượng/thời gian khi chưa kiểm chứng bằng render thật.
- **Ước lượng thời gian chỉ từ số đo thật:** render thử vài khung, đo giây/khung, rồi mới nhân ra. Không hứa mốc khi chưa đo.
- **Báo trước khi cài/xin quyền:** một câu ngắn — cài gì, ở đâu, để làm gì, và không đụng tới máy/tài khoản của anh nếu đúng vậy.
- **Đường dựng:** chỉ dùng Blender (anh bỏ Roblox Studio ngày 16/12/2026). Không hạ chuẩn hình để lấy nhanh nếu anh chưa đồng ý.
- Không xin mật khẩu, mã đăng nhập hay API key của anh. Không cần và không bao giờ yêu cầu.
- **Giọng + nhạc chính của kênh (anh duyệt "Giống rồi" 16/12/2026):**
  - Giọng: GenMax MiniMax clone "Giọng anh Cầy bản đầy đủ" (voice_id đặt trong biến `GENMAX_VOICE_ID`), model `speech-2.8-hd`, **speed 1.15**, đọc từng câu, nghỉ 0,15 giây giữa câu, nghỉ 0,8 giây trước câu twist. Ra khoảng 4,75 chữ/giây tính cả bài, giống tốc độ giọng mẫu trên GenMax.
  - Mẫu clone do anh tạo bằng một AI đổi giọng để so với kênh mẫu. Được giống phong cách và tốc độ kênh mẫu, nhưng không được nghe ra đúng giọng người kênh mẫu; tai anh quyết.
  - Trước khi nhân bản bất kỳ file mẫu mới nào: chép lời bằng Whisper và hỏi anh nguồn. Khóa GenMax để trong một file riêng trên máy anh, chỉ đọc qua script, không bao giờ in ra.
  - Nhạc: "TEMPOREX – Numbers" kiểu `toi`: chậm 90% (khoảng 84,6 nhịp/phút, khớp nhịp đo được trên video kênh mẫu), có vang, lọc tối, vòng intro không lời. Ghép bằng `cong-cu/ghep_nhac_numbers.py <giong> <thu_muc_ra> <ten> toi`.
- **Nhịp giọng (đo 16/12/2026), giọng nào cũng phải đạt trước khi gửi anh:** lúc đang nói 5,4–5,9 chữ/giây; tính trên cả bài 4,9–5,1 chữ/giây; tỉ lệ có tiếng ≥0,85; khoảng lặng p90 ≤0,25 giây; không ngắt ≥0,4 giây, trừ tối đa 2 chỗ lặng kịch tính 0,8–1,5 giây. Cách làm: chỉnh tốc độ cho đúng chữ/giây lúc nói, rồi bóp mọi khoảng lặng >0,2 giây về 0,12–0,18 giây; tăng tốc thêm không thay được việc bóp lặng. Đo bằng `cong-cu/do_giong.py <file> --chu <số chữ>`.

## 6. Vòng lặp học gu (bắt buộc cập nhật file này)

File này sống cùng dự án. Mỗi vòng duyệt là một dữ liệu gu mới:

1. **Anh chê:** ghi lại nguyên văn anh chê + cảnh/bản nào + nguyên nhân cụ thể (tối? phẳng? nhân vật nhỏ? sai màu? mặt xấu?) vào mục "Ví dụ KHÔNG ĐẠT" ở trên. Sửa đúng điểm đó trước, không nâng cấp lan man. Lỗi đó lọt qua bước soát cuối thì thêm công cụ đo hoặc cột soát cho nó (`SKILL.md` mục "Soát cuối trước khi gửi anh").
2. **Anh duyệt:** ghi lại bản đạt có đặc điểm gì (ánh sáng, màu, bố cục, chi tiết) vào mục "Ví dụ ĐẠT" làm chuẩn cho tập sau.
3. **Anh sửa gu:** anh nói thích/không thích điều gì mới (nhân vật, màu, nhịp truyện...) thì cập nhật ngay vào mục tương ứng, ghi ngày.
4. Trước mỗi tập mới, đọc lại file này + `HoSoNhanVat.md` rồi mới dựng. Đừng bắt anh chê lại lỗi cũ.

### Nhật ký gu

- 17/12/2026: Anh hỏi "thế nhạc bình thường có giống kênh mẫu ko", rồi "phải chuẩn". Đo 7 Short kênh mẫu trên YouTube: mức nhạc và cú hạ nhạc của mình đã giống; đoạn kết thì chưa. Mình dâng +5,5 dB (Kênh mẫu khoảng +2) và hết video sau 1 s (Kênh mẫu khoảng 0,7 s). Đã sửa `ghep_nhac_numbers.py` cho giống; tập 1 và tập 2 đã đăng nên để nguyên.
- 17/12/2026: Anh dặn "cập nhật thêm skill a muốn cốt truyện phải khó đoán". Em thêm cách viết cho khó đoán và phép thử đoán mù bằng agent Fable chưa đọc truyện (SKILL.md, mục "Chuẩn đo được"; mục 4B điểm 11 ở file này).
- 17/12/2026: Anh thêm luật "nhân vật mỗi truyện thay đổi nhưng Kay thì ko vẫn phải giữ nguyên". Chỉ Kay cố định (HoSoNhanVat 3B.1); mọi người khác, kể cả người thân như Mẹ, vẽ mới mỗi truyện.
- 17/12/2026: Em hỏi làm ảnh bìa tập 2; anh nói "Thôi", "Kênh mẫu làm gì làm ảnh bìa đâu", "check kênh mẫu xem có ko". Kiểm 12 Shorts mới nhất của kênh mẫu: ảnh bìa toàn là khung YouTube tự cắt từ video (9/12 khung giữa), không chữ hay hình thêm. Luật: không làm ảnh bìa video, không đề xuất lại.
- 17/12/2026: Anh bảo "bỏ khu tự trị đi", "mỗi tập sẽ là 1 nơi khác nhau cho đa dạng" và "mỗi chuyện vẽ thêm nhân vật mới đa dạng hơn". Bỏ hẳn khu tự trị (câu mở, cổng barie, biển, cờ). Câu mở thành "Ở [nơi của tập] này," + luật; mỗi tập một nơi khác; mỗi tập ít nhất 3 nhân vật mới, khác nhau rõ (`SKILL.md` mục "Bối cảnh và câu mở" và "Nhân vật blocky").
- 17/12/2026 (tập 2 "Nhà cao người thấp"): anh duyệt bản cuối ("Duyệt"), rồi sửa thêm 3 chỗ: hạ tiếng động dưới giọng ("Câu nói ý"), biển "NHÀ TA" thành "NHÀ KAY", nhạc nền to bằng kênh mẫu. Nhịp lặng ở "Không tiếng bụp" (nhạc gần tắt 1,5 s đúng cú lật): anh hỏi "Kênh mẫu xử lý sao", lúc đầu chốt giữ, sau đổi thành "Hạ nhẹ như kênh mẫu". Từ nay cú lật chỉ hạ nhạc khoảng 7 dB trong khoảng 0,5 s. Tập 2 đã đăng nên để nguyên ("a đăng r", "sửa skill thôi"). Tập 2 giữ "Ở thị trấn này,". Anh bảo "chốt cập nhật vào skill đi push lên git".
- 16/12/2026 tối (tập 4 "Cái Ghế Đi Theo"): **luật bố cục khung dọc**, rút từ 6 vòng chấm mù bằng Fable. Mỗi vòng chấm 3 lần, đặt 8 khung tập 4 cạnh 4 khung của tập Cây Cầu đã đăng. Tập 4 lên từ 4,7 tới 5,3–5,5, còn mốc Cây Cầu ở 7,4–7,8.
  - Thứ không cộng điểm: chỉnh đèn, nâng vật liệu từ màu phẳng lên vân thủ tục rồi texture PBR CC0. Vách đá có texture thật nhưng bố cục vẫn trống thì điểm vẫn vậy. Cả 3 lượt chấm đều trừ điểm vì bố cục.
  - **Cỡ người**: nhân vật chính cao ≥1/2 khung, quay trung cảnh từ gối hoặc đùi lên. Hai người cạnh nhau thì đứng chéo, cách 0,8 m, máy 31–36 mm cách khoảng 3 m. Người nhỏ giữa phố rộng là lỗi bị chấm nhiều nhất (3–5 điểm).
  - **Cấm khoảng chết**: trời trống, sàn gạch trống, vách đá hoặc mặt bàn trống không được chiếm quá 1/4 khung. Đáy khung phải có thứ để nhìn: phoi bào, đồ phố, đạo cụ. Trần rạp, sàn trống, nửa dưới là vách đều bị trừ.
  - **Hành động đọc được trong 1,5 s**: bào gỗ có phoi bay, leo vách, chỉ tay vào đạo cụ. Hai người "đứng nói chuyện" bị chấm ≤5, dù người to.
  - **Không cắt dở ở mép**: người phụ phải trọn trong khung hoặc ra hẳn ngoài khung. Cắt nửa mặt, cụt tay hay để khối tối (gáy người, thùng) ở góc đều bị trừ. Tiền cảnh phải là vật đọc được, không phải mảng tối.
  - **Góc kịch tính ăn điểm**: máy trên miệng hố nhìn thẳng xuống mặt Kay đang leo, đá vụn và ghế rơi bên dưới, được 6,7–7. Đây là khung tốt nhất của tập.
  - **Cận mặt từ dưới lên** mà nửa dưới là vách hoặc áo trống, phía sau là mây xám khổng lồ, thì chỉ 4. Muốn cận thì nửa dưới phải có vật kể chuyện.
  - Mốc Cây Cầu cao vì ánh đèn ấm đêm, tre và gỗ dày chi tiết, cầu dẫn mắt theo chiều dọc. Khung Cây Cầu không có người cũng chỉ 5–6. Thước chấm này nghiêng về khung kín, có đường dẫn mắt và người rõ mặt.

- 16/12/2026 tối: Anh hỏi "e thấy video của a thế nào" (tập Cây Cầu đã đăng riêng tư). Em chấm khoảng 7/10:
  - Mạnh: mở đầu rõ luật trong 5 s, cú lật mẹ 252 cân, kết thị trưởng 301 cân, nhịp cắt 32 lần/phút (đạt chuẩn kênh mẫu).
  - Yếu: 4 điểm. Anh bác điểm "141 giây là dài": "a thấy kênh mẫu có video 3p mà". Anh đúng: Kênh mẫu dài 132–180 s, độ dài không liên quan view. Bài học: chê gì phải đối chiếu số đo đối thủ trước, đừng nói theo cảm giác.
  - 3 điểm còn lại anh duyệt "Ghi vào skill": phụ đề cả câu, đoạn đêm quá dài, cận mặt tràn khung. Đã thêm `cong-cu/phu_de_cum.py`, `cong-cu/soi_khung_mat.py` và `do_anh_mau.py --theo-giay`.

- 16/12/2026 chiều: Anh bảo "Làm lại ảnh đại diện" theo Kay avatar mới. Anh chê lần lượt: tối, cần da trắng kiểu châu Âu, áo xanh không hợp, mờ, chưa đủ nét. Em gửi bảng 6 màu cắt tròn; anh chọn "tím" (màu ngoài bảng). Bản cuối anh "Duyệt". Bài học: ảnh tĩnh phải nét như ảnh chụp trong game, không xóa phông, không sương; render to rồi thu nhỏ và làm sắc; đừng kéo bão hòa toàn ảnh làm lệch màu da và áo. Thêm mục "Ảnh kênh" trong SKILL.md, công cụ `cong-cu/do_net_anh.py`, sửa Kay trong HoSoNhanVat (da trắng, áo tím). Video tập Cây Cầu giữ bản cũ.
- 16/12/2026: Thấy nhân vật kênh mẫu "giống lego", anh chọn chất **"Nhựa bóng, giữ hoa văn"** cho avatar, rồi duyệt "Duyệt, thay 71 góc". Thông số ở mục "Lỗi kỹ thuật đã gặp ở tập Cây Cầu" trong SKILL.md.
- 16/12/2026: Anh gửi 3 ảnh chụp (C04a, C07a, C10b), rồi nói "Người xuyên người, đang cân sao lại che, mẹ xuyên cửa à / Ko phải tua rơm che mắt mẹ mà là tay mẹ xuyên tường". Em đoán nhầm lỗi tua rơm nên phải sửa hai lần. Soi đủ 71 góc thì ra thêm tay xuyên cột cân, xuyên ghế đèn, đuốc xuyên tay. Đã sửa hết và render lại 36 góc. Anh hỏi "cập nhật mấy cái lỗi này vào skill để ko mắc phải khi làm video sau chưa", nên em thêm luật khoảng cách và công cụ `cong-cu/soi_xuyen.py` (mục "Chống xuyên và che" trong SKILL.md).
- 16/12/2026: Anh nói "a muốn bối cảnh xinh như kênh mẫu". Đo 5 video kênh mẫu: hình nét như ảnh chụp trong game (tương phản 0,20–0,24, chi tiết 0,22–0,29), nắng gắt, trời xanh mây trắng, không sương, khoảng 15 nơi mỗi video, luật hiện bằng chữ trên bảng/màn hình, có góc cận đạo cụ. Set Cây Cầu Blender đo ra tương phản 0,09–0,16, chi tiết 0,07–0,18 vì sương, AgX, bloom, vignette, xóa phông. Anh bảo "Sửa skill luôn", "video cứ ren tiếp đi từ video sau sửa": tập Cây Cầu giữ nguyên, áp từ tập sau. Đã thêm mục "Bối cảnh kiểu game Roblox" trong SKILL.md, công cụ `cong-cu/do_boi_canh.py`, sửa các gạch sương/bloom/vignette/xóa phông ở mục 1 và 2.
- 16/12/2026: Anh xem bảng xếp hàng nhân vật tập Cây Cầu (mẹ áo bà ba, ông Sáu áo dài khăn đóng, cô Ba nón lá, thị trưởng áo the khăn xếp, mặt mắt chấm má hồng), chê "kiểu giống đồng quê Việt Nam đến cả khuôn mặt và vóc dáng" và chốt **"Đổi avatar Roblox"**. Chuẩn mới ở mục 3 ("Kiểu nhân vật"). Dòng 15/12 duyệt 3 nhân vật áo bà ba/áo dài/áo the bên dưới đã bị thay. Đề xuất cũ "giữ áo bà ba, bối cảnh Việt làm điểm khác kênh mẫu" bỏ.
- 16/12/2026: Anh bảo "phân tích chuyển động" rồi "Sửa skill đi". Đo 6 video kênh mẫu: máy chạy 95–99% thời gian, góc 1,5 s (38 lần cắt/phút, số 20–30 cũ là đếm thiếu), mỗi góc 2 động tác máy, đẩy khoảng 10%/s, chạy đủ tốc từ khung đầu, trong khung luôn có thứ đang chuyển động. Thêm mục 7 gạch "Camera cũng phải chạy", mục "Chuyển động camera và nhân vật" trong SKILL.md và script chấm `cong-cu/do_chuyen_dong.py`.
- 14/12/2026: Anh chê liên tiếp preview WebGL v1–v5 và Blender v1–v2 "chưa đẹp". Bài học: trần đồ họa của renderer tự chế không đủ; chuyển Blender, vật liệu thật, nhân vật to rõ, đêm xanh + đèn ấm mới tiệm cận chuẩn. Anh nhấn mạnh nhân vật không được sai/lẫn người, kịch bản phải thật "thối não", và muốn duyệt cảnh mẫu trước khi render full.
- 14/12/2026: Anh chốt "mỗi lần 1 khác nhưng mà kiểu đẹp" — mỗi tập khác truyện/bối cảnh/đạo cụ/màu nhấn, giữ nguyên kiểu hình đẹp và nhân vật nhất quán (mục 2).

- 14/12/2026: Anh yêu cầu "ghi vào skill tất cả của đối thủ model" và xác nhận "pc a có card đồ hoạ". Chuẩn mới: dùng model/vật liệu/SFX tải ngoài có giấy phép như đối thủ (Sketchfab CC0/CC BY, Poly Haven/ambientCG CC0, mặt decal, Mixkit/Sonniss/OpenGameArt) kèm ghi công; render full trên PC có GPU của anh qua Claude Code + Blender, máy phụ chỉ làm preview. Chi tiết ở mục "Model và tài nguyên của đối thủ" trong `SKILL.md`.
- 16/12/2026: Anh chê set Blender đợt 1 tập Cây cầu là "chưa đẹp". Lý do đo được ở mục 1 (Ví dụ KHÔNG ĐẠT). Chuẩn mới thêm vào checklist: "Khung hình như trong video" và màu tự nhiên, bão hòa 0,45–0,65. Anh cũng nghe giọng Nam Minh x1.15 và chê "giọng ko giống": Kênh mẫu đọc khoảng 4,9 chữ/giây, giọng cao, sáng; Nam Minh x1.15 chỉ 3,3 chữ/giây.
- 16/12/2026: Giọng: anh nghe Nam Minh nhanh kiểu kênh mẫu và 30 giọng có sẵn trên GenMax, kể cả bản đã nâng cao độ cho khớp số đo kênh mẫu (167 Hz, dao động 110–253, 4,9 chữ/giây), đều "chưa đc"; anh chọn tạm Friendly Man (nâng +4). Anh gửi một file "giọng a thu" rồi tự nhân bản trên GenMax và bảo lấy làm giọng chính. Chép lời ra thì file đó là tiếng video "Thị trấn hai trăm người" của kênh mẫu, nên em dừng dùng giọng nhân bản đó. Bài học: luôn chép lời và đối chiếu file mẫu TRƯỚC khi nhân bản hay đọc cả bài; không bao giờ dùng giọng của kênh khác.
- 16/12/2026: Anh bảo "sửa đi" theo bản rà soát số đo kênh mẫu (`phan-tich-kenh-mau/QUY-TRINH-CHUAN.md`). Đã sửa skill: câu mở "Ở thị trấn này,", khung kịch bản 8 bước (khủng hoảng ~45%, gỡ nút 55–65%), 650–800 chữ, ban ngày sáng là mặc định, một thị trấn gốc dùng nhiều tập, phụ đề 1–3 chữ ở 68% chiều cao, tiêu chí nhịp giọng và script đo trong `cong-cu/`.
- 16/12/2026 (tối, sau đó; **đã bỏ 17/12/2026**): Anh nói "để đấy đi" và "sau này a muốn có nhiều chỗ khác nữa cho kênh đa dạng": giữ khu tự trị làm mặc định hiện tại, nhưng skill phải chừa chỗ thêm bối cảnh khác khi anh chốt; dấu barie/biển/cờ chỉ bắt buộc ở tập dùng khu tự trị.
- 16/12/2026 (tối; **đã bỏ 17/12/2026**): Anh chốt câu mở chữ ký "Ở khu tự trị này," (biến thể: "Ở khu tự trị của loài cây,", "Ở khu tự trị dưới đáy biển,"...), thay "Ở thị trấn này,". Truyện thế giới riêng kiểu xứ sở loài cây của kênh mẫu vẫn làm, nhưng đóng khung là khu tự trị. Dấu nhận diện hình: cổng barie, biển "KHU TỰ TRỊ", cờ riêng của khu.
- 16/12/2026: Anh chốt "làm full blender bỏ roblox studio": skill chỉ còn đường Blender, bỏ Studio/MCP/OBS. Kịch bản phải qua bước chấm bằng Fable 5.2 (logic, sức hấp dẫn, so với kênh mẫu) trước khi gửi anh duyệt.
- 16/12/2026: Anh đổi tên nhân vật chính (cậu bé kể chuyện) từ "Cầy" thành **Kay**. Từ nay lời bình, hồ sơ, tên object đều dùng Kay; "anh Cầy" vẫn là anh (người dùng).
- 16/12/2026: Nhạc nền kênh: anh chốt dùng **"TEMPOREX – Numbers"** (như video hướng dẫn Haros phần 1), anh khẳng định bài này được dùng. Anh tự lấy file nhạc, em không tải từ YouTube. Ghép: nhạc chạy liền từ đầu đến cuối, thấp hơn giọng 18–24 dB, dâng lên ở 20% cuối, tắt dần 0,5–1 giây sau chữ cuối. Trước khi đăng công khai: tải lên ở chế độ riêng tư, xem bước Kiểm tra bản quyền (Short trên 1 phút bị nhận bản quyền sẽ bị chặn xem). Nếu bị nhận thì thay bằng nhạc gốc cùng không khí.
- 16/12/2026: Anh tự tải file nhạc về `TEMPOREX - Numbers [C87YnB58sKE].webm` (bản CÓ LỜI, 128 giây; lời hát nằm ở giây 20,06–50,38). Anh chê bản nhạc gốc em tự làm ("ko đc"), nên chỉ dùng Numbers. Ghép bằng `cong-cu/ghep_nhac_numbers.py <giong> <thu_muc_ra> <ten>`: script chỉ lấy đoạn không lời (0–19,16 giây và sau 52,36 giây), cắt đúng ô nhịp (94 BPM), đặt nhạc -32 LUFS dưới giọng -14 LUFS, dâng +3 dB ở đoạn kết, tắt dần 0,8 giây sau chữ cuối.
- 15/12/2026: Anh **duyệt bản 2** "Cây cầu bốn mươi cân" ("Duyệt bản 2"). Đây là mẫu kịch bản chuẩn chất kênh mẫu đầu tiên đạt gu anh: luật thế giới ở câu đầu, tràng hệ quả khéo, manh mối gài lặt vặt, luật ngầm gỡ nút, kết ấm hài.
- 15/12/2026 (sau đó): Anh nói "a muốn chuyện giống kênh mẫu". Đã đọc lời kể 2 video nhiều view nhất của kênh mẫu (8,3 và 7,8 triệu view), rút chất kể vào mục 4B, viết lại "Cây cầu bốn mươi cân" thành bản 2: luật ngầm (nói thật thì quả cân rơi xuống sông, kê chân cầu) gỡ nút, kết ấm hài. Bản 1 cảm động/kết lửng giữ ở `kich-ban-ban1.md`.
- 15/12/2026: Anh **duyệt** kịch bản "Cây Cầu Bốn Mươi Cân" (viết theo prompt C1: hook có con số, luật nói dối 1 lần nặng 1 cân, đạo cụ cái cân đồng, leo thang 3 nấc, twist mẹ nặng 214 cân vì nói dối thương con, kết loop 39 cân) và 3 nhân vật mới (mẹ áo bà ba hồng phấn, ông gác cầu áo dài trắng ngà, ông trưởng thôn áo the đen) — "Duyệt, làm tiếp". Đây là mẫu kịch bản đạt gu đầu tiên; hồ sơ ở `HoSoNhanVat.md` mục 3B.
- 15/12/2026: Anh gửi 2 video hướng dẫn Haros (phần 1 + 2), hỏi skill đủ quy trình chưa, rồi bảo "bổ sung đi em". Đã bổ sung: nhịp cắt đo thật từ đối thủ (1,7–2,4 giây/góc máy, 2–3 góc mỗi câu, 70–100 góc/tập — chuẩn cũ 3–6 giây/cảnh là sai), đường Studio kiểu Haros (đồ lẻ Creator Store + quét script, biển SurfaceGui, R6, animation, mặt Toolbox), giọng "Nam Minh" 1.15, prompt kịch bản 8 nhịp 3 cột. Anh hỏi Blender hay Studio đẹp hơn: em trả lời Blender đẹp hơn rõ, giữ Blender làm đường chính.
- 14/12/2026: Anh chê clip chuyển động "ko thấy di chuyển" và đòi "làm giống y hịt" video mẫu. Chuẩn chuyển động: nhân vật phải hoạt động rõ ràng nhìn thấy ngay — bước đi qua khung hình, tay/chân vung, giơ đuốc, quay đầu, khâu vá, bù nhìn đung đưa mạnh. Chuyển động nhẹ/rung tại chỗ là KHÔNG ĐẠT.

## Nhật ký rà soát 14/12/2026 (bổ sung cho đủ, không thiếu)

- PC của anh có card đồ họa: render full trên máy anh khoảng 1–2 giờ/tập; máy phụ CPU 25–75 giây/khung chỉ làm preview.
- Tập bù nhìn: 1.039 chữ, giọng 282,7 giây, nhạc 285,3 giây; tài sản ở `roblox-map/bu-nhin/` (narration.mp3, music.wav, blender/bu_nhin*.blend, build_scene*.py). Chưa preview nào được duyệt.
- Anh chốt: ghi hết mọi quyết định/duyệt/chê vào file gu và hồ sơ, không để anh nhắc lại.

## 7. Chuẩn chuyển động tự nhiên (anh chốt rạng sáng 15/12/2026)

Anh chê bản 8 (nhảy cao, xoay tròn 360°, vẫy hai tay trên đầu, vung đuốc vòng lớn): **"sao nó chuyển động ngu thế"**. Bài học bắt buộc:

- **Rõ nhưng tự nhiên như người thật.** Đủ nhanh/đủ biên độ để nhìn thấy ngay, nhưng hành động phải là hành động của truyện: đi bộ, dừng lại ngoái nhìn, giơ đuốc soi, trao/nhận đồ, quỳ khâu, gật đầu. Cấm nhảy nhót, xoay vòng, vẫy tay lố để chứng minh có chuyển động.
- **Biên độ tham chiếu bản 9:** chân vung khoảng 30° từ khớp hông, tay vung khoảng 20° ngược chân, thân nhún nhỏ theo bước, đầu ổn định chỉ liếc/nghiêng nhẹ. Có easing đầu/cuối động tác, không giật cục.
- **Khớp xoay đúng chỗ:** chân xoay từ hông (không xoay quanh tâm hộp gây lơ lửng/trượt), tay xoay từ vai. Đạo cụ cầm tay (đuốc, kim) gắn vào tay và đi theo tay; đuốc giữ gần thẳng đứng khi nâng, lửa nhấp nháy nhẹ.
- **Trọng lượng cơ thể:** chùng người khi dừng, nghiêng người khi soi/khâu, nhún khi bước. Không trượt nhân vật như tượng.
- **Camera cũng phải chạy (đo 6 video kênh mẫu, 16/12/2026):** máy chạy 95–99% thời gian, góc 1,5 s, mỗi góc 2 động tác máy, đẩy khoảng 10%/s, chạy đủ tốc từ khung đầu; trong khung luôn có thứ đang chuyển động (≥5% khung trong gần nửa thời lượng). Ảnh tĩnh + đẩy nhẹ 3%/s chính là kiểu anh chê "ko chuyển động". Chấm bằng `cong-cu/do_chuyen_dong.py` (cần đủ 8/8, anh chốt 17/12/2026). Chi tiết: `SKILL.md` mục "Chuyển động camera và nhân vật".
- **Kiểm tra trước khi gửi:** trích dải khung hình, xem ở kích thước điện thoại; tư thế đi/ngoái/giơ/quỳ phải đọc rõ từng khung. Đo chênh lệch khung chỉ là phụ — mắt đọc được hành động mới là đạt.
- Bản 9 (đi về phía máy quay, ngoái nhìn/giơ đuốc soi bù nhìn, bà Tư trao kim, quỳ khâu) là mẫu chuyển động hiện tại chờ anh duyệt; chưa duyệt thì không render full theo nó.
