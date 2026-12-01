"""Validation and selection for holds that have exceeded their pickup window."""

from __future__ import annotations

import re
from datetime import date
from typing import Iterable

DEFAULT_DAYS = 14
_POSITIVE_INTEGER = re.compile(r"[0-9]+\Z")


def validate_days(value: str | None) -> int:
    """Validate a supplied window value, or return the default when absent."""
    if value is None:
        return DEFAULT_DAYS
    if not _POSITIVE_INTEGER.fullmatch(value):
        raise ValueError("days must be a positive integer")
    days = int(value)
    if days <= 0:
        raise ValueError("days must be a positive integer")
    return days


def select_overdue(
    holds: Iterable[dict],
    days: int = DEFAULT_DAYS,
    today: date | None = None,
) -> list[dict]:
    """Return ready holds that meet the pickup-window rules."""
    current_date = date.today() if today is None else today
    dated_overdue: list[tuple[int, dict]] = []
    unavailable: list[dict] = []
    for hold in holds:
        if hold.get("status") != "ready":
            continue
        ready_since = hold.get("readySince")
        phone = hold.get("phone")
        if not isinstance(phone, str) or not phone.strip():
            phone = "Not Found"

        base_record = {
            "id": hold["id"],
            "title": hold["title"],
            "patron": hold["patron"],
            "readySince": ready_since,
            "status": hold["status"],
            "phone": phone,
        }

        if not ready_since:
            unavailable.append({**base_record, "waitingDays": "Not Found"})
            continue
        if not isinstance(ready_since, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}", ready_since
        ):
            unavailable.append({**base_record, "waitingDays": "Not Found"})
            continue
        try:
            ready_date = date.fromisoformat(ready_since)
        except ValueError:
            unavailable.append({**base_record, "waitingDays": "Not Found"})
            continue

        waiting_days = (current_date - ready_date).days
        if waiting_days < 0:
            continue
        if waiting_days < days:
            continue
        dated_overdue.append((
            waiting_days,
            {**base_record, "waitingDays": waiting_days},
        ))

    dated_overdue.sort(key=lambda item: item[0], reverse=True)
    return [record for _, record in dated_overdue] + unavailable
