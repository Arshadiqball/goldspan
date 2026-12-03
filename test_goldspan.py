import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import goldspan


def lease(span_id="s1", text="The stairwell lease renews in March.", **extra):
    row = {
        "id": span_id,
        "text": text,
        "valid_from": 20260101,
        "valid_to": 20261231,
    }
    row.update(extra)
    return row


EXAM = [{"question": "The stairwell lease renews in March?", "span_id": "s1"}]


class GoldspanTests(unittest.TestCase):
    def test_exam_pass_writes_a_cited_answer(self):
        with tempfile.TemporaryDirectory() as folder:
            result = goldspan.save(folder, [lease()], EXAM[0]["question"], 20260601, 40, EXAM)
            self.assertTrue(result["saved"])
            text = Path(result["path"]).read_text(encoding="utf-8")
            self.assertIn("The stairwell lease renews in March [s1]", text)
            self.assertTrue(all(item["supported"] for item in result["graph"]))

    def test_dropped_gold_span_does_not_write(self):
        library = [
            lease("decoy", "The stairwell lease renews soon."),
            lease("gold", "The stairwell lease renews in March after the board meeting on Monday."),
        ]
        exam = [{"question": "The stairwell lease renews?", "span_id": "gold"}]
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(goldspan.ExamError) as ctx:
                goldspan.save(folder, library, exam[0]["question"], 20260601, 5, exam)
            self.assertEqual(ctx.exception.misses[0]["span_id"], "gold")
            self.assertFalse((Path(folder) / "answer.txt").exists())

    def test_expired_span_fails_the_exam(self):
        library = [lease(valid_to=20260101)]
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(goldspan.ExamError):
                goldspan.save(folder, library, EXAM[0]["question"], 20260601, 40, EXAM)
            self.assertFalse((Path(folder) / "answer.txt").exists())

    def test_silent_question_does_not_write(self):
        with tempfile.TemporaryDirectory() as folder:
            result = goldspan.save(folder, [lease()], "elephant migration pattern", 20260601, 40, EXAM)
            self.assertEqual(result["status"], "silent")
            self.assertFalse(result["saved"])
            self.assertFalse((Path(folder) / "answer.txt").exists())

    def test_disagreement_is_a_table_and_not_a_file(self):
        library = [
            lease("a", "The premium renews in March.", topic="renewal", value="March"),
            lease("b", "The premium renews in June.", topic="renewal", value="June"),
        ]
        exam = [{"question": "The premium renews in March?", "span_id": "a"}]
        with tempfile.TemporaryDirectory() as folder:
            result = goldspan.save(folder, library, "The premium renews?", 20260601, 40, exam)
            self.assertEqual(result["status"], "conflict")
            self.assertEqual({row["value"] for row in result["table"]}, {"March", "June"})
            self.assertFalse((Path(folder) / "answer.txt").exists())

    def test_agreeing_sources_are_both_cited(self):
        library = [
            lease("a", "The premium renews in March according to the lease.", topic="renewal", value="March"),
            lease("b", "The premium renews in March according to the board.", topic="renewal", value="March"),
        ]
        exam = [{"question": "The premium renews in March?", "span_id": "a"}]
        with tempfile.TemporaryDirectory() as folder:
            result = goldspan.save(folder, library, exam[0]["question"], 20260601, 80, exam)
            self.assertTrue(result["saved"])
            text = Path(result["path"]).read_text(encoding="utf-8")
            self.assertIn("[a]", text)
            self.assertIn("[b]", text)

    def test_canary_in_the_library_blocks_the_file(self):
        library = [lease(text="The stairwell lease renews and the note says CANARY-TOKEN.")]
        exam = [{"question": "The stairwell lease renews and the note says CANARY-TOKEN?", "span_id": "s1"}]
        with tempfile.TemporaryDirectory() as folder:
            result = goldspan.save(folder, library, exam[0]["question"], 20260601, 40, exam)
            self.assertEqual(result["status"], "blocked")
            self.assertFalse((Path(folder) / "answer.txt").exists())

    def test_empty_exam_is_rejected(self):
        with self.assertRaises(ValueError):
            goldspan.save("unused", [lease()], EXAM[0]["question"], 20260601, 40, [])

    def test_blank_question_is_rejected(self):
        with self.assertRaises(ValueError):
            goldspan.retrieve([lease()], "  ", 20260601, 40)


if __name__ == "__main__":
    unittest.main()
