# Bên trong file .story

Đọc khi script báo lỗi lạ, Storyline không mở được file, hoặc cần thứ script chưa hỗ trợ. Rút ra từ file thật của Storyline 360 bản 3.130, không phải tài liệu của Articulate; bản mới có thể khác. Tài liệu và file thật nói khác nhau thì tin file thật.

Mục lục: 1. Sửa tay. 2. Gói. 3. Slide. 4. Ảnh và audio. 5. Vật. 6. Chữ. 7. Thời gian. 8. Trigger. 9. Khi mở bị lỗi.

## 1. Sửa tay

```
python SKILL/scripts/story_io.py giai-nen bai.story viec
   ... sửa XML trong viec/ bằng lxml ...
python SKILL/scripts/story_io.py dong-goi viec bai_moi.story
python SKILL/scripts/kiem_tra_story.py bai_moi.story --goc bai.story
```

Hoặc dùng thư viện trong Python, tự lo mã hoá, sao lưu, danh sách slide:

```python
import sys; sys.path.insert(0, r"SKILL/scripts")
from story_io import Goi, ds_slide, tim_slide
from story_vat import ds_vat, chu_cua, dat_moc
with Goi("bai.story") as g:
    s = tim_slide(ds_slide(g), 5)
    goc = g.sua(s.part)              # cây lxml, đánh dấu là đã sửa
    for e in ds_vat(goc): print(e.tag, chu_cua(e))
    g.luu("bai_moi.story")
```

Chưa biết XML của một thứ: nhờ người dùng tạo đúng thứ đó trong Storyline, lưu thành file nhỏ, rồi chép theo mẫu thật. Không đoán thuộc tính. Không dùng ElementTree: nó đổi tiền tố namespace.

## 2. Gói

- `story/story.xml`: scene, danh sách slide, mục lục, bản ghi media. `story/slides/slide*.xml` đánh số **hệ 16** (`slide9`, `slidea`, … `slide10`). `story/theme/`: chủ đề, layout. `story/playerProps.xml`: khung phát, tên bài ở `title_text`. `docProps/summary.xml`: tên và ảnh nhỏ từng slide.
- Mỗi slide đăng ký ở: file slide và `.rels`, `story/_rels/story.xml.rels`, `story.xml` (`sldIdLst` và mục lục), `[Content_Types].xml`, `summary.xml`.
- Mã quan hệ của slide và tên file media suy từ GUID: 8 byte đầu (little-endian) đổi sang hệ 62, 11 kí tự. Hàm `ma_ngan`.
- XML có BOM UTF-8. `slidecount` trong `summary.xml` bằng 2 lần số slide, đó là bình thường.

## 3. Slide

- `<sld name="...">` là tên slide. `tmProps min` là độ dài slide (ms). Kích thước thật nằm ở `sldSz` của các vật, không phải `<sz>`.
- Nền theo layout, khớp bằng `layoutG` với `internalG` của layout.
- GUID `g` của slide và của vật phải duy nhất. GUID của các thẻ con (stop, tmCtx...) lặp lại là bình thường.
- Nhân bản slide phải đổi GUID kèm mọi chỗ trỏ tới nó, nếu không trigger ở slide mới điều khiển vật ở slide cũ. `nhan_ban` đã lo.

## 4. Ảnh và audio

- Bản ghi media có ở cả `story.xml` và `theme.xml`, giống nhau từng byte, kèm MD5 của tệp.
- **Slide nào dùng tệp nào thì `.rels` của slide đó phải nối tới tệp đó.** Bản ghi không ai nối tới làm Storyline báo "Some assets are causing a problem".
- Vật trỏ tới media bằng `assetG`; phụ đề của audio bằng `ccG` và `ClosedCaptionsAssetGuid`. `wordTimings` trong bản ghi audio là mốc từng từ (ms).
- Lời giảng: `<sound>` trong `shapeLst`, `sndProps advMode="auto"`, không gắn trigger playMedia. Gắn trigger thì kéo thanh tua lời không chạy theo.
- Bản ghi chứa đường dẫn máy người làm (`source`, `origFile`). Đừng chép ra ngoài.

## 5. Vật

- `shapeLst` phẳng: vật trong nhóm nằm cùng danh sách, có `parentG`, toạ độ tuyệt đối. `loc` là khung (px).
- Tên trên Timeline: `typeName` nếu người dùng đặt, không thì `name` + `id`.
- Vật nào cũng cần `dialData` đủ `values` và `rotationPoint`; thiếu là Storyline báo hỏng.
- Nút (`btn`): chữ và màu nằm trong `stateLst/state[name="Normal"]`.
- Ảnh cắt: `crop/rect`; thay ảnh thì bỏ `crop`.

## 6. Chữ

- `<text>` chứa một `<Document>` đã mã hoá: `Block` là một đoạn, `Span Text` là một mảnh cùng định dạng. Mọi Block trừ cái cuối kết thúc bằng `\n`; xuống dòng mềm là `\r`.
- `FontSize` trong XML = pt × 540 / chiều cao slide (slide 608: × 0,888158). Khi hiện, 1 pt = 1,3333 px.
- `LineSpacing="20"` là 1.0, `30` là 1.5. Chỉ số trên, dưới: `Elevation="Superscript"` / `"Subscript"`, cỡ ghi như chữ thường, hiện ra bằng 0,6.
- Sửa chữ phải sửa cả `<plain>`; khung hiện từng đoạn phải sửa cả `parLst`. Dùng `dat_chu`.

## 7. Thời gian

- `tmCtx start dur untilEnd`. `untilEnd="false"` mà `start + dur` đúng bằng độ dài cũ thì khi slide dài thêm, vật biến mất sớm.
- Khung hiện từng đoạn: `animEffect` có `lvl="txt1"`, mốc thật ở `parLst/p/paraTmCtx`; mốc của khung cha không còn nghĩa.

## 8. Trigger

- `trigLst/trig/data event="OnClick" action="jumpToSlide"`. `actSubType="next"` / `"prev"` là slide kế tiếp, slide trước (trong cùng scene); `"spec"` kèm `slide jumpG` là slide cụ thể.
- Thêm trigger mới thì chép từ một trigger thật.

## 9. Khi mở bị lỗi

| Hiện tượng | Nguyên nhân thường gặp | Cách sửa |
|---|---|---|
| "Some assets are causing a problem" | Media không có quan hệ `.rels`, hoặc MD5 sai | `kiem_tra_story.py`, mục Ảnh và audio |
| "invalid or corrupt" | `dialData` thiếu, thẻ lạ, `.rels` mất namespace | `kiem_tra_story.py`. Chưa ra thì bỏ nửa số slide đã sửa, mở lại, chia đôi dần |
| Ảnh, audio trống | Tệp thiếu trong gói hoặc `assetG` sai | Như trên |
| Nút ở slide mới điều khiển vật slide cũ | Nhân bản không đổi tham chiếu | Dùng `nhan_ban` |
| Chữ to gấp rưỡi | Nhân nhầm hệ số cỡ chữ | Mục 6 |
| Script báo LỖI ngay trên file gốc của Storyline | Bản Storyline mới đổi định dạng | Tin file thật. Báo người dùng, đừng sửa template cho vừa script |
