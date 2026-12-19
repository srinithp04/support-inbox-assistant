"""Deterministic classification and conservative review routing."""

import re

from .privacy import redact


def extract_reference(text: str) -> tuple[str | None, str]:
    """Return a reference and its syntax state without guessing missing digits."""
    matches = re.findall(r"\bSR[\s-]*(\d+)(?!\w)", text, flags=re.IGNORECASE | re.ASCII)
    if not matches:
        return None, "absent"
    references = {f"SR-{digits}" for digits in matches}
    if len(references) != 1:
        return None, "ambiguous"
    reference = references.pop()
    return reference, "valid" if len(reference) == 8 else "malformed"


def classify(text: str) -> tuple[str, str, str | None]:
    """Return intent, priority and a review reason when intervention is needed."""
    text = text.lower()
    rules = (
        (r"burning|smoke|fire|electric shock|unsafe|safe to use", "safety_incident", "urgent", "Potential appliance safety incident"),
        (r"aadhaar|aadhar|identity document|warranty claim documents", "sensitive_documents", "high", "Sensitive identity documents require restricted handling"),
        (r"rude|misconduct|extra in cash|extra cash", "technician_complaint", "high", "Technician conduct or payment complaint"),
        (r"consumer forum|third visit|leaking again", "repeat_repair_complaint", "high", "Repeated repair failure or complaint"),
        (r"cancel", "cancellation", "normal", "Cancellation requires an authorized change"),
        (r"refund|money back", "refund", "normal", "Refund information is not in the ticket export"),
        (r"invoice.*payment|payment reminder|accounts", "vendor_payment", "normal", "Route to finance"),
        (r"partnership|platform used|show you how", "sales_outreach", "low", "Non-service sales outreach"),
        (r"installation|book installation", "installation_booking", "normal", "New booking requires the service workflow"),
        (r"third mail|disappointed|nobody|still nobody|where is my technician", "technician_followup", "high", "Technician arrival needs operational follow-up"),
        (r"status|update|when|schedule|confirm|kab|visit|tomorrow", "service_status", "normal", None),
    )
    for pattern, intent, priority, reason in rules:
        if re.search(pattern, text):
            return intent, priority, reason
    return "unclassified", "normal", "Intent requires human review"


def draft_reply(reference: str, ticket: dict) -> str | None:
    """Use only supported status facts. Never infer live availability."""
    status = ticket["status"]
    if status == "scheduled" and ticket["visit_date"] and ticket["slot"]:
        return redact(
            f"The available record lists {reference} as scheduled for "
            f"{ticket['visit_date']} during {ticket['slot']}. "
            "This is the recorded slot; live technician availability is not shown."
        )
    if status == "awaiting_part":
        detail = " No visit date is recorded." if not ticket["visit_date"] else ""
        return f"The available record lists {reference} as awaiting a part.{detail}"
    if status == "unassigned":
        detail = " No visit date is recorded." if not ticket["visit_date"] else ""
        return f"The available record lists {reference} as unassigned.{detail}"
    return None


def process_email(email: dict, tickets: dict[str, dict]) -> dict:
    text = email["subject"] + "\n" + email["body"]
    reference, syntax = extract_reference(text)
    intent, priority, reason = classify(text)
    ticket = tickets.get(reference) if syntax == "valid" else None
    if reason is None:
        if syntax != "valid":
            reason = "Ticket reference is missing, incomplete or ambiguous"
        elif ticket is None:
            reason = "Ticket reference is absent from the export"
        elif ticket["status"] == "unassigned":
            reason = "No technician assigned; scheduling needs follow-up"
        elif draft_reply(reference, ticket) is None:
            reason = "Ticket status requires human review"
    draft = draft_reply(reference, ticket) if reason is None and ticket else None
    return {
        "email_id": email["id"],
        "intent": intent,
        "priority": priority,
        "ticket_reference": reference,
        "ticket_match": "matched" if ticket else ("unmatched" if syntax == "valid" else syntax),
        "action": "draft" if draft else "human_review",
        "review_reason": reason,
        "draft": draft,
    }
