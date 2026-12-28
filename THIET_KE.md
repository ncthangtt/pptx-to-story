# Việc của thiết kế

Dành cho người dùng ở vị trí **thiết kế**: làm ảnh cho bài rồi giao cho học liệu. Không cần template, không dựng `.story`.

## 1. Biết cần ảnh nào

1. `python3 ra_soat.py <thư mục người dùng gửi> thiet_ke`.
2. Xếp file vào một thư mục mới **ngoài kho này**: `ppt.pptx`, `kich_ban.docx` nếu có. Chép ra rồi đổi tên bản chép, không sửa file gốc.
3. `python3 thiet_ke.py xem <đầu vào> <mã bài>`. Lệnh in từng ảnh cần làm theo đúng số slide của PPT, và ghi `<mã>_CAN_THIET_KE.docx`. Lệnh cũng in **nhận xét (comment) của người duyệt trên PPT**: cái nào nói về hình thì phải làm theo, kể cả khi PPT đã có sẵn hình đó. Xong cái nào thì điền `cach_xu_ly` trong `nhan_xet.json`; giao ảnh khi các nhận xét về hình đã xong.
4. **Mở từng slide PPT ra so.** Máy không nhận ra hình ghép từ nét vẽ rời, và báo "AI MỞ XEM". Slide nào thật sự cần làm lại hình thì thêm khối `{"anh": "THIEU_slide09_1.png"}` vào slide đó trong `ke_hoach.json` (số slide hai chữ số, số sau là thứ tự ảnh), ghi nội dung vào `"mo_ta_anh": {"THIEU_slide09_1.png": "..."}` ở đầu file, rồi chạy lại lệnh.
5. Soát nội dung theo SOAT_NOI_DUNG.md: hình trên PPT có khi không khớp số liệu trên slide, vẽ theo là sai.
6. Gửi người dùng **một tin nhắn**: danh sách ảnh chia hai nhóm "vẽ bằng code" và "tìm ảnh thật", chỗ chưa rõ kèm đề xuất, chỗ nội dung cần người soạn chốt.

Người dùng đã có sẵn danh sách học liệu gửi thì làm theo danh sách đó. Họ muốn làm thẳng theo PowerPoint cũng được: chỉ cần tên file có số slide.

## 2. Vẽ hình bằng code

Cho sơ đồ, đồ thị, cấu tạo của Lí, Hoá, Sinh, Địa. Cách viết: VE_HINH.md. Với **mỗi** hình:

1. **Nói tham khảo ở đâu trước khi vẽ**: sách nào, trang nào, hình nào. Phải mở trang đó ra đọc.
2. Viết `hinh_ve/slide5_1.json`, có `can_cu` và `kiem`. `kiem` liệt kê từng chi tiết khoa học trong hình kèm nơi đã đọc: chiều mũi tên, số lượng, tên gọi, điểm cắt trục, tỉ lệ.
3. `python3 ve_hinh.py ve <đầu vào>`, mở ảnh ra xem, tự sửa cho hết lỗi.
4. Gửi người dùng xem ảnh và `hinh_ve/_DUYET.html`. Hỏi hai điều: **đúng kiến thức chưa, nét vẽ đã vừa ý chưa**. Họ chê độ dày nét, màu, bố cục, kiểu mũi tên thì sửa rồi gửi lại, tới khi họ đồng ý.
5. Họ đồng ý thì ghi: `python3 ve_hinh.py duyet <đầu vào> slide5_1 "<tên người duyệt>"`. AI không tự duyệt.

## 3. Tìm ảnh thật

Xem TIM_ANH.md: tìm Wikimedia Commons trước, mở từng ảnh ra xem, đưa người dùng chọn, tải bản gốc, ghi dòng nguồn chữ trắng nhỏ ở góc trái dưới ảnh.

## 4. Lời đọc cho AI giọng nói

Xem LOI_DOC.md: AI viết kí hiệu, số, công thức thành chữ, chia đoạn ngắn, thêm câu mồi tiếng Anh, giao `<mã>_LOI_DOC.docx`. Để file này trong thư mục đầu vào. Làm **sau khi người soạn đã chốt nội dung** (SOAT_NOI_DUNG.md). Thiết kế tự tạo giọng. Bài có tiếng Anh thì làm thủ công và nghe kĩ từng từ: từ đọc sai thì tạo lại vài lần hoặc viết theo âm (LOI_DOC.md, mục Dặn thiết kế).

Có file giọng rồi thì để vào `giong/` và chạy `python3 phat_am.py <đầu vào> <mã bài>` **trước khi giao**: máy nghe các từ tiếng Anh và chỉ ra chỗ đáng nghi để nghe trước. Máy có thể sót, nên người làm giọng vẫn phải tự nghe. Xem PHAT_AM.md.

## 5. Giao cho học liệu

`python3 thiet_ke.py giao <đầu vào> <thư mục ra>`. Lệnh gom ảnh trong `hinh_anh/` và các hình đã duyệt, đặt tên theo số slide, kèm bảng nguồn. Hình chưa duyệt bị giữ lại và báo tên.

- Hình vẽ bằng code là PNG bình thường, nhưng trong file có cất thêm phần chữ. Học liệu đưa vào bài thì chữ trong hình thành chữ thật, sửa được trong Storyline.
- **Gửi zip hoặc gửi dạng tệp.** Gửi dạng ảnh qua Zalo, hoặc mở ra lưu lại bằng phần mềm khác, thì chữ dính vào hình như ảnh thường.
- Giọng đọc đặt tên `Slide5.mp3`, để trong thư mục `giong` cạnh `hinh_anh`.
