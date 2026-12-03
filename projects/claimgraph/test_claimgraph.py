import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import claimgraph


class ClaimGraphTests(unittest.TestCase):
    def test_span_marks_claim_supported(self):
        graph = claimgraph.annotate([("Rain fell", "report p.2")])
        self.assertTrue(graph[0]["supported"])
        self.assertEqual(claimgraph.unsupported(graph), [])

    def test_missing_span_stays_unsupported(self):
        graph = claimgraph.annotate([("Rain fell", None), ("Wind rose", "  ")])
        self.assertEqual(claimgraph.unsupported(graph), ["Rain fell", "Wind rose"])

    def test_empty_claim_rejected(self):
        with self.assertRaises(ValueError):
            claimgraph.annotate([("  ", "p.1")])

    def test_split_drops_blank_pieces(self):
        self.assertEqual(claimgraph.split_claims("Alpha.  . Beta."), ["Alpha", "Beta"])

    def test_mixed_answer(self):
        graph = claimgraph.annotate(
            [("Supported bit", "notes.md:3"), ("Guess", None)]
        )
        self.assertEqual(claimgraph.unsupported(graph), ["Guess"])


if __name__ == "__main__":
    unittest.main()
