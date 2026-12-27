# pptx-to-story

Bộ công cụ dựng bài giảng Articulate Storyline từ PowerPoint: đưa vào PPT, kịch bản, ảnh, giọng đọc và template của môn, nhận về file `.story` cùng gói SCORM 1.2, chữ và hình hiện theo lúc giọng đọc nhắc tới. Không cần mở Storyline trong lúc dựng.

> **Đọc trước khi dùng.** Chưa ai mở thử file `.story` do công cụ này tạo ra trong Storyline 360. File đã qua hai bộ kiểm cấu trúc và chạy được trong trình duyệt, nhưng điều đó không chứng minh Storyline mở được. Trước khi nộp, hãy mở `.story` bằng máy có Storyline, xem lại và publish từ đó.

## Cần chuẩn bị trước

**Giọng đọc và ảnh minh hoạ phải có sẵn trước khi chạy.** Công cụ không tạo giọng và không dùng AI tạo ảnh. Riêng Vật lí, Hoá, Sinh, Địa thì những hình là sơ đồ, đồ thị, mô hình, cấu tạo có thể vẽ bằng code ([VE_HINH.md](VE_HINH.md)); người có chuyên môn phải duyệt hình trước khi nộp. Ảnh thiết kế gửi luôn được dùng trước.

| Bạn chuẩn bị | Công cụ làm |
|---|---|
| PPT đã chốt nội dung, kịch bản | Đưa chữ, bảng vào đúng slide, dàn trang theo font và màu của môn |
| Ảnh minh hoạ, tên có số slide (`slide5_1.png`) | Đặt ảnh vào slide, thêm chú thích, lập file nguồn ảnh |
| Giọng đọc, tên có số slide (`Slide5.mp3`) | Nghe giọng, cho chữ và hình hiện đúng lúc, thêm phụ đề |
| Template `.story` của môn | Xuất file `.story` và gói SCORM |

Chưa có ảnh hoặc giọng mà muốn xem bố cục thì dựng bản nháp với `NHAP=1`: ảnh thiếu thành ô xám, slide thiếu giọng thì im lặng. Bản này không dùng để nộp.

## Quy trình

1. Người viết nội dung làm PPT và kịch bản.
2. **Thiết kế gửi ảnh minh hoạ và giọng đọc trước.**
3. Học liệu chạy công cụ này để ra bản final: chữ, ảnh, giọng khớp nhau.
4. Mở `.story` bằng Storyline để kiểm và publish.

Thiếu ảnh hoặc giọng thì công cụ liệt kê hết những thứ còn thiếu **trước khi dựng** rồi dừng.

## Cách 1: nhờ Claude làm (không cần biết lệnh)

Mở Claude ở chỗ chạy được lệnh trên máy Linux đám mây (Claude Code trên web, hoặc một dự án trong app Claude), gửi kèm file của bài rồi nhắn một câu. Không cần prompt mẫu: AI tự rà file, thiếu gì hay chỗ nào chưa rõ thì hỏi lại một lượt, kèm đề xuất.

> Dùng bộ công cụ ở https://github.com/ncthangtt/pptx-to-story, đọc file AGENTS.md trong đó rồi dựng bài này cho tôi. Mã bài là DL10B07. File đính kèm gồm PPT, kịch bản, ảnh, giọng đọc và template của môn.

Không vào được GitHub thì gửi thẳng file `pptx-to-story.zip` cho Claude và nhắn y như trên, thay đường dẫn bằng "trong file zip đính kèm".

### Cài thành skill để khỏi gửi link mỗi lần

Kho này cũng là một skill (có file `SKILL.md`). Cài một lần, từ đó chỉ cần gửi file của bài và nhắn "dựng bài DL10B07".

- **Claude:** thêm file `pptx-to-story.zip` ở mục Skills trong phần cài đặt.
- **Antigravity:** chạy trong Ubuntu (WSL): `git clone https://github.com/ncthangtt/pptx-to-story ~/.gemini/config/skills/pptx-to-story`

### AI nhớ góp ý của bạn

Bạn góp ý gì thì AI ghi vào sổ bài học trên máy bạn (`~/.pptx-to-story/bai_hoc.md`) và đọc lại ở bài sau. Sổ này không lên GitHub, cập nhật công cụ cũng không mất. Dùng Claude trên web thì AI gửi bạn file `bai_hoc.md`; giữ lại và gửi kèm ở bài sau.

### Gặp lỗi

