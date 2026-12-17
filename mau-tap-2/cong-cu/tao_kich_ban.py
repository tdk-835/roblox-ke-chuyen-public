# Tạo bảng kịch bản cho kich-ban.md từ loi-binh.txt (ROOT = thư mục tập) + bảng góc máy/biểu cảm bên dưới (bản 6).
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = sys.argv[1]
lines = [l.strip() for l in open(ROOT + '/loi-binh.txt', encoding='utf-8') if l.strip()]

RATE = 4.7          # chữ/giây đo từ giọng thật tập 1 (662 chữ / 141 s)
PAUSE_BEFORE = {22: 0.8}   # lặng kịch tính trước câu nhận ra

# (nơi, góc máy, biểu cảm) theo đúng thứ tự 42 dòng lời bình bản 6
ROWS = [
 ("N1", "① Drone hạ từ trên mây xuống rừng nhà-tháp, đẩy nhanh ② Cận một người bước qua cửa nhà bạn: thước đo trên khung cửa tụt một vạch, người đó lùn đi một chút ③ Cùng lúc mái bật lên một tầng, biển đếm 4→5, máy nâng theo mái", "Khách: ngơ → cười · Chủ nhà: sướng ^^"),
 ("N1·N6", "① Mẹ bé xíu xách ấm trà to bằng nửa người bước ra từ một nhà-tháp, máy hạ thấp theo tầm mẹ ② Kay đi tới đứng cạnh: mẹ chưa tới hông Kay", "Mẹ: hiền, cười nhẹ · Kay: cười nhẹ"),
 ("N1", "① Người khách quay lại lần hai: thước và biển đếm đứng yên ② Góc thấp sát tường: tầng mới trồi ra dưới mái, máy nâng theo ③ Drone lượn: tháp cao vút cạnh nhà thấp tè", "Khách: chán, mí sụp · Người đi đường: ngơ"),
 ("N2", "① Thị trưởng dang tay ở cổng, dân xếp hàng vào dưới băng rôn MỜI CẢ THỊ TRẤN DỰ TIỆC ② Cận thước khung cổng: từng người tụt một vạch ③ Máy ngửa từ chân tháp bay dọc lên tới mây, dừng ở biển 299 TẦNG", "Thị trưởng: lém, cười nửa miệng → sướng ^^ · Dân: ngơ"),
 ("N4", "① Máy nâng dọc tháp 87 tầng ② Lia dọc hàng trai cầm hoa trước tiệm XÔI CÔ BA, anh sau lùn hơn anh trước ③ Cận cô Ba kéo cửa cuốn", "Cô Ba: tươi → liếc lém · Các anh: sốc"),
 ("N1", "① Tên trộm bé tí nhón chân dưới cửa sổ, với không tới bệ ② Cận tờ truy nã TRỘM KHÉT · CAO 80 PHÂN dán cột điện", "Tên trộm: cáu, mặt đỏ"),
 ("N1", "① Hai hàng xóm đứng hai bên hàng rào, gọi điện cho nhau, vẫy tay ② Một anh ôm hoa bước qua cửa nhà kia, thước tụt một vạch", "Hàng xóm: cười tươi · Anh ôm hoa: quyết tâm"),
 ("N8", "① Cận Kay nhìn thẳng vào máy (lần đầu xuất hiện), máy đẩy vào ② Kéo ra: lớp 6A xếp hàng đo chiều cao, Kay cao vượt hẳn ③ Cận thước lớp: KAY cao nhất", "Kay: ngượng, cười gượng + giọt mồ hôi"),
 ("N6·N8", "① Nâng dọc tháp 299 tầng, nhà Kay bé dần dưới chân, một con gà đậu trên nóc ② Cận vở Kay bị viết KAY 1 TẦNG, cả lớp chỉ trỏ", "Cả lớp: cười bò · Kay: ngượng, má đỏ"),
 ("N8", "① Tin chìa điện thoại có ảnh nhà 120 TẦNG, máy lia theo tay ② Cận Tin hỏi ③ Cận Kay trả lời", "Tin: lém, tự đắc · Kay: cười gượng + mồ hôi"),
 ("N1", "① Mẹ xách ấm trà đi dọc phố tháp, gõ cửa từng nhà, máy lia theo ② Cận thước khung cửa tụt một vạch mỗi lần mẹ bước vào ③ Biển đếm các nhà nhảy +1 sau lưng mẹ", "Mẹ: tươi, cười hiền"),
 ("N1·N6", "① Kay đi cạnh mẹ, mẹ chưa tới hông Kay, máy lùi trước mặt hai mẹ con ② Drone kéo cao: rừng tháp, dưới chân là nhà một tầng ③ Cận biển 1 TẦNG giăng mạng nhện", "Kay: buồn, mày chữ bát"),
 ("N1", "① Mẹ đứng ngoài cửa một nhà, chủ nhà áp điện thoại nói chuyện qua cửa kính ② Cận mẹ cười, cất điện thoại", "Mẹ: cười hiền → buồn thoáng qua"),
 ("N7·N1", "① Kay nhìn mẹ ngủ gục bên ấm trà ② Kay đứng trước cổng nhà bạn, giơ tay định bấm chuông, máy lượn quanh ③ Cận ngón tay rụt khỏi chuông", "Kay: lo → run"),
 ("N7", "① Nắng sáng: mẹ kiễng chân rót trà vào ấm, đặt lên bàn, máy lượn vòng ② Cận ấm trà bốc khói ③ Cận 12 chén úp sạch bong", "Mẹ: hiền · Kay (lướt qua): xúc động nhẹ"),
 ("N2", "① Hồi tưởng: sân tiệc đông người, mẹ đi rót trà từng bàn, máy lia theo ② Kay đứng ngoài cổng nhìn vào, máy kéo ra ③ Cận Kay nắm quai túi chéo", "Mẹ: tươi · Kay: chán, mí sụp, liếc xuống"),
 ("N10", "① Drone vòng sân thượng: băng rôn MỪNG THẮNG CỬ – TIỆC LỚP 6A, bóng bay, mây ngang tầm ② Mẹ rót trà cho các bạn ③ Cận thùng pháo hoa xếp góc", "Thị trưởng: sướng ^^ · Các bạn: cười to"),
 ("N11", "① Cận thùng PHÁO HOA · CẤM LỬA tóe lửa, nổ, zoom nhòe ② Ngoài tháp: khói đen bung ở tầng 150 trên nền trời xanh, máy phóng nhanh ③ Cận Kay dưới đất ngẩng lên", "Kay: sốc, con ngươi chấm"),
 ("N3·N13·N10", "① Cận bảng thang máy nháy đỏ KẸT ② Cầu thang giữa tháp ngập lửa, máy đẩy vào ③ Sân thượng: mẹ ôm mấy bạn nhỏ, thị trưởng ôm đầu", "Thị trưởng: sợ tột độ · Tin: khóc vệt dài · Mẹ: lo, cố bình tĩnh"),
 ("N12", "① Xe cứu hỏa lao vào quảng trường, máy lia theo ② Thang vươn lên, máy nâng theo rồi khựng lại ở biển TỐI ĐA 30 TẦNG", "Lính cứu hỏa: ngơ, miệng gạch"),
 ("N12·N10", "① Đám đông ngửa cổ, máy hạ từ trên xuống, đồng hồ quảng trường 4:02 ② Sân thượng: mẹ cầm điện thoại, khói sau lưng, cười gượng ③ Cận Kay áp điện thoại vào tai", "Mẹ: cười gượng, mắt ướt · Kay: sợ, mắt rưng"),
 ("N6", "① Qua vai Kay: nhà một tầng bé xíu cạnh chân tháp đang khói, máy đẩy vào ② Cận mặt Kay", "Kay: ngơ → nghi ngờ (liếc)"),
 ("N7·N6", "(lặng 1 s trước câu này) ① Chớp ấm trà trên bàn và 12 chén úp chưa ai dùng, zoom nhòe ② Cận Kay, con ngươi nở to", "Kay: sốc nhận ra → quyết tâm (mày nhíu)"),
 ("N12", "① Máy lượn nhanh qua đám đông ② Cận tay Kay viết vội lên tấm bìa: 300 − 33 = 267 ③ Viết tiếp + 1 TRỆT = 268, khoanh tròn", "Kay: quyết tâm, bóng tối trên mắt"),
 ("N12·N10", "① Cận Kay hét vào điện thoại ② Sân thượng: mẹ nghe, gật, lùa các bạn ra cầu thang, thị trưởng lạch bạch chạy theo", "Kay: hét, miệng chữ D · Mẹ: ngơ → quyết tâm"),
 ("N6", "① Góc thấp: Kay trèo lên bậc cửa, lật tấm bìa sang mặt MỜI VÀO CHƠI, máy nâng ② Cận mặt Kay ③ Đám đông quay lại nhìn", "Kay: run → quyết tâm · Dân: sốc"),
 ("N12·N6", "① Đám đông nhìn thước trên khung cửa nhà Kay, im một nhịp ② Một người bước lên, rồi cả hàng bước theo, máy đẩy chậm", "Dân: lo → quyết tâm · Kay: rưng rưng"),
 ("N12·N6", "① Chớp nhanh: mẹ bé xíu đứng ở cửa từng nhà, rót trà ② Hàng người tự xếp từ cửa nhà Kay ra tận quảng trường, drone kéo lên", "Dân: xúc động, gật"),
 ("N6", "① Tên trộm bé tí bước qua cửa chính, máy hạ thấp ② Bụp: mái bật lên, thước tụt, biển đếm 1→2 ③ Cô Ba bước vào, 2→3", "Tên trộm: ngượng → cười · Kay: sướng ^^"),
 ("N7", "① Trong phòng khách: dòng người đi qua, máy lia ngang theo dòng ② Cận chén trà nhấc lên đặt xuống liên tục, cô Ba xách ấm nước châm thêm ③ Cửa sau: người túa ra", "Dân: cười tươi"),
 ("N14", "① Kay trèo qua cửa mái, máy bay theo ② Góc thấp từ đất: tầng mới mọc dưới mái, mái cùng Kay vọt lên", "Kay: hoảng → cười bò (gió tạt)"),
 ("N14·N13", "① Cận biển đếm nhảy 50… 100… 200 ② Cầu thang tháp: các bạn chạy xuống qua biển TẦNG 280, khói dưới chân ③ Máy bay song song: mái nhà Kay lên, khói tháp lên", "Tin: sợ · Kay: lo"),
 ("N14", "① Máy bay vòng: mái khựng lại, cửa sổ tháp số 268 ngay trước mặt ② Cửa sổ bật mở, mẹ và các bạn ló ra", "Kay: thở phào · Mẹ: mừng, mắt ướt"),
 ("N14", "① Tin bước sang, Kay nắm tay kéo, máy lượn ② Thị trưởng kẹt bụng, Kay và Tin kéo, máy đẩy vào ③ Bụp, ông lọt qua, ngã lên mái", "Tin: ngượng · Thị trưởng: nhăn nhó → sướng · Kay: cười bò"),
 ("N14", "① Drone trên cao: 32 người đứng kín mái cam ② Từng người chui xuống cửa mái, thước tụt, mái nhích lên một tầng ③ Cận biển đếm 268→299", "Mọi người: hú hồn"),
 ("N14·N7", "(lặng 1 s sau \"Mẹ xuống sau cùng\", tắt nhạc) ① Mẹ chui xuống sau cùng, máy chờ ở biển đếm: đứng yên 299 ② Cận thước ở cửa mái: không tụt ③ Cận chân mẹ đặt xuống sàn nhà mình, mẹ mỉm cười", "Mẹ: xúc động, má hồng · Kay: cười, mắt ướt"),
 ("N12", "① Thùng pháo cuối nổ lụp bụp rồi tắt, khói tan, trời xanh, máy nâng ② Đám đông vỗ tay", "Dân: sướng ^^"),
 ("N7", "① Mẹ kiễng chân nhấc ấm trà cạn khô, lắc lắc, máy đẩy chậm ② Cận 12 chén ướt xếp lộn xộn", "Mẹ: ngơ → cười hiền"),
 ("N1", "① Drone: hai tháp 299 tầng đứng cạnh nhau, một cái treo băng rôn tiệc, một cái có ấm trà trên nóc ② Đám đông dưới phố, ai cũng thấp hơn một chút, cười", "Dân: sướng ^^ · Mẹ: xúc động, má hồng"),
 ("N8", "① Ở lớp: Tin ngồi xuống cạnh Kay, gãi đầu hỏi ② Cận Kay", "Tin: ngượng → cười · Kay: ngơ → cười"),
 ("N1·N2", "① Hôm sau: Kay bước qua cửa nhà Tin, mái bật lên, biển 120 → 121 ② Lia sang tháp thị trưởng: biển 299 TẦNG, ông đứng ở cổng nhìn theo ③ Cận thị trưởng thở dài", "Tin: sướng ^^ · Thị trưởng: chán, mí sụp"),
 ("N1", "① Cận thước trên khung cửa nhà Tin tụt một vạch ngang đầu Kay ② Drone kéo ra + nâng: Kay đứng giữa phố tháp, trời xanh mây trắng (giữ khoảng 2,5 s)", "Kay: xúc động, má hồng → cười"),
]
assert len(ROWS) == len(lines), (len(ROWS), len(lines))

