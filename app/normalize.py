"""Turn messy text from an invoice into clean Python values.

Both extractors (Gemini and the offline fallback) pass their output through
here, so the rest of the app only ever sees clean amounts and ISO dates.
"""
import re
from datetime import date, datetime

_DATE_FORMATS = [
    "%Y-%m-%d",
    "%d/%m/%Y",   # Indian invoices: day first
    "%d-%m-%Y",
    "%d.%m.%Y",
    "%d %b %Y",
    "%d %B %Y",
    "%b %d, %Y",
    "%B %d, %Y",
]


def parse_amount(value) -> float | None:
    """'Rs. 5,900/-' -> 5900.0 ; '₹1,23,456.50' -> 123456.5 ; 'N/A' -> None."""
    if value is None:
        return None
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return round(float(value), 2)
    text = str(value).strip()
    if not text:
        return None
    text = re.sub(r"(?i)\b(rs|inr|usd|rupees)\b\.?", "", text)
    text = text.replace("₹", "").replace("$", "").replace("/-", "")
    text = text.replace(",", "").strip()
    match = re.fullmatch(r"-?\d+(\.\d+)?", text)
    if not match:
        return None
    return round(float(text), 2)


def parse_date(value) -> date | None:
    """'03/11/2026' -> 2026-11-03 (day first) ; unreadable -> None."""
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    text = str(value).strip()
    if not text:
        return None
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    return None


def clean_extraction(raw: dict) -> dict:
    """Return the four fields in clean form. Anything unreadable becomes None."""
    vendor = raw.get("vendor_name")
    vendor = str(vendor).strip() if vendor not in (None, "") else None
    return {
        "vendor_name": vendor or None,
        "invoice_date": parse_date(raw.get("invoice_date")),
        "total_amount": parse_amount(raw.get("total_amount")),
        "tax_amount": parse_amount(raw.get("tax_amount")),
    }
