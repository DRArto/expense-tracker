# Expense Tracker

Day 7 of a 99-projects series — an original, dependency-free Python
implementation of an expense tracker. No code copied from any reference
repository; the project list was inspiration only.

## Features

- Record expenses by title, amount, category, date and note
- Money stored in integer minor units (paise/cents) — no float drift
- Totals overall, per category and per month, with month/category filters
- Biggest expenses, text search, and a readable summary
- Monthly category budgets with over-budget alerts, worst first
- Save/load the whole tracker (including budgets) as JSON
- CSV export/import round-trip, with line numbers on bad rows

## Run

```bash
python3 expenses.py
python3 -m unittest discover -s tests -v
```

Example output:

```text
Total: ₹6359.75 across 6 expenses
- food: ₹2090.75
- health: ₹1999.00
```

See `examples/sample_expenses.json` for the JSON format.
