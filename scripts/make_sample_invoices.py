"""Generate the 5 mock invoices (all data is fictional).

Run:  python scripts/make_sample_invoices.py
Output: sample_invoices/*.pdf and sample_invoices/expected.json
"""
import json
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent.parent / "sample_invoices"
W, H = A4


def inv1_clean(path):
    """Tidy, standard layout. Expected: PROCESSED."""
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 20); c.drawString(50, H - 60, "TAX INVOICE")
    c.setFont("Helvetica", 11)
    c.drawString(50, H - 90, "From: Acme Office Supplies Pvt Ltd")
    c.drawString(50, H - 106, "12 MG Road, Hyderabad 500001")
    c.drawString(50, H - 140, "Invoice No: ACM/2026/0412")
    c.drawString(50, H - 156, "Invoice Date: 2026-11-15")
    c.drawString(50, H - 172, "Bill To: Demo Client LLP")
    y = H - 220
    c.drawString(50, y, "Item"); c.drawString(300, y, "Qty"); c.drawString(400, y, "Amount")
    for item, qty, amt in [("A4 Paper (500 sheets)", 20, "6,000.00"), ("Ink cartridges", 8, "4,000.00")]:
        y -= 20
        c.drawString(50, y, item); c.drawString(300, y, str(qty)); c.drawString(400, y, amt)
    y -= 40
    c.drawString(300, y, "Subtotal"); c.drawString(400, y, "10,000.00")
    y -= 18; c.drawString(300, y, "GST 18%"); c.drawString(400, y, "1,800.00")
    y -= 18; c.setFont("Helvetica-Bold", 11)
    c.drawString(300, y, "Total Amount"); c.drawString(400, y, "11,800.00")
    c.save()


def inv2_messy(path):
    """Messy layout: day-first date, Rs./'/-' formats, noise lines. Expected: PROCESSED."""
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Times-Italic", 9); c.drawRightString(W - 40, H - 30, "Page 1 of 1  |  Original for Recipient")
    c.setFont("Helvetica-Bold", 16); c.drawString(60, H - 70, "SRI LAKSHMI TRADERS")
    c.setFont("Helvetica", 10)
    c.drawString(60, H - 86, "Kukatpally, Hyderabad - GSTIN 36ABCDE1234F1Z5")
    c.drawString(60, H - 130, "Bill No. 88/B")
    c.drawString(60, H - 146, "Dated: 03/11/2026")
    c.drawString(60, H - 162, "Customer: Demo Client LLP")
    c.drawString(60, H - 200, "Steel rods 12mm x 40 .......... 3,500/-")
    c.drawString(60, H - 216, "Binding wire 10kg ............. 1,500/-")
    c.drawString(60, H - 260, "Sub Total              5,000/-")
    c.drawString(60, H - 276, "GST @18%                 900/-")
    c.setFont("Helvetica-Bold", 12)
    c.drawString(60, H - 300, "Grand Total Rs. 5,900/-")
    c.setFont("Times-Italic", 9)
    c.drawString(60, H - 340, "Thank you for your business! Goods once sold will not be taken back.")
    c.save()


def inv3_missing_total(path):
    """The total box is blank (handwritten in the original). Expected: NEEDS_HUMAN_REVIEW."""
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 18); c.drawString(50, H - 60, "INVOICE")
    c.setFont("Helvetica", 11)
    c.drawString(50, H - 90, "From: Bluebird Logistics")
    c.drawString(50, H - 106, "Plot 7, Gachibowli, Hyderabad")
    c.drawString(50, H - 140, "Invoice Date: 2026-11-28")
    c.drawString(50, H - 190, "Freight charges, Nov 2026")
    c.drawString(300, H - 190, "24,000.00")
    c.drawString(300, H - 230, "Subtotal"); c.drawString(400, H - 230, "24,000.00")
    c.drawString(300, H - 248, "GST 18%"); c.drawString(400, H - 248, "4,320.00")
    c.rect(300, H - 295, 200, 30)          # empty box where the total should be
    c.drawString(305, H - 285, "")
    c.save()


def inv4_future_date(path):
    """Date is in the future (typo: 2027 instead of 2026). Expected: NEEDS_HUMAN_REVIEW."""
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 18); c.drawString(50, H - 60, "NOVA PRINT WORKS")
    c.setFont("Helvetica", 11)
    c.drawString(50, H - 80, "Vendor: Nova Print Works")
    c.drawString(50, H - 120, "Invoice Date: 15 March 2027")
    c.drawString(50, H - 136, "Invoice No: NPW-2209")
    c.drawString(50, H - 180, "Brochure printing x 500")
    c.drawString(300, H - 220, "Amount"); c.drawString(400, H - 220, "7,000.00")
    c.drawString(300, H - 238, "GST 18%"); c.drawString(400, H - 238, "1,260.00")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(300, H - 262, "Total Amount"); c.drawString(400, H - 262, "8,260.00")
    c.save()


def inv5_no_tax(path):
    """Tax-exempt vendor: no tax line at all. Tax is not a rule. Expected: PROCESSED."""
    c = canvas.Canvas(str(path), pagesize=A4)
    c.setFont("Helvetica-Bold", 16); c.drawString(50, H - 60, "Green Leaf Organics - Bill of Supply")
    c.setFont("Helvetica", 11)
    c.drawString(50, H - 90, "Seller: Green Leaf Organics")
    c.drawString(50, H - 124, "Date: Nov 22, 2026")
    c.drawString(50, H - 160, "Organic vegetables, weekly supply")
    c.drawString(300, H - 160, "3,450.00")
    c.drawString(50, H - 200, "Tax: Exempt (unprocessed agricultural produce)")
    c.setFont("Helvetica-Bold", 11)
    c.drawString(300, H - 230, "Total Payable: 3,450.00")
    c.save()


SAMPLES = [
    ("invoice_1_clean_acme.pdf", inv1_clean,
     dict(vendor_name="Acme Office Supplies Pvt Ltd", invoice_date="2026-11-15",
          total_amount=11800.0, tax_amount=1800.0, status="PROCESSED")),
    ("invoice_2_messy_lakshmi.pdf", inv2_messy,
     dict(vendor_name="SRI LAKSHMI TRADERS", invoice_date="2026-11-03",
          total_amount=5900.0, tax_amount=900.0, status="PROCESSED")),
    ("invoice_3_missing_total.pdf", inv3_missing_total,
     dict(vendor_name="Bluebird Logistics", invoice_date="2026-11-28",
          total_amount=None, tax_amount=4320.0, status="NEEDS_HUMAN_REVIEW")),
    ("invoice_4_future_date.pdf", inv4_future_date,
     dict(vendor_name="Nova Print Works", invoice_date="2027-03-15",
          total_amount=8260.0, tax_amount=1260.0, status="NEEDS_HUMAN_REVIEW")),
    ("invoice_5_tax_exempt.pdf", inv5_no_tax,
     dict(vendor_name="Green Leaf Organics", invoice_date="2026-11-22",
          total_amount=3450.0, tax_amount=None, status="PROCESSED")),
]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    expected = {}
    for name, fn, exp in SAMPLES:
        fn(OUT / name)
        expected[name] = exp
    (OUT / "expected.json").write_text(json.dumps(expected, indent=2))
    print(f"Wrote {len(SAMPLES)} invoices to {OUT}")
