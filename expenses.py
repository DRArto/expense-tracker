"""Expense Tracker — Day 7 of a 99-projects series.

An original, dependency-free Python implementation. Track expenses by
category and date, summarise spending, and save/load as JSON.
Money is handled in integer minor units (paise/cents) to avoid float drift.
"""
from __future__ import annotations

import csv
import io
import json
from dataclasses import asdict, dataclass, field
from datetime import date
from pathlib import Path

CATEGORIES = (
    "food", "transport", "housing", "utilities", "health",
    "education", "entertainment", "shopping", "other",
)


def to_minor(amount: float) -> int:
    """Convert a major-unit amount (e.g. 12.50) to minor units (1250)."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    return round(amount * 100)


def fmt(minor: int, symbol: str = "₹") -> str:
    sign = "-" if minor < 0 else ""
    minor = abs(minor)
    return f"{sign}{symbol}{minor // 100}.{minor % 100:02d}"


@dataclass
class Expense:
    title: str
    amount_minor: int
    category: str = "other"
    day: str = field(default_factory=lambda: date.today().isoformat())
    note: str = ""

    def __post_init__(self) -> None:
        self.title = self.title.strip()
        if not self.title:
            raise ValueError("title must not be empty")
        if not isinstance(self.amount_minor, int) or self.amount_minor <= 0:
            raise ValueError("amount_minor must be a positive integer")
        self.category = self.category.strip().lower()
        if self.category not in CATEGORIES:
            raise ValueError(f"unknown category: {self.category}")
        date.fromisoformat(self.day)  # raises ValueError on a bad date

    @classmethod
    def create(cls, title, amount, category="other", day=None, note=""):
        return cls(title, to_minor(amount), category,
                   day or date.today().isoformat(), note)


class ExpenseTracker:
    def __init__(self, symbol: str = "₹") -> None:
        self.symbol = symbol
        self.expenses: list[Expense] = []
        self.budgets: dict[str, int] = {}

    def add(self, expense: Expense) -> Expense:
        self.expenses.append(expense)
        return expense

    def record(self, title, amount, category="other", day=None, note=""):
        return self.add(Expense.create(title, amount, category, day, note))

    def remove(self, index: int) -> Expense:
        return self.expenses.pop(index)

    def total_minor(self, category=None, month=None) -> int:
        return sum(e.amount_minor for e in self._filter(category, month))

    def by_category(self, month=None) -> dict[str, int]:
        totals: dict[str, int] = {}
        for e in self._filter(month=month):
            totals[e.category] = totals.get(e.category, 0) + e.amount_minor
        return dict(sorted(totals.items(), key=lambda kv: -kv[1]))

    def by_month(self) -> dict[str, int]:
        totals: dict[str, int] = {}
        for e in self.expenses:
            totals[e.day[:7]] = totals.get(e.day[:7], 0) + e.amount_minor
        return dict(sorted(totals.items()))

    def top(self, n: int = 5) -> list[Expense]:
        return sorted(self.expenses, key=lambda e: -e.amount_minor)[:n]

    def search(self, text: str) -> list[Expense]:
        needle = text.strip().lower()
        return [e for e in self.expenses
                if needle in e.title.lower() or needle in e.note.lower()]

    def _filter(self, category=None, month=None) -> list[Expense]:
        out = self.expenses
        if category:
            out = [e for e in out if e.category == category.lower()]
        if month:
            out = [e for e in out if e.day.startswith(month)]
        return out

    def set_budget(self, category: str, amount: float) -> None:
        category = category.strip().lower()
        if category not in CATEGORIES:
            raise ValueError(f"unknown category: {category}")
        self.budgets[category] = to_minor(amount)

    def budget_status(self, month: str) -> list[dict]:
        status = []
        for category, limit in sorted(self.budgets.items()):
            spent = self.total_minor(category=category, month=month)
            status.append({"category": category, "spent_minor": spent,
                           "limit_minor": limit,
                           "remaining_minor": limit - spent,
                           "over": spent > limit})
        return status

    def alerts(self, month: str) -> list[dict]:
        over = [s for s in self.budget_status(month) if s["over"]]
        return sorted(over, key=lambda s: s["remaining_minor"])

    def summary(self, month=None) -> str:
        count = len(self._filter(month=month))
        total = fmt(self.total_minor(month=month), self.symbol)
        lines = [f"Total: {total} across {count} expenses"]
        for cat, total in self.by_category(month).items():
            lines.append(f"- {cat}: {fmt(total, self.symbol)}")
        return "\n".join(lines)

    def export_csv(self, path=None) -> str:
        buffer = io.StringIO()
        writer = csv.writer(buffer)
        writer.writerow(["title", "amount", "category", "day", "note"])
        for e in self.expenses:
            writer.writerow([e.title, f"{e.amount_minor / 100:.2f}",
                             e.category, e.day, e.note])
        text = buffer.getvalue()
        if path:
            Path(path).write_text(text, encoding="utf-8")
        return text

    def import_csv(self, path) -> int:
        rows = list(csv.DictReader(io.StringIO(
            Path(path).read_text(encoding="utf-8"))))
        added = 0
        for lineno, row in enumerate(rows, start=2):
            try:
                self.record(row["title"], float(row["amount"]),
                            row["category"], row["day"], row.get("note", ""))
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError(f"bad CSV row at line {lineno}: {exc}") from exc
            added += 1
        return added

    def to_dict(self) -> dict:
        return {"symbol": self.symbol, "budgets": self.budgets,
                "expenses": [asdict(e) for e in self.expenses]}

    @classmethod
    def from_dict(cls, data: dict) -> ExpenseTracker:
        tracker = cls(data.get("symbol", "₹"))
        tracker.expenses = [Expense(**e) for e in data.get("expenses", [])]
        tracker.budgets = {c: int(v) for c, v in data.get("budgets", {}).items()}
        return tracker

    def save(self, path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2),
                              encoding="utf-8")

    @classmethod
    def load(cls, path) -> ExpenseTracker:
        return cls.from_dict(json.loads(Path(path).read_text(encoding="utf-8")))


def demo() -> ExpenseTracker:
    t = ExpenseTracker()
    t.record("Groceries", 1450.50, "food", "2026-12-03", "weekly shop")
    t.record("Metro card", 500, "transport", "2026-12-04")
    t.record("Electricity", 1320, "utilities", "2026-12-10")
    t.record("Lunch with friends", 640.25, "food", "2026-12-12")
    t.record("Gym protein", 1999, "health", "2026-12-15")
    t.record("Movie night", 450, "entertainment", "2026-12-20")
    return t


if __name__ == "__main__":
    tracker = demo()
    print(tracker.summary(month="2026-12"))
    print("Biggest:", tracker.top(1)[0].title,
          fmt(tracker.top(1)[0].amount_minor, tracker.symbol))
