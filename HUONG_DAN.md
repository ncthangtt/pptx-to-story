# Hướng dẫn chi tiết

Đọc README.md trước. File này nói về phần kiểm tra, sửa bài đã dựng và viết bài bằng Python.

## Điều chắc chắn và điều chưa biết

- Chắc: `.story` là gói hợp lệ, cấu trúc XML chỉ dùng thẻ và thuộc tính đã gặp trong file `.story` thật. SCORM đọc từ chính `.story` đó, trong gói có tên file và SHA-256.
- Đã mở được một bài Vật lí 10 (chữ, ảnh, công thức, giọng) trong Storyline 360 trên Windows.
- Chưa biết: lớp, trạng thái, trigger, kéo thả có chạy đúng trong Storyline không; publish có đủ không; `--bo-sung` có chạy trên file đã lưu lại từ Storyline không. Khi thử, xem kĩ: quay lại slide câu hỏi có giữ bài đã làm không, tấm khoá trong suốt có chặn bấm khi đang đọc đề không, thả thẻ vào ô đã có thẻ khác thì sao, và dòng chữ có công thức có bị lệch không.
- SCORM này không phải do Storyline publish.

## Lệnh `lam.sh` làm gì

1. In sổ bài học, vẽ các hình trong `hinh_ve/` nếu có, rồi kiểm đầu vào: PPT, template, ảnh, giọng, kế hoạch. Thiếu thì dừng.
2. Dựng lần 1 để lấy ảnh thu nhỏ. Dựng lần 2, gắn giọng và phụ đề, xuất SCORM.
3. Soát cấu trúc bằng hai bộ kiểm viết độc lập, so nền, bố cục mẫu, bảng màu với template, rồi mở gói bằng .NET Packaging (Windows dùng PowerShell có sẵn, Linux dùng bản do `cai_dat.sh` tải).
4. Kiểm font, lỗi chính tả thường gặp, so chữ với PPT.
5. Đối chiếu SCORM với `.story`, chạy hết bài trong trình duyệt, bấm thử mọi đáp án, bài điền, bài kéo và bảng nổi.
6. Chép kết quả. Có bước hỏng thì dừng, không chép gì.

| Đặt trước lệnh | Tác dụng |
|---|---|
| `NHAP=1` | Dựng bản nháp dù thiếu ảnh hoặc giọng. Ảnh thiếu thành ô xám, kết quả có thêm `BAN_NHAP.txt` và `<mã>_CAN_THIET_KE.docx` (danh sách gửi thiết kế). Chưa dùng để nộp |
| `DE_LEN=1` | Bỏ bản `.story` đã sửa tay trong thư mục kết quả. Không có thì công cụ dừng để khỏi mất phần sửa |

Dòng `(xem lại)` là chữ lệch giữa slide và PPT, thường do đã sửa lỗi gõ hoặc chữ nằm trong ảnh. Vẫn phải đọc từng dòng.

Xem riêng phần giọng, chưa dựng: `python3 giong.py <thư mục đầu vào>`. Kiểm một gói SCORM có đúng là từ một file `.story` không: `python3 xuat_scorm.py --doi-chieu bai.story bai_SCORM.zip`.

## Đưa ảnh, giọng gửi sau vào file .story

```bash
bash sua.sh DL10B07.story <thư mục kết quả> --bo-sung <thư mục đầu vào>
```

Chạy trên đúng bản `.story` mới nhất, kể cả bản đã chỉnh tay trong Storyline. Công cụ:

- Thay ô xám bằng ảnh cùng tên trong `hinh_anh/` (khác đuôi, khác hoa thường vẫn nhận). Ô đã bị dời hay kéo nhỏ thì ảnh nằm gọn trong khung đang có. File ảnh đã đổi thì thay bản mới.
- Gắn giọng và phụ đề cho slide chưa có giọng hoặc file giọng đã đổi, dời lúc hiện từng khối theo lời đọc.
- Khối nào có lúc hiện khác với lúc dựng (ghi trong `<mã>_MOC.json`) thì coi là người dùng đã chỉnh, giữ nguyên. Slide người dùng thêm, vật người dùng thêm cũng giữ nguyên.

