# Kiểm phát âm tiếng Anh trong file giọng

Máy nghe mọi từ tiếng Anh trong giọng đọc của bài và chỉ ra chỗ đáng nghi để nghe trước. **Công cụ chỉ hỗ trợ:** thiết kế vẫn tự nghe các từ tiếng Anh và chỉnh giọng thủ công. Cách sửa từ đọc sai nằm ở LOI_DOC.md, mục Dặn thiết kế.

```bash
python3 phat_am.py <thư mục đầu vào> <mã bài>
```

Cần `ppt.pptx` và thư mục `giong/`. `lam.sh` và `sua.sh --bo-sung` tự chạy bước này khi bài có giọng. Bài không có từ tiếng Anh thì không tải gì, không báo gì.

## Kết quả

- Dòng tóm tắt: bao nhiêu lượt từ, máy cho qua bao nhiêu, còn mấy chỗ cần nghe.
- `<mã>_PHAT_AM.html`: mỗi từ đáng nghi có số slide, giây, máy nghe ra âm gì, nút nghe đúng đoạn đó, link nghe mẫu UK ở Cambridge, và đoạn lời cần đưa lại vào công cụ tạo giọng.
- Cuối trang có các từ máy cho qua, mỗi từ một nút nghe, để nghe nốt mà không phải tua.
- Giọng của cả bài nghiêng về Anh-Anh hay Anh-Mỹ, chỉ để biết. Từ đọc kiểu Mỹ mà đúng âm thì không bị báo. Đừng khuyên đổi giọng khi nhóm đã chốt giọng.

## Việc của AI

1. Chạy lệnh, báo người dùng dòng tóm tắt và các từ cần nghe, gửi kèm file HTML.
2. "Gần như chắc đọc sai": đề nghị tạo lại luôn. "Có thể đọc sai": người dùng bấm nghe rồi quyết. **Đừng tự kết luận thay họ.**
3. Từ thu lại thì thay file trong `giong/`, chạy lại lệnh.
4. "Chữ lạ không có trong từ điển": thường là lỗi gõ trong lời, soát lại lời.
5. Từ nào từ điển ghi khác Cambridge UK thì sửa trong `mon/phat_am.json` (cột đầu là Anh-Anh, sau là Anh-Mỹ và các cách đọc khác cũng chấp nhận).

## Giới hạn, phải nói thật với người dùng

Đo trên bài ghép thử: giọng máy đọc từ khoa học, đặt giữa câu tiếng Việt. Ngưỡng được chọn trên chính bộ thử này nên thực tế có thể kém hơn.

| Trường hợp | Máy báo |
|---|---|
| Đọc hẳn theo kiểu tiếng Việt ("ô xi gien") | 34/34 lượt |
| Chỉ sai một hai âm (oxygen đọc "g" cứng, laser đọc "la-zơ") | 20/32 lượt |
| Đọc đúng mà bị báo nhầm, giọng rõ (Kokoro) | 5/136 lượt, khoảng 4% |
| Đọc đúng mà bị báo nhầm, giọng kém rõ (Piper) | 38/170 lượt, khoảng 22% |
| Cả bài giọng Anh hay giọng Mỹ | đúng cả 11 giọng thử (6 Anh, 5 Mỹ) |

Thử thêm một đoạn Hoá ngắn bằng giọng AI mà một nhóm đang dùng thật (28/12/2026, ngưỡng giữ nguyên):

- 27 lượt từ viết đúng tiếng Anh, có câu mồi: máy cho qua 22, đưa ra 5 từ để nghe lại. Chưa có người nghe để biết 5 từ này sai thật hay báo nhầm.
- 12 lượt từ cố ý viết kiểu Việt ("ô xi gien"): máy báo 11, lọt "clo rin".
- Kết luận cả đoạn là giọng Anh-Mỹ. Câu mồi và nhãn `[British accent]` đều không đổi được.

- **"Đạt" không có nghĩa là chuẩn từng âm.** Từ quan trọng, từ xuất hiện ở tiêu đề vẫn nên có người nghe.
- Giọng Mỹ chỉ kết luận cho cả bài, cần ít nhất 8 lượt từ đạt. Một từ lẻ đọc kiểu Mỹ trong bài giọng Anh thì máy không báo.
- Trọng âm sai không được kiểm riêng.

## Máy tải gì

Lần đầu gặp bài có tiếng Anh: mô hình nghe âm 33 MB (GitHub) và mô hình nghe kĩ 318 MB (huggingface.co). Mạng chặn huggingface.co thì lệnh vẫn chạy, nhưng chỉ bắt được khoảng 1/8 số từ sai một hai âm; báo người dùng đổi mạng rồi chạy lại. Gặp từ chưa có trong `mon/phat_am.json`: thêm giọng mẫu 132 MB để tự tạo mẫu cho từ đó, giữ lại cho bài sau. Tất cả nằm trong `~/.cache/pptx-to-story/phat-am`, chạy trên máy, không gửi giọng đi đâu. Thử trên máy: `python3 phat_am.py thu`.
