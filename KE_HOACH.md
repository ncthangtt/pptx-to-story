# Viết và sửa ke_hoach.json

`ke_hoach.json` nằm trong thư mục đầu vào, nói cho công cụ biết mỗi slide có gì. Bản nháp do máy tạo từ PPT. Bạn chỉ ghi nội dung; vị trí, cỡ khung, màu, font, lúc hiện do công cụ lo. Xem một bài đầy đủ ở `vi_du/bai_mau/ke_hoach.json`.

Gõ sai tên trường, thiếu ảnh, thiếu đáp án, bảng lệch cột thì công cụ liệt kê hết chỗ sai rồi dừng.

## Phần đầu

| Trường | Bắt buộc | Ý nghĩa |
|---|---|---|
| `ma` | có | Mã bài, ví dụ `"DL10B07"` |
| `mon` | có | Môn và lớp trong `mon/mon.json`, ví dụ `"DL10"` |
| `ten` | có | Tên bài trên bìa |
| `chuong` | không | Dòng tên chương trên bìa |
| `slide` | có | Danh sách slide, đúng thứ tự PPT |
| `template` | không | Tên file template, khi thư mục có nhiều file `T_*.story` |
| `nguon_anh` | không | `{"slide5_1.png": "Wikimedia Commons"}`, đi vào file Excel nguồn ảnh |
| `giong` | không | `false` nếu cả bài cố ý không có giọng |
| `can_xem_lai` | không | Việc phải xem do bản nháp ghi ra. Còn mục nào thì công cụ chưa dựng bản chính |
| `ghi_chu` | không | Ghi gì cũng được, công cụ bỏ qua. Dùng được ở mọi cấp |

## Các kiểu slide

Trường `kieu` là một trong sáu loại:

| `kieu` | Dùng cho | Trường chính |
|---|---|---|
| `bia` | Bìa | không cần gì thêm |
| `muc_tieu` | Mục tiêu bài học | `tieu_de`, `y` |
| `noi_dung_bai` | Nội dung bài học | `tieu_de`, `y` |
| `phan` | Trang mở phần | `tieu_de`, `phu` |
| `noi_dung` | Slide nội dung | `tieu_de`, `phu`, `khoi`, `lop` |
| `trac_nghiem` | Câu hỏi | `tieu_de`, `cau_hoi`, `dap_an`, `dung` |

Trường dùng được cho mọi slide:

| Trường | Ý nghĩa |
|---|---|
| `ten` | Tên trong mục lục, khi muốn khác tiêu đề |
| `phu` | Dòng phụ dưới tiêu đề |
| `so` | Số đứng trước tiêu đề |
| `con` | `true`: thụt vào một cấp trong mục lục |
| `giong` | Tên file giọng (hoặc danh sách) nếu tên file không có số slide. `false`: slide này không có giọng |
| `giong_du` | `true`: đã nghe lại, chấp nhận giọng khác kịch bản hoặc đọc thiếu |
| `loi_thoai` | Lời giảng của slide, thắng kịch bản |
| `ngoai_ppt` | `true`: slide không có trên PPT. Số slide PPT vẫn được so đúng, và số trong tên file giọng vẫn tính theo PPT |

`y` là danh sách ý: `["Ý một", "Ý hai"]`, hoặc có nhãn: `[["Phần I", "Mở đầu"], ["Phần II", "Nội lực"]]`.

## Khối

Slide `noi_dung` nên có một đến bảy khối, mỗi khối là một thẻ, hiện lần lượt. Công cụ tự xếp hàng, cột và chọn cách ít chật nhất.

| Trường | Ý nghĩa |
|---|---|
| `chu` | Một chuỗi, hoặc danh sách dòng. Dòng bắt đầu bằng `- ` là gạch đầu dòng |
| `anh` | Tên file trong `hinh_anh/`, hoặc danh sách ảnh đặt cạnh nhau |
| `chu_thich` | Chú thích ảnh. Nhiều ảnh thì ghi danh sách |
| `nhan` | Nhãn tô màu nằm trên mép thẻ |
| `bang` | Bảng: danh sách hàng, hàng đầu là tiêu đề. Các hàng phải cùng số ô |
| `cot` | Tỉ lệ bề rộng cột, ví dụ `[1, 2, 2]` |
| `cot_dau` | `false`: cột đầu là ô thường, không in đậm |
| `nen` | `"nhat"`: thẻ có nền màu nhạt |
| `ket` | `true`: khung kết luận, có viền, chữ canh giữa |
| `moc` | Cụm từ trong lời đọc. Khối hiện đúng lúc đọc tới cụm này |

