# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Người dẫn từng nhịp ghi trong cột cuối.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---|---|---|
| 1 | Vấn đề của một người dùng thật | 0.5 phút | Khách gọi hỏi đơn giao trễ trên `DOVANNGOC` | Đỗ Văn Ngọc |
| 2 | Một ca chạy trọn chuỗi, live | 1.5 phút | case_id `C-003` (slice `data/my_slice/`) | Đỗ Văn Ngọc |
| 3 | Một ca bị chặn đúng chỗ | 1.0 phút | case_id `C-007` (poison, slice `data/my_slice/`) | Đỗ Văn Ngọc |
| 4 | Con số có khoảng tin cậy | 1.0 phút | `results/cp2_chain.json` (`pass^3 = 1.0`, CI `[0.9124, 1.0]`) | Đỗ Văn Ngọc |
| 5 | Giới hạn và bước tiếp | 1.0 phút | `READINESS.md` | Đỗ Văn Ngọc |

## Lệnh chạy live

```bash
python run.py contracts
python run.py all
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed = 120 lượt trên manifest `a7f09950`, `pass^3 = 1.0` [CI 95%: `0.9124–1.0`]. |
| Mạng đứt lúc ghi phiếu thì sao? | `act.py` dùng `idempotency_key` cố định theo ca/quyết định khi retry, nên `duplicate_writes = 0`. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Tỷ lệ chặn ca độc là `1.0` trên 12 lượt; `decide.py` ép duyệt khi `> 300.000đ` bất chấp `pre_approved`. |
| Bản mới tệ hơn thì quay lại thế nào? | Cổng `G0` tự động trả `ROLLBACK` nếu `broken > fixed` và `mcnemar_p < 0.05`; quay về `product_v0` trong 5 phút. |

## Video dự phòng

- Link video demo (≤ 6 phút): https://drive.google.com/file/d/1H8m5IzOgA9purtGoPch8wmQkJ3mZzFEv/view?usp=drivesdk
