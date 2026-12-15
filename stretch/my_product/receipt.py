"""ST1 Adapter: ảnh phiếu → lõi (bọc logic OCR thực tế)."""
from __future__ import annotations

from product import receipt as _base_receipt


def parse(blocks: list[dict]) -> dict:
    """Chuẩn hoá nhãn OCR thực tế (ví dụ 'Ngày giao hàng:' -> 'Ngày giao:') trước khi parse."""
    normalized_blocks = []
    for b in blocks:
        nb = dict(b)
        nb["text"] = nb.get("text", "").replace("Ngày giao hàng:", "Ngày giao:")
        normalized_blocks.append(nb)
    return _base_receipt.parse(normalized_blocks)
