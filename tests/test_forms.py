import unittest

from scripts.bot.forms import (
    parse_student_request,
    parse_student_result,
    parse_volunteer_card,
    parse_vram_gb,
    vram_label,
)
from tests.fixtures import COMPLETE_DONE, COMPLETE_REQUEST, INCOMPLETE_REQUEST, VOLUNTEER_CARD


class FormParsingTests(unittest.TestCase):
    def test_complete_student_request(self):
        parsed = parse_student_request(COMPLETE_REQUEST)
        self.assertTrue(parsed["complete"], parsed["missing"])
        self.assertEqual(parsed["task_type"], "run-job")
        self.assertEqual(parsed["vram_gb"], 24)
        self.assertEqual(parsed["deadline"], "2027-01-20")
        self.assertEqual(vram_label(parsed["vram_gb"]), "gpu:24gb")

    def test_incomplete_student_request_lists_missing_fields(self):
        parsed = parse_student_request(INCOMPLETE_REQUEST)
        self.assertFalse(parsed["complete"])
        self.assertIn("what_to_run", parsed["missing"])
        self.assertIn("deadline", parsed["missing"])
        self.assertIn("share_rights", parsed["missing"])

    def test_volunteer_card(self):
        parsed = parse_volunteer_card(VOLUNTEER_CARD)
        self.assertTrue(parsed["complete"], parsed["missing"])
        self.assertIn("run-job", parsed["help_types"])
        self.assertEqual(parsed["vram_gb"], 24)

    def test_result_requires_logs_seed_environment_checksums(self):
        complete = parse_student_result(COMPLETE_DONE)
        self.assertTrue(complete["complete"], complete["missing"])
        incomplete = parse_student_result("/done\nlogs: only logs")
        self.assertFalse(incomplete["complete"])
        self.assertIn("seed", incomplete["missing"])
        self.assertIn("environment", incomplete["missing"])
        self.assertIn("checksums", incomplete["missing"])

    def test_vram_none(self):
        self.assertEqual(parse_vram_gb("不需要 GPU / No GPU"), 0)
        self.assertEqual(vram_label(0), "gpu:none")


if __name__ == "__main__":
    unittest.main()
