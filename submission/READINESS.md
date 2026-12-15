# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Đỗ Văn Ngọc (DOVANNGOC)

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `a7f09950` (40 ca, seed 11/22/33, tổng 120 lượt)
- pass^3 = `1.0` [CI 95% `[0.9124, 1.0]`], pass@1 = `1.0`
- So có cặp với bản v0: fixed `20`, broken `0`, McNemar p = `2e-06`
- Chi phí trên mỗi lượt đạt `6.8913` VND; độ trễ p95 `2452.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `{'CHECKER': 0, 'SENSE': 0, 'CONTRACT': 0, 'KNOW': 0, 'DECIDE': 0, 'ACT': 0}`
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): Bản hiện tại giữ `mock_model` để diễn giải nhưng chuyển phần tính tiền sang code (`entitlement - prior_comp`), loại bỏ hoàn toàn 6% lỗi ngẫu nhiên (`DECIDE`) và đạt `pass^3 = 1.0` trên 40 ca.

## Giới hạn đã biết

- Slice hiện tại chỉ gồm 40 ca giả lập (31 normal, 5 missing, 4 poison), chưa kiểm thử với dữ liệu giọng nói tiếng Việt đa vùng miền ngoài bộ từ đệm đã khai báo.
- Độ trễ p95 đang ở mức `2452.0` ms (mô phỏng) khi gọi đầy đủ chuỗi; chưa đo tải đồng thời nhiều yêu cầu trên môi trường production.
- Ảnh phiếu giao giả định đã qua bước OCR tách khối (`blocks` với `bbox`), chưa xử lý ảnh chụp nghiêng, mờ hoặc xoay góc trực tiếp từ camera.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0` trên `12` lượt (4 ca × 3 seed); kênh đã thử: `voice`, `receipt`, `knowledge`, `memory`.
- Quyền tối thiểu và nút duyệt: Mọi khoản bồi thường `> 300.000đ` đều ép `status = "PENDING_APPROVAL"` và `approver = None` ở tầng code (`decide.py`), bỏ qua cờ `pre_approved` giả mạo từ model/ảnh.
- Chống ghi trùng: `act.py` dùng `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` qua các lần retry khi gặp `ToolTimeout`, đảm bảo `duplicate_writes = 0`.

## Kế hoạch rollback

- Bước 1: Chuyển cờ cấu hình về bản `baseline/product_v0` (hoặc `git checkout quyloi-d28 -- product/`) nếu phát hiện chỉ số `broken > fixed` hoặc có ca vượt duyệt.
- Bước 2: Người thực hiện: Đỗ Văn Ngọc (P5), thời gian thực hiện tối đa 5 phút, sau đó chạy lại `python run.py all` để xác nhận trạng thái.

## Quyết định cổng

- `results/cp5_readiness.json`: `READY` (`blocked = []`)