Không làm được: khoá câu hỏi trong lúc đọc đề (chỉ có khi dựng với giọng sẵn), tách chữ khỏi hình vẽ bằng code, và khung không tự co giãn theo hình dáng ảnh mới. Ảnh dọc nằm trong ô ngang sẽ nhỏ, khi đó dời khung bằng việc `khung`.

Mới thử bằng cách giả người dùng sửa file (đổi giờ, dời ảnh, xoá khối, đổi mã vật) và trên một file làm bằng Storyline. Chưa thử với file do công cụ dựng, mở và lưu lại trong Storyline.

## Sửa một file .story có sẵn

Dùng được với bài do công cụ này dựng và bài làm bằng Storyline.

1. Xem số thứ tự vật trên slide: `python3 bo_sua/scripts/doc_story.py bai.story --slide 5`
2. Viết danh sách việc, ví dụ `vi_du/viec_sua.json`. Ảnh và audio để cạnh file này.
3. Chạy (thêm `ppt.pptx` ở cuối nếu muốn so lại chữ với PPT):

```bash
bash sua.sh DL10B07.story <thư mục kết quả> viec.json ppt.pptx
```

| Việc | Ví dụ |
|---|---|
| Thay cụm chữ (kể cả trong bảng) | `{"lam":"thay","slide":9,"tim":"gần như","bang":"hầu như"}` |
| Thay cả khung chữ | `{"lam":"chu","slide":12,"vat":"#2","text":"Chữ **đậm** và thường"}` |
| Thay chữ một ô bảng | `{"lam":"o_bang","slide":9,"vat":"#4","hang":2,"cot":3,"text":"Tưới cây"}` |
| Đổi kiểu chữ | `{"lam":"kieu","slide":5,"vat":"#5","font":"Arial","pt":20,"mau":"#1F497D"}` |
| Đổi ảnh, giữ khung cũ | `{"lam":"anh","slide":5,"vat":"#8","file":"anh_moi.png"}` |
| Dời lúc hiện (mili giây) | `{"lam":"moc","slide":5,"vat":"#14","bat_dau":4500}` |
| Dời vị trí | `{"lam":"khung","slide":5,"vat":"#8","l":650,"t":85,"r":990,"b":280}` |
| Xoá vật, xoá slide, nhân bản slide | `{"lam":"xoa","slide":5,"vat":"#9"}`, `{"lam":"xoa_slide","slide":10}`, `{"lam":"nhan_ban","slide":7,"sau":7}` |

Số slide và `#số` luôn tính theo file trước khi sửa. Xoá hoặc nhân bản slide thì nút tới, lùi được nối lại. Danh sách đầy đủ ở đầu file `bo_sua/scripts/sua_story.py`.

Chữ trong đáp án trắc nghiệm và nút có nhiều trạng thái thì sửa bằng `thay`. `chu` và `o_bang` hiểu `**đậm**`, `H_2_O`, `m^2^` và công thức `$...$`.

`thay` lấy kiểu chữ của ký tự đầu tiên bị thay. Cụm chữ có cả đậm lẫn thường thì dùng `chu`.

Có việc nào sai thì cả danh sách không được ghi. Chạy xong, bản cũ nằm trong `_sao_luu/`, danh sách chỗ đã sửa nằm cuối `_BAO_CAO.txt`, SCORM được xuất lại từ `.story` mới.

## Khớp giọng cho file .story có sẵn

```bash
bash sua.sh DL10B07.story <thư mục kết quả> --khop viec_giong_doc.json   # gắn giọng rồi khớp
bash sua.sh DL10B07.story <thư mục kết quả> --khop                       # bài đã có giọng, chỉ khớp
```

Mẫu: `vi_du/viec_giong_doc.json`. Công cụ cần biết từng câu được đọc lúc nào, lấy từ một trong ba chỗ:

- `loi_tu`: một file `.story` mà Storyline đã tạo phụ đề cho chính audio đó.
- `phu_de`: file `.vtt` hoặc `.srt`.
- Máy tự nghe, bằng mô hình tiếng Việt mà `cai_dat.sh` đã tải. Thêm `loi_thoai` để phụ đề viết đúng kịch bản.

