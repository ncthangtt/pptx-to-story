# Hướng dẫn cho AI khi dùng kho này

File này dành cho mọi AI chạy được lệnh: Antigravity, Claude Code, Codex. Đọc hết trước khi làm, làm đúng thứ tự, không bỏ bước.

## Trước mỗi bài: kiểm tra bản mới

Kho này được cập nhật thường xuyên. Trước khi bắt đầu một bài, hoặc khi lần kiểm tra gần nhất đã quá 24 giờ, làm việc này trước:

1. Windows: chạy lại lệnh `bat_dau` ở mục dưới, lệnh tự tải bản mới. Linux: `git -C ~/pptx-to-story pull --ff-only`.
2. Có bản mới thì đọc lại `AGENTS.md`, rồi nói với người dùng một câu: đã cập nhật công cụ, có gì mới.
3. Mất mạng hoặc cập nhật lỗi thì dùng bản đang có và báo người dùng một câu. Đừng xoá, đừng ép ghi đè.
4. Đang làm dở một bài thì không cập nhật. Không động vào file bài của người dùng.

## Bạn chỉ nhận được đường link kho này

Người dùng chỉ gửi link và thư mục bài. Việc tải, cài, rà file, hỏi, dựng là của bạn. Đừng bắt họ mở terminal hay gõ lệnh.

**Máy Windows** (Antigravity phần lớn chạy ở đây). Chạy trong PowerShell:

```powershell
irm https://raw.githubusercontent.com/ncthangtt/pptx-to-story/main/win.ps1 -OutFile "$HOME\win.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\win.ps1" bat_dau
```

Lệnh thứ hai tải kho về `%USERPROFILE%\pptx-to-story` (có rồi thì cập nhật), kiểm máy, cài những gì còn thiếu. Chạy thẳng trên Windows 10, 11 bản 64 bit, **không cần Ubuntu, WSL hay quyền quản trị**. Lần đầu tải khoảng 250 MB, mất vài phút, chờ tới khi in một trong hai dòng:

| In ra | Bạn làm |
|---|---|
| `SẴN SÀNG` | Mở `AGENTS.md` trong thư mục kho vừa tải, đọc hết, sang phần dưới |
| `DỪNG` | Đọc lí do đi kèm rồi xử lý. Không tải được từ GitHub thì xin file `pptx-to-story.zip`. Mạng cơ quan chặn trang khác (nuget.org, pypi.org, nodejs.org, npmjs.org) thì nhờ người dùng đổi mạng, ví dụ phát wifi từ điện thoại, rồi chạy lại |

Nghi máy có vấn đề thì chạy `thu_may.py` (qua `win.ps1` như bên dưới): lệnh tự dựng một bài mẫu có giọng và câu hỏi rồi sửa thử, khoảng một hai phút, in `MÁY CHẠY ĐƯỢC CÔNG CỤ` là ổn.

Từ đó mọi lệnh `bash x.sh ...` hay `python3 x.py ...` trong các tài liệu của kho đều gọi qua `win.ps1`, bỏ chữ `bash`, `python3`, đường dẫn viết kiểu Windows trong nháy kép:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\pptx-to-story\win.ps1" ra_soat.py "D:\Bai giang\DL10B07"
powershell -NoProfile -ExecutionPolicy Bypass -File "$HOME\pptx-to-story\win.ps1" NHAP=1 lam.sh DL10B07 "D:\Bai giang\DL10B07\vao" "D:\Bai giang\DL10B07\ra"
```

Gõ đúng như trên, đừng gọi thẳng `python` hay `bash` của máy. Đọc, sửa file của bài bằng công cụ sẵn có của bạn, lưu UTF-8. Công cụ cài thêm nằm trong `%USERPROFILE%\.cache\pptx-to-story`, muốn gỡ thì xoá thư mục đó. Máy nào trước đây đã cài Ubuntu cho công cụ này thì không cần nữa; đừng tự gỡ Ubuntu của người dùng.

**Máy Linux** (Claude trên web): `git clone https://github.com/ncthangtt/pptx-to-story ~/pptx-to-story && cd ~/pptx-to-story && bash cai_dat.sh`. Kho có rồi thì `git pull --ff-only`.

