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
| `diem` | không | `true`: hiện dòng "Điểm" trên các slide câu hỏi. Đúng lượt đầu 10 điểm, đúng lượt hai 5 điểm. Điểm chỉ hiện trong bài, không gửi lên LMS |
| `giong` | không | `false` nếu cả bài cố ý không có giọng |
| `can_xem_lai` | không | Việc phải xem do bản nháp ghi ra. Còn mục nào thì công cụ chưa dựng bản chính |
| `ghi_chu` | không | Ghi gì cũng được, công cụ bỏ qua. Dùng được ở mọi cấp |

## Các kiểu slide

Trường `kieu` là một trong các loại:

| `kieu` | Dùng cho | Trường chính |
|---|---|---|
| `bia` | Bìa | không cần gì thêm |
| `muc_tieu` | Mục tiêu bài học | `tieu_de`, `y` |
| `noi_dung_bai` | Nội dung bài học | `tieu_de`, `y` |
| `phan` | Trang mở phần | `tieu_de`, `phu` |
| `noi_dung` | Slide nội dung | `tieu_de`, `phu`, `khoi`, `lop` |
| `trac_nghiem` | Câu hỏi | `tieu_de`, `cau_hoi`, `dap_an`, `dung` |
| `dien` | Gõ chữ hoặc số vào ô trống | `tieu_de`, `cau_hoi`, `dong` |
| `chon` | Bấm vào ô, chọn trong danh sách | `tieu_de`, `cau_hoi`, `dong` |
| `keo_tha` | Kéo thẻ vào chỗ trống | `tieu_de`, `cau_hoi`, `dong`, `nhieu` |
| `phan_loai` | Kéo thẻ vào đúng nhóm | `tieu_de`, `cau_hoi`, `nhom` |
| `dung_sai` | Bảng khẳng định, chọn Đúng hoặc Sai | `tieu_de`, `cau_hoi`, `y` |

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

## Công thức

Đặt công thức giữa hai dấu `$`. Phân số, căn, vectơ được ghép từ hộp chữ và nét kẻ, là chữ thật chứ không phải ảnh.

| Gõ | Ra |
|---|---|
| `$v={s\|t}$` | phân số s trên t |
| `$√{a^{2}+b^{2}}$`, `$√[3]{V}$` | căn bậc hai, căn bậc ba |
| `$x^{2}$`, `$v_{0}$` | mũ, chỉ số dưới |
| `$vec{F}$`, `$bar{v}$`, `$hat{ABC}$` | vectơ, gạch ngang, mũ góc |
| `$9,8 "m/s"$` | phần trong ngoặc kép là chữ đứng (trong JSON gõ `\"`) |

Dùng được trong `chu`, `bang`, `cau_hoi`, `dap_an`, `phan_hoi_dung`, `phan_hoi_sai` và `dong` (ở ngoài ô trống). Chưa dùng được trong `nhan`, `tieu_de`, `chu_thich`, trong ô trống và thẻ kéo. Ma trận, hệ phương trình, cung tròn: dùng ảnh. Muốn hiện dấu `$` thường thì gõ `\\$`.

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
- Mỗi câu có hai lượt. Sai lượt đầu thì được chọn lại, sai lượt hai thì hiện đáp án đúng rồi khoá. Câu một đáp án chỉ có hai lựa chọn thì không giới hạn lượt. Quay lại slide thì bài đã làm vẫn còn.
- Slide có giọng đọc thì đọc xong đề mới bấm được đáp án.
- Một đáp án: bấm là biết đúng sai ngay. Nhiều đáp án (`"dung": ["A", "C"]`): chọn xong bấm "Kiểm tra", chưa chọn gì thì được nhắc. Câu chỉ có một đáp án đúng mà vẫn muốn kiểu này thì thêm `"nhieu": true`.
- `anh` và `chu_thich`: hình bên phải câu hỏi.
- Câu nào có trong kịch bản mà không có trên PPT thì nằm ở `goi_y_trac_nghiem.json`. Muốn dùng thì chép vào `slide`. Câu chưa có `dung` thì phải điền, công cụ không đoán.

## Điền, chọn, kéo thả, phân loại, đúng sai

```json
{"kieu": "dien", "tieu_de": "BÀI 1", "cau_hoi": "Điền số thích hợp vào ô trống.",
 "dong": ["13 km = [[13 000]] m", "Đơn vị đo lực là [[niutơn|newton|N]]."]}
{"kieu": "chon", "tieu_de": "BÀI 2", "cau_hoi": "Chọn dấu đúng.",
 "dong": ["${1|2}$ [[<|*>|=]] ${1|3}$"]}
{"kieu": "keo_tha", "tieu_de": "BÀI 3", "cau_hoi": "Kéo từ thích hợp vào chỗ trống.",
 "dong": ["Nước bị mặt trời đốt nóng sẽ [[bốc hơi]] rồi [[ngưng tụ]] trên cao."], "nhieu": ["đóng băng"]}
{"kieu": "phan_loai", "tieu_de": "BÀI 4", "cau_hoi": "Kéo mỗi thẻ vào đúng nhóm.",
 "nhom": [{"ten": "Số chẵn", "the": ["2", "4"]}, {"ten": "Số lẻ", "the": ["1", "3"]}]}
{"kieu": "dung_sai", "tieu_de": "BÀI 5", "cau_hoi": "Mỗi câu sau đúng hay sai?",
 "y": [["Số 4 chia hết cho 2.", "Đúng"], ["Số 7 chia hết cho 2.", "Sai"]]}
```

- `[[...]]` là chỗ trống. Kiểu `dien`: các đáp án cùng được chấp nhận ngăn bằng `|`. Số thì tự nhận cả cách gõ có hoặc không có dấu cách hàng nghìn, dấu phẩy hoặc dấu chấm thập phân. Chữ thì tự nhận viết hoa hay viết thường, nhưng gõ thiếu dấu tiếng Việt là sai.
- Kiểu `chon`: ghi các lựa chọn ngăn bằng `|`, dấu `*` đứng trước lựa chọn đúng. Tối đa 6 lựa chọn một ô.
- Kiểu `keo_tha`: `nhieu` là danh sách thẻ thừa để gây nhiễu, không bắt buộc. Tối đa 10 thẻ, không có hai thẻ giống nhau. Thứ tự thẻ được xáo sẵn, lần nào dựng cũng giống nhau.
- Kiểu `phan_loai`: 2 đến 4 nhóm, tối đa 12 thẻ.
- Kiểu `dung_sai`: tối đa 6 khẳng định.
- Tất cả đều có nút "Kiểm tra", hai lượt làm và lời nhắc khi chưa làm xong, như trắc nghiệm. Thêm được `phan_hoi_dung`, `phan_hoi_sai`.
- Bài không có trên PPT thì phải được người dùng đồng ý và ghi `"ngoai_ppt": true`. Bản nháp chưa tự nhận ra các dạng này, bạn đổi `kieu` bằng tay.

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