words = [len(re.findall(r"[0-9A-Za-zÀ-ỹ]+", l)) for l in lines]
total = sum(words)
import json
MOC = json.load(open(sys.argv[3], encoding='utf-8'))['moc'] if len(sys.argv) > 3 else None
fmt = lambda x: f"{int(x//60)}:{x%60:04.1f}"
t = 0.0
table = ["| # | Giây (giọng thật) | Lời bình | Nơi | Góc máy | Biểu cảm |", "|---|---|---|---|---|---|"]
shots = 0; canh_bao = []
for i, (l, w, (noi, goc, mat)) in enumerate(zip(lines, words, ROWS), 1):
    n = goc.count('①') + goc.count('②') + goc.count('③'); shots += n
    if MOC:
        a, b = MOC[i-1]['bat_dau'], MOC[i-1]['ket_thuc']
        b2 = MOC[i]['bat_dau'] if i < len(MOC) else b + 0.6
        o = f"{fmt(a)}–{fmt(b)}"
        if (b2 - a) / n < 0.9 or (b2 - a) / n > 2.6: canh_bao.append((i, n, round(b2 - a, 2), round((b2 - a) / n, 2)))
        dur = b2
    else:
        t += PAUSE_BEFORE.get(i, 0); o = fmt(t); t += w / RATE; dur = t + 0.8
    table.append(f"| {i} | {o} | {l} | {noi} | {goc} | {mat} |")
m, s = divmod(dur, 60)
print('chu', total, 'cau', len(lines), 'goc', shots, 'giay', round(dur, 1), 'cat/phut', round(shots / dur * 60, 1))
print('canh bao (cau, so goc, giay, giay/goc):', canh_bao)
open(sys.argv[2], 'w', encoding='utf-8').write("\n".join(table) + "\n")
print(f"THOI_LUONG={int(m)}:{int(round(s)):02d}")