Người dùng chưa gửi file bài thì hỏi một câu: file của bài nằm ở thư mục nào, hoặc gửi kèm vào đây. Trả lời người dùng bằng tiếng Việt, lời thường, họ thường không biết lập trình.

## Hỏi vị trí trước tiên

Công cụ phục vụ hai vị trí, việc khác hẳn nhau. Tin nhắn chưa nói rõ thì **câu đầu tiên là hỏi: "Bạn làm học liệu hay thiết kế?"** Có thể hỏi ngay trong lúc máy đang cài.

| Vị trí | Họ cần | Bạn làm theo |
|---|---|---|
| **Học liệu** | File `.story` dàn từ PPT và template | Phần còn lại của file này |
| **Thiết kế** | Ảnh cho bài: hình vẽ bằng code, ảnh thật; lời đọc để tạo giọng | [THIET_KE.md](THIET_KE.md), rồi xem lại mục Quy tắc và Học từ góp ý ở đây |

Cả hai vị trí đều nên soát PPT với lời giảng trước khi thu giọng: [SOAT_NOI_DUNG.md](SOAT_NOI_DUNG.md).

# Học liệu

Đợt 1, có PPT và template: dựng nháp, kèm danh sách ảnh và giọng cho thiết kế. Đợt 2, thiết kế gửi ảnh và giọng: đưa vào làm nốt, trả `.story`. Sau đó họ tự chỉnh chi tiết nhỏ trong Storyline, không cần quay lại AI.

## Trước khi bắt đầu

- **Dựng nháp trước, không ngồi chờ.** Thiếu ảnh hoặc giọng vẫn dựng ngay bản nháp. Trong lúc đó thiết kế làm ảnh và giọng.
- **Học liệu không làm ảnh.** Đừng đề nghị vẽ hộ. Ảnh thiếu để ô xám và ghi vào danh sách cho thiết kế. Chỉ vẽ (VE_HINH.md) khi chính họ yêu cầu.
- **Sau lần dựng đầu, file `.story` là bản gốc.** Mọi lần sửa sau làm thẳng trên file `.story` đang có, vì người dùng có thể đã chỉnh tay trong Storyline. Không dựng lại từ kế hoạch, trừ khi họ yêu cầu làm lại cả bài và biết là mất phần chỉnh tay.
- **Thiếu template hoặc setting player** thì nói đúng tên file đang thiếu, ví dụ "Template Sinh học 10" và "Setting Player Xanh lá", nhờ người dùng tải ở sheet tài liệu của đơn vị, mục TEMPLATE và SETTING PLAYER, chọn bản có ngày cập nhật mới nhất. Lệnh dựng in `TEMPLATE KHÁC BẢN CHÍNH THỨC` thì file đang dùng có thể là bản cũ, báo người dùng tải lại.
- **Công cụ không tạo giọng, không dùng AI tạo ảnh.**
- **Bước 8 cần xem được ảnh.** Model không mở được ảnh thì nói thẳng với người dùng và nhờ họ xem `xem_truoc/`, đừng báo là đã kiểm.
- Trên Linux, `cai_dat.sh` có thể hỏi mật khẩu Linux. Để người dùng tự gõ trong terminal, đừng hỏi mật khẩu trong khung chat.
- Lệnh dựng có khi chạy vài phút. Chờ nó in `XONG` hoặc `DỪNG`.

## Các bước

