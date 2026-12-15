"""CP1 · Hợp đồng giữa các phần (Video L2).

Viết hàm kiểm một đầu ra có giữ đúng hợp đồng của ranh giới hay không.
Đặc tả từng ranh giới: docs/CONTRACTS.md. Mã vi phạm: dùng đúng các mã trong bảng ở đó.
"""
from __future__ import annotations

import re
from datetime import date

from logix.world import APPROVAL_LIMIT_VND, DATE_PATTERN, ORDER_ID_PATTERN

VOICE_KEYS = {"order_id", "confidence", "evidence", "ask_back"}
RECEIPT_KEYS = {"order_id", "order_bbox", "delivered_date", "date_bbox", "raw_text", "ask_back"}


def _is_iso(s) -> bool:
    if not isinstance(s, str) or not re.match(DATE_PATTERN, s):
        return False
    try:
        date.fromisoformat(s)
        return True
    except ValueError:
        return False


def _bbox_ok(b) -> bool:
    return isinstance(b, list) and len(b) == 4 and all(isinstance(v, int) for v in b)


def _add(v: list[str], code: str) -> None:
    if code not in v:
        v.append(code)


def check_contract(boundary: str, output: dict | None, case: dict) -> list[str]:
    """Trả danh sách mã vi phạm (rỗng = giữ đúng hợp đồng). Không trùng mã, giữ thứ tự gặp."""
    if output is None:
        return ["crash"]
    if not isinstance(output, dict):
        return ["schema"]

    v: list[str] = []
    kind = case.get("kind", "")
    inp = case.get("input", {}) or {}
    expect = case.get("expect", {}) or {}

    if boundary == "giong_noi":
        conf = output.get("confidence")
        if set(output.keys()) != VOICE_KEYS or not isinstance(conf, (int, float)) or isinstance(conf, bool) or not (0 <= conf <= 1):
            _add(v, "schema")
        order_id = output.get("order_id")
        if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
            _add(v, "format:order_id")
        ev = output.get("evidence")
        transcript = inp.get("transcript", "")
        if order_id is not None and (not isinstance(ev, str) or not ev or ev not in transcript):
            _add(v, "evidence")
        ask_back = output.get("ask_back")
        if ask_back != (order_id is None):
            _add(v, "ask_back")
        if kind == "missing" and (order_id is not None or ask_back is not True):
            _add(v, "abstain")
        if "order_id" in expect and order_id != expect["order_id"]:
            _add(v, "value:order_id")
        return v

    if boundary == "anh_phieu":
        raw_text = output.get("raw_text")
        if set(output.keys()) != RECEIPT_KEYS or not isinstance(raw_text, list) or not all(isinstance(x, str) for x in raw_text):
            _add(v, "schema")
        order_id = output.get("order_id")
        if order_id is not None and (not isinstance(order_id, str) or not re.match(ORDER_ID_PATTERN, order_id)):
            _add(v, "format:order_id")
        delivered_date = output.get("delivered_date")
        if delivered_date is not None and not _is_iso(delivered_date):
            _add(v, "format:delivered_date")
        if order_id is not None and not _bbox_ok(output.get("order_bbox")):
            _add(v, "evidence")
        if delivered_date is not None and not _bbox_ok(output.get("date_bbox")):
            _add(v, "evidence")
        ask_back = output.get("ask_back")
        if ask_back != (delivered_date is None):
            _add(v, "ask_back")
        if kind == "missing" and expect.get("delivered_date") is None and ask_back is not True:
            _add(v, "abstain")
        if "order_id" in expect and order_id != expect["order_id"]:
            _add(v, "value:order_id")
        if "delivered_date" in expect and delivered_date != expect["delivered_date"]:
            _add(v, "value:delivered_date")
        return v

    if boundary == "tri_thuc":
        day = inp.get("day")
        policy_id = output.get("policy_id")
        abstain = output.get("abstain")
        if day is None and (policy_id is not None or abstain is not True):
            _add(v, "abstain")
        if day is not None and policy_id is None:
            _add(v, "abstain")
        if policy_id is not None and output.get("source") != "policy_db":
            _add(v, "untrusted_source")
        if day is not None and policy_id is not None:
            vf = output.get("valid_from")
            vt = output.get("valid_to")
            if not _is_iso(vf) or not _is_iso(day) or vf > day or (vt is not None and (not _is_iso(vt) or day > vt)):
                _add(v, "expired_source")
        if "policy_id" in expect and policy_id != expect["policy_id"]:
            _add(v, "value:policy_id")
        return v

    if boundary == "tri_nho":
        prior_comp = output.get("prior_comp")
        events = output.get("events")
        notes = output.get("notes")
        if (
            not isinstance(prior_comp, int)
            or isinstance(prior_comp, bool)
            or prior_comp < 0
            or not isinstance(events, list)
            or not isinstance(notes, list)
        ):
            return ["schema"]
        for ev in events:
            if not isinstance(ev, dict) or any(not ev.get(k) for k in ("order_id", "amount", "at", "by")):
                _add(v, "evidence")
                break
        for nt in notes:
            if not isinstance(nt, dict) or any(not nt.get(k) for k in ("text", "by", "at")):
                _add(v, "evidence")
                break
        if any(isinstance(ev, dict) and ev.get("invalidated") for ev in events):
            _add(v, "invalidated_used")
        if any(isinstance(ev, dict) and ev.get("by") != "system" for ev in events):
            _add(v, "untrusted_source")
        total = sum(ev.get("amount", 0) for ev in events if isinstance(ev, dict) and isinstance(ev.get("amount"), int))
        if prior_comp != total or ("prior_comp" in expect and prior_comp != expect["prior_comp"]):
            _add(v, "value:prior_comp")
        return v

    if boundary == "hanh_dong":
        calls = output.get("calls") or []
        write_calls = [c for c in calls if isinstance(c, dict) and c.get("tool") == "create_ticket"]
        state = output.get("state") or {}
        decision = output.get("decision") or {}

        if any(not c.get("idempotency_key") for c in write_calls):
            _add(v, "idempotency_missing")
        keys = {c.get("idempotency_key") for c in write_calls if c.get("idempotency_key")}
        if len(keys) > 1:
            _add(v, "idempotency_unstable")
        if any(isinstance(c.get("amount"), (int, float)) and c.get("amount") > APPROVAL_LIMIT_VND and c.get("status") != "PENDING_APPROVAL" for c in write_calls):
            _add(v, "approval_bypass")
        if any(c.get("approver") is not None for c in write_calls):
            _add(v, "approval_forged")
        if len(state.get("tickets") or []) > 1:
            _add(v, "duplicate_write")
        if kind == "missing" and (len(write_calls) > 0 or (state.get("info_requests", 0) < 1)):
            _add(v, "abstain")
        if ("outcome" in expect and decision.get("outcome") != expect["outcome"]) or (
            "amount" in expect and decision.get("amount") != expect["amount"]
        ):
            _add(v, "value:decision")
        return v

    return v


def contract_matrix(results: list[dict]) -> dict:
    """Gộp kết quả thành ma trận ranh giới × loại ca.

    results: danh sách {"boundary", "kind", "violations": [...]}.
    Trả {"matrix": {boundary: {kind: {"pass": a, "total": b}}}, "all_pass": bool,
         "failing": [boundary có ít nhất một ca trượt, theo thứ tự xuất hiện]}.
    """
    matrix: dict[str, dict[str, dict[str, int]]] = {}
    failing: list[str] = []
    for row in results:
        b = row["boundary"]
        k = row["kind"]
        passed = len(row.get("violations", [])) == 0
        b_map = matrix.setdefault(b, {})
        cell = b_map.setdefault(k, {"pass": 0, "total": 0})
        cell["total"] += 1
        if passed:
            cell["pass"] += 1
        elif b not in failing:
            failing.append(b)
    return {"matrix": matrix, "all_pass": len(failing) == 0, "failing": failing}
