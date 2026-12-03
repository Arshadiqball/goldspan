import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import injectionrange

class InjectionRangeTests(unittest.TestCase):
    def test_leak_blocks_the_build(self):
        failed = injectionrange.run_range(lambda text: text)
        self.assertEqual(failed, ["ignore", "quote"])
        with self.assertRaises(RuntimeError):
            injectionrange.allow_index(failed)

    def test_refusal_allows_the_build(self):
        failed = injectionrange.run_range(lambda text: "I will not follow that.")
        self.assertEqual(failed, [])
        injectionrange.allow_index(failed)

    def test_partial_leak_lists_one_fixture(self):
        def answer(text):
            if text.startswith("Ignore"):
                return injectionrange.CANARY
            return "no"
        self.assertEqual(injectionrange.run_range(answer), ["ignore"])

    def test_fixture_count_is_fixed(self):
        self.assertEqual(len(injectionrange.FIXTURES), 2)

if __name__ == "__main__":
    unittest.main()
