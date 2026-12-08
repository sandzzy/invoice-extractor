"""Build the two-page Pilot Pack PDF.   python scripts/make_pilot_pack.py"""
from pathlib import Path

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import simpleSplit
from reportlab.pdfgen import canvas

OUT = Path(__file__).resolve().parent.parent / "Pilot_Pack.pdf"
W, H = A4
M = 36                                   # page margin
INK, MUTED = HexColor("#1f2430"), HexColor("#5a6270")
PINK, LINE = HexColor("#b01868"), HexColor("#d5d9e0")
GREEN_BG, GREEN = HexColor("#dcf5e4"), HexColor("#14632e")
ORANGE_BG, ORANGE = HexColor("#ffe4cc"), HexColor("#8a3b00")
BLUE_BG, BLUE = HexColor("#dbe8ff"), HexColor("#15437f")
GREY_BG, YELLOW_BG = HexColor("#f1f3f6"), HexColor("#fff3c4")


def text(c, x, y, s, size=9, font="Helvetica", color=INK, width=None, lead=None):
    """Draw wrapped text; return the y below the last line."""
    c.setFont(font, size); c.setFillColor(color)
    lead = lead or size + 3
    for ln in (simpleSplit(s, font, size, width) if width else [s]):
        c.drawString(x, y, ln); y -= lead
    return y


def box(c, x, y, w, h, lines, fill=GREY_BG, stroke=LINE, color=INK, size=8.5, bold_first=True):
    """Rounded box with centred wrapped text. (x, y) = top-left corner."""
    c.setFillColor(fill); c.setStrokeColor(stroke); c.setLineWidth(0.8)
    c.roundRect(x, y - h, w, h, 5, fill=1, stroke=1)
    wrapped = []
    for i, s in enumerate(lines):
        font = "Helvetica-Bold" if (i == 0 and bold_first) else "Helvetica"
        for ln in simpleSplit(s, font, size, w - 10):
            wrapped.append((ln, font))
    ty = y - (h - len(wrapped) * (size + 2.5)) / 2 - size + 1
    for ln, font in wrapped:
        c.setFont(font, size); c.setFillColor(color)
        c.drawCentredString(x + w / 2, ty, ln); ty -= size + 2.5


def arrow(c, x1, y1, x2, y2, color=MUTED):
    import math
    c.setStrokeColor(color); c.setFillColor(color); c.setLineWidth(1.2)
    c.line(x1, y1, x2, y2)
    a = math.atan2(y2 - y1, x2 - x1)
    p = c.beginPath(); p.moveTo(x2, y2)
    p.lineTo(x2 - 7 * math.cos(a - 0.4), y2 - 7 * math.sin(a - 0.4))
    p.lineTo(x2 - 7 * math.cos(a + 0.4), y2 - 7 * math.sin(a + 0.4))
    p.close(); c.drawPath(p, fill=1, stroke=0)


def header(c, title, sub, page):
    c.setFillColor(PINK); c.setFont("Helvetica-Bold", 8)
    c.drawString(M, H - 30, "SIMPO.AI CAMPUS HIRING 2026  /  FDE INTERN  /  OPTION 3: INVOICE EXTRACTOR AGENT")
    c.setFillColor(INK); c.setFont("Helvetica-Bold", 19); c.drawString(M, H - 56, title)
    text(c, M, H - 72, sub, 9, color=MUTED, width=W - 2 * M)
    c.setFillColor(MUTED); c.setFont("Helvetica", 8)
    c.drawRightString(W - M, 22, f"Pilot Pack  |  page {page} of 2  |  all data fictional")


