# Soạn lời đọc cho thiết kế tạo giọng

Đầu ra là một file văn bản hai phần: **lời gốc** (lấy từ Ghi chú PPT, trống thì lấy `kich_ban.docx`) và **lời cho AI đọc** (đã viết ký hiệu, số, công thức thành chữ, chia đoạn, kèm câu mồi tiếng Anh). Công cụ không tạo giọng: người tự tạo và tự nghe. **Bài có tiếng Anh thì thiết kế phải tạo giọng thủ công**, nghe kĩ từng từ tiếng Anh và chỉnh tới khi đúng; AI đừng nhận làm thay cả bài.

## Các bước

1. Lấy lời, máy chuẩn hoá và chia đoạn bản nháp:
   `python3 loi_doc.py rut <ppt.pptx hoặc thư mục đầu vào> <loi_doc.json> <mã bài>`
   Mã bài quyết định cách đọc: `F` ở bài Hoá là fluorine, ở bài Vật lí là lực.
2. **Đọc từng đoạn `doc` cạnh `goc`** và sửa trong `loi_doc.json`. Máy không hiểu câu, nên phải tự soát:
   - Lỗi gõ mà vẫn thành tiếng ("cảu"), chữ hoa giữa câu, dấu phẩy thừa.
   - Số, công thức, đơn vị có đọc đúng nghĩa không. Chữ `tA`, `vt` viết liền phải tách và đọc thành tiếng.
   - Tên riêng tiếng Anh có chữ trùng tiếng Việt thì tự gắn dấu nháy cho cả cụm.
   - Chỗ dễ nghe nhầm thì thêm dấu phẩy: "tại thời điểm ban đầu tê không, bằng không".
3. Viết câu mồi vào `moi` cho mọi đoạn có từ tiếng Anh.
4. `python3 loi_doc.py kiem <loi_doc.json>` tới khi in `ĐẠT`. Mục "SỬA TAY SO VỚI LỜI GỐC" chỉ được có lỗi gõ và cách đọc. Có chỗ đổi ý thì trả lại như gốc.
5. `python3 loi_doc.py xuat <loi_doc.json> <mã>_LOI_DOC.docx`, mở ra xem rồi giao. Nghi sai kiến thức, số liệu thì liệt kê cho người dùng, không tự sửa.

Mẫu một đoạn trong `loi_doc.json`:

```json
{"moi": "Plants take in 'carbon dioxide' and release 'oxygen'.",
 "doc": "Khi có ánh sáng, cây xanh hấp thụ 'carbon dioxide' và thải ra 'oxygen'."}
```

Từ tên riêng tiếng Việt bị báo nhầm là tiếng nước ngoài thì thêm vào danh sách `bo_qua` trong file đó.

## Quy tắc

- **Chỉ đổi cách viết để đọc, không đổi ý, không thêm bớt câu.** Mỗi slide ở phần 2 khớp đúng slide đó ở phần 1. Phụ đề luôn lấy từ lời gốc, không lấy từ phần 2.
- **Đoạn có tiếng Anh dài khoảng 40 đến 60 từ**, vì AI đọc dài sẽ quên giọng tiếng Anh. Đoạn thuần tiếng Việt được dài tới khoảng 150 từ, không cần câu mồi.
- **Câu mồi**: đúng một câu tiếng Anh tự nhiên, đúng kiến thức, nên dưới 20 từ, chứa đủ mọi từ tiếng Anh của đoạn. Mọi từ tiếng Anh nằm trong dấu nháy đơn, ở cả câu mồi lẫn lời giảng.
- **Mỗi ký hiệu một cách đọc**, khai ở `mon/cach_doc.json`. Muốn đổi thì sửa ở đó, không sửa lẻ từng chỗ. Công thức chưa có trong bảng thì thêm vào bảng.
- Trong bài chữ nào đã viết sẵn tên tiếng Việt (sắt, đồng) thì giữ. Chỉ ký hiệu và công thức mới đổi theo bảng.

## Dặn thiết kế

- Giữ đúng giọng nhóm đã chốt, không tự đổi giọng. Câu mồi nhắc AI chuyển sang tiếng Anh, không bảo đảm từ nào cũng đúng.
- **Tự nghe hết các từ ở dòng "Nghe kỹ".** Sau đó chạy `phat_am.py` (PHAT_AM.md) để máy chỉ thêm từ đáng nghi. Máy hỗ trợ, không thay việc nghe.
- Từ đọc sai thì thử lần lượt:
  1. Giữ câu mồi, tạo lại đoạn đó vài lần. AI tạo sinh nên mỗi lần đọc một khác, chọn lần đúng.
  2. Viết từ đó theo âm trong ô tạo giọng, ví dụ `dioxide` viết "đaióksize". Đây là gợi ý để thử, chưa kiểm cách viết nào ăn với giọng nào: thử vài cách rồi nghe.
- **Cách viết theo âm chỉ nằm trong ô tạo giọng.** Không sửa Ghi chú PPT hay kịch bản, vì phụ đề lấy từ đó. Muốn ghi lại để file Word có sẵn thì thêm `viet_am` vào đoạn trong `loi_doc.json`, còn `doc` giữ nguyên từ gốc:

  ```json
  {"moi": "Plants take in 'carbon dioxide'.", "doc": "Cây xanh hấp thụ 'carbon dioxide'.", "viet_am": {"dioxide": "đaióksize"}}
  ```
- **Cắt bỏ câu mồi trước khi giao file.** Còn sót thì học sinh nghe thấy, và công cụ dựng bài khớp sai lúc hiện chữ.
- Lưu đúng tên ghi trên mỗi khung: `Slide5.mp3`, hoặc `Slide5_a.mp3`, `Slide5_b.mp3`. Không cần ghép các đoạn, công cụ dựng bài tự nối theo thứ tự chữ cái.

## Nơi có kết nối Google Docs

`python3 loi_doc.py gdoc <loi_doc.json> <thư mục>` ghi hai file:

1. Tải `loi_cho_ai_doc.docx` lên Drive, để Drive đổi sang Google Docs. Đổi tên tab có sẵn thành "2. Lời cho AI đọc".
2. Thêm tab "1. Lời gốc" ở vị trí 0 (`addDocumentTab`, `index: 0`), thay `TAB` trong `tab_loi_goc.json` bằng mã tab vừa nhận rồi gửi các yêu cầu đó. Đọc lại tab và so với lời gốc.

Không có kết nối thì giao file Word, nội dung như nhau.
