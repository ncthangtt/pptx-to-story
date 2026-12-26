# Cách viết ke_hoach.json của skill gốc

**Khác với `ke_hoach.json` của `lam.sh`** (xem KE_HOACH.md ở thư mục gốc). File này chỉ dùng cho `dung_story.py`, tự đặt toạ độ từng vật.

Mục lục: 1. Khung chung. 2. Slide. 3. Vật. 4. Toạ độ. 5. Mốc thời gian. 6. Chữ và công thức. 7. Font. 8. Khi chữ không vừa. 9. Nguồn không khớp nhau. 10. Gợi ý bố cục.

Mọi toạ độ là pixel của slide, gốc ở góc trên trái, theo kích thước template (`doc_story.py` in ở dòng đầu). Mọi thời gian là mili giây. Đường dẫn tính từ thư mục chứa `ke_hoach.json`. Gõ sai tên trường thì script cảnh báo.

## 1. Khung chung

```json
{
  "template": "template.story",
  "audio": "thu_muc_audio",
  "tieu_de": "Bài 1: Dao động điều hoà",
  "font": {"noi_dung": {"ten": "Arial", "pt": 20}},
  "vung": {"l": 90, "t": 92, "r": 990, "b": 596},
  "slide": [ ... ]
}
```

| Trường | Nghĩa |
|---|---|
| `template` | File `.story` làm nền. Chỉ được đọc |
| `audio` | Thư mục chứa MP3 |
| `tieu_de` | Tên bài trên khung phát. Không khai thì vẫn là tên bài cũ của template |
| `font` | Bảng font, mục 7 |
| `vung` | Vùng được đặt nội dung. Vật ra ngoài là LỖI. Đo trên slide mẫu: dưới tiêu đề, trên chân trang, giữa hai mũi tên |
| `can_giua` | `true`: mỗi hàng phải cân quanh trục giữa slide |
| `hieu_ung` | Hiệu ứng vào chung, mặc định `{"loai": "fade", "ms": 500}`. `false` là không có |
| `am_luong` | Âm lượng lời giảng, mặc định 50 như Storyline |
| `du_cuoi` | Slide dài hơn lời giảng bao nhiêu, mặc định 800 |
| `phu_de` | `false`: không gắn phụ đề |

## 2. Slide

Mỗi slide khai **đúng một** trong hai:

- `"slide_mau": 5`: nhân bản slide 5 của template. Slide mẫu nào không dùng thì tự bị bỏ (giữ lại hết bằng `--giu-slide-khac`).
- `"sua_slide": 5`: sửa thẳng slide 5 của bài có sẵn, mọi slide khác giữ nguyên. Muốn chèn thêm slide vào bài có sẵn thì thêm mục `slide_mau` kèm `"sau": 7`.

| Trường | Nghĩa |
|---|---|
| `ten` | Tên slide trong Storyline. Nên trùng tiêu đề nhưng bỏ số thứ tự ("Dao động tự do", không phải "1. Dao động tự do"), vì nó hiện ở mục lục |
| `audio` | File MP3 lời giảng. Lời giảng cũ của slide mẫu tự được gỡ, slide dài theo audio |
| `loi_thoai` | Nguyên văn lời giảng trong kịch bản. Dùng để bắt lỗi đọc sai, đọc lặp và viết phụ đề |
| `ghi_chu` | Nội dung ô Notes |
| `xoa` | Vật của slide mẫu cần bỏ: `["#5", "#6"]`. Slide câu hỏi chấm điểm thì chỉ bỏ được audio, vật khác xoá tay trong Storyline |
| `cho_de` | Vật của template được phép đè lên |
| `nut` | Nối lại nút: `{"#5": 8, "btn_next": "tiep", "#3": "lui"}`. Mũi tên thường tự nối đúng |
| `thoi_luong` | Độ dài slide khi không có audio |
| `doi_tuong` | Danh sách vật, thứ tự từ lớp dưới lên lớp trên |

Số `#` lấy từ `doc_story.py template.story --slide 5` và luôn là số trong file gốc. Thay cho `#5` có thể ghi tên trên Timeline hoặc chính dòng chữ.

Lần dùng đầu tiên của một slide mẫu lấy luôn slide gốc nên mục lục và menu vẫn trỏ đúng. Khai lại `slide_mau` đó bao nhiêu lần cũng được.

## 3. Vật

| `kieu` | Dùng để | Trường riêng |
|---|---|---|
| `chu` | Khung chữ | `text`, `vai`, `can` (`trai` `giua` `phai`), `can_doc` (`tren` `giua` `duoi`), `gian` (1.0, 1.5) |
| `cong_thuc` | Công thức đứng riêng | `text` theo mục 6, `cx`+`cy` (tâm) hoặc `l`+`cy` |
| `hop` | Nền, khung viền | `nen`, `vien`, `day_vien`, `bo_goc` (0 tới 0.5) |
| `anh` | Ảnh | `file`. Khai `l`, `t` và một trong `r`, `b`; ảnh luôn giữ tỉ lệ |
| `khung_anh` | Chỗ chờ ảnh chưa có | `text` mô tả ảnh cần tìm |
| `bang` | Bảng | `hang` (danh sách hàng), `cot` (tỉ lệ rộng), `dong_dau`, `nen_dau`, `cao_hang` |
| `co_san` | Dùng lại vật của template, kể cả cả nhóm | `thay` |
| `ban_sao` | Chép thêm một vật của slide mẫu | `cua` |

