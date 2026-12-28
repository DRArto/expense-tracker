import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from expenses import Expense, ExpenseTracker, demo, fmt, to_minor


class TestExpenses(unittest.TestCase):
    def test_money_helpers(self):
        self.assertEqual(to_minor(12.50), 1250)
        self.assertEqual(fmt(1250), "₹12.50")
        self.assertEqual(fmt(-505), "-₹5.05")
        with self.assertRaises(ValueError):
            to_minor(0)

    def test_validation(self):
        with self.assertRaises(ValueError):
            Expense("", 100)
        with self.assertRaises(ValueError):
            Expense("X", 0)
        with self.assertRaises(ValueError):
            Expense("X", 100, "luxury")
        with self.assertRaises(ValueError):
            Expense("X", 100, "food", "28-12-2026")

    def test_totals_and_filters(self):
        t = demo()
        self.assertEqual(t.total_minor(month="2026-12"), 635975)
        self.assertEqual(t.total_minor(category="food"), 209075)
        self.assertEqual(t.by_month(), {"2026-12": 635975})
        self.assertEqual(list(t.by_category())[0], "food")

    def test_top_search_remove(self):
        t = demo()
        self.assertEqual(t.top(1)[0].title, "Gym protein")
        self.assertEqual([e.title for e in t.search("weekly")], ["Groceries"])
        removed = t.remove(0)
        self.assertEqual(removed.title, "Groceries")
        self.assertEqual(len(t.expenses), 5)

    def test_json_round_trip(self):
        t = demo()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "expenses.json"
            t.save(path)
            loaded = ExpenseTracker.load(path)
        self.assertEqual(loaded.total_minor(), t.total_minor())
        self.assertEqual(loaded.expenses[0].title, "Groceries")


if __name__ == "__main__":
    unittest.main()
