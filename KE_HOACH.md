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
| `mo_ta_anh` | không | `{"slide5_1.png": "sơ đồ vòng tuần hoàn nước"}`: tả ảnh còn thiếu, để máy biết vẽ được hay phải chờ ảnh thật (VE_HINH.md) |
| `vi_tri_anh` | không | Máy ghi: chỗ của từng ảnh trên PPT, để lập danh sách cho thiết kế. Đừng sửa |
| `cong_thuc_dung` | không | `true`: chữ trong công thức in đứng; `false`: đại lượng in nghiêng. Không ghi thì theo môn (Vật lí in đứng) |
| `tu_mau` | không | `{"nhanh dần đều": "xanh"}`: cụm từ này đậm và cùng màu ở mọi slide (BO_CUC.md, mục In đậm và màu chữ) |
| `kieu_the` | không | `"dai"` (mặc định) đầu thẻ là dải màu, `"nhe"` đầu thẻ là chữ màu |
| `ghi_chu` | không | Ghi gì cũng được, công cụ bỏ qua. Dùng được ở mọi cấp |

## Các kiểu slide

Trường `kieu` là một trong các loại:

| `kieu` | Dùng cho | Trường chính |
|---|---|---|
| `bia` | Bìa | không cần gì thêm |
| `muc_tieu` | Mục tiêu bài học | `tieu_de`, `y` |
| `noi_dung_bai` | Nội dung bài học | `tieu_de`, `y`: mỗi mục là chữ, hoặc `["Phần I", "tên phần"]` nếu PPT ghi rõ phần |
| `phan` | Trang mở phần | `tieu_de`, `phu`, `y` (các mục con, thành thẻ nhỏ) |
| `noi_dung` | Slide nội dung | `tieu_de`, `phu`, `bo_cuc`, `khoi`, `hang`, `tam`, `lop` |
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

Tiêu đề tự in hoa. Riêng Vật lí chỉ mục La Mã in hoa ("I. TỐC ĐỘ"), mục số giữ như PPT ("1. Tốc độ trung bình"). Kí hiệu như `(v – t)` được giữ nguyên chữ thường. Muốn giữ nguyên phần khác thì đặt giữa hai dấu `` ` ``: ``Độ `pH` của dung dịch``.

`y` là danh sách ý: `["Ý một", "Ý hai"]`, hoặc có nhãn: `[["Phần I", "Mở đầu"], ["Phần II", "Nội lực"]]`.

## Khối

Slide `noi_dung` nên có một đến bảy khối, mỗi khối là một thẻ, hiện lần lượt. **Từ ba khối trở lên thì chọn `bo_cuc` theo [BO_CUC.md](BO_CUC.md)** (so sánh, các bước, dòng thời gian, ảnh chính...). Không ghi thì công cụ tự xếp cho vừa chỗ, thường không đẹp.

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
| `nhom`, `tieu_chi` | Tên nhóm, tên hàng, dùng với vài `bo_cuc` |
| `bac`, `trong_tam`, `suy_ra`, `mau`, `the`, `so` | Phân cấp, xem mục dưới |

Một khối có cả `chu` và `anh` thì chữ và ảnh nằm chung một thẻ. Muốn ảnh to thì để ảnh thành khối riêng.

## Phân cấp

Mục này dùng cho slide không ghi `bo_cuc`. Có `bo_cuc` rồi thì chỉ cần `bac` cho khối đầu, `ket` cho khối cuối, `trong_tam` cho công thức chính.

Slide có các khối to bằng nhau, ngang hàng thì người học không biết nhìn vào đâu. Với mỗi slide, trước khi ghi khối, hãy trả lời: **ý nào bao trùm, ý nào là nhánh của nó, công thức hay kết quả nào phải nhớ, câu nào là kết luận.** Rồi ghi:

| Trường | Ghi gì | Ra gì |
|---|---|---|
| `bac` | `"chinh"` | Ý bao trùm: khung viền đậm, chiếm cả hàng |
| | `"nhanh"` | Ý nhánh: các khối `nhanh` liền nhau nằm chung một hàng, có đường nối từ khối ngay trên |
| | `"dan"` | Câu dẫn: chữ thường, không có khung |
| `trong_tam` | Một công thức hoặc một cụm ngắn | Khung màu đậm chữ trắng, nằm trong khối, tách khỏi phần chữ. Trong khối `nhanh` thì khung nhạt |
| `trong_tam_nen` | `"dam"` hoặc `"nhat"` | Đổi nền khung trọng tâm |
| `suy_ra` | `true` | Phần `chu`, mũi tên, rồi `trong_tam`. Dùng cho biến đổi công thức, nguyên nhân và kết quả |
| `so` | `"1"`, `"2"` | Số thứ tự tròn ở mép trái, dùng cho các bước |
| `mau` | `cam`, `do`, `luc`, `xanh`, `tim` | Vạch màu bên trái, dùng khi hai nhánh trái ngược nhau |
| `the` | Cụm ngắn | Nhãn màu ở đáy khối, ví dụ tên loại |
| `ket` | `true` | Kết luận, chiếm cả hàng |

Trường của slide:

| Trường | Ghi gì |
|---|---|
| `hang` | `"anh_phai"` hoặc `"anh_trai"`: dồn ảnh về một cột, chữ ở cột kia. `[3, 1]`: tự chia, hàng đầu 3 khối, hàng sau 1 khối (cách này bỏ qua phân cấp) |
| `tam` | Chủ đề ở giữa sơ đồ tổng kết, 2 đến 6 khối nối ra xung quanh. Dùng cho slide Tổng kết. Chỉ ghi tên bài, công cụ tự thêm "BÀI <số>" ở trên theo mã bài |

```json
{"kieu": "noi_dung", "tieu_de": "1. Vật nổi, vật chìm", "khoi": [
  {"bac": "chinh", "chu": "Thả một vật vào nước, vật có thể **nổi** hoặc **chìm**."},
  {"bac": "nhanh", "mau": "xanh", "chu": "Vật nhẹ hơn phần nước cùng thể tích thì **nổi**."},
  {"bac": "nhanh", "mau": "cam", "chu": "Vật nặng hơn phần nước cùng thể tích thì **chìm**."},
  {"chu": "So sánh bằng **khối lượng riêng**:", "trong_tam": "$D = {m|V}$"}]},
{"kieu": "noi_dung", "tieu_de": "2. Tính khối lượng", "khoi": [
  {"bac": "chinh", "chu": "Biết khối lượng riêng và thể tích thì tính được khối lượng:"},
  {"suy_ra": true, "chu": "$D = {m|V}$", "trong_tam": "$m = D . V$"}]}
