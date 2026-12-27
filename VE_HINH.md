# Vẽ hình minh hoạ bằng code

Dùng cho Vật lí, Hoá học, Sinh học, Địa lí, khi hình cần là **sơ đồ, đồ thị, mô hình, cấu tạo**. Bạn viết một file JSON tả nội dung khoa học, máy tính vị trí từng nét rồi vẽ. **Không dùng AI tạo ảnh**, vì hình AI hay sai chi tiết nhỏ mà khó thấy.

Đây là việc của **thiết kế** (THIET_KE.md). Học liệu chỉ vẽ khi chính họ yêu cầu. Có ảnh trong `hinh_anh/` rồi thì ảnh đó được dùng trước.

## Hình nào được vẽ

`python3 hinh_can.py <đầu vào>` xếp từng ảnh còn thiếu vào một loại:

| Loại | Làm gì |
|---|---|
| VẼ ĐƯỢC BẰNG CODE | Vẽ theo file này |
| CẦN HÌNH THỰC TẾ | Chờ thiết kế. Không vẽ thay |
| CHƯA RÕ | Hỏi người dùng. Họ đồng ý cho vẽ thì ghi `"cho_phep": "ai đồng ý, vì sao"` vào file mô tả |

Luôn chờ ảnh thật hoặc file gốc: chân dung, hiện vật, cảnh, ảnh kính hiển vi, bản đồ có lãnh thổ, biển báo và kí hiệu cảnh báo theo tiêu chuẩn.

## Các bước

1. Có hình SGK tham khảo thì để ảnh chụp vào `hinh_sgk/`, tên có số slide: `slide9_1.jpg`. **Đọc hiểu rồi thiết kế lại, không can lại, không chép bố cục.** Ảnh SGK không bao giờ được đưa lên slide.
2. Viết `hinh_ve/<tên ảnh không đuôi>.json`. Tên ảnh lấy đúng trong danh sách, ví dụ `slide9_1` là ảnh thứ nhất của slide 9 thì file là `hinh_ve/slide9_1.json`. Ghi `kiem`: từng chi tiết khoa học trong hình và nơi đã đọc.
3. `python3 ve_hinh.py ve <đầu vào>`. Báo LỖI thì sửa file mô tả. Lệnh `lam.sh` cũng tự chạy bước này.
4. **Mở từng ảnh trong `hinh_ve/ra/` ra xem**, so với căn cứ. Máy chỉ kiểm được số liệu, vị trí, chữ đè chữ, nét cắt chữ. Máy không biết hình có đúng kiến thức hay không.
5. Đưa `hinh_ve/_DUYET.html` cho người dùng: hình vẽ nằm cạnh ảnh SGK, dưới là danh sách chi tiết đã đối chiếu. Hỏi đúng kiến thức chưa và **nét vẽ đã vừa ý chưa**, sửa tới khi họ đồng ý. Họ đồng ý thì `python3 ve_hinh.py duyet <đầu vào> <tên hình> "<tên người duyệt>"`. **AI không tự duyệt.** Sửa hình sau khi duyệt thì phải duyệt lại.

Trên slide không ghi nguồn cho hình tự vẽ. File Excel tự ghi "Tự thiết kế" và căn cứ.

## Lấy SGK

Kho này không kèm SGK. Làm bài nào thì chỉ lấy đúng các trang của bài đó, đừng tải cả quyển:

```bash
python3 tai_sgk.py VL10 1-6 <thư mục đầu vào>      # xem mục lục, tìm trang của bài
python3 tai_sgk.py VL10 39-44 <thư mục đầu vào>    # lấy các trang của bài vào hinh_sgk/
```

Có sẵn: Lí, Hoá, Sinh, Địa 10 đến 12 (`VL10`, `HH11`, `SH12`, `DL10`...), `KHTN6` đến `KHTN9`, `LSDL6` đến `LSDL9`, bộ Kết nối tri thức. Sách khác thì đưa link sách trên trang đó thay cho mã. Hỏi người dùng nếu không chắc họ dạy bộ sách nào.

Máy không vào được trang, hoặc lệnh báo DỪNG: nhờ người dùng mở https://taphuan.nxbgd.vn/tap-huan, chọn sách, bấm nút mũi tên xuống để tải, hoặc chụp đúng vài trang của bài, rồi để vào `hinh_sgk/`. Trang ghi sách miễn phí cho dạy và học, không dùng cho kinh doanh.

Dùng SGK để làm bốn việc:

