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
| `vo_ten` | Tên slide trong template (biểu thức tìm kiếm, chữ thường) cho từng loại: `muctieu`, `noidungbai`, `phan`, `noidung`, `tongket`. Công cụ tìm theo tên trước vì mỗi bản template đánh số slide một khác, không thấy mới dùng số trong `vo` |
| `mui_ten` | `true` nếu template chuyển trang bằng hai mũi tên đặt ngay trên slide |
| `mau` | Kiểu đầu mục và cách bày slide Mục tiêu, Nội dung bài học, Phần của môn, xem mục dưới |
| `player` | Tên file màu thanh điều khiển |

Khung slide là 1080 x 608. Công cụ hiện chỉ dựng cho cỡ này.

### Khai `mau` cho đúng template

Mỗi môn bày một kiểu, đừng chép kiểu của môn khác sang. Trước khi khai, mở ảnh nhỏ `R....jpg` của từng slide trong template (nằm trong `story/media`, tên ghi ở `story/slides/_rels`): đó là ảnh do chính Storyline chụp, màu đáng tin nhất. Template không có thứ gì thì **không tự vẽ thêm**.

| Khoá | Ý nghĩa |
|---|---|
| `dau_muc.kieu` | `chu`: chỉ có chữ. `gach`: có gạch dọc trước chữ. `so_gach`: số 01, gạch dọc, chữ. `the`: chữ nằm trong thẻ màu, `so` là `tron` hoặc `o` nếu số đứng riêng |
| `dau_muc.hoa_so` | `false`: đầu mục đánh số 1, 2, 3 giữ kiểu chữ của PPT, chỉ mục La Mã in hoa. Bỏ trống: đầu mục nào cũng in hoa |
| `tong_ket` | `giua`: chữ "Tổng kết" căn giữa. `san`: chữ có sẵn trong nền |
| `muc_tieu`, `noi_dung_bai` | `tieu_de`: ảnh chữ (`anh`, `o`), chữ có sẵn trong nền (`san`), băng màu (`bang`) hoặc vị trí chữ (`giua`). `khung`: khung chung. `hang`: khung từng dòng, `hang.dau` là ô đầu dòng: `anh`, `so` hoặc `nhan`. `cot` và `the_cot`: tới bao nhiêu mục thì xếp thành cột |
| `phan` | `khung`, `nhan` (viên nền sau chữ PHẦN) hoặc `so_tron`, cỡ và màu hai dòng chữ, `muc`: các mục nhỏ bên dưới |

Môn không khai `mau` thì đầu mục chỉ có chữ, danh sách và trang Phần dùng khung chung.

3. Dựng thử bằng bài mẫu rồi xem ảnh:

```bash
python3 vi_du/tao_bai_mau.py /tmp/thu SH11
cp T_SH11.story /tmp/thu/
bash lam.sh SH11B01 /tmp/thu /tmp/ra
```

Font chưa có trong `font/` thì thêm file `.ttf` vào đó và khai trong `FILES` của `lib.py` và `FONTS` của `xuat_scorm.py`.

Bộ kiểm báo "chưa từng thấy" hoặc "con lạ" ở những chỗ template mới có mà công cụ không đụng tới: học thêm từ file thật bằng `python3 hoc_mau.py mau.json <các thư mục .story đã giải nén>`. Lệnh này ghi đè `mau.json`, nên đưa vào càng nhiều file thật càng tốt.

Tiếng Anh (`TA`) mới có font. Có template thì đổi khoá thành `TA10` (hoặc lớp tương ứng) và điền các trường còn lại.