Storyline không mở được file, hoặc hiện sai: chụp màn hình hay chép nguyên văn thông báo rồi gửi lại cho AI. AI có bảng xử lý trong `AGENTS.md`.

### Cập nhật bản mới

Bảo AI "cập nhật công cụ", hoặc chạy `git -C ~/pptx-to-story pull`. Skill đã thêm vào Claude thì tải zip mới rồi thêm lại.

## Cách 2: dùng Antigravity trên Windows

> Chưa ai chạy thử công cụ này trên Antigravity. Các bước dưới đây viết theo tài liệu của Antigravity và WSL.

1. Mở PowerShell bằng quyền quản trị, chạy `wsl --install`, khởi động lại máy, rồi đặt tên và mật khẩu Linux khi được hỏi.
2. Cập nhật Antigravity (cần bản 2.16 trở lên). Vào Application Settings, kết nối với bản WSL vừa cài.
3. Mở ứng dụng Ubuntu, tải kho về: `git clone https://github.com/ncthangtt/pptx-to-story ~/pptx-to-story`
4. Trong Antigravity, mở thư mục `~/pptx-to-story`. Antigravity tự đọc `AGENTS.md` ở đây.
5. Để file của bài trong một thư mục riêng, ví dụ `D:\BaiGiang\DL10B07`, rồi nhắn:

> Chạy cai_dat.sh, rồi dựng bài DL10B07 từ thư mục /mnt/d/BaiGiang/DL10B07, làm đúng theo AGENTS.md. Kết quả để ở /mnt/d/BaiGiang/DL10B07_ket_qua.

Nên chọn model xem được ảnh, vì bước cuối phải mở ảnh từng slide ra kiểm.

## Cách 3: tự chạy

Cần Linux hoặc WSL trên Windows. Chưa thử trên macOS.

```bash
git clone https://github.com/ncthangtt/pptx-to-story && cd pptx-to-story
bash cai_dat.sh                                  # chạy một lần, cần mạng
bash lam.sh DL10B07 <thư mục đầu vào> <thư mục kết quả>
```

Thư mục đầu vào của một bài:

| Tên | Bắt buộc | Là gì |
|---|---|---|
| `ppt.pptx` | có | Quyết định số slide và nội dung |
| `T_<môn>.story` | có | Template của môn, ví dụ `T_DL10.story`. **Kho này không kèm template của môn nào** (file `template.story` trong `bo_sua/assets/` chỉ là bài trắng để tự kiểm), bạn dùng template của đơn vị mình |
| `hinh_anh/` | có | Ảnh thiết kế gửi. Tên có số slide: `slide5_1.png`, `Slide 5.2.png` |
| `hinh_sgk/` | không | Ảnh chụp hình SGK để tham khảo khi vẽ lại. Không bao giờ lên slide |
| `bai_hoc.md` | không | Sổ bài học giữ từ bài trước |
| `giong/` | có | Giọng đọc. Tên có số slide: `Slide5.mp3`. Một slide nhiều file: `Slide5_a.mp3`, `Slide5_b.mp3` |
| `kich_ban.docx` | nên có | Lời giảng từng slide. Có thì phụ đề đúng chữ, đúng dấu câu |
| `player_cam.xml`, `player_xanhduong.xml`, `player_xanhla.xml` | không | Màu thanh điều khiển theo môn. Không có thì giữ màu của template |
| `nguon_anh_goc.csv` | không | Cột 2 là tên ảnh, cột 3 là nguồn. Có cột "CHÚ THÍCH ẢNH" thì dùng làm chú thích và để phát hiện ảnh đánh nhầm số slide |

Lần chạy đầu công cụ đọc PPT, ghi `ke_hoach.json` (bản nháp của bài) và liệt kê mục "CẦN XEM LẠI". Danh sách này cũng nằm ở `can_xem_lai` đầu file: xử lý xong mục nào thì xoá mục đó, xoá hết công cụ mới dựng bản chính. Sau đó chạy lại đúng lệnh cũ. Cách sửa: [KE_HOACH.md](KE_HOACH.md).

Kết quả: `<mã>.story`, `<mã>_SCORM.zip`, `<mã>_GIONG.txt` (giây hiện của từng khối, chỗ nào khớp lời, chỗ nào chỉ ước chừng), `<mã>_HINH_VE.html` (nếu có hình vẽ, để người duyệt), `<mã>_KIEM_CHU.txt` (nhắc về chữ và chú thích), `<mã>_NGUON_ANH.xlsx`, `<mã>_BAO_CAO.txt`, `xem_truoc/` (ảnh từng slide và từng bảng nổi).

