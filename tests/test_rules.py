"""Unit tests for the cleaning helpers and the two review rules."""
from datetime import date

from app.normalize import parse_amount, parse_date
from app.validation import NEEDS_HUMAN_REVIEW, PROCESSED, validate

TODAY = date(2026, 12, 7)


def test_amount_formats():
    assert parse_amount("Rs. 5,900/-") == 5900.0
    assert parse_amount("₹1,23,456.50") == 123456.5      # Indian digit grouping
    assert parse_amount("11,800.00") == 11800.0
    assert parse_amount(3450) == 3450.0


def test_amount_unreadable_is_none_not_zero():
    for bad in (None, "", "N/A", "Exempt", "abc"):
        assert parse_amount(bad) is None


def test_date_formats_are_day_first():
    assert parse_date("03/11/2026") == date(2026, 11, 3)   # 3 Nov, not 11 Mar
    assert parse_date("15 March 2027") == date(2027, 3, 15)
    assert parse_date("Nov 22, 2026") == date(2026, 11, 22)
    assert parse_date("2026-11-15") == date(2026, 11, 15)
    assert parse_date("not a date") is None


def test_normal_invoice_is_processed():
    status, codes, reason = validate(11800.0, date(2026, 11, 15), TODAY)
    assert (status, codes, reason) == (PROCESSED, None, None)


def test_null_total_is_flagged():
    status, codes, reason = validate(None, date(2026, 11, 15), TODAY)
    assert status == NEEDS_HUMAN_REVIEW and codes == "TOTAL_MISSING"
    assert "total" in reason.lower()


def test_future_date_is_flagged():
    status, codes, _ = validate(100.0, date(2027, 3, 15), TODAY)
    assert status == NEEDS_HUMAN_REVIEW and codes == "FUTURE_DATE"


def test_today_is_not_future_but_tomorrow_is():
    assert validate(100.0, TODAY, TODAY)[0] == PROCESSED
    assert validate(100.0, date(2026, 12, 8), TODAY)[0] == NEEDS_HUMAN_REVIEW


def test_both_rules_can_fire_together():
    status, codes, _ = validate(None, date(2027, 1, 1), TODAY)
    assert status == NEEDS_HUMAN_REVIEW and codes == "TOTAL_MISSING,FUTURE_DATE"


def test_zero_total_is_not_null():
    # A total of 0 is a real (if odd) value; only a *missing* total is flagged.
    assert validate(0.0, date(2026, 11, 1), TODAY)[0] == PROCESSED


def test_missing_tax_is_allowed():
    # Tax is extracted but is not one of the review rules.
    assert validate(3450.0, date(2026, 11, 22), TODAY)[0] == PROCESSED