1. Cài đặt như phần đầu file (một lần mỗi máy, cần github.com, pypi.org, npm).
2. **Rà file.** `python3 ra_soat.py <thư mục người dùng gửi> hoc_lieu [mã bài]`. File để lẫn lộn cũng được. Lệnh in ba phần: đã rõ, cần hỏi, AI tự xem thêm. Cuối cùng là bài học từ các bài trước, **phải làm theo**.
3. **Tự xem thêm rồi hỏi một lượt.** Làm hết phần "AI TỰ XEM THÊM": mở từng slide PPT, đọc kịch bản, mở ảnh. Sau đó gửi người dùng **một tin nhắn duy nhất**: một hai câu nói mình đã hiểu bài thế nào, rồi các câu hỏi đánh số, câu nào cũng kèm đề xuất. Quy tắc hỏi:
   - Tự kiểm được thì không hỏi. Không hỏi lại điều đã rõ.
   - **Nhận xét (comment) của người duyệt trên PPT** được in ra kèm số slide. Mở slide xem đã sửa sẵn chưa, chưa thì phải làm theo. Nói lại với người dùng từng cái và định làm thế nào; chỗ chưa rõ, trái với kịch bản hoặc SGK thì hỏi.
   - Hỏi cho đủ những gì ảnh hưởng tới nội dung: thiếu file, PPT lệch kịch bản, đáp án chưa ghi, số liệu mâu thuẫn, chữ nghi sai.
   - Cuối tin ghi: trả lời "theo đề xuất" là được.
   - Chưa có giọng thì soát theo SOAT_NOI_DUNG.md, gửi kèm `<mã>_CAN_CHOT.docx` để người soạn chốt trước khi thu.
   - Trong lúc chờ trả lời cứ làm tiếp bước 4, 5, 6 theo đề xuất của mình, rồi sửa lại theo câu trả lời.
4. Xếp file vào một thư mục đầu vào **ngoài kho này**: `ppt.pptx`, `kich_ban.docx`, `hinh_anh/`, `giong/`, `T_<môn>.story`, `player_*.xml` nếu có. Bảng tên file ở README.md. **Chép ra bản mới rồi đổi tên bản chép**, không sửa file gốc. Mã bài có dạng `<môn><lớp>B<số bài>`, ví dụ `DL10B07`. Môn: HH, VL, LS, SH, DL, TO, TA. Môn và lớp không có trong `mon/mon.json` thì đọc THEM_MON.md.
5. `bash lam.sh <mã> <đầu vào> <kết quả>`. Lần đầu lệnh ghi `ke_hoach.json` rồi dừng (mã thoát 3).
6. **Sửa kế hoạch theo KE_HOACH.md.**
   - Xử lý từng mục trong `can_xem_lai` ở đầu file, xong mục nào xoá mục đó. Không xoá cả danh sách khi chưa xem. Mở các ảnh trong `can_xem/`: là chữ thì gõ lại vào kế hoạch.
   - So kế hoạch với ảnh chụp từng slide PPT: bảng vẽ bằng ô rời viết lại thành `bang`, ảnh đúng khối, chú thích đúng ảnh.
   - **Chọn bố cục cho từng slide** theo [BO_CUC.md](BO_CUC.md): các ý là so sánh, trình tự, nguyên nhân, nhóm hay ngang hàng thì ghi `bo_cuc` tương ứng. Bản nháp chọn sẵn vài slide, so lại với PPT. Slide từ ba khối mà để trống là chưa xong.
   - **In đậm, màu chữ**: khái niệm xuyên suốt khai vào `tu_mau`; đọc các dòng nhắc về đậm và màu khi dựng, xem BO_CUC.md.
   - **Phân cấp từng slide**: ý chính, ý nhánh, công thức hay kết quả chính, kết luận (KE_HOACH.md, mục Phân cấp). Slide để các khối to bằng nhau, ngang hàng là chưa xong.
   - **Chừa đủ chỗ cho ảnh.** PPT ghép hình từ nét rời, hoặc người soạn xác nhận slide cần thêm ảnh mà PPT không chừa chỗ, thì thêm khối ảnh tên `THIEU_slide09_1.png` (KE_HOACH.md). Có chỗ sẵn thì ảnh gửi sau mới tự vào đúng nơi, và danh sách cho thiết kế mới đủ.
   - Lời lấy ở phần Ghi chú của PPT, trống thì lấy kịch bản. Ghi chú viết kiểu phiên âm ("đen ta v", "v tê") thì phụ đề hiện đúng như vậy: chép lời slide đó sang `loi_thoai`, viết lại kí hiệu cho đúng (Δv, vt), giữ nguyên câu chữ khác.
   - **Đối chiếu SGK**: lấy đúng vài trang của bài bằng `python3 tai_sgk.py <môn lớp> <trang> <đầu vào>` (VE_HINH.md, mục Lấy SGK), không vào được trang thì nhờ người dùng tải hoặc chụp. Mở từng trang ra đọc, so kiến thức, thuật ngữ, kí hiệu, công thức, số liệu; so từng ảnh minh hoạ và chú thích trên slide với hình tương ứng trong sách; học cách sách dẫn dắt và nhấn ý chính. Chỗ lệch thì ghi lại và báo người dùng, không tự sửa nội dung PPT. Không chép nguyên hình, nguyên đoạn.