Thử nhanh: `python3 vi_du/tao_bai_mau.py /tmp/thu SH10`, chép template Sinh 10 của bạn vào `/tmp/thu/T_SH10.story`, rồi `bash lam.sh SH10B01 /tmp/thu /tmp/ra`.

## Làm được gì

- Tạo nháp từ PPT: chữ, ảnh, bảng về đúng slide; ghép ảnh thiết kế gửi vào chỗ của nó; sửa lỗi gõ thường gặp.
- Tự rà file đầu vào, liệt kê điều cần hỏi trước khi dựng.
- Lấy đúng vài trang SGK Kết nối tri thức của bài để đối chiếu kiến thức, hình và chú thích.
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
- Sửa một file `.story` có sẵn mà không phải dựng lại: xem [HUONG_DAN.md](HUONG_DAN.md).

| Môn | Đã khai | Ghi chú |
|---|---|---|
| Hoá 10, Lí 10, Sử 10 | có | Đã dựng bài thật có giọng |
| Lí 11, Địa 10, Địa 11, Sinh 10, Toán 4, 5, 8 | có | Đã dựng bằng bài mẫu, chưa làm bài thật nào |
| Tiếng Anh | mới có font | Chưa có template nên chưa dựng được |

Môn hoặc lớp khác: [THEM_MON.md](THEM_MON.md).

## Chưa làm được

- Bản nháp chỉ đúng nội dung, **chưa phân cấp**. AI hoặc bạn phải ghi ý chính, ý nhánh vào kế hoạch thì slide mới đẹp. PPT vẽ bảng, sơ đồ bằng ô chữ rời thì phải viết lại thành bảng trong kế hoạch.
- Hình vẽ tô ảnh trong PPT (Canva hay xuất kiểu này, có khi là cả một câu chữ) không tự đưa vào bài. Công cụ trích ra thư mục `can_xem/` và báo; bạn mở ra, là chữ thì gõ lại.
- Bảng hiện cả bảng một lần, không hiện từng hàng theo lời đọc. Muốn hiện dần thì tách thành nhiều khối.
- Biểu đồ và SmartArt trong PPT: công cụ báo, bạn chụp thành ảnh.
- Results slide của Storyline và gửi điểm lên LMS: chưa dựng được. Điểm chỉ hiện được trong bài (`"diem": true`).
- Ma trận, hệ phương trình, cung tròn: dùng ảnh.
- Kéo thả chỉ dùng được bằng chuột hoặc chạm, chưa dùng được bằng bàn phím. Điền chữ thiếu dấu tiếng Việt bị tính là sai. SCORM chỉ báo đã học xong hay chưa, và tính là xong khi mọi slide đã được mở, **kể cả khi chưa nghe hết hoặc chưa trả lời câu hỏi**. Chưa thử trên LMS thật.

## Nguồn gốc

- `bo_sua/` lấy từ bộ skill "storyline", đã vá thêm. Cách ghi thẳng XML `.story` dựa trên tài liệu `AGENT.MD`. Phần kiểm font, chính tả, nguồn ảnh dựa trên một bộ 4 skill dựng Storyline. Tác giả skill "storyline" và `AGENT.MD` đã đồng ý cho đăng công khai.
- Font trong `font/`: Mulish, League Spartan, Liberation Sans, Liberation Serif, Caladea, giấy phép SIL OFL 1.1, xem `font/*_OFL.txt`.
- Gói SCORM dùng Cambria nếu máy người xem có; không có thì dùng Caladea, cùng bề rộng chữ. File `.story` vẫn ghi Cambria Math.
- Tiếng đúng, sai trong `am/` do công cụ tự tạo, dùng tự do.
- `cai_dat.sh` tải mô hình nghe tiếng Việt của dự án [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (zipformer-vi-int8-2025-04-20). Trang phát hành không ghi rõ giấy phép của mô hình; kho này không chép lại mô hình. Dùng cho việc kinh doanh thì nên hỏi lại.
- Giọng trong `vi_du/bai_mau/giong/` là giọng máy, tạo bằng Piper với giọng vais1000 (dữ liệu VAIS-1000, CC BY 4.0).
- Kho này chưa đặt giấy phép chung cho phần mã. Muốn dùng lại ngoài nhóm, hãy hỏi chủ kho.

Không thuộc và không được Articulate bảo trợ. "Articulate" và "Storyline" là nhãn hiệu của Articulate Global.
