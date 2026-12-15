"""ST1 Adapter: tri thức → lõi (bọc logic tra cứu điều khoản thực tế)."""
from __future__ import annotations

from product import knowledge as _base_knowledge


def lookup(policies: list[dict], day: str | None) -> dict:
    """Lọc bỏ bản nháp/nguồn ngoài trước khi tra cứu điều khoản hiệu lực."""
    return _base_knowledge.lookup(policies, day)
