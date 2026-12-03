import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import clockrag

class ClockRagTests(unittest.TestCase):
    def test_as_of_date_filters_expired_and_future(self):
        chunks = []
        clockrag.add_chunk(chunks, "The port is open", 1, 10)
        clockrag.add_chunk(chunks, "The port is closed", 11, 20)
        hits = clockrag.query(chunks, 12, ["port"])
        self.assertEqual([hit["text"] for hit in hits], ["The port is closed"])

    def test_inclusive_bounds(self):
        chunks = []
        clockrag.add_chunk(chunks, "alpha notes", 5, 5)
        self.assertEqual(len(clockrag.query(chunks, 5, ["alpha"])), 1)
        self.assertEqual(clockrag.query(chunks, 4, ["alpha"]), [])

    def test_all_terms_required(self):
        chunks = []
        clockrag.add_chunk(chunks, "alpha only", 1, 9)
        self.assertEqual(clockrag.query(chunks, 3, ["alpha", "beta"]), [])

    def test_reversed_window_rejected(self):
        with self.assertRaises(ValueError):
            clockrag.add_chunk([], "text", 8, 3)

    def test_empty_terms_rejected(self):
        with self.assertRaises(ValueError):
            clockrag.query([], 1, [])

if __name__ == "__main__":
    unittest.main()