7. **Dựng.** Đủ ảnh và giọng thì chạy lại lệnh ở bước 5. Còn thiếu thì thêm `NHAP=1` trước lệnh: ảnh thiếu thành ô xám, slide thiếu giọng thì im lặng. Bản nháp vẫn phải sửa hết các chỗ công cụ báo chữ tràn, slide chật, vì sau này không dựng lại nữa. Kết quả có `<mã>_CAN_THIET_KE.docx`: từng ảnh, từng giọng còn thiếu theo đúng số slide của PPT, vị trí trên slide, lời đọc chép nguyên văn. **Mở ra so với PPT** trước khi gửi; sai chỗ nào thì sửa kế hoạch, đừng sửa tay trong danh sách.
8. **Mở từng ảnh trong `xem_truoc/` ra xem**, cả `lop_*.png`. Bộ kiểm không thấy được bố cục xấu. Với mỗi slide, trả lời bảy câu:
   1. Liếc hai giây có thấy ngay ý chính không?
   2. Có khối nào trống hoác, hoặc chữ dồn cục, dính nhau không?
   3. Ảnh có rõ, đúng nội dung, che chữ không?
   4. Chữ có đủ và đúng như PPT không?
   5. Công thức đúng font, đúng chỉ số trên dưới không?
   6. Bố cục có nói đúng quan hệ của các ý không? Chữ đậm, chữ màu có đúng từ khoá và cùng màu với các slide khác không?

   7. Đặt cạnh slide cùng loại trong template (mục tiêu, nội dung bài học, phần, nội dung, tổng kết): đầu mục, khung, biểu tượng, màu, mũi tên có giống không? Có thứ gì template không có không?

   Chỗ nào chưa đạt thì sửa kế hoạch và chạy lại. Không sửa được thì nói rõ slide nào còn xấu, xấu chỗ nào. **Không gửi bài với câu "đã kiểm" khi chưa mở ảnh.**
9. Đọc `_KIEM_CHU.txt` và sửa các chỗ nhắc cho đúng. Đọc `_GIONG.txt`: dòng "đoán", "ước" và "XEM LẠI" cần người nghe lại. Muốn ép một khối hiện đúng cụm từ thì thêm `"moc"`.
10. **Đối chiếu từng nhận xét của người duyệt trước khi giao.** Cuối lệnh dựng có mục "NHẬN XÉT CỦA NGƯỜI DUYỆT". Với từng cái, mở ảnh slide đó ra xem đã đúng yêu cầu chưa rồi điền `cach_xu_ly` trong `nhan_xet.json` ở thư mục đầu vào, ví dụ "đã bỏ nét đứt ở đồ thị 2" hoặc "chuyển thiết kế vẽ lại". Chưa làm thì không điền. `python3 nhan_xet.py <đầu vào>` in lại sổ. Còn `[CHƯA]` thì chưa giao bản chính; bản nháp thì nói rõ cái nào chưa xong, ai làm.
11. Giao `.story`, gói SCORM, danh sách chỗ cần người xem. Bản nháp thì giao kèm `_CAN_THIET_KE.docx` để họ gửi thiết kế. Nhắc họ mở thử `.story` bằng Storyline, và chỉnh tay lúc nào cũng được.

## Đợt 2: thiết kế đã gửi ảnh và giọng

1. Chép ảnh vào `hinh_anh/`, giọng vào `giong/`, `nguon_anh_goc.csv` vào thư mục đầu vào. Tên theo danh sách (`slide5_1.png`) hay chỉ có số slide (`Slide 5.2.jpg`, `5.png`) đều nhận được.
2. Chạy lại đúng lệnh `lam.sh` của đợt 1, đủ ảnh và giọng thì bỏ `NHAP=1`. Lệnh tự chọn: `.story` chưa ai sửa thì dựng lại cả bài cho đẹp; đã sửa tay thì chỉ đưa ảnh, giọng mới vào chính file đó và giữ phần sửa. File `.story` người dùng đang sửa nằm chỗ khác thì dùng lệnh `sua.sh ... --bo-sung` bên dưới.
3. Đọc các dòng ảnh "chưa đưa vào bài": không rõ thuộc chỗ nào thì mở ảnh ra xem rồi đổi tên; slide không có chỗ thì thêm chỗ vào kế hoạch rồi dựng lại, hoặc file đã sửa tay thì nhờ người dùng kéo ảnh vào trong Storyline.
4. Xem lại từng ảnh trong `xem_truoc/` như bước 8, giao `.story`. Nhắc họ: chi tiết nhỏ cứ chỉnh thẳng trong Storyline.

