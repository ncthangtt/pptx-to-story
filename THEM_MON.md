# Thêm môn hoặc lớp mới

Mỗi môn và lớp là một mục trong `mon/mon.json`, khoá là mã môn hai chữ và số lớp, ví dụ `SH11`. Cần có template `.story` của môn đó.

1. Xem template có những slide nào và có vật gì:

```bash
python3 bo_sua/scripts/doc_story.py T_SH11.story
```

2. Chép mục giống nhất trong `mon/mon.json` thành khoá mới rồi sửa:

| Trường | Ý nghĩa |
|---|---|
| `ten` | Tên môn |
| `dau`, `than`, `chu` | Font và cỡ của đầu mục, nội dung, chú thích ảnh |
| `cong_thuc` | Font công thức, nếu môn có quy định |
| `mau_dau`, `mau_phu` | Màu tiêu đề, màu đề mục con (có dấu `#`) |
| `nhan`, `vien`, `nhat`, `bong`, `the` | Màu nhãn, viền, nền nhạt, bóng, nền thẻ (không có `#`) |
| `nhan2` | Màu nhấn thứ hai, cho vế đối lập khi so sánh. Phải đủ tối để chữ trắng đọc được. Không ghi thì là cam đậm |
| `phan_khung` | `[trái, trên, phải, dưới]`: khung có sẵn trong nền của trang mở phần, chữ đặt vào đó. Nền không có khung thì bỏ qua |
| `nhan_manh` | Màu chữ nhấn `~...~` |
| `vo` | Slide lấy nền cho từng loại: `bia`, `muctieu`, `noidung`, `phan`. Giá trị là phần đuôi tên file: `slide5.xml` ghi `"5"`, `slide.xml` ghi `""`. Không có trang mở phần thì bỏ `phan` |
| `bia` | Vị trí các ô chữ trên bìa, mỗi ô `[trái, trên, rộng, cao, cỡ chữ, giãn dòng]`. Hai ô là tên chương rồi tên bài; một ô thì công cụ dồn cả hai vào đó |
| `bongden` | `[đuôi tên slide, đầu mã ảnh]` của nhân vật ở góc, lấy ở slide nội dung mà nhân vật đứng đúng chỗ thường thấy nhất trong template. Công cụ đặt nhân vật đúng chỗ, đúng cỡ đó, slide nào nội dung bị che thì bỏ. Không có nhân vật thì bỏ |
| `logo` | `[loại vỏ, đầu mã ảnh, [trái, trên, phải, dưới]]` nếu logo là ảnh nằm trên slide chứ không nằm trong layout |
| `player` | Tên file màu thanh điều khiển |

Khung slide là 1080 x 608. Công cụ hiện chỉ dựng cho cỡ này.

3. Dựng thử bằng bài mẫu rồi xem ảnh:

```bash
python3 vi_du/tao_bai_mau.py /tmp/thu SH11
cp T_SH11.story /tmp/thu/
bash lam.sh SH11B01 /tmp/thu /tmp/ra
```

Font chưa có trong `font/` thì thêm file `.ttf` vào đó và khai trong `FILES` của `lib.py` và `FONTS` của `xuat_scorm.py`.

Bộ kiểm báo "chưa từng thấy" hoặc "con lạ" ở những chỗ template mới có mà công cụ không đụng tới: học thêm từ file thật bằng `python3 hoc_mau.py mau.json <các thư mục .story đã giải nén>`. Lệnh này ghi đè `mau.json`, nên đưa vào càng nhiều file thật càng tốt.

Tiếng Anh (`TA`) mới có font. Có template thì đổi khoá thành `TA10` (hoặc lớp tương ứng) và điền các trường còn lại.
