import unittest
from datetime import datetime, timezone

from scripts.bot.engine import Engine
from tests.fakes import FakeGitHub
from tests.fixtures import COMPLETE_REQUEST, INCOMPLETE_REQUEST, VOLUNTEER_CARD


class TriageTests(unittest.TestCase):
    def test_incomplete_request_asks_for_missing_fields(self):
        gh = FakeGitHub()
        issue = gh.add_issue(
            number=1,
            title="[互助] incomplete",
            body=INCOMPLETE_REQUEST,
            user="student",
            labels=["type:student-request", "status:needs-info"],
        )
        engine = Engine(gh, now=datetime(2027, 1, 2, tzinfo=timezone.utc))
        engine.handle_issue_event({"action": "opened", "issue": issue})
        self.assertIn("status:needs-info", gh.label_names(1))
        self.assertTrue(any("还不完整" in body for body in gh.comment_bodies(1)))

    def test_complete_request_opens_and_mentions_matching_volunteer(self):
        gh = FakeGitHub()
        gh.add_issue(
            number=2,
            title="[志愿者] card",
            body=VOLUNTEER_CARD,
            user="gpu-owner",
            labels=["type:volunteer", "status:available"],
        )
        issue = gh.add_issue(
            number=1,
            title="[互助] eval",
            body=COMPLETE_REQUEST,
            user="student",
            labels=["type:student-request", "status:needs-info"],
        )
        engine = Engine(gh, now=datetime(2027, 1, 2, tzinfo=timezone.utc))
        engine.handle_issue_event({"action": "opened", "issue": issue})
        labels = gh.label_names(1)
        self.assertIn("status:open", labels)
        self.assertIn("task:run-job", labels)
        self.assertIn("gpu:24gb", labels)
        self.assertIn("deadline:2027-01-20", labels)
        self.assertTrue(any("@gpu-owner" in body for body in gh.comment_bodies(1)))

    def test_optional_track_does_not_block_student_flow(self):
        gh = FakeGitHub()
        optional = gh.add_issue(
            number=9,
            title="[公益需求] archive",
            body="need",
            user="org",
            labels=["type:request", "status:blocked"],
        )
        engine = Engine(gh, now=datetime(2027, 1, 2, tzinfo=timezone.utc))
        engine.handle_issue_event({"action": "opened", "issue": optional})
        self.assertTrue(any("不会阻塞学生互助请求" in body for body in gh.comment_bodies(9)))


if __name__ == "__main__":
    unittest.main()
