# Soát bài trước khi giao

## Lỗi người duyệt hay bắt

| Lỗi | Cách phát hiện |
|---|---|
| Chữ hiện sớm hoặc muộn so với lời | `khop_loi.py`. Xem Preview và chụp vài ảnh thì bỏ sót khoảng giữa các lần chụp |
| Tiêu đề phần hiện theo từ nối, sớm vài giây | Đọc cột "nhắc": tiêu đề phải theo từ khoá |
| Tiêu đề, banner biến mất ngay cuối slide | `kiem_tra_story.py` báo; do vật có Duration cố định mà slide đã dài thêm |
| Thiếu, thừa chữ so với kịch bản | `doc_story.py --loi`, so từng dòng |
| Sai dấu: kiên/kiện, si/vi, cần/cản | Đọc chữ bằng `doc_story.py`, không đọc trên ảnh chụp nhỏ |
| `f0` chưa thành f₀, chữ thường bị để Cambria Math, đậm lẻ một chữ | `doc_story.py` in font từng khung; nhìn ảnh `ve_story.py --phong 2` |
| Chữ cũ của template còn sót | `dung_story.py` liệt kê "Chữ của template còn giữ nguyên" |
| Mũi tên nhảy sai slide | `kiem_tra_story.py`; nối lại bằng `sua_story.py --nut` |
| Tên slide "Untitled", "Phần..." hiện ở mục lục | `sua_story.py --ten-theo-tieu-de` |
| Tên bài trên khung phát vẫn là bài cũ | Dòng thứ hai của `doc_story.py`; sửa bằng `--tieu-de` |
| Lời giảng tắt tiếng, nút hỏng có từ bản cũ | Dòng `LỖI CŨ` của `kiem_tra_story.py`, hoặc chạy không có `--goc` |
| Chữ câu hỏi đã sửa mà phần chấm điểm, phần xem lại vẫn chữ cũ | Sửa trong Form View; `doc_story.py` đánh dấu slide câu hỏi chấm điểm |
| Chữ trong Text Box, hình của Word bị sót | Các dòng `CẦN XEM` của `doc_nguon.py` |
| Vật bị kéo giãn ngang, công thức hở hoặc rớt chữ, hiện thanh cuộn | `kiem_tra_story.py` báo "kéo giãn" khi vật dựng sai cỡ khung; công thức thì phải nhìn trong Preview |
| Chữ quá nhỏ trên khung 1920x1080 | Cỡ chữ không tự theo khung: khung cao gấp đôi thì `pt` cũng gấp đôi. Lấy theo cỡ chữ của template |
| Audio của slide khác | `moc_audio.py` báo nhầm audio khi có `loi_thoai` |

## Đọc kết quả khop_loi.py

Chữ hiện từ 0,5 giây trước tới 1,5 giây sau lúc nhắc tới là đạt. Các ca hay gặp mà không phải lỗi:

- Khái niệm được nhắc tên trước rồi mới định nghĩa: hiện ở lần nào cũng được.
- Chữ là câu tóm tắt, lời giảng diễn đạt khác: script chỉ khớp một phần, tự nghe hoặc đọc lời quanh đó.
- Năm và số lớn được so theo cách đọc đủ ("một nghìn chín trăm bốn mươi lăm"). Giọng đọc tắt "một chín bốn lăm" thì chỉ khớp một phần, tự nghe lại.
- Sơ đồ, tổng kết lặp lại chữ đã hiện.

Mốc từng từ do Storyline tạo khi chèn audio là chính xác nhất. Phụ đề nhập từ ngoài chỉ có mốc từng câu nên từng từ là nội suy, sai số tới khoảng 0,3 giây.

Khung chữ hiện từng đoạn (By Paragraph) hay lệch một bậc vì một lần Enter thừa thành thêm một đoạn. `doc_story.py` in số đoạn và mốc của từng đoạn; đếm trước khi sửa mốc.

Người dùng còn mở Preview thì `khop_loi.py --preview` soát đúng bản họ đang xem, không cần đóng Storyline. Cách này dùng mốc từng câu và tách riêng từng dòng, nên dòng là nửa sau của một câu (hiện cùng lúc với nửa đầu) có thể bị báo SỚM nhầm. Gặp vậy thì đóng Storyline rồi soát lại trên file `.story` trước khi sửa.

## Báo cáo cho người dùng

Dùng bảng ngắn, viết cho người không biết kỹ thuật:

1. Đã sửa: `Slide | Trước | Sau`.
2. Cần bạn xem: từng điểm, kèm số slide và giây.
3. Kịch bản có vẻ sai ở đâu (vẫn chép nguyên).
4. Chưa kiểm được gì.

Ảnh do `ve_story.py` vẽ gần giống Storyline nhưng không phải bản chụp: không có bóng đổ, ảnh GIF chỉ lấy khung đầu (có thể trống). Muốn chắc thì xem Preview.
