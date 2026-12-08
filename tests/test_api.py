"""End-to-end tests: upload the 5 sample invoices and check the SQL outcome."""
import json
from pathlib import Path

import pytest

SAMPLES = Path(__file__).resolve().parent.parent / "sample_invoices"
EXPECTED = json.loads((SAMPLES / "expected.json").read_text())


def upload(client, name):
    data = (SAMPLES / name).read_bytes()
    return client.post("/upload", files={"file": (name, data, "application/pdf")})


@pytest.mark.parametrize("name", list(EXPECTED))
def test_each_sample_invoice(client, name):
    exp = EXPECTED[name]
    r = upload(client, name)
    assert r.status_code == 200
    row = r.json()
    for field in ("vendor_name", "invoice_date", "total_amount", "tax_amount", "status"):
        assert row[field] == exp[field], f"{name}: {field}"
    if exp["status"] == "NEEDS_HUMAN_REVIEW":
        assert row["review_reason"]          # staff always get a reason
    else:
        assert row["review_reason"] is None


def test_specific_reasons(client):
    assert upload(client, "invoice_3_missing_total.pdf").json()["review_codes"] == "TOTAL_MISSING"
    assert upload(client, "invoice_4_future_date.pdf").json()["review_codes"] == "FUTURE_DATE"


def test_counts_add_up_to_five(client):
    for name in EXPECTED:
        upload(client, name)
    s = client.get("/summary").json()
    assert s["total_uploads"] == 5
    assert s["by_status"] == {"PROCESSED": 3, "NEEDS_HUMAN_REVIEW": 2}
    assert sum(s["by_status"].values()) == s["total_uploads"]
    assert s["pct_needing_human_review"] == 40.0
    assert len(client.get("/review-queue").json()) == 2


def test_unsupported_file_type_is_rejected_and_not_saved(client):
    r = client.post("/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert r.status_code == 415
    assert client.get("/summary").json()["total_uploads"] == 0


def test_empty_file_is_rejected(client):
    r = client.post("/upload", files={"file": ("a.pdf", b"", "application/pdf")})
    assert r.status_code == 400


def test_extraction_failure_is_saved_for_review_not_lost(client):
    """A corrupt PDF must still produce one row, flagged for a person."""
    r = client.post("/upload", files={"file": ("broken.pdf", b"%PDF-1.4 garbage", "application/pdf")})
    assert r.status_code == 200
    row = r.json()
    assert row["status"] == "NEEDS_HUMAN_REVIEW"
    assert "EXTRACTION_FAILED" in row["review_codes"]
    assert client.get("/summary").json()["total_uploads"] == 1


def test_staff_can_resolve_a_missing_total(client):
    bad = upload(client, "invoice_3_missing_total.pdf").json()
    r = client.post(f"/invoices/{bad['id']}/resolve",
                    json={"resolved_by": "priya", "total_amount": "28,320.00"})
    assert r.status_code == 200
    fixed = r.json()
    assert fixed["status"] == "RESOLVED" and fixed["total_amount"] == 28320.0
    assert fixed["resolved_by"] == "priya"
    assert client.get("/review-queue").json() == []


def test_resolve_must_actually_fix_the_problem(client):
    bad = upload(client, "invoice_4_future_date.pdf").json()
    r = client.post(f"/invoices/{bad['id']}/resolve", json={"resolved_by": "priya"})
    assert r.status_code == 422                       # date is still in the future
    r = client.post(f"/invoices/{bad['id']}/resolve",
                    json={"resolved_by": "priya", "invoice_date": "2026-03-15"})
    assert r.status_code == 200


def test_cannot_resolve_an_already_processed_invoice(client):
    ok = upload(client, "invoice_1_clean_acme.pdf").json()
    r = client.post(f"/invoices/{ok['id']}/resolve", json={"resolved_by": "priya"})
    assert r.status_code == 409


def test_staff_page_is_served(client):
    r = client.get("/")
    assert r.status_code == 200 and "Invoice Desk" in r.text
