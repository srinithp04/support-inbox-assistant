"""Dataset loading and validation."""

import json
import re
from datetime import date, datetime
from pathlib import Path


def load_dataset(path: Path) -> tuple[list[dict], dict[str, dict]]:
    """Load records and build a unique ticket index."""
    with path.open(encoding="utf-8") as source:
        data = json.load(source)
    if not isinstance(data, dict) or not isinstance(data.get("inbox"), list):
        raise ValueError("Expected an inbox list")
    export = data.get("open_tickets_export")
    if not isinstance(export, dict) or not isinstance(export.get("tickets"), list):
        raise ValueError("Expected a ticket export")
    validate_timestamp(export.get("exported_at"))
    email_ids = set()
    for email in data["inbox"]:
        require_strings(email, ("id", "received", "subject", "body"))
        validate_timestamp(email["received"])
        if email["id"] in email_ids:
            raise ValueError("Duplicate email ID")
        email_ids.add(email["id"])
    tickets = {}
    for ticket in export["tickets"]:
        require_strings(ticket, ("ticket", "product", "status"))
        reference = ticket["ticket"]
        if not re.fullmatch(r"SR-\d{5}", reference, flags=re.ASCII):
            raise ValueError("Invalid exported ticket reference")
        if reference in tickets:
            raise ValueError("Duplicate exported ticket reference")
        if "visit_date" not in ticket or "slot" not in ticket:
            raise ValueError("Missing ticket date or slot field")
        if ticket["visit_date"] is not None:
            date.fromisoformat(ticket["visit_date"])
        if ticket["slot"] is not None and not isinstance(ticket["slot"], str):
            raise ValueError("Invalid ticket slot")
        tickets[reference] = ticket
    return data["inbox"], tickets


def require_strings(record: dict, fields: tuple[str, ...]) -> None:
    if not isinstance(record, dict) or any(
        not isinstance(record.get(field), str) or not record[field].strip()
        for field in fields
    ):
        raise ValueError("Missing or invalid required text field")


def validate_timestamp(value: str) -> None:
    if not isinstance(value, str):
        raise ValueError("Missing timestamp")
    timestamp = datetime.fromisoformat(value)
    if timestamp.utcoffset() is None:
        raise ValueError("Timestamp must include a timezone offset")
