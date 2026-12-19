import json
from collections import Counter
from pathlib import Path

import pytest

from support_inbox.app import run
from support_inbox.data import load_dataset
from support_inbox.privacy import redact
from support_inbox.routing import extract_reference, process_email

DATA = Path(__file__).resolve().parents[1] / "examples" / "synthetic-inbox.json"


@pytest.mark.parametrize(("text", "expected"), [
    ("sr 58202", ("SR-58202", "valid")),
    ("SR-5820", ("SR-5820", "malformed")),
    ("SR-58999", ("SR-58999", "valid")),
    ("SR-58201 and SR-58202", (None, "ambiguous")),
    ("no reference", (None, "absent")),
    ("SR-582010", ("SR-582010", "malformed")),
])
def test_reference_extraction(text, expected):
    assert extract_reference(text) == expected


def test_redaction():
    text = "Dummy Aadhaar 0000 0000 0000, call +1 202 555 0142"
    result = redact(text)
    assert "0000 0000 0000" not in result
    assert "202 555 0142" not in result
    assert "[REDACTED ID]" in result
    assert "[REDACTED PHONE]" in result


def test_routing_and_drafts():
    emails, tickets = load_dataset(DATA)
    results = {email["id"]: process_email(email, tickets) for email in emails}
    assert len(emails) == len(results) == 11
    assert len(tickets) == 5
    assert results["demo02"]["ticket_reference"] == "SR-58202"
    assert results["demo04"]["ticket_match"] == "malformed"
    assert results["demo05"]["ticket_match"] == "unmatched"
    assert results["demo11"]["ticket_match"] == "ambiguous"
    for email_id in ("demo04", "demo05", "demo06", "demo07", "demo08", "demo09", "demo10", "demo11"):
        assert results[email_id]["action"] == "human_review"
        assert results[email_id]["review_reason"]
        assert results[email_id]["draft"] is None
    for email_id in ("demo01", "demo02", "demo03"):
        assert results[email_id]["action"] == "draft"
        assert results[email_id]["draft"]
    assert results["demo07"]["priority"] == "urgent"
    assert results["demo08"]["intent"] == "sensitive_documents"


def test_output_covers_each_email_without_personal_data(tmp_path):
    results = run(DATA, tmp_path)
    emails, _ = load_dataset(DATA)
    assert Counter(r["email_id"] for r in results) == Counter(e["id"] for e in emails)
    raw = (tmp_path / "results.json").read_text(encoding="utf-8")
    summary = (tmp_path / "summary.txt").read_text(encoding="utf-8")
    assert json.loads(raw) == results
    for value in ("0000 0000 0000", "202 555 0142", "taylor@example.invalid"):
        assert value not in raw and value not in summary


def test_duplicate_email_rejected(tmp_path):
    data = json.loads(DATA.read_text(encoding="utf-8"))
    data["inbox"].append(data["inbox"][0])
    path = tmp_path / "invalid.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="Duplicate email"):
        load_dataset(path)
