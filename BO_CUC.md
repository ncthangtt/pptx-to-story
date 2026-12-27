# Chọn bố cục cho slide

Mỗi slide `noi_dung` có từ ba ý trở lên nên ghi `"bo_cuc"` trong `ke_hoach.json`. Bạn chọn mẫu theo **các ý quan hệ với nhau thế nào**, công cụ lo chỗ đặt, cỡ khung, khoảng cách, mũi tên. Chữ giữ nguyên như PPT, mỗi khối vẫn hiện theo lời đọc và vẫn sửa tay được trong Storyline.

Bản nháp đã chọn sẵn ở những slide máy đoán được, ghi trong `can_xem_lai`. Vẫn phải mở PPT ra so: máy chỉ nhìn vị trí các ô, không hiểu nội dung.

## Bảng chọn

Tự hỏi theo thứ tự từ trên xuống, dừng ở dòng đầu tiên đúng.

| Nội dung là | `bo_cuc` | Phần thân cần |
|---|---|---|
| Đề bài và lời giải | `vi_du` | Khối đầu là đề, các khối sau là từng bước giải. Đáp số ghi `ket` |
| Một công thức phải nhớ, kèm giải thích đại lượng | `cong_thuc` | Khối đầu có `trong_tam`, sau đó 1 đến 4 khối chú giải |
| So sánh theo nhiều tiêu chí | `ma_tran` | Mỗi khối là một ô: `nhan` là đối tượng (cột), `tieu_chi` là hàng |
| So sánh 2 đến 4 đối tượng, mỗi bên một đoạn | `so_sanh` | Mỗi khối có `nhan` là tên đối tượng |
| Một ý chia thành các loại | `phan_loai` | Khối đầu `"bac": "chinh"`, 2 đến 4 khối có `nhan` |
| Trước và nay, nguyên nhân và kết quả | `truoc_sau` | Mỗi khối có `nhom`, cả slide đúng hai tên nhóm |
| Hai mặt cùng dẫn tới một kết luận | `hoi_tu` | Như trên, khối cuối ghi `ket`, sẽ nằm ở giữa |
| Các bước phải làm lần lượt | `buoc` | 2 đến 6 khối. Muốn đánh số khác 1, 2, 3 thì ghi `so` |
| Các giai đoạn lặp lại | `chu_trinh` | 3 đến 6 khối. Thêm `tam` của slide nếu có tên chu trình |
| Mốc năm, giai đoạn | `dong_thoi_gian` | 3 đến 6 khối, `nhan` là mốc |
| Nhiều thẻ thuộc nhiều nhóm | `nhom` | 3 đến 8 khối, mỗi khối có `nhom` |
| Một ảnh, đồ thị, sơ đồ cần nhìn kĩ | `anh_chinh` | 1 đến 3 khối chỉ có ảnh, các khối chữ riêng. Ảnh bẹt tự nằm trên, chữ ở dưới |
| Nhiều ảnh, biểu tượng ngang hàng | `luoi_anh` | 2 đến 10 khối ảnh, có `chu_thich` |
| Các ý thật sự ngang hàng | `the_y` | 2 đến 6 khối. Có số thì ghi `so`. Đây là lựa chọn cuối, đừng dùng cho mọi slide |

Mẫu nào cũng đặt thêm được, luôn chiếm cả hàng:

- Ở đầu: câu dẫn (`"bac": "dan"`), ý bao trùm (`"bac": "chinh"`).
- Ở cuối: kết luận (`"ket": true`).

Slide không cần mẫu: một hai khối, một bảng số liệu (`bang`), sơ đồ tổng kết (`tam`), biến đổi công thức (`suy_ra`). Trang mở phần có vài mục con thì dùng `"kieu": "phan"` với `phu` và `y`, ví dụ `"y": [["1", "Khí hậu"], ["2", "Sông ngòi"]]`.

```json
{"kieu": "noi_dung", "tieu_de": "Hai loại rễ", "bo_cuc": "ma_tran", "khoi": [
  {"tieu_chi": "Hình dạng", "nhan": "Rễ cọc", "chu": "Một rễ chính, nhiều rễ con."},
  {"tieu_chi": "Hình dạng", "nhan": "Rễ chùm", "chu": "Các rễ gần bằng nhau."},
  {"tieu_chi": "Ví dụ", "nhan": "Rễ cọc", "chu": "Cây cải, cây nhãn."},
  {"tieu_chi": "Ví dụ", "nhan": "Rễ chùm", "chu": "Cây lúa, cây hành."},
  {"ket": true, "chu": "Cả hai loại rễ đều hút **nước** và **chất khoáng**."}]},
{"kieu": "noi_dung", "tieu_de": "Vì sao có lũ quét", "bo_cuc": "truoc_sau", "khoi": [
  {"nhom": "Nguyên nhân", "chu": "Rừng đầu nguồn bị chặt phá."},
  {"nhom": "Nguyên nhân", "chu": "Mưa lớn kéo dài nhiều ngày."},
  {"nhom": "Kết quả", "chu": "Lũ quét và sạt lở đất xảy ra thường xuyên hơn."}]}
```