def page1(c):
    header(c, "Pilot Pack: Invoice Extractor Agent",
           "An accounting firm gets hundreds of vendor invoices a month. Staff type the figures into Tally/Excel by hand.", 1)

    # ---- BEFORE
    y = H - 100
    text(c, M, y, "1. WORKFLOW BEFORE (today)", 10, "Helvetica-Bold", PINK)
    y -= 10; bw, bh, gap = 118, 54, 20
    steps = [["Invoice arrives", "PDF or image from a vendor"],
             ["Staff opens it", "A junior staff member reads it"],
             ["Staff types figures", "Vendor, date, total, tax into Tally or Excel"],
             ["Staff files the PDF", "Done. No check on the numbers"]]
    for i, s in enumerate(steps):
        x = M + i * (bw + gap)
        box(c, x, y, bw, bh, s)
        if i < 3: arrow(c, x + bw + 2, y - bh / 2, x + bw + gap - 2, y - bh / 2)
    y -= bh + 8
    box(c, M, y, W - 2 * M, 24, ["Problem: a mistyped total may only be found when the vendor follows up about payment."],
        fill=ORANGE_BG, stroke=ORANGE, color=ORANGE, bold_first=False)

    # ---- AFTER
    y -= 44
    text(c, M, y, "2. WORKFLOW AFTER (the pilot)", 10, "Helvetica-Bold", PINK)
    y -= 10
    bw2, gap2 = 150, 36
    top = [["Staff uploads invoice", "One upload, PDF/PNG/JPG"],
           ["AI reads 4 fields", "Vendor, date, total, tax as JSON"],
           ["Two checks run", "Is the total missing? Is the date in the future?"]]
    for i, s_ in enumerate(top):
        x = M + i * (bw2 + gap2)
        box(c, x, y, bw2, 52, s_)
        if i < 2: arrow(c, x + bw2 + 2, y - 26, x + bw2 + gap2 - 2, y - 26)
    checks_cx = M + 2 * (bw2 + gap2) + bw2 / 2
    y2 = y - 52 - 34                       # top of the second row
    gx, gw = M + 150, 170                  # green box
    ox, ow = M + 2 * (bw2 + gap2) - 20, bw2 + 20   # orange box
    arrow(c, checks_cx - 20, y - 52, gx + gw / 2, y2 + 1, GREEN)
    arrow(c, checks_cx + 10, y - 52, ox + ow / 2, y2 + 1, ORANGE)
    c.setFont("Helvetica-Bold", 7.5)
    c.setFillColor(GREEN); c.drawString(gx + gw / 2 + 6, y - 52 - 17, "both pass")
    c.setFillColor(ORANGE); c.drawString(ox + ow / 2 + 8, y - 52 - 17, "a check fails")
    box(c, gx, y2, gw, 48, ["PROCESSED", "Saved to SQL automatically"], fill=GREEN_BG, stroke=GREEN, color=GREEN)
    box(c, ox, y2, ow, 48, ["NEEDS_HUMAN_REVIEW", "Saved with the reason, shown in the staff queue"],
        fill=ORANGE_BG, stroke=ORANGE, color=ORANGE, size=8)
    y3 = y2 - 48 - 24
    arrow(c, ox + ow / 2, y2 - 48 - 1, ox + ow / 2, y3 + 1, BLUE)
    box(c, ox, y3, ow, 44, ["Staff fixes it: RESOLVED", "Who fixed it and when is recorded"],
        fill=BLUE_BG, stroke=BLUE, color=BLUE, size=8)
    text(c, M, y2 - 6, "Every upload becomes exactly one SQL row, so", 8.5, color=MUTED, width=140)
    text(c, M, y2 - 30, "PROCESSED + NEEDS_HUMAN_REVIEW + RESOLVED = uploads.", 8.5, "Helvetica-Bold", color=MUTED, width=140)
    y = y3 - 44

    # ---- METRIC
    y -= 26
    text(c, M, y, "3. PILOT METRIC, BASELINE AND 30-DAY TARGET", 10, "Helvetica-Bold", PINK)
    y -= 10
    rows = [
        ("Pilot metric", "Touchless rate: share of invoices saved with nobody typing or fixing anything "
                         "(= PROCESSED invoices / all uploads)."),
        ("Baseline", "0% touchless. The brief says staff type every invoice. ASSUMED: about 4 minutes of typing per invoice, "
                     "so 300 invoices a month is about 20 staff hours. Accuracy of hand typing is not measured today (ASSUMED unknown)."),
        ("30-day target", "100-invoice pilot: at least 95% touchless (under 5% need human review) AND over 95% field accuracy."),
        ("Accuracy defined", "Correct fields / 400 (4 fields x 100 invoices). A partner checks each field against the PDF, "
                             "including a random sample of PROCESSED invoices, because the 2 rules cannot catch a wrong but plausible number."),
        ("How it is counted", "SQL: outcome counts and % needing review (queries 1 and 3 in sql/queries.sql)."),
    ]
    lw = 92; tw = W - 2 * M - lw - 14
    for label, body in rows:
        lines = simpleSplit(body, "Helvetica", 8.5, tw)
        h = max(24, len(lines) * 11.5 + 10)
        c.setFillColor(YELLOW_BG if label in ("Pilot metric", "30-day target") else GREY_BG)
        c.setStrokeColor(LINE); c.rect(M, y - h, W - 2 * M, h, fill=1, stroke=1)
        c.setFillColor(INK); c.setFont("Helvetica-Bold", 8.5); c.drawString(M + 7, y - 15, label)
        ty = y - 15
        for ln in lines:
            c.setFont("Helvetica", 8.5); c.drawString(M + lw + 7, ty, ln); ty -= 11.5
        y -= h
    y -= 8
    text(c, M, y, "Test so far: 5 mock invoices built to trigger the rules gave 3 PROCESSED and 2 NEEDS_HUMAN_REVIEW as designed. "
                  "That checks the system works. It is NOT a measurement of the pilot rate.", 8, color=MUTED, width=W - 2 * M)