1. Nắm đúng kiến thức, thuật ngữ, kí hiệu trước khi vẽ hoặc sửa.
2. Học cách sách chọn ý chính, thứ tự dẫn dắt, chỗ nào dùng hình thay chữ.
3. So từng hình trên slide, cả hình thiết kế gửi, với hình trong sách: thiếu bộ phận nào, sai chiều, sai nhãn, sai số liệu.
4. So chú thích ảnh: nói đúng điều hình cho thấy, dùng đúng tên gọi.

Ghi trang đã đọc vào `can_cu`.

## Quy tắc cho mọi hình

- Chữ trong hình đứng thẳng, màu đen, không nhỏ hơn cỡ chú thích của môn. Hình bị thu nhỏ khi lên slide thì công cụ báo: giảm `rong`, `cao` rồi vẽ lại, không kéo nhỏ hình.
- Vật lí, Toán: kí hiệu đại lượng và số in bằng font công thức của môn.
- Thuật ngữ và kí hiệu đúng như SGK. Màu, bố cục thì tự thiết kế.
- Không viết "Hình 9.1", "SGK", không đánh (a), (b), (c) trong hình. Cần phân biệt thì ghi thẳng tên từng phần.
- Kí hiệu, màu, loại nét nào mang nghĩa thì phải có chữ giải thích trong hình hoặc trong chú thích.
- Một loại mũi tên cho một nghĩa. Đầu mũi tên và đường chỉ chạm đúng bộ phận.
- Trục đồ thị có tên và đơn vị. Số liệu ghi đúng số gốc, không làm tròn.
- Mỗi hình trên slide có một dòng `chu_thich`.
- Một hình nói một ý. Hai ý thì vẽ hai hình.

## File mô tả

Trường dùng cho mọi kiểu:

| Trường | Ý nghĩa |
|---|---|
| `kieu` | Bắt buộc. Một trong các kiểu dưới đây |
| `can_cu` | Bắt buộc. Kiến thức lấy từ đâu: `"SGK Vật lí 10 KNTT, trang 41"`. Phải mở nguồn ra đọc, không ghi theo trí nhớ |
| `kiem` | Bắt buộc trước khi duyệt. `[{"y": "Đồ thị nhanh dần đều cắt trục tung ở v_0_", "nguon": "SGK Vật lí 10 KNTT, trang 41"}]`: mỗi chi tiết khoa học một dòng, kèm nơi đã mở ra đọc |
| `sgk` | Tên ảnh trong `hinh_sgk/` để đặt cạnh khi duyệt |
| `phai_co` | Danh sách chữ bắt buộc có trong hình, thiếu thì báo lỗi |
| `cho_phep` | Ai đồng ý cho vẽ, khi ảnh thuộc loại phải hỏi |
| `them` | Vẽ thêm lên trên, cách viết như `vat` của `tu_do` |

Chữ trong hình: `H_2_O`, `10^3^`, `vec{F}`, `**đậm**`. Không dùng `$...$`. Gõ sai tên trường thì công cụ báo.

Ví dụ chạy được của mọi kiểu nằm ở `vi_du/hinh_ve/`. **Chép ví dụ gần nhất rồi sửa**, nhanh và ít sai hơn viết từ đầu. Chạy thử: `MON=VL10 python3 ve_hinh.py ve <bản sao thư mục vi_du/hinh_ve/VL10>`.

| `kieu` | Vẽ gì | Trường chính | Máy tự kiểm | Ví dụ |
|---|---|---|---|---|
| `do_thi` | Đồ thị hàm số, v – t, d – t | `truc_x`, `truc_y`, `duong`, `to`, `dai`, `tam_giac`, `moc`, `vach_x`, `vach_y`, `an_so`, `rong`, `cao` | Điểm nằm đúng đường, vạch chia, đơn vị | `VL10/vt1` đến `vt3` |
| `mach_dien` | Mạch điện | `diem`, `linh_kien`, `day`, `chieu` | Mạch hở, đoản mạch, ampe kế nối tiếp, vôn kế song song | `VL10/mach` |
| `thau_kinh` | Đường truyền tia sáng, ảnh của vật | `loai`, `f`, `d`, `h` | Vị trí và chiều cao ảnh tính từ công thức | `VL10/tk`, `tk2`, `tk3` |
| `phan_tu` | Mô hình phân tử, liên kết hydrogen | `phan_tu` hoặc `nguyen_tu` và `lien_ket`, `hydro`, `cong_thuc` | Hoá trị, cặp electron riêng, công thức, điều kiện liên kết hydrogen | `HH10/nh3`, `h2o`, `pentan` |
| `lewis` | Electron hoá trị, sự nhường nhận | `day`, `chuyen_e` | Số electron của từng nguyên tố và ion | `HH10/nacl` |
| `nguyen_tu` | Lớp electron | `nguyen_to`, `dien_tich` | Số electron từng lớp | `HH10/s16` |
| `bieu_do` | Cột, đường, tròn | `nhom`, `cot`, `duong`, `so_lieu`, `dang`, `ten_trai`, `ten_phai` | Đơn vị, tổng 100% của biểu đồ tròn | `DL10/khihau`, `kk` |
| `lop` | Tầng khí quyển, lớp Trái Đất | `lop`, `dang` (`ngang`, `vong`), `ti_le` | Ghi rõ khi hình không theo tỉ lệ | `DL10/kq`, `td` |
| `so_do` | Chuỗi, vòng tuần hoàn, cây phân nhánh | `dang` (`chuoi`, `vong`, `nhanh`), `muc`, `tam`, `goc`, `con` | Chữ vừa ô, mũi tên đủ | `SH10/chuki`, `DL10/sodo` |
| `tu_do` | Ghép từ bộ phận có sẵn | `vat` | Chữ đè, nét cắt chữ, lực cân bằng | `HH10/tn`, `SH10/tebao`, `VL10/nghieng` |

