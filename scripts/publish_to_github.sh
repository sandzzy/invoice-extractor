#!/usr/bin/env bash
# Create a clean commit history and push to a NEW, EMPTY GitHub repository.
# Usage:  bash scripts/publish_to_github.sh https://github.com/YOUR-USERNAME/invoice-extractor-agent.git
# Commits use YOUR git identity. Set it first if you have not:
#   git config --global user.name  "Your Name"
#   git config --global user.email "you@example.com"
set -euo pipefail
REMOTE="${1:?Pass the new repo URL, e.g. https://github.com/YOUR-USERNAME/invoice-extractor-agent.git}"
cd "$(dirname "$0")/.."
[ -d .git ] || git init -q -b main
git add requirements.txt .gitignore .env.example LICENSE sql app/__init__.py app/db.py app/normalize.py app/validation.py
git commit -q -m "Add schema, SQL queries, value cleaning and the two review rules"
git add app/extractor.py app/main.py app/static sample_invoices scripts/make_sample_invoices.py scripts/show_sql.py
git commit -q -m "Add Gemini and offline extractors, upload API, staff page, five sample invoices"
git add tests .github
git commit -q -m "Add 35 tests and a GitHub Actions workflow"
git add -A
git commit -q -m "Add README with Engineering and AI Log, Pilot Pack, demo script and screenshots"
git remote remove origin 2>/dev/null || true
git remote add origin "$REMOTE"
git push -u origin main
echo "Done. Open $REMOTE in a private/incognito window to check it is public."
