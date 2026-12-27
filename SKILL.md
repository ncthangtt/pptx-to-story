---
name: pptx-to-story
description: Dựng bài giảng Articulate Storyline (.story) và gói SCORM từ PPT, kịch bản, ảnh, giọng đọc và template. Dùng khi người dùng bảo dựng bài kèm mã như DL10B07, hoặc sửa, khớp giọng, xuất SCORM một file .story.
---

# Dựng bài giảng Storyline từ PPT

Skill này chạy bộ công cụ ở https://github.com/ncthangtt/pptx-to-story. Trả lời người dùng bằng tiếng Việt, lời thường, họ thường không biết lập trình.

## 1. Tìm bộ công cụ

Lấy nơi đầu tiên có file `lam.sh`:

1. Thư mục chứa chính file SKILL.md này. Thư mục này không ghi được thì chép cả kho sang `~/pptx-to-story` rồi chạy ở đó.
2. `~/pptx-to-story`. Chạy `git -C ~/pptx-to-story pull --ff-only` để lấy bản mới; không được thì dùng bản đang có và nói với người dùng.
3. Chưa có ở đâu thì chạy `git clone https://github.com/ncthangtt/pptx-to-story ~/pptx-to-story`. Mạng chặn GitHub thì xin người dùng gửi file `pptx-to-story.zip`.

Trên Windows, mọi lệnh phải chạy trong WSL.

## 2. Đọc hướng dẫn rồi làm theo

Mở `AGENTS.md` trong thư mục đó, đọc hết và làm đúng từng bước. Sửa kế hoạch thì đọc `KE_HOACH.md`. Sửa một file `.story` có sẵn thì đọc `HUONG_DAN.md`.

## 3. Trước khi dựng, kiểm đủ file

| Cần có | Thiếu thì |
|---|---|
| PPT của bài | Hỏi người dùng |
| Template `.story` của môn | Hỏi người dùng, kho không kèm template |
| Ảnh minh hoạ và giọng đọc | Đưa danh sách còn thiếu. Công cụ không tạo hai thứ này. Chỉ dựng nháp (`NHAP=1`) khi họ muốn xem trước |
| Kịch bản | Vẫn dựng được, nhưng phụ đề có thể sai chữ |

Người dùng không ghi mã bài thì suy từ tên file hoặc trang bìa PPT, rồi nói rõ mã đã chọn.

## 4. Giao bài

Đưa file `.story`, gói SCORM và các chỗ cần người xem lại. Nhắc người dùng mở thử `.story` bằng Storyline trước khi nộp, vì chưa ai kiểm chứng điều này.
