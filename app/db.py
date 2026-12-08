"""SQLite helpers. Plain SQL on purpose, so every statement is easy to read."""
import os
import sqlite3
from pathlib import Path

SCHEMA = Path(__file__).resolve().parent.parent / "sql" / "schema.sql"


def db_path() -> str:
    return os.getenv("INVOICE_DB", "invoices.db")


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(db_path())
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.executescript(SCHEMA.read_text())


def insert_invoice(conn, *, filename, fields, status, codes, reason, extractor, raw_json) -> int:
    cur = conn.execute(
        """INSERT INTO invoices
           (filename, vendor_name, invoice_date, total_amount, tax_amount,
            status, review_codes, review_reason, extractor, raw_json)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            filename,
            fields["vendor_name"],
            fields["invoice_date"].isoformat() if fields["invoice_date"] else None,
            fields["total_amount"],
            fields["tax_amount"],
            status, codes, reason, extractor, raw_json,
        ),
    )
    return cur.lastrowid
