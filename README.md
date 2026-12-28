# pptx-to-story

Công cụ giúp nhóm làm bài giảng Storyline từ PowerPoint. Bạn gửi link này và file bài cho AI, AI lo phần còn lại.

## Công cụ làm được gì

| Bạn làm **học liệu** | Bạn làm **thiết kế** |
|---|---|
| Gửi PPT và template, nhận file `.story` đã dàn: chữ, bảng đúng slide, đúng font, có ý chính ý phụ | Gửi PPT, biết ngay slide nào cần ảnh gì, đặt tên file ra sao |
| Nhận danh sách ảnh, giọng còn thiếu theo đúng từng slide để gửi thiết kế | Vẽ sơ đồ, đồ thị, cấu tạo của Lí, Hoá, Sinh, Địa: AI nói tham khảo sách trang nào, đối chiếu từng chi tiết, sửa nét tới khi bạn ưng |
| Có ảnh và giọng thì gửi lại, công cụ gắn vào, cho chữ và hình hiện đúng lúc giọng đọc nhắc tới, thêm phụ đề | Tìm ảnh thật có giấy phép mở, đưa vài ảnh để bạn chọn, tải bản gốc và ghi nguồn |
| Xuất gói SCORM, chụp ảnh từng slide để xem trước | Soạn lời đọc đã chuẩn hoá cho AI giọng nói |

Cả hai đều dùng được: **đọc nhận xét (comment) người duyệt gắn trên PPT**, nhắc AI làm theo từng cái trước khi giao; **soát PPT với lời giảng trước khi thu giọng**, tìm số liệu lệch, công thức trỏ sai, lỗi gõ, để người soạn chốt sớm.

**Công cụ không làm:** không tạo giọng, không dùng AI vẽ ảnh, không tự sửa nội dung bài.

> **Đọc trước khi dùng.** Đã mở được một bài Vật lí 10 do công cụ này dựng trong Storyline 360: nền, chữ, ảnh hiện đúng; hai lỗi thấy ở đó (công thức gãy dòng, chữ dính nhau khi xuống dòng) đã sửa, bản sửa chưa ai mở lại. Chưa ai thử trong Storyline: câu hỏi, kéo thả, lớp (layer), publish, và gắn thêm ảnh, giọng vào file đã lưu lại từ Storyline. Trước khi nộp, hãy mở `.story` bằng máy có Storyline, xem lại và publish từ đó.

> **AI đang đọc trang này:** mở https://raw.githubusercontent.com/ncthangtt/pptx-to-story/main/AGENTS.md, đọc hết và làm theo từ mục đầu tiên. Đừng bắt người dùng tự cài.

## Gửi gì cho AI

Mở **Antigravity** (hoặc Claude, Codex, miễn là AI chạy được lệnh), gửi một câu, đổi đường dẫn cuối thành thư mục bài của bạn. File để lẫn lộn cũng được.

**Học liệu:**

> Đọc https://github.com/ncthangtt/pptx-to-story rồi làm theo AGENTS.md. Tôi làm học liệu, dựng bài này thành .story giúp tôi. File ở D:\BaiGiang\DL10B07

**Thiết kế:**

> Đọc https://github.com/ncthangtt/pptx-to-story rồi làm theo AGENTS.md. Tôi làm thiết kế, giúp tôi làm ảnh cho bài này. File ở D:\BaiGiang\DL10B07

AI tự tải công cụ, cài đặt, rà file, thiếu gì hoặc chỗ nào chưa rõ thì hỏi bạn một lượt. Chạy thẳng trên Windows 10, 11 bản 64 bit, không cần cài Ubuntu, không cần quyền quản trị; lần đầu tải khoảng 250 MB nên chờ vài phút. Nên chọn model xem được ảnh, vì AI phải mở ảnh ra kiểm.

> Phần chạy trên Windows đã thử trên máy Windows của GitHub: cài từ đầu, dựng bài mẫu, gắn giọng, sửa file, xuất SCORM, vẽ hình đều xong. Chưa thử trên máy cá nhân và chưa ai chạy qua Antigravity. Gặp lỗi thì gửi nguyên văn cho AI.

## Học liệu làm theo thứ tự nào

1. **Đợt 1: gửi PPT và template.** Nhận bản nháp `.story`, chỗ thiếu ảnh là ô xám, kèm danh sách ảnh và giọng cho thiết kế.
2. **Đợt 2: thiết kế làm xong thì gửi ảnh và giọng lại cho AI.** Nhận `.story` hoàn chỉnh. Lỡ sửa tay bản nháp rồi cũng không sao, phần bạn sửa được giữ.
3. **Chi tiết nhỏ thì tự chỉnh trong Storyline**, không cần quay lại AI. Rồi publish từ Storyline.