### Đồ thị

```json
{"kieu": "do_thi", "can_cu": "SGK ..., trang ...", "rong": 210, "cao": 180, "an_so": true,
 "truc_x": {"ten": "t", "tu": 0, "den": 10}, "truc_y": {"ten": "v", "tu": 0, "den": 10},
 "duong": [{"ham": "2+0.6*x"}], "vach_y": [[2, "v_0_"]],
 "tam_giac": [{"tu": 3, "den": 8, "nhan_x": "Δt", "nhan_y": "Δv"}]}
```

- `duong`: mỗi đường có `ham` (biểu thức theo `x`) hoặc `diem` (danh sách điểm nối thẳng), thêm được `tu`, `den`, `ten`, `dut`.
- `truc_x.buoc` là khoảng cách hai vạch. `an_so: true` bỏ số và lưới, chỉ còn các vạch ghi ở `vach_x`, `vach_y`.
- `to`: tô phần dưới đường từ `tu` đến `den`. `dai`: chia phần đó thành `so` dải, `noi` là số thứ tự dải tô nổi, `hcn: true` vẽ thêm hình chữ nhật tương ứng.

### Tự ghép (`tu_do`)

`vat` là danh sách, vật sau nằm trên vật trước. Toạ độ tính bằng px, trục y hướng xuống. Vật có `ten` thì vật khác gọi được mốc của nó: `"k.mat"`, hoặc dịch thêm `["k.mat", 10, -5]`.

- Hình cơ bản (`loai`): `duong`, `luc`, `lo_xo`, `nhan` (chữ), `khung` (chữ có nền), `chi` (đường chỉ từ chữ tới bộ phận), `tron`, `hop`, `cung`, `path`, `moc`.
- Dụng cụ: `coc`, `ong_nghiem`, `binh_tam_giac`, `den_con`, `kieng`, `gia_do`, `nhiet_ke`.
- Vật lí: `vat`, `qua_cau`, `nghieng`, `nam_cham`.
- Sinh: `mang` (mỗi phospholipid đúng hai đuôi), `protein_kenh`, `te_bao`, `nhan_tb`, `ti_the`, `luc_lap`, `khong_bao`, `golgi`, `nst`.
- Địa: `trai_dat` (hình tròn đơn giản, có mốc vĩ tuyến `vi0`, `vi30B`, `vi30N`, `vi60B`, `vi60N`), `dam_may`, `mua`, `mat_troi`, `cay`.

`luc` có `can_bang: true` thì máy kiểm tổng các lực bằng 0. Gõ sai tên mốc thì công cụ liệt kê các mốc đang có.

## Giới hạn

- Hình phức tạp như giải phẫu cơ thể, máy móc nhiều chi tiết thì nhờ thiết kế.
- Chữ và số trong hình được đặt lên slide thành chữ thật của Storyline, đúng font của môn (công thức là Cambria Math), sửa được. Ảnh PNG chỉ còn nét. Máy dựng không có Cambria nên ảnh xem trước hiện Caladea, một font cùng bề rộng và rất giống.
- File PNG giao đi (`thiet_ke.py giao`) có đủ chữ như ảnh thường, và cất thêm phần chữ ở trong. Đưa vào bài lúc dựng hay gắn sau bằng `--bo-sung` thì chữ vẫn thành chữ thật. Ảnh bị nén hoặc lưu lại bằng phần mềm khác thì mất phần cất thêm, dùng như ảnh thường.
- Vẽ đúng cỡ chỗ trống. Chỗ trên slide nhỏ hơn hình thì chữ bị thu nhỏ theo, công cụ sẽ báo.
