# 3-minute demo video script

Record with Loom (free) or any screen recorder, upload to YouTube as "Unlisted", paste the link in `README.md`.
Speak in your own words. The text below is a guide, not something to read out.

**Before recording (2 minutes):**

```bash
rm -f invoices.db                 # start with an empty database (Windows: del invoices.db)
export INVOICE_TODAY=2026-12-07   # Windows PowerShell: $env:INVOICE_TODAY="2026-12-07"
uvicorn app.main:app              # leave running, open http://127.0.0.1:8000
```

Have these ready in tabs: the browser page `http://127.0.0.1:8000`, a terminal in the project folder, and `sample_invoices/invoice_1_clean_acme.pdf` open in a PDF viewer.

| Time | Show | Say (roughly) |
|------|------|---------------|
| **0:00–0:30** | Slide or the Pilot Pack page 1 (before-workflow) | "Accounting staff type invoice figures by hand into Tally. A mistyped total is only found when the vendor chases payment. I built an upload service that reads the invoice with AI, checks two rules, and saves it to SQL, so staff only look at risky invoices." |
| **0:30–1:35** | Open `invoice_1_clean_acme.pdf` briefly, point at the total. Then on the browser page upload it. Then in the terminal run `python scripts/show_sql.py` (or the `/invoices` URL) | "A normal invoice. I upload it. The AI returns vendor, date, total and tax. Both checks pass, so it is saved as PROCESSED. Here is the SQL row: same total as the PDF, 11,800." Also upload `invoice_2_messy_lakshmi.pdf` and `invoice_5_tax_exempt.pdf`: "A messy layout with a day-first date, and a tax-exempt one with no tax. Both still process." |
| **1:35–2:30** | Upload `invoice_3_missing_total.pdf`. Show the orange row and the reason. Click **Fix**, enter your name and a total. Then upload `invoice_4_future_date.pdf` and show its reason | "Now an exception. This invoice has no total, so the system does not guess. It saves it as NEEDS_HUMAN_REVIEW with the reason. This is what staff see. They open the PDF, click Fix, type the total, and the row becomes RESOLVED with their name recorded. This one has a date in 2027. Same idea: flagged, with the reason." |
| **2:30–3:00** | Terminal: `python scripts/show_sql.py`, pause on query 1 (outcome counts) and query 2 (review queue) | "Five uploads: three PROCESSED, one RESOLVED after a fix, one still waiting for review. Five equals five, nothing lost. For the pilot I would measure the touchless rate, with a target of over 95% and over 95% accuracy checked by a partner. One limit: the two rules cannot catch a wrong but plausible number, so a partner spot-checks processed invoices." |

**Tips**

- If you have a Gemini key, set `GEMINI_API_KEY` before starting the server so the video shows the real AI extraction, and say so. If you don't, say clearly that the demo uses the offline text reader and that Gemini is the production extractor.
- If an upload fails during recording, stop and re-record; do not edit around it.
- After the fix, the counts will read PROCESSED 3, RESOLVED 1, NEEDS_HUMAN_REVIEW 1 (the future-date invoice). That is correct; say it out loud.
- Keep it under 3:00.
