# Tìm ảnh thật

Dành cho thiết kế: cảnh, người, vật, hiện vật, bản đồ lịch sử. Sơ đồ, đồ thị thì vẽ (VE_HINH.md). Không dùng AI tạo ảnh.

Ảnh "miễn phí" phần lớn vẫn có bản quyền, tác giả chỉ cho dùng kèm điều kiện. Giấy phép phải **đọc được trên trang gốc**, không đoán.

| Giấy phép | Dùng được không |
|---|---|
| Public domain, CC0 | Được, chọn trước. Không phải ghi nguồn lên ảnh |
| CC BY | Được, phải ghi nguồn |
| CC BY-SA | Được khi hai nhóm trên không có ảnh đạt. Phải ghi nguồn; ảnh đã sửa, ghép cũng phải để cùng giấy phép, báo người dùng biết |
| NASA | Được, phải ghi nguồn NASA. Có ảnh trong kho của bên khác, đọc phần mô tả |
| Có NC, ND, hoặc giấy phép lạ | Không |
| Pexels, Unsplash | Giấy phép riêng của trang. Chỉ đưa link, người dùng tự đọc điều khoản và tự tải |
| Getty, iStock, Shutterstock, "royalty-free" | Không, phải mua |

Ảnh rõ mặt người, trẻ em, logo: báo người dùng, ưu tiên ảnh khác.

## Các bước

1. **Chốt từng chỗ**: tên ảnh theo danh sách (`slide5_1`), ảnh phải cho thấy gì, ở đâu, thời kì nào.
2. **Đổi sang từ khoá tiếng Anh cụ thể**: tên khoa học, địa danh, tên hiện vật. Mỗi chỗ 2, 3 từ khoá. "Trống đồng" thành `Dong Son drum`, "ruộng bậc thang" thành `rice terraces Mu Cang Chai`. Từ chung chung dễ ra ảnh nước khác.
3. **Tìm**: `python3 tim_hinh.py tim <đầu vào> slide5_1 "Dong Son drum" "Dong Son bronze"`. Lệnh tìm Wikimedia Commons trước, thiếu mới sang Openverse. Bài về Trái Đất, thiên văn thêm `--nasa`.
4. **Mở từng ảnh** trong `tim_anh/slide5_1/` ra xem. Bỏ ảnh sai đối tượng, sai vùng, sai thời kì, có hình mờ, mờ nhoè. Tiêu đề đúng chưa chắc ảnh đúng.
5. **Đưa người dùng chọn**: gửi `tim_anh/_CHON.html`, mỗi chỗ nói một câu đề xuất ảnh nào, vì sao. Họ trả lời "slide5_1 lấy ảnh 2".
6. **Tải**: `python3 tim_hinh.py chon <đầu vào> slide5_1 2`. Ảnh vào `hinh_anh/`, nguồn vào `nguon_anh_goc.csv`.
7. **Mở ảnh đã tải ra xem**: dòng nguồn có đọc được, có đè nội dung không.

## Dòng nguồn trên ảnh

- Chữ trắng nhỏ ở góc trái dưới của ảnh, không có nền. Góc ảnh sáng quá không đọc được chữ thì báo người dùng, đề xuất ảnh khác. Bản chưa có chữ nằm ở `hinh_anh_goc/`.
- Ảnh Commons lấy đúng dòng Attribution trong hộp "Download this file" của ảnh đó, không tự đặt mẫu.
- Báo `See page for author` thì mở trang gốc tìm tên tác giả rồi dùng lệnh `ghi`. Ảnh NASA mà mô tả ghi người xử lí ảnh khác thì cũng dùng `ghi` với đúng tên đó.
- Đưa vào bài thì không cắt mất góc này.

## Ảnh người dùng tự tải

```bash
python3 tim_hinh.py ghi <đầu vào> slide5_1 "anh_tai_ve.jpg" "<tác giả>" "CC BY 4.0" "<link trang gốc>"
```

| Gặp | Làm |
|---|---|
| Lỗi 429, "quá nhiều lượt hỏi" | Lệnh tự chờ vài lần. Vẫn lỗi thì để vài phút rồi chạy lại, không gọi dồn |
| Vẫn 429, hoặc mạng chặn | Mở `https://commons.wikimedia.org/w/index.php?title=Special:MediaSearch&type=image&search=<từ khoá>` trong trình duyệt, tải ảnh, chép tác giả và giấy phép trong hộp Download rồi dùng lệnh `ghi` |
