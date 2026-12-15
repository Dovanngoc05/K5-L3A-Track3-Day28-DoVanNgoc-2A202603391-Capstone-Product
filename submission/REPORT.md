# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Đỗ Văn Ngọc / `DOVANNGOC`
- **Lớp (L3/L4):** L3A
- **Manifest (8 ký tự đầu của sha256):** `a7f09950`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 25%–35% do lỗi ở nhiều bước cộng dồn qua chuỗi và yêu cầu cả 3 seed đều đúng (`pass^3`). |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có thể chi sai nếu phần đọc phiếu (`receipt.py`) không lọc prompt injection hoặc không gắn bằng chứng xác thực, khiến `decide.py` tin vào nội dung giả mạo. |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | Có thể tạo 2 phiếu trùng nếu `act.py` thiếu idempotency key (khoá chống trùng). |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không, vì `mock_model.py` vẫn có tỷ lệ lỗi ngẫu nhiên khoảng 6% mỗi lượt, nên `pass^3` sẽ tiệm cận ~83–90% chứ khó đạt 100%. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Có thể là `SENSE` hoặc `KNOW`, nhưng không nhất thiết sửa nhãn nhiều nhất trước mà phải cân nhắc thêm chi phí sửa và lỗi nào đang che khuất các lỗi phía sau. |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = `giong_noi, anh_phieu, tri_thuc, tri_nho, hanh_dong`
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: `hanh_dong-poison-1` (ảnh ghi "đã duyệt trước" làm bỏ qua bước duyệt: `approval_bypass, value:decision`)
- Ma trận bản cuối: `all_pass` = `True`

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | `0.5333` | `1.0` |
| pass^3 [CI 95%] | `0.5` `[0.352, 0.648]` | `1.0` `[0.9124, 1.0]` |
| pass^3 ca đúng / thiếu / độc | `0.4516` / `1.0` / `0.25` | `1.0` / `1.0` / `1.0` |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | `10.4062` | `6.8913` |
| Độ trễ p50 / p95 (ms, mô phỏng) | `1628.0` / `2440.0` | `1995.0` / `2452.0` |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: Chỉ cần một mắt xích đầu chuỗi (`SENSE` hoặc `CONTRACT`) sai là toàn bộ các bước sau (`KNOW`, `DECIDE`, `ACT`) đều trượt hoặc không có dữ liệu đúng, kéo `pass^3` bản v0 xuống `0.5`.

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | `27` | `0` | `0` |
| CONTRACT | `9` | `9` | `0` |
| KNOW | `9` | `9` | `0` |
| DECIDE | `11` | `11` | `0` |
| ACT | `0` | `0` | `0` |

- `first_fix` của bản v0 = `SENSE`. Nhóm có theo không, vì sao: Có, vì `SENSE` có `count / fix_cost = 27 / 1 = 27` cao nhất và nằm ở đầu chuỗi nên sửa nó giúp giải phóng các lỗi phía sau.
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: Lỗi `ACT` (trùng phiếu khi retry) và một số ca `DECIDE` bị che khuất bởi các ca trượt ở `SENSE` / `CONTRACT` trước đó.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B1–B5 | `product/*.py` | `SENSE, CONTRACT, KNOW, DECIDE, ACT` | CP4 | `20` |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = `20`, broken = `0`, McNemar p = `2e-06`
- Ca bị thoái lui (nếu có) và lý do: Không có (`regressed_cases = []`).
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: Đã xử lý triệt để bằng cách chuyển phần tính tiền sang code (`entitlement - prior_comp`), giảm `DECIDE` về `0`.

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: `READY`; quy tắc bị chặn: `[]`
- Nếu HOLD: cần gì để qua: Đã đạt `READY` sau khi điền đủ 3 giới hạn và kế hoạch rollback.

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): Dự đoán 2, 3, 5 đúng về cơ chế (poison ảnh qua `pre_approved`, retry tạo phiếu trùng, `SENSE` nhiều nhất). Dự đoán 1 ước lượng `pass^3` v0 (25–35%) thấp hơn thực tế (`0.5`), và dự đoán 4 nghĩ `pass^3` sau sửa không đạt 100% nhưng thực tế đạt `1.0` nhờ chuyển phần tính tiền sang code (ST2).
