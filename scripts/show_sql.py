"""Run every query in sql/queries.sql and print the results as tables.

Use this in the demo video if you don't have the sqlite3 command installed.
    python scripts/show_sql.py            (uses INVOICE_DB or invoices.db)
"""
import os
import sqlite3
from pathlib import Path

db = os.getenv("INVOICE_DB", "invoices.db")
sql = (Path(__file__).resolve().parent.parent / "sql" / "queries.sql").read_text()
conn = sqlite3.connect(db)

for block in [b.strip() for b in sql.split(";") if b.strip()]:
    title = next((ln[2:].strip() for ln in block.splitlines() if ln.startswith("--") and ln[2:].strip()
                  and not ln.startswith("-- Queries") and "sqlite3" not in ln), "")
    query = "\n".join(ln for ln in block.splitlines() if not ln.strip().startswith("--")).strip()
    if not query:
        continue
    cur = conn.execute(query)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    print(f"\n=== {title} ===")
    widths = [max(len(str(x)) for x in [c] + [r[i] for r in rows]) for i, c in enumerate(cols)]
    print("  ".join(c.ljust(w) for c, w in zip(cols, widths)))
    print("  ".join("-" * w for w in widths))
    for r in rows:
        print("  ".join(str(x).ljust(w) for x, w in zip(r, widths)))