Thiếu template hoặc setting player thì tìm ở sheet tài liệu của đơn vị, mục TEMPLATE và SETTING PLAYER, lấy bản mới nhất.

## Thiết kế làm theo thứ tự nào

1. **Gửi PPT** (có kịch bản thì gửi kèm). AI liệt kê ảnh cần làm theo từng slide, chia hai nhóm: vẽ bằng code và tìm ảnh thật.
2. **Duyệt từng hình.** Chưa ưng nét vẽ thì nói, AI sửa. Ảnh thật thì chọn một trong vài ảnh AI đưa.
3. **Nhận thư mục ảnh** đã đặt tên theo số slide, gửi học liệu dạng zip. Đừng gửi dạng ảnh qua Zalo vì ảnh bị nén.

Muốn tự làm theo PowerPoint cũng được: chỉ cần tên file có số slide, ví dụ `slide5_1.png`, `Slide5.mp3`.

Nên chốt PPT và lời giảng trước khi thu giọng. Đổi lời sau đó là phải thu lại.

## AI nhớ góp ý của bạn

Bạn góp ý gì thì AI ghi vào sổ bài học trên máy bạn và đọc lại ở bài sau. Sổ không lên GitHub, cập nhật công cụ cũng không mất. Dùng Claude trên web thì AI gửi bạn file `bai_hoc.md`; giữ lại và gửi kèm ở bài sau.

## Gặp lỗi, cập nhật, cài thành skill

- **Lỗi:** Storyline không mở được file hoặc hiện sai thì chụp màn hình, hay chép nguyên văn thông báo, gửi lại cho AI.
- **Cập nhật:** nhắn AI "cập nhật công cụ".
- **Không vào được GitHub:** tải `pptx-to-story.zip`, gửi cho AI, nhắn "đọc AGENTS.md trong file zip này rồi dựng bài".
- **Cài thành skill cho Claude:** thêm file zip ở mục Skills trong phần cài đặt, từ đó chỉ cần gửi file và nhắn "dựng bài DL10B07".

## Tự chạy bằng lệnh

Trên Windows, trong PowerShell (tên lệnh giống phần Linux bên dưới, bỏ chữ `bash`, `python3`):

```powershell
irm https://raw.githubusercontent.com/ncthangtt/pptx-to-story/main/win.ps1 -OutFile "$HOME\win.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\win.ps1" bat_dau
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\pptx-to-story\win.ps1" lam.sh DL10B07 "D:\Bai giang\vao" "D:\Bai giang\ra"
```

Trên Linux (chưa thử trên macOS):

```bash
git clone https://github.com/ncthangtt/pptx-to-story && cd pptx-to-story
bash cai_dat.sh                                  # chạy một lần, cần mạng
bash lam.sh DL10B07 <thư mục đầu vào> <thư mục kết quả>          # thêm NHAP=1 ở đầu khi chưa đủ ảnh, giọng
bash sua.sh <bai.story> <thư mục kết quả> --bo-sung <thư mục đầu vào>   # gắn ảnh, giọng vào .story đang có
python3 soat_noi_dung.py xem <thư mục đầu vào>    # soát PPT với lời giảng
python3 thiet_ke.py xem <thư mục đầu vào> DL10B07 # thiết kế: cần ảnh nào
python3 tim_hinh.py tim <thư mục đầu vào> slide5_1 "Dong Son drum"   # tìm ảnh thật
```

Thư mục đầu vào của một bài:

| Tên | Bắt buộc | Là gì |
|---|---|---|
| `ppt.pptx` | có | Quyết định số slide và nội dung |
| `T_<môn>.story` | có | Template của môn, ví dụ `T_DL10.story`. **Kho này không kèm template của môn nào** (file `template.story` trong `bo_sua/assets/` chỉ là bài trắng để tự kiểm), bạn dùng template của đơn vị mình |
| `hinh_anh/` | gửi sau được | Ảnh thiết kế gửi. Tên có số slide: `slide5_1.png`, `Slide 5.2.png` |
| `hinh_sgk/` | không | Ảnh chụp hình SGK để tham khảo khi vẽ lại. Không bao giờ lên slide |
| `bai_hoc.md` | không | Sổ bài học giữ từ bài trước |
| `giong/` | gửi sau được | Giọng đọc. Tên có số slide: `Slide5.mp3`. Một slide nhiều file: `Slide5_a.mp3`, `Slide5_b.mp3` |
| `kich_ban.docx` | nên có | Lời giảng từng slide. Có thì phụ đề đúng chữ, đúng dấu câu |
| `player_cam.xml`, `player_xanhduong.xml`, `player_xanhla.xml` | không | Màu thanh điều khiển theo môn. Không có thì giữ màu của template |
| `nguon_anh_goc.csv` | không | Cột 2 là tên ảnh, cột 3 là nguồn. Có cột "CHÚ THÍCH ẢNH" thì dùng làm chú thích và để phát hiện ảnh đánh nhầm số slide |

