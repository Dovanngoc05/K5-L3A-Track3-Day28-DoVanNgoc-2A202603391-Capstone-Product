"""ST1 Adapter: giọng nói → lõi (bọc logic xử lý transcript thực tế)."""
from __future__ import annotations

from product import voice as _base_voice


def parse(transcript: str) -> dict:
    """Chuẩn hoá một số biến thể thực tế trước khi gọi parser chuẩn."""
    cleaned = transcript.replace("đê-hát", "đê hát").replace("DH ", "DH-")
    return _base_voice.parse(cleaned)
