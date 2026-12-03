import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import citationcompiler

class CitationCompilerTests(unittest.TestCase):
    def test_resolved_markers_build(self):
        text = citationcompiler.build([("Rain fell", "s1")], {"s1": "p.2"})
        self.assertEqual(text, "Rain fell [s1]")

    def test_missing_marker_is_build_error(self):
        with self.assertRaises(citationcompiler.BuildError) as ctx:
            citationcompiler.build([("Rain fell", "missing"), ("Wind rose", "s1")], {"s1": "p.3"})
        self.assertEqual(ctx.exception.claims, ["Rain fell"])

    def test_blank_span_is_build_error(self):
        with self.assertRaises(citationcompiler.BuildError):
            citationcompiler.build([("Rain fell", "s1")], {"s1": "  "})

    def test_none_marker_is_build_error(self):
        with self.assertRaises(citationcompiler.BuildError):
            citationcompiler.build([("Guess", None)], {})

    def test_empty_claim_list_rejected(self):
        with self.assertRaises(ValueError):
            citationcompiler.build([], {})

if __name__ == "__main__":
    unittest.main()
