-- Queries used in the demo video. Run with:
--   sqlite3 invoices.db < sql/queries.sql

-- 1. Outcome counts (must add up to the number of uploads)
SELECT status, COUNT(*) AS invoices
FROM invoices
GROUP BY status
UNION ALL
SELECT 'TOTAL UPLOADS', COUNT(*) FROM invoices;

-- 2. The review queue: what staff must look at, oldest first, with the reason
SELECT id, filename, vendor_name, invoice_date, total_amount, review_codes, review_reason
FROM invoices
WHERE status = 'NEEDS_HUMAN_REVIEW'
ORDER BY created_at, id;

-- 3. Pilot metric: share of invoices needing human review (target < 5%)
SELECT ROUND(100.0 * SUM(CASE WHEN status != 'PROCESSED' THEN 1 ELSE 0 END) / COUNT(*), 1)
       AS pct_needing_review
FROM invoices;

-- 4. Why were invoices flagged? Counts per rule, an invoice can hit both
SELECT 'TOTAL_MISSING' AS rule, COUNT(*) AS invoices FROM invoices WHERE review_codes LIKE '%TOTAL_MISSING%'
UNION ALL
SELECT 'FUTURE_DATE',            COUNT(*)              FROM invoices WHERE review_codes LIKE '%FUTURE_DATE%';

-- 5. Auto-processed invoices
SELECT id, filename, vendor_name, invoice_date, total_amount, tax_amount
FROM invoices
WHERE status = 'PROCESSED'
ORDER BY id;
