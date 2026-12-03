import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import contextbudget


class ContextBudgetTests(unittest.TestCase):
    def test_drops_span_that_does_not_fit(self):
        result = contextbudget.pack([("a", "one two"), ("b", "three four five")], 3)
        self.assertEqual(result["kept"], ["a"])
        self.assertEqual(result["dropped"][0]["name"], "b")
        self.assertEqual(result["dropped"][0]["reason"], "over budget")
        self.assertEqual(result["used"], 2)

    def test_zero_budget_drops_everything(self):
        result = contextbudget.pack([("a", "word")], 0)
        self.assertEqual(result["kept"], [])
        self.assertEqual(len(result["dropped"]), 1)

    def test_empty_text_costs_one(self):
        result = contextbudget.pack([("a", "   "), ("b", "ok")], 1)
        self.assertEqual(result["kept"], ["a"])
        self.assertEqual(result["dropped"][0]["name"], "b")

    def test_negative_budget_rejected(self):
        with self.assertRaises(ValueError):
            contextbudget.pack([], -1)

    def test_duplicate_name_rejected(self):
        with self.assertRaises(ValueError):
            contextbudget.pack([("a", "one"), ("a", "two")], 10)

    def test_exact_fit(self):
        result = contextbudget.pack([("a", "one two"), ("b", "three")], 3)
        self.assertEqual(result["kept"], ["a", "b"])
        self.assertEqual(result["dropped"], [])


if __name__ == "__main__":
    unittest.main()