```

Nguyên tắc:

- Mỗi slide **một** ý chính, một đến hai khung trọng tâm đậm. Cái gì cũng nổi thì không có gì nổi.
- Chỉ đổi cách bày, giữ nguyên chữ của PPT. Tách công thức ra `trong_tam` thì bỏ nó khỏi `chu`, đừng để lặp.
- Hai màu trở lên phải mang nghĩa (nhanh và chậm, đúng và sai), không tô cho vui.
- Công thức quan trọng không nằm lẫn trong đoạn văn.
- Các bước có thứ tự thì dùng `so`, hai ý so sánh thì dùng `nhanh`, đừng dùng gạch đầu dòng cho mọi thứ.
- Slide chỉ có một, hai khối thì không cần ghi bậc.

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
- Một đáp án: bấm là biết đúng sai ngay. Nhiều đáp án (`"dung": ["A", "C"]`): chọn xong bấm KIỂM TRA, chưa chọn gì thì được nhắc. Câu chỉ có một đáp án đúng mà vẫn muốn kiểu này thì thêm `"nhieu": true`.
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
- Cách trình bày theo Template Luyện tập: không có bảng thông báo giữa màn hình. Nhân vật giơ bảng đúng hoặc sai, chỗ đúng chuyển xanh, chỗ sai chuyển đỏ, chỗ chưa làm chuyển cam. Làm xong thì đáp án đúng hiện ngay tại chỗ.
- `phan_hoi_dung` hiện trong khung "Giải thích" ở cuối slide, nên viết lời giải thích, đừng viết lời khen. Dài quá thì khung mở bằng nút BÀI GIẢI. `phan_hoi_sai` là câu nhắc ngắn sau lượt sai đầu.
- `tieu_de` là "Câu 3" hoặc "Bài 3" thì số nằm trong thẻ cam ở góc trái, câu hỏi nằm cùng hàng.
- Tất cả đều có nút KIỂM TRA, hai lượt làm và lời nhắc khi chưa làm xong, như trắc nghiệm. Thêm được `phan_hoi_dung`, `phan_hoi_sai`.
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
| `CHẬT: thiếu 46px` | Cho ảnh nhỏ lại, gộp khối, hoặc chuyển một phần thành bảng nổi. Muốn bớt chữ thì phải hỏi người dùng |
| `CHỮ TRONG HÌNH NHỎ HƠN CỠ CHÚ THÍCH` | Hình vẽ bằng code bị thu nhỏ. Giảm `rong`, `cao` trong `hinh_ve/` theo số công cụ gợi ý, hoặc dùng `"hang": "anh_phai"` |
| `các khối đang to bằng nhau` | Chọn `bo_cuc` theo BO_CUC.md, hoặc ghi phân cấp |
| `NHÃN DÀI HƠN KHUNG` | Rút nhãn, hoặc đưa vào `chu` thành dòng `**đậm**` |
| `NÊN SẮP LẠI TAY` | PPT vẽ bảng hoặc sơ đồ bằng ô chữ rời. Mở PPT, viết lại thành `bang` |
| `THIẾU ẢNH` | Dựng nháp với `NHAP=1`, xin ảnh theo `<mã>_CAN_THIET_KE.docx`, có ảnh thì chạy lại `lam.sh`. `THIEU_slide05_1.png` là chỗ còn trống, xin thiết kế dưới tên `slide5_1`; `ppt_slide05_1.png` là đang lấy tạm ảnh của PPT. Muốn chừa thêm chỗ thì tự thêm khối ảnh với tên kiểu này, số slide hai chữ số |
| `giọng chỉ khớp 30% lời giảng` | Thường là nhầm file. Nghe lại; đúng là file đó thì ghi lời thật vào `loi_thoai` |
| `giọng mới đọc 34% lời giảng` | Thiếu một file giọng của slide, hoặc giọng thu trước khi kịch bản đổi. Chấp nhận thì ghi `"giong_du": true` |
| `CÓ THỂ CẢ BỘ ẢNH LỆCH SỐ` | Thiết kế đánh số theo bản PPT cũ. Mở từng ảnh, sửa tên ảnh trong kế hoạch cho đúng slide |
| `N giây đầu chỉ có tiêu đề` | Thêm `moc` cho khối đầu, hoặc thêm một khối mở đầu |