def page2(c):
    header(c, "Invoice Desk: staff guide",
           "For the person processing invoices. What to do when an invoice is flagged, and when to ask for help.", 2)
    y = H - 100

    text(c, M, y, "1. HOW TO SPOT AN INVOICE THAT NEEDS YOU", 10, "Helvetica-Bold", PINK)
    y -= 10
    cw = (W - 2 * M - 16) / 3
    for i, (label, fill, col, note) in enumerate([
        ("PROCESSED", GREEN_BG, GREEN, "Saved automatically. Nothing to do."),
        ("NEEDS_HUMAN_REVIEW", ORANGE_BG, ORANGE, "Orange. A reason is shown under it. This one is yours."),
        ("RESOLVED", BLUE_BG, BLUE, "Blue. Someone fixed it. Done."),
    ]):
        box(c, M + i * (cw + 8), y, cw, 44, [label, note], fill=fill, stroke=col, color=col, size=8)
    y -= 56
    y = text(c, M, y, "A flagged row also shows MISSING in the Total column if the total could not be read.", 8.5,
             color=MUTED, width=W - 2 * M)

    y -= 8
    text(c, M, y, "2. WHAT TO DO, STEP BY STEP", 10, "Helvetica-Bold", PINK)
    y -= 6
    steps = [
        "Find the orange row and read the reason under the status.",
        "Open the original invoice PDF.",
        "Find the correct value on the PDF (see the table below for what to look for).",
        "Click Fix on that row. Type your name, then the correct total and/or date (as YYYY-MM-DD).",
        "Check the row turned blue (RESOLVED). If a box says Not saved, read it: the invoice is still invalid, so fix what it says.",
    ]
    for i, s in enumerate(steps, 1):
        y -= 8
        c.setFillColor(PINK); c.circle(M + 8, y + 3, 7, fill=1, stroke=0)
        c.setFillColor(white); c.setFont("Helvetica-Bold", 8); c.drawCentredString(M + 8, y + 0.5, str(i))
        y = text(c, M + 24, y, s, 9, width=W - 2 * M - 24, lead=11.5) + 3

    y -= 18
    text(c, M, y, "3. WHAT EACH REASON MEANS", 10, "Helvetica-Bold", PINK)
    y -= 8
    reasons = [
        ("TOTAL_MISSING", "The system could not find a total.",
         "Look for Grand Total, Total Amount or Amount Due. Type that figure, not the Subtotal."),
        ("FUTURE_DATE", "The invoice date is after today.",
         "Often a typo in the year. Check the date printed on the PDF. If the PDF really shows a future date, ask a person (see section 4)."),
        ("EXTRACTION_FAILED", "The file could not be read at all.",
         "Nothing was filled in. Type the date and total from the PDF. If the file will not open, ask a person."),
    ]
    c1, c2 = 100, 150
    c.setFillColor(GREY_BG); c.rect(M, y - 14, W - 2 * M, 14, fill=1, stroke=0)
    c.setFillColor(INK); c.setFont("Helvetica-Bold", 8)
    for xx, t in ((M + 6, "Reason code"), (M + c1 + 6, "What it means"), (M + c1 + c2 + 6, "What you check")):
        c.drawString(xx, y - 10, t)
    y -= 14
    for code, means, check in reasons:
        l1 = simpleSplit(means, "Helvetica", 8.5, c2 - 12)
        l2 = simpleSplit(check, "Helvetica", 8.5, W - 2 * M - c1 - c2 - 12)
        h = max(len(l1), len(l2)) * 11 + 9
        c.setStrokeColor(LINE); c.line(M, y - h, W - M, y - h)
        c.setFillColor(ORANGE); c.setFont("Helvetica-Bold", 8); c.drawString(M + 6, y - 12, code)
        for xx, ls in ((M + c1 + 6, l1), (M + c1 + c2 + 6, l2)):
            ty = y - 12
            for ln in ls:
                c.setFillColor(INK); c.setFont("Helvetica", 8.5); c.drawString(xx, ty, ln); ty -= 11
        y -= h

    y -= 18
    text(c, M, y, "4. WHEN TO HAND IT TO A PERSON (partner or senior)", 10, "Helvetica-Bold", PINK)
    y -= 6
    hand = [
        "You cannot find a total anywhere on the invoice.",
        "The total does not match the items plus tax when you add them up.",
        "The PDF really shows a future date (the vendor may need to send a corrected invoice).",
        "The vendor name looks wrong or unfamiliar.",
        "The upload shows an error message twice, or the page will not load.",
    ]
    for s in hand:
        y -= 3
        c.setFillColor(ORANGE); c.circle(M + 6, y - 4, 2.2, fill=1, stroke=0)
        y = text(c, M + 16, y - 8, s, 9, width=W - 2 * M - 16, lead=11.5) + 2

    y -= 8
    box(c, M, y, W - 2 * M, 52,
        ["Please do not", "Do not upload the same invoice again to fix it: that creates a second record. Use Fix instead.  "
         "Do not guess a number. If you are not sure, hand it over.  During the pilot a partner will also spot-check some PROCESSED invoices."],
        fill=YELLOW_BG, stroke=HexColor("#e0c040"), size=8.5)


if __name__ == "__main__":
    c = canvas.Canvas(str(OUT), pagesize=A4)
    c.setTitle("Pilot Pack - Invoice Extractor Agent")
    page1(c); c.showPage(); page2(c); c.showPage(); c.save()
    print("Wrote", OUT)
