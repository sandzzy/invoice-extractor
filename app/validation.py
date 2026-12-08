"""The two review rules from the assignment. Nothing else decides the status.

Rule 1: total amount is missing (null)  -> TOTAL_MISSING
Rule 2: invoice date is in the future    -> FUTURE_DATE

Either rule (or both) sets status NEEDS_HUMAN_REVIEW and records why.
"""
import os
from datetime import date

PROCESSED = "PROCESSED"
NEEDS_HUMAN_REVIEW = "NEEDS_HUMAN_REVIEW"
RESOLVED = "RESOLVED"


def today() -> date:
    """Today's date. INVOICE_TODAY=YYYY-MM-DD lets tests and demos pin the date."""
    pinned = os.getenv("INVOICE_TODAY")
    return date.fromisoformat(pinned) if pinned else date.today()


def validate(total_amount, invoice_date, now: date | None = None):
    """Return (status, codes, reason_text)."""
    now = now or today()
    codes, reasons = [], []

    if total_amount is None:
        codes.append("TOTAL_MISSING")
        reasons.append("Total amount could not be found on the invoice. "
                       "Open the PDF and type the total.")

    if invoice_date is not None and invoice_date > now:
        codes.append("FUTURE_DATE")
        reasons.append(f"Invoice date {invoice_date.isoformat()} is after today "
                       f"({now.isoformat()}). Check the date on the invoice.")

    if codes:
        return NEEDS_HUMAN_REVIEW, ",".join(codes), " ".join(reasons)
    return PROCESSED, None, None
