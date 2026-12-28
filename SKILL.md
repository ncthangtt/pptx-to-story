---
name: pptx-to-story
description: Dựng bài giảng Articulate Storyline (.story) và SCORM từ PPT, và chuẩn bị ảnh, lời đọc cho bài. Dùng khi được bảo dựng bài hoặc làm ảnh cho bài kèm mã như DL10B07, soát PPT trước khi thu giọng, sửa hay xuất SCORM file .story.
---

**Trước mỗi bài, kiểm tra kho có bản mới không** (mục đầu của `AGENTS.md`): có thì cập nhật và báo người dùng một câu; lỗi mạng thì dùng bản đang có. Không cập nhật giữa chừng một bài.

# Dựng bài giảng Storyline từ PPT

Skill này chạy bộ công cụ ở https://github.com/ncthangtt/pptx-to-story. Trả lời người dùng bằng tiếng Việt, lời thường, họ thường không biết lập trình.

## 1. Tìm bộ công cụ

Lấy nơi đầu tiên có file `lam.sh`:

1. Thư mục chứa chính file SKILL.md này. Thư mục này không ghi được thì chép cả kho sang `~/pptx-to-story` rồi chạy ở đó.
2. `~/pptx-to-story`. Chạy `git -C ~/pptx-to-story pull --ff-only` để lấy bản mới; không được thì dùng bản đang có và nói với người dùng.
3. Chưa có ở đâu thì chạy `git clone https://github.com/ncthangtt/pptx-to-story ~/pptx-to-story`. Mạng chặn GitHub thì xin người dùng gửi file `pptx-to-story.zip`.

Trên Windows thì đừng gọi thẳng `bash`: làm theo phần đầu của `AGENTS.md`, mọi lệnh đi qua `win.ps1`, nó tự cài những gì thiếu, không cần Ubuntu.

## 2. Hỏi vị trí, rồi đọc hướng dẫn

Người dùng chưa nói rõ thì câu đầu tiên là: "Bạn làm học liệu hay thiết kế?"

- **Học liệu** (dàn file `.story`): đọc hết `AGENTS.md`, làm đúng từng bước. Sửa kế hoạch thì đọc `KE_HOACH.md`, chọn bố cục từng slide và màu chữ thì đọc `BO_CUC.md`. Sửa một file `.story` có sẵn thì đọc `HUONG_DAN.md`. Đừng đề nghị vẽ ảnh hộ, đó là việc của thiết kế.
- **Thiết kế** (vẽ hình bằng code, tìm ảnh thật, lời đọc): đọc `THIET_KE.md`, vẽ thì đọc `VE_HINH.md`. Không cần template, không dựng `.story`.
- Cả hai: soát PPT với lời giảng trước khi thu giọng, theo `SOAT_NOI_DUNG.md`.

## 3. Trước khi làm, rà file rồi hỏi một lượt

Chạy `python3 ra_soat.py <thư mục người dùng gửi> hoc_lieu` hoặc `thiet_ke`. Lệnh in ra điều đã rõ, câu cần hỏi kèm đề xuất, và bài học từ các bài trước. Gộp mọi câu hỏi vào một tin nhắn. Người dùng không cần viết prompt mẫu.

Với học liệu:

| Cần có | Thiếu thì |
|---|---|
| PPT của bài | Hỏi người dùng |
| Template `.story` của môn, setting player | Nói đúng tên file còn thiếu, nhờ người dùng tải ở sheet tài liệu của đơn vị, mục TEMPLATE và SETTING PLAYER, bản mới nhất |
| Ảnh, giọng | Dựng nháp luôn (`NHAP=1`), chỗ thiếu ảnh là ô xám, giao kèm `<mã>_CAN_THIET_KE.docx` cho thiết kế. Có rồi thì chạy lại để làm nốt |
| Kịch bản | Lấy lời ở phần Ghi chú của PPT. Cũng không có thì phụ đề có thể sai chữ |

Người dùng không ghi mã bài thì suy từ tên file hoặc trang bìa PPT, rồi nói rõ mã đã chọn.

**Tham khảo SGK.** Làm bài nào thì lấy đúng vài trang của bài đó: `python3 tai_sgk.py VL10 39-44 <thư mục đầu vào>`. Mở ra đọc để nắm kiến thức, học cách sách trình bày, và đối chiếu ảnh minh hoạ, chú thích. Không vào được taphuan.nxbgd.vn thì nhờ người dùng tải hoặc chụp vài trang đó. Lệch thì báo người dùng, không tự sửa nội dung, không chép hình trong sách.

## 4. Có bản đầu tiên rồi thì sửa thẳng trên .story

File `.story` là bản gốc, người dùng chỉnh tay trong Storyline lúc nào cũng được. Có ảnh, giọng mới thì `bash sua.sh <bai.story> <kết quả> --bo-sung <đầu vào>`: chỗ đã chỉnh tay được giữ nguyên. Sửa khác thì `sua.sh` với danh sách việc. Không dựng lại từ kế hoạch, trừ khi họ muốn làm lại cả bài và biết là mất phần chỉnh tay.

## 5. Giao bài

Mở xem từng ảnh trong `xem_truoc/` trước khi giao, đặt cạnh slide cùng loại trong template của đúng môn và lớp, nói rõ slide nào còn xấu. Nhận xét (comment) của người duyệt trên PPT phải làm xong hoặc hỏi lại từng cái. Người dùng góp ý thì sửa xong ghi lại bằng `bai_hoc.py` để bài sau không lặp.

Đưa file `.story`, gói SCORM và các chỗ cần người xem lại. Nhắc người dùng mở thử `.story` bằng Storyline trước khi nộp: mới có một bài Vật lí 10 được mở thử, câu hỏi, kéo thả, lớp và publish thì chưa.