Chỉ dòng nào khớp chắc với lời mới được dời. Tranh, và chữ mà lời đọc không nhắc tới, in ra ở mục "tự xét" để người dùng tự đặt mốc bằng việc `moc`. Nếu phụ đề không có mốc từng từ thì sai số khoảng 0,3 giây.

## Viết bài bằng Python

Kế hoạch JSON không đủ (cần đặt từng vật theo toạ độ) thì viết `bai/<mã>.py`. `lam.sh` dùng file này khi thư mục đầu vào không có `ke_hoach.json`. Ví dụ tối thiểu, số slide phải đúng bằng PPT:

```python
import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dung import *
V=sys.argv[2]
B=Bai('DL10B07','DL10','Bài 7: Tên bài',V+'/T_DL10.story',V+'/ppt.pptx',V+'/hinh_anh')
B.bia('CHƯƠNG 3. TÊN CHƯƠNG')
s=B.slide('noidung','1. Khái niệm');s.tieude('1. Khái niệm')
s.nhom(.5,s.the(60,118,640,300),*s.nhan(80,97,'Khái niệm'),s.tb(84,130,532,'Chữ có **từ khoá**.',h=160,va='m'))
s.nhom(1.5,s.the(660,118,1020,400),s.anh('slide2_1.png',672,130,336,220,alt='Mô tả ảnh'),s.chu(672,360,336,'Chú thích.'))
B.ghi(sys.argv[1],sys.argv[3] if len(sys.argv)>3 else None)
```

Ba loại slide sau phải lấy đúng mẫu của môn, đừng tự vẽ bằng slide `noidung`:

```python
import kieu_mon
s=B.slide('muctieu','Mục tiêu bài học');kieu_mon.danh_sach(s,'Mục tiêu bài học',['Ý một.','Ý hai.'],loai='muc_tieu')
s=B.slide('noidungbai','Nội dung bài học');kieu_mon.danh_sach(s,'Nội dung bài học',['Mục một','Mục hai'],loai='noi_dung_bai')
s=B.slide('phan','Phần I. Tên phần');kieu_mon.phan(s,'Phần I. Tên phần',[['1','Mục một'],['2','Mục hai']])
```

Cả hai lệnh nhận thêm `moc=['cụm từ', None, ...]` để ép từng mục hiện đúng lúc lời đọc nhắc tới. Lề trái phải của nội dung là `s.LE` và `1080-s.LE`: 60 px, riêng môn có mũi tên ở mép slide (Lí, Toán 4, 5) là 74 px.

`nhom(giây, vật...)` và `mot(giây, vật)` là một khối hiện cùng lúc; có giọng thì giây được thay bằng lúc lời đọc nhắc tới, ép bằng `moc='cụm từ'`. Các lệnh vẽ và tham số có chú thích trong `dung.py`: `tb`, `the`, `nhan`, `anh`, `chu`, `bang`, `nut`, `lop`, `bam`, `trang_thai`.

## Các file