Tên nhóm, tên đối tượng, tiêu chí phải lấy từ chữ có trên PPT. PPT không ghi thì chọn mẫu khác, không tự đặt tên. Muốn xem đủ các mẫu với template của mình: `python3 vi_du/tao_bo_cuc.py <thư mục mới> <môn>` rồi làm theo dòng đầu file đó.

Kiểu đầu thẻ của cả bài: `"kieu_the": "dai"` (dải màu chữ trắng, mặc định) hoặc `"nhe"` (chữ màu trên nền thẻ, thoáng hơn).

## Nguyên tắc

1. **Mỗi slide một điểm nhìn đầu tiên.** Liếc hai giây phải biết ý chính ở đâu. Hai ba chỗ cùng to, cùng đậm là không có chỗ nào.
2. **Hình dạng nói lên quan hệ.** Mũi tên chỉ dùng khi có thứ tự hoặc nhân quả. Thẻ to bằng nhau chỉ dùng khi các ý thật sự ngang hàng. So sánh thì đặt cạnh nhau, cùng tiêu chí nằm cùng hàng.
3. **Ít khung.** Các ý ngắn cùng một chuyện nằm chung một khung, ngăn bằng vạch mảnh. Không lồng quá hai lớp khung.
4. **Ảnh phải to đủ nhìn và nằm sát chữ nói về nó.** Ảnh nhỏ tới mức không đọc được chi tiết thì bỏ hoặc phóng to. Ảnh chỉ để trang trí làm người học phân tâm.
5. **Khoảng cách có nghĩa.** Thứ liên quan thì gần nhau, khác ý thì xa hơn. Chữ cách mép khung khoảng 10 px trở lên.
6. **Thẳng hàng, lặp lại.** Các thẻ cùng loại cùng cỡ, cùng góc bo, cùng cách canh. Chữ dài canh trái, chữ một hai dòng mới canh giữa.
7. **Đổi mẫu theo nội dung, không đổi cho lạ.** Ba slide liền cùng một mẫu mà nội dung khác loại thì xem lại; các slide cùng loại thì nên cùng mẫu.
8. **Hiện từng ý theo lời đọc.** Slide nhiều chữ vẫn dễ theo nếu lời nói tới đâu ý hiện tới đó.

Các nguyên tắc 1, 4, 8 dựa trên nghiên cứu về học đa phương tiện (Mayer: bỏ thứ thừa, đặt chữ gần hình, hình khớp lời nói, chia nhỏ). Phần còn lại là kinh nghiệm thiết kế, có lí do thì làm khác được.

## In đậm và màu chữ

| Nên | Không nên |
|---|---|
| Đậm từ khoá, mỗi đoạn một hai cụm | Đậm cả câu, cả đoạn. Cả câu quan trọng thì ghi `ket` hoặc `"bac": "chinh"` |
| Giữ chữ đậm, chữ màu của PPT khi nó có nghĩa | Chép cả màu đánh dấu chỗ sửa bài |
| Cùng một khái niệm thì cùng màu ở mọi slide | Slide này tô, slide kia để đen |
| Màu cho cặp dễ lẫn: nhanh và chậm, axit và bazơ | Quá ba màu, hoặc màu cho vui |
| Công thức cùng vai trò thì cùng độ đậm: kết quả đậm, bước trung gian thường | Công thức này đậm, công thức kia không, chẳng vì sao |

Khái niệm xuyên suốt thì khai một lần ở đầu kế hoạch, công cụ tự tô đậm và tô màu ở mọi chỗ trong thân bài:

```json
"tu_mau": {"nhanh dần đều": "xanh", "chậm dần đều": "cam"}
```

Màu: `cam`, `do`, `luc`, `xanh`, `tim`, đều đủ tương phản trên nền trắng. Chữ trắng trên dải màu và chú thích ảnh giữ nguyên màu. Nhấn một lần ở một slide thì dùng `~cụm từ~`.

Lúc dựng, công cụ nhắc `(xem lại)` khi thấy: đậm gần cả câu, chữ đậm quá nhiều, một cụm tô màu ở slide này mà để thường ở slide khác, chữ đậm hoặc chữ màu của PPT bị mất. Nhắc thôi, không tự sửa, vì chỉ người hoặc AI đọc nội dung mới biết màu đó có nghĩa không.

## Khi chưa đẹp

| Thấy | Làm |
|---|---|
| `CHẬT` | Thử mẫu khác trước. Bớt ảnh. Vẫn chật thì chuyển một phần thành bảng nổi (`lop`). Không cắt chữ của PPT |
| Ảnh bé | Tách ảnh thành khối riêng rồi dùng `anh_chinh` |
| Một thẻ dài, các thẻ khác trống | Các ý không ngang hàng: dùng `anh_chinh`, `vi_du`, hoặc đưa ý dài lên `"bac": "chinh"` |
| Thẻ hẹp, chữ xuống dòng liên tục | Bớt số cột: `nhom` chia hai hàng, hoặc ghi `so` để công cụ được xếp dọc |
| Nhìn đều đều | Chưa chọn ý chính. Quay lại nguyên tắc 1 |