Một khối có cả `chu` và `anh` thì chữ và ảnh nằm chung một thẻ. Muốn ảnh to thì để ảnh thành khối riêng.

## Định dạng trong chữ

| Gõ | Ra |
|---|---|
| `**đậm**` | chữ đậm |
| `~nhấn~` | đậm và tô màu nhấn |
| `H_2_O` | số 2 nhỏ, ở dưới |
| `10^3^ m` | số 3 nhỏ, ở trên |
| **Dấu phải đủ cặp** | Mở mà quên đóng thì công cụ dừng và chỉ chỗ |
| `\\_` `\\^` `\\~` `\\*` | chính ký tự đó (trong JSON phải gõ hai dấu `\`) |

## Trắc nghiệm

```json
{"kieu": "trac_nghiem", "ngoai_ppt": true, "tieu_de": "LUYỆN TẬP", "ten": "Câu 1",
 "cau_hoi": "Hơi nước gặp lạnh trên cao thì chuyển thành gì?",
 "dap_an": ["Nắng", "Những hạt nước nhỏ", "Gió", "Nước biển"],
 "dung": "B",
 "phan_hoi_dung": "Hơi nước ngưng tụ thành hạt nước nhỏ.",
 "phan_hoi_sai": "Em hãy xem lại phần ngưng tụ."}
```

- Hai đến sáu đáp án. Không cần gõ "A.", "B.".
- Một đáp án: bấm là biết đúng sai ngay, sai thì chọn lại được, đúng rồi thì khoá. Nhiều đáp án (`"dung": ["A", "C"]`): chọn xong bấm "Kiểm tra". Câu chỉ có một đáp án đúng mà vẫn muốn kiểu này thì thêm `"nhieu": true`.
- `anh` và `chu_thich`: hình bên phải câu hỏi.
- Câu nào có trong kịch bản mà không có trên PPT thì nằm ở `goi_y_trac_nghiem.json`. Muốn dùng thì chép vào `slide`. Câu chưa có `dung` thì phải điền, công cụ không đoán.

## Bảng nổi

Thêm `lop` vào slide `noi_dung`: mỗi mục là một nút ở đáy slide, bấm vào thì bảng nổi mở ra.

```json
"lop": [{"nut": "Nước ngầm là gì?", "chu": "Nước mưa thấm xuống đất, đọng lại trong các lớp đất đá."}]
```

Mỗi mục có `nut`, `chu` hoặc `anh`, thêm được `tieu_de`, `chu_thich`, và `moc` cho lúc nút hiện ra. Lời đọc của slide tạm dừng khi bảng nổi mở, đóng lại thì đọc tiếp.

## Khi công cụ báo

Chữ tràn, slide chật và nhãn quá dài làm công cụ dừng. Muốn xem hình trước khi sửa thì chạy với `NHAP=1`.

| Báo | Làm gì |
|---|---|
| `CHẬT: thiếu 46px` | Bớt chữ, bỏ bớt ảnh, gộp khối, hoặc chuyển một phần thành bảng nổi |
| `NHÃN DÀI HƠN KHUNG` | Rút nhãn, hoặc đưa vào `chu` thành dòng `**đậm**` |
| `NÊN SẮP LẠI TAY` | PPT vẽ bảng hoặc sơ đồ bằng ô chữ rời. Mở PPT, viết lại thành `bang` |
| `THIẾU ẢNH` | Xin ảnh, đặt đúng tên. Tên `THIEU_...` là chỗ PPT để trống |
| `giọng chỉ khớp 30% lời giảng` | Thường là nhầm file. Nghe lại; đúng là file đó thì ghi lời thật vào `loi_thoai` |
| `giọng mới đọc 34% lời giảng` | Thiếu một file giọng của slide, hoặc giọng thu trước khi kịch bản đổi. Chấp nhận thì ghi `"giong_du": true` |
| `CÓ THỂ CẢ BỘ ẢNH LỆCH SỐ` | Thiết kế đánh số theo bản PPT cũ. Mở từng ảnh, sửa tên ảnh trong kế hoạch cho đúng slide |
| `N giây đầu chỉ có tiêu đề` | Thêm `moc` cho khối đầu, hoặc thêm một khối mở đầu |
