-- One row per uploaded invoice. Every upload gets exactly one row,
-- so the outcome counts always add up to the number of uploads.
CREATE TABLE IF NOT EXISTS invoices (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    filename      TEXT    NOT NULL,
    vendor_name   TEXT,
    invoice_date  TEXT,                 -- ISO date YYYY-MM-DD, NULL if unreadable
    total_amount  REAL,                 -- NULL if the total was not found
    tax_amount    REAL,                 -- NULL if no tax shown (allowed)
    status        TEXT    NOT NULL
                  CHECK (status IN ('PROCESSED', 'NEEDS_HUMAN_REVIEW', 'RESOLVED')),
    review_codes  TEXT,                 -- e.g. 'TOTAL_MISSING,FUTURE_DATE'
    review_reason TEXT,                 -- plain-English reason for staff
    extractor     TEXT    NOT NULL,     -- 'gemini' or 'offline'
    raw_json      TEXT,                 -- exactly what the extractor returned
    created_at    TEXT    NOT NULL DEFAULT (datetime('now')),
    resolved_at   TEXT,
    resolved_by   TEXT
);

CREATE INDEX IF NOT EXISTS idx_invoices_status ON invoices(status);
