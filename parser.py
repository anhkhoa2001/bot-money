from __future__ import annotations

import re

MIN_AMOUNT = 1000


def parse_expense_message(message: str) -> tuple[int, str] | None:
    if not message or not message.strip():
        return None

    message = message.strip()
    match = re.match(r"^(\d+)([kK])?\s*(.*)$", message)

    if not match:
        return None

    amount_str = match.group(1)
    suffix = match.group(2)
    description = match.group(3).strip()

    amount = int(amount_str)
    if suffix:
        amount *= 1000

    if amount < MIN_AMOUNT:
        return None

    if not description:
        description = "Không có mô tả"

    return (amount, description)