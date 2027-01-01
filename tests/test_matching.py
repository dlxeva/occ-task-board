import unittest

from scripts.bot.forms import parse_student_request, parse_volunteer_card
from scripts.bot.matching import match_volunteers, volunteer_fits
from tests.fixtures import COMPLETE_REQUEST, VOLUNTEER_CARD


class MatchingTests(unittest.TestCase):
    def test_vram_and_task_fit(self):
        request = parse_student_request(COMPLETE_REQUEST)
        volunteer = parse_volunteer_card(VOLUNTEER_CARD)
        volunteer["login"] = "gpu-owner"
        self.assertTrue(volunteer_fits(request, volunteer))
        self.assertEqual(match_volunteers(request, [volunteer], "student"), ["gpu-owner"])

    def test_insufficient_vram_does_not_match(self):
        request = parse_student_request(COMPLETE_REQUEST)
        volunteer = parse_volunteer_card(VOLUNTEER_CARD.replace("24 GB", "8 GB"))
        volunteer["login"] = "small-gpu"
        self.assertFalse(volunteer_fits(request, volunteer))
        self.assertEqual(match_volunteers(request, [volunteer], "student"), [])

    def test_requester_is_not_mentioned(self):
        request = parse_student_request(COMPLETE_REQUEST)
        volunteer = parse_volunteer_card(VOLUNTEER_CARD)
        volunteer["login"] = "student"
        self.assertEqual(match_volunteers(request, [volunteer], "student"), [])


if __name__ == "__main__":
    unittest.main()
