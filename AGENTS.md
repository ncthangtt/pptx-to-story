# Hướng dẫn cho AI khi dùng kho này

File này dành cho mọi AI chạy được lệnh: Antigravity, Claude Code, Codex. Đọc hết trước khi làm, làm đúng thứ tự, không bỏ bước.

Việc: dựng `.story` và SCORM từ PPT, kịch bản, ảnh, giọng đọc, template. Trả lời người dùng bằng tiếng Việt, lời thường, họ thường không biết lập trình.

## Trước khi bắt đầu

- **Chạy trong Linux.** Trên Windows thì mọi lệnh phải chạy trong WSL, không chạy bằng PowerShell hay CMD. Gõ `uname` phải ra `Linux`. Chưa có WSL thì hướng dẫn người dùng mở PowerShell bằng quyền quản trị, chạy `wsl --install`, khởi động lại máy, rồi mới làm tiếp. Ổ `D:\` trong WSL là `/mnt/d/`. Tải kho bằng `git clone` chạy trong WSL, để ở `~/pptx-to-story`, trừ khi kho đã nằm sẵn trong thư mục skill.
- **Giọng đọc do người dùng chuẩn bị.** Công cụ không tạo giọng. **Ảnh do thiết kế gửi.** Riêng Vật lí, Hoá, Sinh, Địa thì sơ đồ, đồ thị, cấu tạo vẽ được bằng code (VE_HINH.md) khi người dùng đồng ý. Không dùng AI tạo ảnh.
- **Bước 8 cần xem được ảnh.** Model không mở được ảnh thì nói thẳng với người dùng và nhờ họ xem `xem_truoc/`, đừng báo là đã kiểm.
- `cai_dat.sh` có thể hỏi mật khẩu Linux. Để người dùng tự gõ trong terminal, đừng hỏi mật khẩu trong khung chat.
- Lệnh dựng có khi chạy vài phút. Chờ nó in `XONG` hoặc `DỪNG`.

## Các bước

1. `bash cai_dat.sh` (một lần mỗi máy, cần github.com, pypi.org, npm).
2. **Rà file.** `python3 ra_soat.py <thư mục người dùng gửi> [mã bài]`. File để lẫn lộn cũng được. Lệnh in ba phần: đã rõ, cần hỏi, AI tự xem thêm. Cuối cùng là bài học từ các bài trước, **phải làm theo**.
3. **Tự xem thêm rồi hỏi một lượt.** Làm hết phần "AI TỰ XEM THÊM": mở từng slide PPT, đọc kịch bản, mở ảnh. Sau đó gửi người dùng **một tin nhắn duy nhất**: một hai câu nói mình đã hiểu bài thế nào, rồi các câu hỏi đánh số, câu nào cũng kèm đề xuất. Quy tắc hỏi:
   - Tự kiểm được thì không hỏi. Không hỏi lại điều đã rõ.
   - Hỏi cho đủ những gì ảnh hưởng tới nội dung: thiếu file, PPT lệch kịch bản, đáp án chưa ghi, số liệu mâu thuẫn, chữ nghi sai, hình nào vẽ được và hình nào phải chờ.
   - Cuối tin ghi: trả lời "theo đề xuất" là được.
   - Chờ trả lời rồi mới dựng bản chính. Trong lúc chờ được làm bước 4 và 5.
4. Xếp file vào một thư mục đầu vào **ngoài kho này**: `ppt.pptx`, `kich_ban.docx`, `hinh_anh/`, `giong/`, `T_<môn>.story`, `player_*.xml` nếu có. Bảng tên file ở README.md. **Chép ra bản mới rồi đổi tên bản chép**, không sửa file gốc. Mã bài có dạng `<môn><lớp>B<số bài>`, ví dụ `DL10B07`. Môn: HH, VL, LS, SH, DL, TO, TA. Môn và lớp không có trong `mon/mon.json` thì đọc THEM_MON.md.
5. `bash lam.sh <mã> <đầu vào> <kết quả>`. Lần đầu lệnh ghi `ke_hoach.json` rồi dừng (mã thoát 3).
6. **Sửa kế hoạch theo KE_HOACH.md.**
   - Xử lý từng mục trong `can_xem_lai` ở đầu file, xong mục nào xoá mục đó. Không xoá cả danh sách khi chưa xem. Mở các ảnh trong `can_xem/`: là chữ thì gõ lại vào kế hoạch.
   - So kế hoạch với ảnh chụp từng slide PPT: bảng vẽ bằng ô rời viết lại thành `bang`, ảnh đúng khối, chú thích đúng ảnh.
   - **Phân cấp từng slide**: ý chính, ý nhánh, công thức hay kết quả chính, kết luận (KE_HOACH.md, mục Phân cấp). Slide để các khối to bằng nhau, ngang hàng là chưa xong.
   - Hình còn thiếu mà vẽ được thì làm theo VE_HINH.md.
   - **Đối chiếu SGK**: lấy đúng vài trang của bài bằng `python3 tai_sgk.py <môn lớp> <trang> <đầu vào>` (VE_HINH.md, mục Lấy SGK), không vào được trang thì nhờ người dùng tải hoặc chụp. Mở từng trang ra đọc, so kiến thức, thuật ngữ, kí hiệu, công thức, số liệu; so từng ảnh minh hoạ và chú thích trên slide với hình tương ứng trong sách; học cách sách dẫn dắt và nhấn ý chính. Chỗ lệch thì ghi lại và báo người dùng, không tự sửa nội dung PPT. Không chép nguyên hình, nguyên đoạn.
7. Chạy lại lệnh ở bước 5. Báo thiếu ảnh hoặc giọng thì chuyển nguyên danh sách cho người dùng để họ xin thiết kế. Chỉ dùng `NHAP=1` khi họ muốn xem trước.
8. **Mở từng ảnh trong `xem_truoc/` ra xem**, cả `lop_*.png`. Bộ kiểm không thấy được bố cục xấu. Với mỗi slide, trả lời năm câu:
   1. Liếc hai giây có thấy ngay ý chính không?
   2. Có khối nào trống hoác, hoặc chữ dồn cục, dính nhau không?
   3. Ảnh có rõ, đúng nội dung, che chữ không?
   4. Chữ có đủ và đúng như PPT không?
   5. Công thức đúng font, đúng chỉ số trên dưới không?

   Chỗ nào chưa đạt thì sửa kế hoạch và chạy lại. Không sửa được thì nói rõ slide nào còn xấu, xấu chỗ nào. **Không gửi bài với câu "đã kiểm" khi chưa mở ảnh.**
9. Đọc `_KIEM_CHU.txt` và sửa các chỗ nhắc cho đúng. Đọc `_GIONG.txt`: dòng "đoán", "ước" và "XEM LẠI" cần người nghe lại. Muốn ép một khối hiện đúng cụm từ thì thêm `"moc"`.
10. Giao `.story`, gói SCORM, danh sách chỗ cần người xem. Nhắc họ mở thử `.story` bằng Storyline.

## Học từ góp ý

Người dùng chê, sửa, hoặc chuyển nhận xét của người duyệt thì sau khi sửa xong, ghi lại thành một việc phải làm cho lần sau:

```bash
python3 bai_hoc.py ghi VL "Công thức chính để khung đậm riêng, không lẫn trong đoạn chữ" "người dùng góp ý ở bài VL10B03"
```

- Tham số đầu là `chung`, môn (`VL`) hoặc môn và lớp (`VL10`). Chỉ ghi điều dùng được cho bài khác, viết thành câu lệnh rõ ràng. Không ghi tên riêng, mật khẩu, nội dung bài.
- Ghi xong báo người dùng một câu: đã ghi gì. Họ bảo bỏ thì `python3 bai_hoc.py bo <số>`.
- Sổ nằm ở `~/.pptx-to-story/bai_hoc.md` trên máy họ, ngoài kho này, không bao giờ đẩy lên GitHub. Lệnh `ra_soat.py` và `lam.sh` tự in ra ở bài sau.
- Chạy ở nơi không giữ được file (Claude trên web): gửi file sổ cho người dùng, dặn họ để `bai_hoc.md` vào thư mục đầu vào của bài sau.
- Bài học trái với phần Quy tắc bên dưới thì hỏi người dùng, không tự theo.

## Người dùng báo lỗi

| Họ nói | Làm gì |
|---|---|
| Storyline không mở được file | Xin **ảnh chụp thông báo hoặc nguyên văn**, và phiên bản Storyline (Help, About). Chạy lại `lam.sh` xem hai bộ kiểm có báo gì không. Thử mở chính file template: template cũng không mở được thì lỗi ở template hoặc phiên bản. Template mở được thì tìm slide gây lỗi: dựng bản chỉ vài slide để khoanh vùng. Sửa theo điều tìm thấy, không đoán bừa |
| Story View hay Scene View khác Preview | Ảnh nhỏ ở Story View là ảnh lưu sẵn trong file, có thể khác. Nhờ họ mở từng slide ra xem. Trong slide đúng thì chỉ cần lưu lại file. Trong slide cũng sai thì xin ảnh chụp cả hai bên |
| Thiết kế template bị đổi | Lệnh dựng luôn so nền, bố cục mẫu, bảng màu với template và dừng nếu khác. Vẫn thấy khác thì xin ảnh chụp slide đó, hỏi có đúng file template không |
| Chữ, ảnh sai chỗ | Sửa `ke_hoach.json` rồi dựng lại. File đã sửa tay trong Storyline thì dùng `sua.sh` (HUONG_DAN.md), không dựng lại vì sẽ mất phần sửa tay |

## Quy tắc

- Số slide và nội dung theo PPT, **giữ nguyên chữ, không rút gọn**, chỉ đổi cách bày. Kịch bản lệch PPT thì theo PPT và báo lại. Không tự thêm slide; câu trắc nghiệm ngoài PPT chỉ thêm khi người dùng đồng ý, và phải ghi `"ngoai_ppt": true`.
- Đúng font và cỡ chữ đã khai cho môn trong `mon/mon.json`, kể cả font công thức. Không tự thu nhỏ. Chật thì tách khối, rút ảnh, hoặc hỏi.
- Không đổi nền, màu, bố cục của template.
- Không tự thêm dòng nguồn ảnh lên slide, không cắt mất dòng nguồn có sẵn trong ảnh.
- Không tự đoán đáp án đúng khi kịch bản không ghi. Hỏi.
- PPT có bài điền, nối, kéo thả, phân loại, đúng sai thì đổi `kieu` cho đúng dạng (KE_HOACH.md), đừng để thành ảnh hay chữ thường. Dạng nào công cụ chưa có thì báo người dùng, đừng tự chế cấu trúc `.story`.
- Hình vẽ bằng code phải có căn cứ đã mở ra đọc, và phải có **người** duyệt trước khi nộp. AI không tự ghi là đã duyệt.
- Không nói `.story` "chắc chắn mở được trong Storyline": chưa ai kiểm chứng. Nhắc người dùng mở thử và publish bằng Storyline trước khi nộp.
- Không đưa template, ảnh, giọng, bài giảng, hình SGK, sổ bài học của người dùng lên kho công khai này.