## Sau khi có bản đầu tiên: sửa thẳng trên file .story

Trước mỗi lần sửa: hỏi người dùng đang để bản mới nhất ở đâu nếu chưa rõ, và nhờ họ lưu rồi đóng file trong Storyline. Mở lại đúng bản đó, chỉ đổi chỗ cần đổi. Bản cũ tự lưu ở `_sao_luu/`.

| Việc | Lệnh |
|---|---|
| Có thêm ảnh, giọng, hoặc file giọng, file ảnh thu lại | Chép vào `hinh_anh/`, `giong/` rồi `bash sua.sh <bai.story> <kết quả> --bo-sung <đầu vào>` |
| Sửa chữ, đổi ảnh, dời chỗ, đổi lúc hiện, xoá | Viết danh sách việc theo HUONG_DAN.md rồi `bash sua.sh <bai.story> <kết quả> viec.json <đầu vào>/ppt.pptx` |
| Bài làm bằng Storyline, muốn khớp chữ theo giọng | `bash sua.sh <bai.story> <kết quả> --khop` |

`--bo-sung` thay ô xám bằng ảnh, gắn giọng và phụ đề, dời lúc hiện theo lời đọc, xuất lại SCORM. Khối nào người dùng đã dời chỗ, sửa chữ hoặc đổi lúc hiện thì giữ nguyên và in ra "giữ lúc hiện người dùng đã chỉnh". Giữ file `<mã>_MOC.json` cạnh file `.story`: nhờ nó mới biết chỗ nào đã chỉnh tay. Đọc hết các dòng `XEM LẠI`, xem lại `xem_truoc/` như bước 8, rồi mới giao.

Bài đã chỉnh tay nhiều hiệu ứng trong Storyline thì khuyên người dùng publish SCORM bằng Storyline: gói SCORM của công cụ có thể thiếu hiệu ứng, xem mục "CHƯA CHUYỂN" trong báo cáo.

## Học từ góp ý

Người dùng chê, sửa, hoặc chuyển nhận xét của người duyệt thì sau khi sửa xong, ghi lại thành một việc phải làm cho lần sau:

```bash
python3 bai_hoc.py ghi VL "Công thức chính để khung đậm riêng, không lẫn trong đoạn chữ" "người dùng góp ý ở bài VL10B03"
```

- Tham số đầu là `chung`, môn (`VL`) hoặc môn và lớp (`VL10`). Chỉ ghi điều dùng được cho bài khác, viết thành câu lệnh rõ ràng. Không ghi tên riêng, mật khẩu, nội dung bài.
- Ghi xong báo người dùng một câu: đã ghi gì. Họ bảo bỏ thì `python3 bai_hoc.py bo <số>`.
- Sổ nằm ở `~/.pptx-to-story/bai_hoc.md` trên máy họ, ngoài kho này, không bao giờ đẩy lên GitHub. Lệnh `ra_soat.py` và `lam.sh` tự in ra ở bài sau.
- Trên Windows là `%USERPROFILE%\.pptx-to-story\bai_hoc.md`, vẫn giữ qua các lần dùng.
- Chạy ở nơi không giữ được file (Claude trên web): gửi file sổ cho người dùng, dặn họ để `bai_hoc.md` vào thư mục đầu vào của bài sau.
- Bài học trái với phần Quy tắc bên dưới thì hỏi người dùng, không tự theo.

## Người dùng báo lỗi

