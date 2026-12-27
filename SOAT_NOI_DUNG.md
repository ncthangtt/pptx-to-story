# Soát nội dung trước khi thu giọng

Thu giọng rồi mới thấy PPT sai là phải thu lại. Bước này tìm chỗ lệch giữa chữ, hình, lời giảng và SGK, gom thành một danh sách ngắn cho **người soạn chốt**. Học liệu và thiết kế đều chạy được, chỉ cần PPT. **AI không tự sửa nội dung.**

1. `python3 soat_noi_dung.py xem <đầu vào>`. Lệnh in chữ và lời của từng slide, chỗ máy nghi, trích hình và ảnh chụp slide vào `soat/`.
2. Đọc hết từng slide, **mở từng hình** ra đọc số, nhãn, đơn vị. Chỗ máy nghi chỉ là gợi ý: có cái không sao, và máy không đọc được chữ trong hình. Soát sáu việc:
   - Số liệu giữa chữ, hình và lời có khớp nhau không. Hay gặp nhất: ví dụ đã đổi số mà hình vẫn là hình cũ trong sách.
   - "Công thức 1", "hình 2" trong lời có trỏ đúng thứ người nghe nhìn thấy không. Phép biến đổi trong lời có đi đúng như trên slide không.
   - Lời thiếu ý có trên slide, hoặc nói ý slide không có.
   - Câu hỏi đã ghi đáp án đúng chưa. Không tự chọn.
   - Lỗi gõ trong lời, vì máy đọc sẽ đọc sai theo.
   - Kiến thức, thuật ngữ, công thức so với đúng trang SGK của bài (VE_HINH.md, mục Lấy SGK).
3. Viết `soat/ket_qua.json`, chỉ ghi chỗ lệch thật, ngắn gọn.
4. `python3 soat_noi_dung.py ghi <đầu vào> <mã>`. Lệnh kiểm câu trích có đúng nguyên văn không rồi ghi `<mã>_CAN_CHOT.docx`, có cột trống để người soạn trả lời.
5. Người soạn chốt xong mới thu giọng. Họ sửa PPT hoặc lời thì xin bản mới và chạy lại.

```json
{
  "da_xem_hinh": [4, 6],
  "sgk": "Đã đọc Sinh học 10 Kết nối tri thức, trang 30 đến 33",
  "muc": [
    {"slide": 4, "loai": "so_lieu",
     "van_de": "Hình không phải của ví dụ đang nói.",
     "tren_slide": "sau 3 giờ có 64 tế bào",
     "trong_hinh": "đường cong đi qua điểm 2 giờ, 64 tế bào",
     "trong_loi": "sau ba giờ, số tế bào là 64",
     "de_xuat": "Vẽ lại đồ thị theo 3 giờ."}
  ]
}
```

| Trường | Ý nghĩa |
|---|---|
| `da_xem_hinh` | Các slide có hình mà bạn đã mở ra đọc thật. Thiếu slide nào thì lệnh không ghi |
| `sgk` | Đã đối chiếu trang nào của sách nào, hoặc vì sao chưa đối chiếu được |
| `loai` | `so_lieu`, `tham_chieu`, `thieu_loi`, `thua_loi`, `dap_an`, `sgk`, `chinh_ta`, `khac` |
| `van_de`, `de_xuat` | Bắt buộc. Mỗi trường một hai câu |
| `tren_slide`, `trong_loi` | Chép nguyên văn, sai một chữ là lệnh báo |
| `trong_hinh`, `trong_sgk` | Tả điều đọc được trong hình; sách ghi gì, trang mấy |