Lần chạy đầu công cụ đọc PPT, ghi `ke_hoach.json` (bản nháp của bài) và liệt kê mục "CẦN XEM LẠI". Danh sách này cũng nằm ở `can_xem_lai` đầu file: xử lý xong mục nào thì xoá mục đó, xoá hết công cụ mới dựng bản chính. Sau đó chạy lại đúng lệnh cũ. Cách sửa: [KE_HOACH.md](KE_HOACH.md).

Kết quả: `<mã>.story`, `<mã>_SCORM.zip`, `<mã>_CAN_THIET_KE.docx` (ảnh và giọng còn thiếu theo từng slide, để gửi thiết kế), `<mã>_MOC.json` (để cạnh `.story`, nhờ nó công cụ biết chỗ nào bạn đã chỉnh tay), `<mã>_GIONG.txt` (giây hiện của từng khối, chỗ nào khớp lời, chỗ nào chỉ ước chừng), `<mã>_HINH_VE.html` (nếu có hình vẽ, để người duyệt), `<mã>_KIEM_CHU.txt` (nhắc về chữ và chú thích), `<mã>_NGUON_ANH.xlsx`, `<mã>_BAO_CAO.txt`, `xem_truoc/` (ảnh từng slide và từng bảng nổi).

Thử nhanh: `python3 vi_du/tao_bai_mau.py /tmp/thu SH10`, chép template Sinh 10 của bạn vào `/tmp/thu/T_SH10.story`, rồi `bash lam.sh SH10B01 /tmp/thu /tmp/ra`.

## Chi tiết những gì làm được

- Tạo nháp từ PPT: chữ, ảnh, bảng về đúng slide; ghép ảnh thiết kế gửi vào chỗ của nó; sửa lỗi gõ thường gặp.
- Tự rà file đầu vào, liệt kê điều cần hỏi trước khi dựng.
- Lấy đúng vài trang SGK Kết nối tri thức của bài để đối chiếu kiến thức, hình và chú thích.
- 14 bố cục mẫu chọn theo nội dung (so sánh, ma trận, các bước, trước và sau, dòng thời gian, ảnh chính, ví dụ có lời giải...), xem [BO_CUC.md](BO_CUC.md). Khái niệm xuyên suốt cùng một màu trong cả bài.
- Phân cấp slide: ý chính, ý nhánh có đường nối, khung công thức chính, kết luận, sơ đồ tổng kết.
- Vẽ bằng code đồ thị, mạch điện, thấu kính, phân tử, biểu đồ, sơ đồ, hình ghép (Lí, Hoá, Sinh, Địa), kèm trang để người duyệt so với hình SGK.
- So nền, bố cục mẫu, bảng màu với template, khác là dừng.
- Tự dàn trang theo font và màu của môn. Chữ tràn hay slide quá chật thì **dừng** và liệt kê chỗ phải sửa, không tự thu nhỏ chữ.
- Tự nghe giọng đọc tiếng Việt ngay trên máy (không gửi đi đâu), đặt lúc hiện của từng khối theo lời đọc, thêm phụ đề. Chỗ khớp yếu được ghi riêng để người nghe lại. Phát hiện file giọng nhầm slide, hỏng, đọc thiếu hoặc thừa.
- Câu trắc nghiệm một hoặc nhiều đáp án, bài điền vào ô trống, chọn trong danh sách, kéo thả, phân loại, đúng sai. Có hai lượt làm, tiếng báo đúng sai, và giữ bài khi quay lại slide.
- Nút mở bảng nổi (layer). Chạy thử tự bấm, gõ và kéo hết các câu hỏi rồi so với đáp án.
- Phân số, căn, vectơ gõ bằng chữ trong kế hoạch, không cần ảnh.
- Nhắc những lỗi hay bị trả bài: thiếu dấu chấm cuối câu, viết hoa sau dấu hai chấm, ảnh chưa có chú thích, mục lục không phân cấp, giọng to nhỏ không đều. Ghi trong `<mã>_KIEM_CHU.txt` và `<mã>_GIONG.txt`.
- SCORM được đọc ra từ chính file `.story`, có lệnh đối chiếu.
- Đưa ảnh, giọng gửi sau vào file `.story` đang có, giữ chỗ đã chỉnh tay.
- Chữ trong hình vẽ bằng code là chữ thật của Storyline, đúng font, sửa được.
- Sửa một file `.story` có sẵn mà không phải dựng lại: xem [HUONG_DAN.md](HUONG_DAN.md).

