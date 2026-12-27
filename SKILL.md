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

Trên Windows thì đừng gọi thẳng `bash`: làm theo phần đầu của `AGENTS.md`, mọi lệnh đi qua `win.ps1`, nó tự cài và gọi WSL.

## 2. Đọc hướng dẫn rồi làm theo

Mở `AGENTS.md` trong thư mục đó, đọc hết và làm đúng từng bước. Sửa kế hoạch và phân cấp slide thì đọc `KE_HOACH.md`. Vẽ sơ đồ, đồ thị thì đọc `VE_HINH.md`. Sửa một file `.story` có sẵn thì đọc `HUONG_DAN.md`.

## 3. Trước khi dựng, rà file rồi hỏi một lượt

Chạy `python3 ra_soat.py <thư mục người dùng gửi>`. Lệnh in ra điều đã rõ, câu cần hỏi kèm đề xuất, và bài học từ các bài trước. Gộp mọi câu hỏi vào một tin nhắn. Người dùng không cần viết prompt mẫu.

| Cần có | Thiếu thì |
|---|---|
| PPT của bài | Hỏi người dùng |
| Template `.story` của môn, setting player | Nói đúng tên file còn thiếu, nhờ người dùng tải ở sheet tài liệu của đơn vị, mục TEMPLATE và SETTING PLAYER, bản mới nhất |
| Giọng đọc | Dựng nháp luôn (`NHAP=1`), giao kèm `<mã>_CAN_THIET_KE.txt`. Công cụ không tạo giọng |
| Ảnh minh hoạ | Lí, Hoá, Sinh, Địa: hỏi có cho vẽ sơ đồ, đồ thị bằng code không (`VE_HINH.md`), hình cần ảnh thật thì để ô xám trong bản nháp. Không dùng AI tạo ảnh |
| Kịch bản | Vẫn dựng được, nhưng phụ đề có thể sai chữ |

Người dùng không ghi mã bài thì suy từ tên file hoặc trang bìa PPT, rồi nói rõ mã đã chọn.

**Tham khảo SGK.** Làm bài nào thì lấy đúng vài trang của bài đó: `python3 tai_sgk.py VL10 39-44 <thư mục đầu vào>`. Mở ra đọc để nắm kiến thức, học cách sách trình bày, và đối chiếu ảnh minh hoạ, chú thích. Không vào được taphuan.nxbgd.vn thì nhờ người dùng tải hoặc chụp vài trang đó. Lệch thì báo người dùng, không tự sửa nội dung, không chép hình trong sách.

## 4. Có bản đầu tiên rồi thì sửa thẳng trên .story

File `.story` là bản gốc, người dùng chỉnh tay trong Storyline lúc nào cũng được. Có ảnh, giọng mới thì `bash sua.sh <bai.story> <kết quả> --bo-sung <đầu vào>`: chỗ đã chỉnh tay được giữ nguyên. Sửa khác thì `sua.sh` với danh sách việc. Không dựng lại từ kế hoạch, trừ khi họ muốn làm lại cả bài và biết là mất phần chỉnh tay.

## 5. Giao bài

Mở xem từng ảnh trong `xem_truoc/` trước khi giao, nói rõ slide nào còn xấu. Người dùng góp ý thì sửa xong ghi lại bằng `bai_hoc.py` để bài sau không lặp.

Đưa file `.story`, gói SCORM và các chỗ cần người xem lại. Nhắc người dùng mở thử `.story` bằng Storyline trước khi nộp, vì chưa ai kiểm chứng điều này.