| Họ nói | Làm gì |
|---|---|
| Storyline không mở được file | Xin **ảnh chụp thông báo hoặc nguyên văn**, và phiên bản Storyline (Help, About). Chạy lại `lam.sh` xem hai bộ kiểm có báo gì không. Thử mở chính file template: template cũng không mở được thì lỗi ở template hoặc phiên bản. Template mở được thì tìm slide gây lỗi: dựng bản chỉ vài slide để khoanh vùng. Sửa theo điều tìm thấy, không đoán bừa |
| Story View hay Scene View khác Preview | Ảnh nhỏ ở Story View là ảnh lưu sẵn trong file, có thể khác. Nhờ họ mở từng slide ra xem. Trong slide đúng thì chỉ cần lưu lại file. Trong slide cũng sai thì xin ảnh chụp cả hai bên |
| Thiết kế template bị đổi | Lệnh dựng luôn so nền, bố cục mẫu, bảng màu với template và dừng nếu khác. Vẫn thấy khác thì xin ảnh chụp slide đó, hỏi có đúng file template không |
| Chữ, ảnh sai chỗ | Sửa thẳng trên `.story` bằng `sua.sh` (HUONG_DAN.md). Chưa ai chỉnh tay và sai cả bố cục slide thì sửa `ke_hoach.json` rồi dựng lại |

## Quy tắc

- Số slide và nội dung theo PPT, **giữ nguyên chữ, không rút gọn**, chỉ đổi cách bày. Kịch bản lệch PPT thì theo PPT và báo lại. Người duyệt ghi nhận xét (comment) trên PPT bảo sửa chữ thì sửa theo nhận xét và báo lại. Không tự thêm slide; câu trắc nghiệm ngoài PPT chỉ thêm khi người dùng đồng ý, và phải ghi `"ngoai_ppt": true`.
- Đúng font và cỡ chữ đã khai cho môn trong `mon/mon.json`, kể cả font công thức. Không tự thu nhỏ. Chật thì tách khối, rút ảnh, hoặc hỏi.
- Không đổi nền, màu, bố cục của template. Đầu mục, Mục tiêu, Nội dung bài học, Phần của mỗi môn một kiểu, công cụ tự lấy đúng kiểu; đừng tự vẽ thêm gạch, khung, số mà template môn đó không có.
- Không tự thêm dòng nguồn ảnh lên slide, không cắt mất dòng nguồn có sẵn trong ảnh.
- Không tự đoán đáp án đúng khi kịch bản không ghi. Hỏi.
- PPT có bài điền, nối, kéo thả, phân loại, đúng sai thì đổi `kieu` cho đúng dạng (KE_HOACH.md), đừng để thành ảnh hay chữ thường. Dạng nào công cụ chưa có thì báo người dùng, đừng tự chế cấu trúc `.story`.
- Hình vẽ bằng code phải có căn cứ đã mở ra đọc, từng chi tiết khoa học đã đối chiếu, và phải có **người** duyệt trước khi giao. AI không tự ghi là đã duyệt.
- **Nội dung luôn nằm giữa slide**, cân hai bên. Không dồn sang trái để né nhân vật (bóng đèn) ở góc.
- Nhân vật ở góc: che nội dung thì bỏ ở slide đó, không che thì giữ đúng chỗ, đúng cỡ template. Slide luyện tập, bài tập thì giữ: nội dung thu hẹp đều hai bên. Công cụ tự làm việc này và in ra slide nào đã bỏ. Slide bài tập mà báo "PHẢI BỎ NHÂN VẬT" thì bớt chữ rồi dựng lại, không bớt được thì nói với người dùng. Template không có nhân vật thì không thêm.
- Sơ đồ tổng kết có "BÀI <số>" nổi bật phía trên tên bài ở ô giữa. Công cụ tự lấy số từ mã bài. Đây là chỗ duy nhất được thêm chữ ngoài PPT.
- Không nói `.story` "chắc chắn mở được trong Storyline". Tới nay mới mở được một bài Vật lí 10 trong Storyline thật (chữ, ảnh, công thức, giọng). Câu hỏi, kéo thả, lớp, publish và gắn thêm bằng `--bo-sung` sau khi đã lưu lại trong Storyline thì chưa ai thử. Nhắc người dùng mở thử và publish bằng Storyline trước khi nộp.
- Không đưa template, ảnh, giọng, bài giảng, hình SGK, sổ bài học của người dùng lên kho công khai này.
