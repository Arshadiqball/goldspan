import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import conflictrag

class ConflictRagTests(unittest.TestCase):
    def test_agreement(self):
        result = conflictrag.resolve([
            {"source": "a", "topic": "port", "value": "open"},
            {"source": "b", "topic": "port", "value": "open"},
        ])
        self.assertEqual(result["kind"], "agree")
        self.assertEqual(result["value"], "open")

    def test_conflict_is_a_table(self):
        result = conflictrag.resolve([
            {"source": "a", "topic": "port", "value": "open"},
            {"source": "b", "topic": "port", "value": "closed"},
        ])
        self.assertEqual(result["kind"], "conflict")
        self.assertEqual(result["table"][1]["value"], "closed")
        self.assertNotIn("value", result)

    def test_mixed_topics_rejected(self):
        with self.assertRaises(ValueError):
            conflictrag.resolve([
                {"source": "a", "topic": "port", "value": "open"},
                {"source": "b", "topic": "disk", "value": "full"},
            ])

    def test_single_statement_rejected(self):
        with self.assertRaises(ValueError):
            conflictrag.resolve([{"source": "a", "topic": "port", "value": "open"}])

if __name__ == "__main__":
    unittest.main()