Trường chung: `id` (đặt để vật khác trỏ tới), `ten` (tên trên Timeline), `mau`, `pt`, `font`, `hieu_ung`.

**Thay nội dung của template là cách nên dùng nhất**, vì giữ được đúng kiểu chữ, vị trí, hiệu ứng người thiết kế đã làm:

```json
{"id": "td", "kieu": "chu", "vai": "dau_muc", "thay": "#4", "text": "1. Dao động tự do"}
{"id": "bia", "kieu": "co_san", "thay": "#3", "text": ["CHƯƠNG I. DAO ĐỘNG", "Bài 1: Dao động điều hoà"]}
{"id": "h", "kieu": "anh", "thay": "#8", "file": "anh/s05.png"}
{"id": "xe", "kieu": "co_san", "thay": "#9", "bat_dau": 4000}
```

Dòng 2: `#3` là một nhóm, `text` là danh sách theo thứ tự từ trên xuống; `null` là giữ nguyên chữ ở chỗ đó. Dòng 4 chỉ đổi mốc.

`hieu_ung`: `{"loai": "fade", "ms": 750}`, hoặc `false`.

## 4. Toạ độ

Khai `l`, `t`, `r`, `b`; bỏ `b` thì khung chữ tự cao theo chữ. Thay vì tự tính:

| Trường | Nghĩa |
|---|---|
| `"duoi": "id"`, `"cach": 24` | Nằm dưới vật kia, cách 24 px. `duoi` nhận cả danh sách |
| `"trong": "id"` | Nằm trong hộp đó, canh giữa, hiện cùng lúc |
| `"quanh": ["a", "b"]`, `"dem": 14` | Hộp ôm vừa các vật, chừa lề 14 px |
| `"nhom": "ten"` | Xét cân giữa cho cả cụm |

Vật được trỏ tới khai trước hay sau đều được; hai vật không được trỏ vòng vào nhau. Thứ tự trong danh sách chỉ quyết định lớp trên, lớp dưới.

## 5. Mốc thời gian

Chọn một cho mỗi vật:

| Trường | Nghĩa |
|---|---|
| `"cau_moc": "tần số riêng"` | Hiện khi giọng đọc tới cụm này. Chép 2 tới 6 từ liền nhau, chọn cụm chỉ xuất hiện một lần; nhắc nhiều lần thì thêm `#2` |
| `"cau_moc": ["cụm 1", "cụm 2"]` | Từng đoạn của khung chữ, hoặc từng hàng của bảng, hiện theo từng cụm |
| `"theo": "id"` | Hiện cùng lúc với vật kia (hộp nền theo chữ, ảnh theo chú thích) |
| `"bat_dau": 6000` | Tự đặt. Danh sách thì mỗi đoạn một mốc |

Thêm `"het_khi": "id"` (biến mất khi vật kia hiện) hoặc `"ket_thuc": 12000`. `moc_audio.py ke_hoach.json` đổi `cau_moc` thành `bat_dau`, lùi sớm 0,25 giây để hiệu ứng chạy xong vừa lúc người học nghe tới.

- Số mốc phải bằng số đoạn có chữ. Muốn xuống dòng mà vẫn là một đoạn thì dùng `<br>`, không dùng `\n`.
- Chọn từ khoá, không chọn từ nối: phần "Cộng hưởng có hại" theo "có hại", không theo "Tuy nhiên".
- Không có nguồn lời đọc thì để trống mốc và nói rõ là chưa khớp. Khoảng lặng trong audio không cho biết câu nào đang đọc, đừng điền mốc từ đó.

## 6. Chữ và công thức

Trong `text` của chữ: `**từ khoá**` in đậm, `$ω$`, `$v_{max}$`, `$x^{2}$` là kí hiệu (tự dùng font công thức), `\n` sang đoạn mới, `<br>` xuống dòng trong đoạn.

Công thức viết một dòng, script tách thành các khung chữ và gạch ngang rồi gom lại một nhóm:

```
{7π|2}                    phân số: tử | mẫu
√{a + b}    √[3]{V}       căn bậc hai, căn bậc ba
T = 2π√{{l|g}}            căn của phân số (hai lớp ngoặc)
vec{F} = −kvec{x}         vectơ
bar{v}                    gạch ngang trên đầu
hat{ABC}   cung{AB}       mũ góc, dấu cung (mũ nằm giữa, không kéo dài hết chữ)
x^{2}   v_{max}   ^{235}_{92}U
v = 5 "m/s"               chữ trong nháy in đứng (đơn vị)
```