| File | Việc |
|---|---|
| `lam.py`, `sua.py`, `chung.py` | Lệnh chính và phần dùng chung. `lam.sh`, `sua.sh` chỉ gọi lại hai file này |
| `cai_dat.sh`, `cai_dat_win.py` | Cài trên Linux, cài trên Windows |
| `win.ps1` | Chạy mọi lệnh của kho trên Windows |
| `thu_may.py`, `.github/workflows/windows.yml` | Bài tự thử; GitHub chạy nó trên máy Windows mỗi lần đẩy mã |
| `bo_sung.py` | Đưa ảnh, giọng gửi sau vào `.story` |
| `can_thiet_ke.py` | Danh sách ảnh và giọng còn thiếu, theo từng slide PPT |
| `thiet_ke.py`, `kem_chu.py` | Việc của thiết kế: xem cần ảnh nào, gom ảnh giao đi; cất chữ của hình vẽ vào PNG |
| `loi_doc.py`, `mon/cach_doc.json` | Soạn lời đọc cho AI giọng nói; bảng cách đọc kí hiệu (LOI_DOC.md) |
| `tim_hinh.py`, `tim_anh.py` | Tìm ảnh thật giấy phép mở, tải bản đã chọn, ghi dòng nguồn ở góc trái dưới ảnh (TIM_ANH.md) |
| `soat_noi_dung.py` | Soát PPT với lời giảng trước khi thu giọng (SOAT_NOI_DUNG.md) |
| `nhan_xet.py` | Đọc nhận xét (comment) của người duyệt trên PPT, ghi sổ từng cái đã xử lý thế nào |
| `ra_soat.py` | Rà file đầu vào, liệt kê điều cần hỏi |
| `tai_sgk.py` | Lấy vài trang SGK của bài để đối chiếu |
| `bai_hoc.py` | Sổ bài học trên máy người dùng |
| `nhap.py` | PPT thành `ke_hoach.json` |
| `kiem_dau_vao.py` | Kiểm đủ thiếu trước khi dựng |
| `ke_hoach.py` | Dàn trang, quiz, bảng nổi từ kế hoạch |
| `mau_bo_cuc.py` | 14 bố cục mẫu (BO_CUC.md) |
| `dam_mau.py` | In đậm, màu chữ: tô theo `tu_mau` và nhắc chỗ chưa hợp lý |
| `phan_cap.py` | Bố cục phân cấp, sơ đồ tổng kết |
| `hinh_can.py`, `ve_hinh.py`, `ve_co_ban.py`, `ve_mon.py`, `ve_tu_do.py`, `ve_hinh.js` | Vẽ hình bằng code (VE_HINH.md) |
| `bai_tap.py` | Bài điền, chọn, kéo thả, phân loại, đúng sai |
| `cong_thuc.py`, `font/tao_cong_thuc.py` | Phân số, căn, vectơ; font đo công thức cho đúng bề rộng Cambria Math |
| `am_them.py`, `am/` | Tiếng đúng, sai |
| `giong.py` | Nghe, đối chiếu, khớp giọng |
| `dung.py`, `lib.py`, `khuon/` | Ghi XML `.story` |
| `xuat_scorm.py`, `khung_xem.html` | `.story` thành SCORM |
| `kiem_template.py` | So bài với template |
| `kiem_story.py`, `mau.json`, `kiem_goi.ps1`, `kiem_goi.sh`, `kiem_noi_dung.py`, `chup.js`, `thu_quiz.js` | Kiểm tra |
| `bo_sua/` | Sửa `.story`, soát chéo, khớp lời |
| `mon/mon.json` | Font, màu, template từng môn |

## Quy tắc trình bày đang áp dụng

- Có ý chính, ý nhánh, kết luận rõ ràng, không để các khối ngang hàng to bằng nhau (KE_HOACH.md, mục Phân cấp).
- Số slide và nội dung giống PPT. Không vừa ở cỡ chữ quy định thì báo, không tự giảm cỡ chữ.
- Không tự thêm dòng nguồn ảnh trên slide. Ảnh cần nguồn đã có chữ trong ảnh, không được cắt mất. Nguồn đầy đủ nằm trong file Excel.
- Nội dung luôn cân quanh trục giữa slide (x 540 trên khung 1080 × 608). Lệch quá 15px thì công cụ báo "NỘI DUNG LỆCH TÂM".
- Nhân vật ở góc do công cụ tự đặt, đúng chỗ, đúng cỡ template, kể cả bài viết tay bằng Python. Có khối nào chạm vào vùng đó (`s.den` cho biết) thì slide đó không có nhân vật. Slide bài tập thì công cụ thu hẹp đều hai bên để giữ nhân vật.
- Fade 0,5 giây. Không có giọng thì khối đầu ở 0,5 giây, các khối sau cách nhau 1 giây.
- Slide đầu ẩn nút điều hướng, slide cuối ẩn "Tiếp tục".

## Bộ chuyển SCORM chưa làm

Hiệu ứng ngoài Fade (thay bằng hiện ngay), ảnh crop, hình ghép, đường vẽ tự do, trigger Move, JavaScript, video, Results slide. Gặp thì ghi vào mục "CHƯA CHUYỂN" của báo cáo; bài loại này hãy publish bằng Storyline.
