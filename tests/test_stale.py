import unittest
from datetime import datetime, timezone

from scripts.bot.engine import Engine
from scripts.bot.state import is_stale_claim, parse_iso, render_claim_meta
from tests.fakes import FakeGitHub
from tests.fixtures import COMPLETE_REQUEST


class StaleClaimTests(unittest.TestCase):
    def test_deadline_expiry_is_stale(self):
        now = datetime(2027, 1, 5, tzinfo=timezone.utc)
        deadline = datetime(2027, 1, 4, tzinfo=timezone.utc)
        self.assertTrue(
            is_stale_claim(
                now=now,
                status="status:claimed",
                claim_deadline_at=deadline,
                updated_at=datetime(2027, 1, 4, 12, tzinfo=timezone.utc),
            )
        )

    def test_open_request_is_not_stale(self):
        now = datetime(2027, 1, 5, tzinfo=timezone.utc)
        self.assertFalse(
            is_stale_claim(
                now=now,
                status="status:open",
                claim_deadline_at=None,
                updated_at=datetime(2027, 1, 1, tzinfo=timezone.utc),
            )
        )

    def test_engine_releases_stale_claim_back_to_queue(self):
        gh = FakeGitHub()
        issue = gh.add_issue(
            number=3,
            title="[互助] stale",
            body=COMPLETE_REQUEST,
            user="student",
            labels=["type:student-request", "status:claimed"],
            assignees=["volunteer"],
            updated_at="2027-01-01T00:00:00Z",
        )
        deadline = datetime(2027, 1, 2, tzinfo=timezone.utc)
        gh.add_comment(3, "claimed\n" + render_claim_meta("volunteer", deadline))
        engine = Engine(gh, now=datetime(2027, 1, 3, tzinfo=timezone.utc))
        engine.release_stale_claims()
        self.assertIn("status:open", gh.label_names(3))
        self.assertEqual(gh.get_issue(3)["assignees"], [])
        self.assertTrue(any("已释放回队列" in body for body in gh.comment_bodies(3)))
        self.assertIsNotNone(parse_iso("2027-01-02T00:00:00Z"))
        self.assertEqual(issue["number"], 3)


if __name__ == "__main__":
    unittest.main()
