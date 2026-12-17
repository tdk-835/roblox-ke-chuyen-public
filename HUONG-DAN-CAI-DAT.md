# Hướng dẫn cài đặt Skill Roblox Kể Chuyện (chỉ Blender)

Anh Cầy ơi, skill này chỉ dùng Blender, không cần Roblox Studio hay MCP nữa (anh chốt bỏ Studio ngày 16/12/2026).

## Bước 1: Cài skill

- **Trên claude.ai:** vào Customize > Skills, xóa bản `roblox-ke-chuyen` cũ, rồi tải file `roblox-ke-chuyen.zip` lên. App trên máy tự đồng bộ bản mới.
- **Trên Claude Code ở máy Windows (nếu cần):** giải nén, copy thư mục vào `%USERPROFILE%\.claude\skills\roblox-ke-chuyen\` (Win + R, dán `%USERPROFILE%\.claude\skills`, Enter). Bên trong phải có `SKILL.md` và thư mục `cong-cu/`.

## Bước 2: Chuẩn bị máy

1. Cài Blender bản mới nhất. Edit → Preferences → System: bật GPU (CUDA/OptiX cho NVIDIA, HIP cho AMD). Eevee tự dùng GPU.
2. Cài Python 3 và ffmpeg để chạy các công cụ đo trong `cong-cu/`.
3. Gõ `/skills` trong Claude Code (hoặc hỏi "em có skill roblox-ke-chuyen không") để chắc Claude đã nhận skill.

## Bước 3: Ra lệnh đầu tiên

Các câu lệnh mẫu nằm trong `PROMPT-MAU.md`: viết kịch bản bằng C1 (có bước chấm Fable 5.2), rồi dựng theo A1 → A5.

## Mẹo để đỡ tốn hạn mức

- Ra lệnh theo đợt nhỏ: kịch bản → duyệt → set → duyệt → nhân vật → duyệt → camera → kiểm tra → render full.
- Trước mỗi đợt dựng lớn, lưu `.blend` thành bản đánh số mới để lỡ xấu còn quay lại được.
- Chê cụ thể: "tối quá", "nhân vật nhỏ quá", "mặt bị cắt" — Claude sửa trúng chỗ.
- Đừng dán mật khẩu hay API key vào Claude. Skill này không cần bất kỳ khóa nào.
- Trước khi làm bất cứ tập nào, Claude phải đọc GU-CUA-ANH.md và HoSoNhanVat.md, gửi cảnh mẫu cho anh duyệt trước khi render full.