Xem thử: `python SKILL/scripts/bo_cuc.py cong-thuc "T = 2π√{{l|g}}" --anh ct.png`.

- Phân số, căn, vectơ, mũ góc nằm giữa câu văn: tách câu, đưa công thức xuống dòng riêng.
- Hệ phương trình, ma trận, tích phân nhiều dòng: chưa dàn được. Chèn ảnh nền trong và báo người dùng.
- Không viết `1/3` khi sách in phân số đứng.

Chuẩn chữ: hoà, hoá, khoẻ, thuỷ (Quyết định 1989/QĐ-BGDĐT); số thập phân dùng dấu phẩy; tên riêng giữ nguyên. Script cảnh báo chỗ khác chuẩn, nhưng **chữ chép từ kịch bản thì giữ y nguyên và ghi vào báo cáo**. Kí tự lạ hay ô vuông trong nguồn thường là chữ Hy Lạp mất font: tra lại, đừng đoán.

## 7. Font

Có bốn vai: `dau_muc`, `noi_dung`, `cong_thuc`, `chu_thich`. Vai không khai thì theo font chủ đề của template; công thức mặc định Cambria Math 20.

```json
"font": {
  "dau_muc":   {"ten": "League Spartan", "pt": 24, "dam": true, "mau": "#1F497D"},
  "noi_dung":  {"ten": "Arial", "pt": 20},
  "cong_thuc": {"ten": "Cambria Math", "pt": 20},
  "chu_thich": {"ten": "Mulish", "pt": 16, "nghieng": true}
}
```

Đây chỉ là ví dụ. Nhóm người dùng có bảng quy định font theo môn thì lấy theo bảng đó: hỏi một lần rồi ghi vào `~/.storyline/ghi_chu.md`.

- Nhiều font tiêu đề không có chữ Hy Lạp (League Spartan không có chữ nào, Mulish thiếu φ, ω, λ, →). Viết kí hiệu trong `$...$` kể cả ở tiêu đề.
- Arial không có `⇒`. Viết "suy ra", "nên", hoặc `→`.
- Vật dùng `"thay"` giữ font, cỡ của template. Bảng font khác template (ví dụ tiêu đề Mulish mà template là League Spartan) thì khai ngay trong vật: `"font": {"ten": "Mulish", "pt": 24, "dam": true}`. Script cảnh báo chỗ lệch.
- `bo_cuc.py font ke_hoach.json` cho biết máy thiếu font nào.

## 8. Khi chữ không vừa

Cỡ chữ theo quy định và nội dung theo kịch bản đều cố định, nên làm lần lượt:

1. Dàn lại: nới khung tới hết `vung`, chia hai cột, tách thành các thẻ.
2. Hiện làm hai lượt trên cùng slide: nhóm trước đặt `het_khi` bằng vật đầu của nhóm sau. Audio và số slide giữ nguyên.
3. Vẫn không vừa thì hỏi người dùng: tách slide (phải cắt audio) hay rút gọn chữ.

## 9. Nguồn không khớp nhau

| Tình huống | Cách xử lý |
|---|---|
| Kịch bản và slide mẫu khác cách viết, thứ tự ý | Theo kịch bản, ghi vào báo cáo |
| Khác số, công thức, đơn vị, định nghĩa, đáp án | Dừng, hỏi |
| Khác bố cục, màu, vị trí | Theo slide mẫu |
| Audio đọc lặp | Đưa mốc cắt. Người dùng đồng ý mới chạy `moc_audio.py --cat FILE TU DEN` (tự giữ bản gốc) |
| Audio đọc sai, thừa, thiếu câu | Hỏi: thu lại hay sửa chữ trên slide |
| Số audio khác số slide | Hỏi, kèm bảng ghép đề xuất |
| Audio là wav, m4a | `moc_audio.py --sang-mp3 THU_MUC` |
| Kịch bản có câu hỏi chấm điểm, kéo thả | Nhân bản slide mẫu cùng loại nếu có, nhưng chữ câu hỏi và đáp án phải nhập trong Storyline (Form View). Ghi rõ phần đó cho người dùng |

## 10. Gợi ý bố cục

- Giữ nguyên nền, logo, nhân vật, mũi tên của template.
- Khối nội dung cân quanh trục giữa slide. Né nhân vật ở góc bằng cách thu hẹp đều hai bên, đừng đẩy cả khối sang trái.
- Slide có ảnh: chữ một bên, ảnh một bên, mép trên thẳng nhau.
- Một ý hiện một lần theo lời; đừng cho cả slide hiện ngay từ đầu.
- Slide phân phần, mục tiêu, hoàn thành: lấy slide có sẵn của template, chỉ thay chữ. Thừa ô thì `xoa`, thiếu ô thì `ban_sao`.
