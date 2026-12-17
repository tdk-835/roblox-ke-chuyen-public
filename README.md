# roblox-ke-chuyen

Skill dựng video kể chuyện Roblox (machinima) dạng Shorts dọc 9:16 hoàn toàn bằng Blender (bpy, Eevee): kịch bản theo khung 8 bước,
giọng, chia cảnh, dựng set kiểu game Roblox, nhân vật avatar mặt dán biểu cảm, camera chạy và cắt nhanh, phụ đề 1–3 chữ,
và bộ công cụ đo để tự chấm trước khi gửi duyệt.

## Agent (Codex, Claude Code...) đọc theo thứ tự

1. `SKILL.md`: quy trình làm một tập, chuẩn đo được, luật dựng. Làm đúng theo mục "Quy trình làm một tập".
   Lệnh chạy từng bước: `HUONG-DAN-LAM-TAP.md`. Dựng nơi quay, nhân vật, mặt, hành động, máy quay bằng code: `HUONG-DAN-BO-MAY.md`.
   `mau-tap-2/` là một tập đầy đủ code (chạy lại được); `cong-cu/tao_tap_moi.py` chép nó thành tập mới.
2. `GU-CUA-ANH.md`: gu và các lần người dùng đã chê hoặc duyệt. Checklist trong file này phải qua trước khi gửi cảnh mẫu.
3. `HoSoNhanVat.md`: hồ sơ nhân vật, đối chiếu từng cảnh.
4. `QuyTrinh-DoiThu-RobloxKeChuyen.md`: số đo kênh mẫu (chỉ học quy trình, không chép truyện, nhân vật, lời bình).
5. `cong-cu/`: công cụ đo và soát. Mỗi file có hướng dẫn ở đầu file; phần lớn có chế độ `--tu-thu` để chạy thử.

Truyện luôn gốc 100%. Dựng theo đợt, gửi người dùng duyệt từng đợt. Không xin mật khẩu hay khóa API.

## Cài cho Claude Code

Xem `HUONG-DAN-CAI-DAT.md`.

## Ghi chú

- Bản này được xuất từ repo gốc riêng tư; tên kênh tham khảo được đổi thành "kênh mẫu", ghi chú riêng của chủ kênh được bỏ.
- Không có trong repo: khóa GenMax, file nhạc (có bản quyền), file giọng và khung render. Cách đặt khóa và nhạc: `HUONG-DAN-LAM-TAP.md` mục 0.
