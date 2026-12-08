"""Regression tests for bugs found while building the extractor.

Bug 1: 'GST 18%' made the tax amount come out as 18 instead of 1,800.
Bug 2: 'Total Amount' with the number on the NEXT line came out as null.
Bug 3: a page footer ('Page 1 of 1') was picked as the vendor name.
Bug 4 (guard): an empty total box must stay null and not borrow a number.
"""
import io

from reportlab.pdfgen import canvas

from app.extractor import extract_offline


def make_pdf(lines):
    buf = io.BytesIO()
    c = canvas.Canvas(buf)
    y = 800
    for ln in lines:
        c.drawString(50, y, ln)
        y -= 18
    c.save()
    return buf.getvalue()


def run(lines):
    return extract_offline(make_pdf(lines), "application/pdf")


def test_gst_percentage_is_not_the_tax_amount():
    out = run(["From: Acme", "GST 18%", "1,800.00"])
    assert out["tax_amount"] == "1,800.00"           # was "18" before the fix


def test_gst_percentage_and_amount_on_same_line():
    out = run(["From: Acme", "GST @18%    900/-"])
    assert out["tax_amount"] == "900"


def test_total_with_number_on_next_line():
    out = run(["From: Acme", "Total Amount", "11,800.00"])
    assert out["total_amount"] == "11,800.00"        # was None before the fix


def test_subtotal_is_never_used_as_total():
    out = run(["From: Acme", "Subtotal", "10,000.00"])
    assert out["total_amount"] is None


def test_empty_total_does_not_borrow_a_number_from_the_next_line():
    out = run(["From: Acme", "Total Amount", "Please pay within 30 days"])
    assert out["total_amount"] is None


def test_vendor_skips_page_footer():
    out = run(["Page 1 of 1  |  Original for Recipient", "SRI LAKSHMI TRADERS", "Dated: 03/11/2026"])
    assert out["vendor_name"] == "SRI LAKSHMI TRADERS"   # was the footer before the fix


def test_tax_exempt_gives_null_tax_not_a_wrong_number():
    out = run(["Seller: Green Leaf", "Tax: Exempt (unprocessed agricultural produce)"])
    assert out["tax_amount"] is None