| Môn | Đã khai | Ghi chú |
|---|---|---|
| Hoá 10, Lí 10, Sử 10 | có | Đã dựng bài thật có giọng |
| Lí 11, Địa 10, Địa 11, Sinh 10, Toán 4, 5, 8 | có | Đã dựng bằng bài mẫu, chưa làm bài thật nào |
| Tiếng Anh | mới có font | Chưa có template nên chưa dựng được |

Môn hoặc lớp khác: [THEM_MON.md](THEM_MON.md).

## Chưa làm được

- Kế hoạch do máy tạo từ PPT chỉ đúng nội dung; bố cục mẫu máy chỉ đoán được ở một số slide, **còn lại chưa phân cấp**. AI hoặc bạn phải ghi ý chính, ý nhánh vào kế hoạch thì slide mới đẹp. PPT vẽ bảng, sơ đồ bằng ô chữ rời thì phải viết lại thành bảng trong kế hoạch.
- Hình vẽ tô ảnh trong PPT (Canva hay xuất kiểu này, có khi là cả một câu chữ) không tự đưa vào bài. Công cụ trích ra thư mục `can_xem/` và báo; bạn mở ra, là chữ thì gõ lại.
- Bảng hiện cả bảng một lần, không hiện từng hàng theo lời đọc. Muốn hiện dần thì tách thành nhiều khối.
- Biểu đồ và SmartArt trong PPT: công cụ báo, bạn chụp thành ảnh.
- Results slide của Storyline và gửi điểm lên LMS: chưa dựng được. Điểm chỉ hiện được trong bài (`"diem": true`).
- Ma trận, hệ phương trình, cung tròn: dùng ảnh.
- Kéo thả chỉ dùng được bằng chuột hoặc chạm, chưa dùng được bằng bàn phím. Điền chữ thiếu dấu tiếng Việt bị tính là sai. SCORM chỉ báo đã học xong hay chưa, và tính là xong khi mọi slide đã được mở, **kể cả khi chưa nghe hết hoặc chưa trả lời câu hỏi**. Chưa thử trên LMS thật.

## Nguồn gốc

- `bo_sua/` lấy từ bộ skill "storyline", đã vá thêm. Cách ghi thẳng XML `.story` dựa trên tài liệu `AGENT.MD`. Phần kiểm font, chính tả, nguồn ảnh dựa trên một bộ 4 skill dựng Storyline. Tác giả skill "storyline" và `AGENT.MD` đã đồng ý cho đăng công khai.
- Font trong `font/`: Mulish, League Spartan, Liberation Sans, Liberation Serif, Cong Thuc, giấy phép SIL OFL 1.1, xem `font/*_OFL.txt`. Cong Thuc là Caladea được nới cho bằng bề rộng Cambria Math (`font/tao_cong_thuc.py`).
- Font Cambria Math của Microsoft không được kèm. Gói SCORM và ảnh xem trước hiện công thức bằng Cong Thuc, máy nào cũng giống nhau. File `.story` ghi Cambria Math, Storyline trên Windows có sẵn font này.
- Tiếng đúng, sai trong `am/` do công cụ tự tạo, dùng tự do.
- `cai_dat.sh` tải mô hình nghe tiếng Việt của dự án [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (zipformer-vi-int8-2025-04-20). Trang phát hành không ghi rõ giấy phép của mô hình; kho này không chép lại mô hình. Dùng cho việc kinh doanh thì nên hỏi lại.
- `mon/phat_am.json` lấy phiên âm từ từ điển đi kèm Kokoro-82M (Apache 2.0), có sửa và thêm vài từ; `mon/phat_am.npz` là đặc trưng tính từ giọng đọc của Kokoro, không phải âm thanh. Mô hình nghe từng âm và Kokoro tải từ trang phát hành của sherpa-onnx (Apache 2.0), mô hình nghe kĩ wav2vec2-lv-60-espeak-cv-ft của Meta (Apache 2.0) tải từ huggingface.co, khi cần, không nằm trong kho.
- Giọng trong `vi_du/bai_mau/giong/` là giọng máy, tạo bằng Piper với giọng vais1000 (dữ liệu VAIS-1000, CC BY 4.0).
- Kho này chưa đặt giấy phép chung cho phần mã. Muốn dùng lại ngoài nhóm, hãy hỏi chủ kho.

Không thuộc và không được Articulate bảo trợ. "Articulate" và "Storyline" là nhãn hiệu của Articulate Global.
