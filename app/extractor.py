"""Read an invoice and return four fields as JSON-like data.

Two extractors, same output shape:

* gemini  - sends the PDF/image to Google Gemini (vision model) and asks for JSON.
* offline - reads the text layer of a PDF with pypdf + regex. No API key or
            internet needed, so tests and demos run anywhere. It cannot read
            scanned images; for those use Gemini.

EXTRACTOR=auto (default) uses Gemini when GEMINI_API_KEY is set, else offline.
"""
import io
import json
import os
import re

from pypdf import PdfReader

FIELDS = ["vendor_name", "invoice_date", "total_amount", "tax_amount"]

PROMPT = """You are reading a vendor invoice. Return JSON with exactly these keys:
vendor_name  - the company that issued the invoice (the seller), as printed
invoice_date - the invoice date exactly as printed on the document
total_amount - the final amount payable, as a number (no currency symbol)
tax_amount   - total tax / GST / VAT amount, as a number

Rules:
- If a value is not clearly visible on the document, return null. Never guess.
- Do not calculate a total yourself from line items; only report a printed total.
- total_amount is the grand total, not the subtotal."""


def choose_extractor() -> str:
    mode = os.getenv("EXTRACTOR", "auto").lower()
    if mode in ("gemini", "offline"):
        return mode
    return "gemini" if os.getenv("GEMINI_API_KEY") else "offline"


# ---------------------------------------------------------------- Gemini ----
def extract_with_gemini(data: bytes, mime_type: str) -> dict:
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        contents=[types.Part.from_bytes(data=data, mime_type=mime_type), PROMPT],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0,
        ),
    )
    parsed = json.loads(response.text)
    if isinstance(parsed, list):          # model sometimes wraps the object
        parsed = parsed[0] if parsed else {}
    return {k: parsed.get(k) for k in FIELDS}


# --------------------------------------------------------------- Offline ----
_TOTAL_LABEL = re.compile(
    r"^\s*(grand\s+total|total\s+amount|total\s+payable|total\s+due|"
    r"amount\s+due|net\s+payable|total)\b[\s:.\-]*(.*)$", re.I)
_TAX_LABEL = re.compile(r"^\s*(gst|igst|cgst|sgst|vat|tax)\b(.*)$", re.I)
_PERCENT = re.compile(r"\d+(?:\.\d+)?\s*%")
_NOISE_LINE = re.compile(r"^\s*(page\s+\d|tax\s+invoice|invoice$|bill\s+of\s+supply|original\b)", re.I)
_DATE_LABEL = re.compile(r"^\s*(invoice\s+date|dated?|date)\b[\s:.\-]*(.*)$", re.I)
_AMOUNT = re.compile(r"(?:rs\.?|inr|₹)?\s*([\d][\d,]*(?:\.\d+)?)", re.I)
_VENDOR_LABEL = re.compile(r"^\s*(from|vendor|seller|sold\s+by)\b[\s:.\-]*(.*)$", re.I)


def _pdf_text(data: bytes) -> str:
    reader = PdfReader(io.BytesIO(data))
    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _amount_near(rest: str, next_line: str | None) -> str | None:
    """Find the amount on the label's own line, else on the line below.

    Tables often print the label and the number on separate lines, and a tax
    line like 'GST 18%' carries a percentage that must not be read as money.
    """
    for text in (rest, next_line or ""):
        text = _PERCENT.sub(" ", text)
        m = _AMOUNT.search(text)
        if m:
            return m.group(1)
    return None


def extract_offline(data: bytes, mime_type: str) -> dict:
    if mime_type != "application/pdf":
        raise ValueError("offline extractor only reads PDFs with a text layer; "
                         "set GEMINI_API_KEY to read images")
    lines = [ln.strip() for ln in _pdf_text(data).splitlines() if ln.strip()]

    out = {k: None for k in FIELDS}
    for i, line in enumerate(lines):
        m = _VENDOR_LABEL.match(line)
        if m and out["vendor_name"] is None:
            out["vendor_name"] = m.group(2).strip() or (lines[i + 1] if i + 1 < len(lines) else None)

        m = _DATE_LABEL.match(line)
        if m and out["invoice_date"] is None and m.group(2).strip():
            out["invoice_date"] = m.group(2).strip()

        nxt = lines[i + 1] if i + 1 < len(lines) else None
        # Only look at the next line if it is a bare number, so an empty
        # "Total" box can never borrow a number from some unrelated line.
        nxt_num = nxt if nxt and re.fullmatch(r"[^A-Za-z]*\d[\d,]*(\.\d+)?[^A-Za-z]*", nxt) else None

        m = _TOTAL_LABEL.match(line)
        if m and out["total_amount"] is None:
            out["total_amount"] = _amount_near(m.group(2), nxt_num)

        m = _TAX_LABEL.match(line)
        if m and out["tax_amount"] is None and "exempt" not in line.lower():
            out["tax_amount"] = _amount_near(m.group(2), nxt_num)

    if out["vendor_name"] is None:
        out["vendor_name"] = next((ln for ln in lines if not _NOISE_LINE.match(ln)), None)
    return out


def extract(data: bytes, mime_type: str):
    """Return (raw_dict, extractor_name). Raises if extraction itself fails."""
    name = choose_extractor()
    fn = extract_with_gemini if name == "gemini" else extract_offline
    return fn(data, mime_type), name
