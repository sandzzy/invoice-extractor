"""Invoice extractor API.

GET  /                            simple staff page (upload, review queue, fix)
POST /upload                      upload a PDF/PNG/JPG -> extracted fields + status
GET  /invoices                    all invoices (optional ?status=NEEDS_HUMAN_REVIEW)
GET  /review-queue                just the invoices a person must check
GET  /summary                     outcome counts (they add up to the upload count)
POST /invoices/{id}/resolve       staff types the correct values and closes the item

Run:  uvicorn app.main:app --reload     then open http://127.0.0.1:8000/docs
"""
import json
from contextlib import asynccontextmanager
from datetime import datetime

from pathlib import Path

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel

from . import db, extractor, validation
from .normalize import clean_extraction, parse_amount, parse_date

ALLOWED_TYPES = {"application/pdf", "image/png", "image/jpeg"}
MAX_BYTES = 10 * 1024 * 1024


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(title="Invoice Extractor Agent", lifespan=lifespan)


@app.get("/", include_in_schema=False)
def home():
    """Simple staff page: upload, see the queue, fix flagged invoices."""
    return FileResponse(Path(__file__).parent / "static" / "index.html")


def _row(r) -> dict:
    return dict(r)


@app.post("/upload")
async def upload(file: UploadFile = File(...)):
    mime = file.content_type or ""
    if mime not in ALLOWED_TYPES:
        raise HTTPException(415, f"Unsupported file type '{mime}'. Upload a PDF, PNG or JPG.")
    data = await file.read()
    if not data:
        raise HTTPException(400, "The uploaded file is empty.")
    if len(data) > MAX_BYTES:
        raise HTTPException(413, "File is larger than 10 MB.")

    # 1. Extract. If extraction itself fails we still save a row, flagged for a
    #    person, so no upload is ever lost or uncounted.
    extraction_error = None
    try:
        raw, used = extractor.extract(data, mime)
    except Exception as exc:  # noqa: BLE001 - any failure must end in a saved row
        raw, used = {k: None for k in extractor.FIELDS}, extractor.choose_extractor()
        extraction_error = f"{type(exc).__name__}: {exc}"

    # 2. Clean the values, 3. apply the two rules.
    fields = clean_extraction(raw)
    status, codes, reason = validation.validate(fields["total_amount"], fields["invoice_date"])
    if extraction_error:
        status = validation.NEEDS_HUMAN_REVIEW
        codes = ",".join(filter(None, [codes, "EXTRACTION_FAILED"]))
        reason = f"Automatic reading failed ({extraction_error}). " + (reason or "Enter all values by hand.")

    # 4. Save to SQL.
    with db.get_conn() as conn:
        new_id = db.insert_invoice(
            conn, filename=file.filename or "unnamed", fields=fields, status=status,
            codes=codes, reason=reason, extractor=used,
            raw_json=json.dumps(raw, default=str),
        )
        row = conn.execute("SELECT * FROM invoices WHERE id = ?", (new_id,)).fetchone()
    return _row(row)


@app.get("/invoices")
def list_invoices(status: str | None = None):
    sql, args = "SELECT * FROM invoices", ()
    if status:
        sql, args = sql + " WHERE status = ?", (status,)
    with db.get_conn() as conn:
        return [_row(r) for r in conn.execute(sql + " ORDER BY id", args)]


@app.get("/review-queue")
def review_queue():
    return list_invoices(status=validation.NEEDS_HUMAN_REVIEW)


@app.get("/summary")
def summary():
    with db.get_conn() as conn:
        rows = conn.execute("SELECT status, COUNT(*) AS n FROM invoices GROUP BY status").fetchall()
    counts = {r["status"]: r["n"] for r in rows}
    total = sum(counts.values())
    needing = counts.get(validation.NEEDS_HUMAN_REVIEW, 0)
    resolved = counts.get(validation.RESOLVED, 0)
    return {
        "total_uploads": total,
        "by_status": counts,
        "pct_needing_human_review": round(100 * (needing + resolved) / total, 1) if total else 0.0,
    }


class Resolution(BaseModel):
    resolved_by: str
    vendor_name: str | None = None
    invoice_date: str | None = None
    total_amount: str | float | None = None
    tax_amount: str | float | None = None


@app.post("/invoices/{invoice_id}/resolve")
def resolve(invoice_id: int, body: Resolution):
    with db.get_conn() as conn:
        row = conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
        if row is None:
            raise HTTPException(404, "Invoice not found.")
        if row["status"] != validation.NEEDS_HUMAN_REVIEW:
            raise HTTPException(409, f"Invoice is {row['status']}, not waiting for review.")

        new_total = parse_amount(body.total_amount) if body.total_amount is not None else row["total_amount"]
        new_date = parse_date(body.invoice_date) if body.invoice_date else (
            parse_date(row["invoice_date"]))
        # Staff must leave the invoice valid, otherwise it is not resolved.
        status, codes, reason = validation.validate(new_total, new_date)
        if status != validation.PROCESSED:
            raise HTTPException(422, f"Still invalid: {reason}")

        conn.execute(
            """UPDATE invoices SET vendor_name = COALESCE(?, vendor_name),
                   invoice_date = ?, total_amount = ?,
                   tax_amount = COALESCE(?, tax_amount),
                   status = 'RESOLVED', resolved_at = ?, resolved_by = ?
               WHERE id = ?""",
            (body.vendor_name, new_date.isoformat() if new_date else None, new_total,
             parse_amount(body.tax_amount), datetime.now().isoformat(timespec="seconds"),
             body.resolved_by, invoice_id),
        )
        row = conn.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()
    return _row(row)
