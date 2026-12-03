import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import silencedetect

CORPUS = "The packaging guide explains python wheels and installers."

class SilenceDetectTests(unittest.TestCase):
    def test_supported_question_is_answerable(self):
        groups = silencedetect.classify(["Explain python wheels and installers"], CORPUS)
        self.assertEqual(groups["answerable"], ["Explain python wheels and installers"])
        self.assertEqual(groups["silent"], [])

    def test_unknown_topic_is_silent(self):
        groups = silencedetect.classify(["What is the volcano budget?"], CORPUS)
        self.assertEqual(groups["silent"], ["What is the volcano budget?"])

    def test_silent_question_does_not_call_model(self):
        def model(question):
            raise AssertionError("model should not be called")
        result = silencedetect.respond("What is the volcano budget?", CORPUS, model)
        self.assertFalse(result["called"])
        self.assertEqual(result["text"], "silent")

    def test_answerable_question_calls_model(self):
        result = silencedetect.respond("python wheels", CORPUS, lambda question: "wheels")
        self.assertTrue(result["called"])
        self.assertEqual(result["text"], "wheels")

    def test_blank_question_rejected(self):
        with self.assertRaises(ValueError):
            silencedetect.classify(["  "], CORPUS)

if __name__ == "__main__":
    unittest.main()
