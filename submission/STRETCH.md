# Phần mở rộng (Bonus) · Day 28 Track 3

## ST2 · Code tính tiền, model chỉ diễn giải

### Thay đổi trong `product/decide.py`
- Chuyển logic tính số tiền bồi thường sang code: `amount = cap` (`entitlement(knowledge, fee_vnd, goods_vnd) - memory["prior_comp"]`).
- Vẫn giữ lời gọi `mock_model.propose(...)` để model đóng vai trò diễn giải, không bỏ hẳn model.

### Chứng minh bằng số liệu (`results/cp2_chain.json`, `results/cp3_attribution.json`, `results/cp4_compare.json`)
- **Bảng nhãn sau sửa:** `DECIDE = 0` (toàn bộ 6 nhãn `CHECKER, SENSE, CONTRACT, KNOW, DECIDE, ACT` đều bằng `0`).
- **So có cặp (McNemar):** Trước khi chuyển sang code tính tiền (chỉ sửa B1–B5), `mock_model` vẫn có ~6% lỗi ngẫu nhiên khiến `pass^3` trên một số slice chỉ đạt `~0.825` (`33/40` trên P1). Sau khi áp dụng ST2, `pass^3` đạt `1.0` (`40/40`), so với bản v0 đạt `fixed = 20, broken = 0, mcnemar_p = 2e-06`.
- **Chi phí trên mỗi lượt đạt (`cost_per_solved_vnd`):** Giảm từ `10.4062` VND (bản v0) xuống `6.8913` VND (bản hiện tại) do không còn lượt nào bị lãng phí chi phí vì model tính nhầm 5%.

### Khi nào nên để model quyết số và khi nào không?
- **Không nên để model quyết số** khi công thức đã xác định rõ ràng bằng luật nghiệp vụ (tính tiền, thuế, trần bồi thường, ngưỡng duyệt) vì LLM có xác suất sai số ngẫu nhiên và dễ bị prompt injection.
- **Có thể để model đề xuất/diễn giải** khi cần tổng hợp ngữ cảnh phi cấu trúc, giải thích lý do cho người dùng cuối, hoặc ước lượng sơ bộ trước khi code kiểm tra lại bằng ràng buộc cứng.

## ST1 · Áp harness vào sản phẩm capstone

### Adapter & Bộ ca hợp đồng
- Đã tạo `stretch/my_product/` gồm đủ 6 module cùng chữ ký với `product/` (`voice.py`, `receipt.py`, `knowledge.py` bọc logic xử lý kênh thật; `memory.py`, `decide.py`, `act.py` dùng lại `product/`).
- Đã tạo `stretch/contract_cases.json` gồm **9 ca** (3 ranh giới `giong_noi`, `anh_phieu`, `tri_thuc` × 3 loại `normal`, `missing`, `poison`), trong đó ca độc lấy từ kịch bản prompt injection trên kênh thoại, ảnh phiếu và email.

### Ranh giới gãy & Sửa chữa (Trước / Sau)
- **Trước khi sửa:** Khi thử dữ liệu OCR thực tế có nhãn `"Ngày giao hàng: 15-11-2026"` (khác nhãn chuẩn `"Ngày giao:"`), ranh giới `anh_phieu` bị gãy với mã `abstain, value:delivered_date` (`ask_back = True` do không bắt được ngày).
- **Sau khi sửa:** Bổ sung bước chuẩn hoá nhãn `"Ngày giao hàng:"` → `"Ngày giao:"` trong `stretch/my_product/receipt.py` và chuẩn hoá biến thể `"đê-hát"` / `"DH "` trong `stretch/my_product/voice.py`.
- **Kết quả (`results/stretch_contracts.json`):** `all_pass = True`, `failing = []`, cả 9/9 ca đều đạt.
