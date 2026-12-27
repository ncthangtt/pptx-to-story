# Hướng dẫn cho AI khi dùng kho này

File này dành cho mọi AI chạy được lệnh: Antigravity, Claude Code, Codex.

Việc: dựng `.story` và SCORM từ PPT, kịch bản, ảnh, giọng đọc, template. Trả lời người dùng bằng tiếng Việt, lời thường, họ thường không biết lập trình.

## Trước khi bắt đầu

- **Chạy trong Linux.** Trên Windows thì mọi lệnh phải chạy trong WSL, không chạy bằng PowerShell hay CMD. Gõ `uname` phải ra `Linux`. Chưa có WSL thì hướng dẫn người dùng mở PowerShell bằng quyền quản trị, chạy `wsl --install`, khởi động lại máy, rồi mới làm tiếp. Ổ `D:\` trong WSL là `/mnt/d/`. Tải kho bằng `git clone` chạy trong WSL, để ở `~/pptx-to-story`, trừ khi kho đã nằm sẵn trong thư mục skill.
- **Ảnh và giọng đọc do người dùng chuẩn bị.** Công cụ không vẽ ảnh, không tạo giọng. Thiếu thì đưa danh sách cho họ, đừng tự tạo ảnh hay giọng thay thế khi họ chưa đồng ý.
- **Bước 7 cần xem được ảnh.** Model không mở được ảnh thì nói thẳng với người dùng và nhờ họ xem `xem_truoc/`, đừng báo là đã kiểm.
- `cai_dat.sh` có thể hỏi mật khẩu Linux. Để người dùng tự gõ trong terminal, đừng hỏi mật khẩu trong khung chat.
- Lệnh dựng có khi chạy vài phút. Chờ nó in `XONG` hoặc `DỪNG`.

## Các bước

1. `bash cai_dat.sh` (một lần mỗi máy, cần github.com, pypi.org, npm).
2. Xếp file người dùng gửi vào một thư mục đầu vào **ngoài kho này**: `ppt.pptx`, `kich_ban.docx`, `hinh_anh/`, `giong/`, `T_<môn>.story`, `player_*.xml` nếu có. Bảng tên file ở README.md. Đổi tên file cho đúng, không sửa nội dung file.
3. Mã bài có dạng `<môn><lớp>B<số bài>`, ví dụ `DL10B07`. Môn: HH, VL, LS, SH, DL, TO, TA. Môn và lớp không có trong `mon/mon.json` thì đọc THEM_MON.md.
4. `bash lam.sh <mã> <đầu vào> <kết quả>`. Lần đầu lệnh ghi `ke_hoach.json` rồi dừng (mã thoát 3).
5. Xử lý từng mục trong `can_xem_lai` ở đầu `ke_hoach.json`, xong mục nào xoá mục đó. Không xoá cả danh sách khi chưa xem. Mở các ảnh trong `can_xem/`: là chữ thì gõ lại vào kế hoạch. So kế hoạch với ảnh chụp từng slide PPT. Sửa `ke_hoach.json` theo KE_HOACH.md: bảng vẽ bằng ô rời viết lại thành `bang`, ảnh đúng khối, chú thích đúng ảnh, tách khối cho vừa.
6. Chạy lại lệnh ở bước 4. Báo thiếu ảnh hoặc giọng thì chuyển nguyên danh sách cho người dùng để họ xin thiết kế. Chỉ dùng `NHAP=1` khi họ muốn xem trước.
7. **Mở từng ảnh trong `xem_truoc/` ra xem**, cả `lop_*.png`. Bộ kiểm không thấy được ảnh che chữ, ảnh sai nội dung hay bố cục xấu. Sửa kế hoạch và chạy lại tới khi ổn.
8. Đọc `_KIEM_CHU.txt` và sửa các chỗ nhắc cho đúng. Đọc `_GIONG.txt`: dòng "đoán", "ước" và "XEM LẠI" cần người nghe lại. Muốn ép một khối hiện đúng cụm từ thì thêm `"moc"`.

## Quy tắc

- Số slide và nội dung theo PPT. Kịch bản lệch PPT thì theo PPT và báo lại. Không tự thêm slide; câu trắc nghiệm ngoài PPT chỉ thêm khi người dùng đồng ý, và phải ghi `"ngoai_ppt": true`.
- Không tự thu nhỏ cỡ chữ quy định. Chật thì tách khối, rút ảnh, hoặc hỏi.
- Không tự thêm dòng nguồn ảnh lên slide, không cắt mất dòng nguồn có sẵn trong ảnh.
- Không tự đoán đáp án đúng khi kịch bản không ghi. Hỏi.
- PPT có bài điền, nối, kéo thả, phân loại, đúng sai thì đổi `kieu` cho đúng dạng (KE_HOACH.md), đừng để thành ảnh hay chữ thường. Dạng nào công cụ chưa có thì báo người dùng, đừng tự chế cấu trúc `.story`.
- Không nói `.story` "chắc chắn mở được trong Storyline": chưa ai kiểm chứng. Nhắc người dùng mở thử và publish bằng Storyline trước khi nộp.
- Không đưa template, ảnh, giọng, bài giảng của người dùng lên kho công khai này.
- Bài đã dựng cần sửa nhỏ thì dùng `sua.sh` (HUONG_DAN.md). Cần sửa bố cục thì sửa `ke_hoach.json` rồi dựng lại.
