import unittest
from datetime import datetime, timezone

from scripts.bot.commands import authorize_command, parse_command
from scripts.bot.engine import Engine
from tests.fakes import FakeGitHub
from tests.fixtures import COMPLETE_DONE, COMPLETE_REQUEST, INCOMPLETE_DONE


class CommandHandlingTests(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.engine = Engine(self.gh, now=datetime(2027, 1, 2, 12, 0, tzinfo=timezone.utc))
        self.issue = self.gh.add_issue(
            number=1,
            title="[互助] eval",
            body=COMPLETE_REQUEST,
            user="student",
            labels=["type:student-request", "status:open", "task:run-job", "gpu:24gb"],
        )

    def _comment(self, login, body):
        self.engine.handle_comment_event(
            {
                "action": "created",
                "issue": self.gh.get_issue(1),
                "comment": {"body": body, "user": {"login": login}},
            }
        )

    def test_parse_command(self):
        command = parse_command("hello\n/claim please\n")
        self.assertIsNotNone(command)
        self.assertEqual(command.name, "claim")

    def test_claim_assigns_and_labels(self):
        self._comment("volunteer", "/claim")
        self.assertIn("status:claimed", self.gh.label_names(1))
        self.assertEqual(self.gh.get_issue(1)["assignees"][0]["login"], "volunteer")
        self.assertTrue(any("occ-board claim_user=volunteer" in body for body in self.gh.comment_bodies(1)))

    def test_requester_cannot_claim_own_request(self):
        self._comment("student", "/claim")
        self.assertIn("status:open", self.gh.label_names(1))
        self.assertTrue(any("不能认领自己的请求" in body for body in self.gh.comment_bodies(1)))

    def test_only_requester_can_accept(self):
        self._comment("volunteer", "/claim")
        self._comment("volunteer", COMPLETE_DONE)
        self.assertIn("status:submitted", self.gh.label_names(1))
        self._comment("volunteer", "/accept")
        self.assertIn("status:submitted", self.gh.label_names(1))
        self.assertNotIn(1, self.gh.closed)
        self.assertTrue(any("只有原请求人可以验收" in body for body in self.gh.comment_bodies(1)))
        self._comment("student", "/accept")
        self.assertIn("status:accepted", self.gh.label_names(1))
        self.assertEqual(self.gh.closed[1], "accepted")

    def test_only_requester_can_reject(self):
        allowed, reason = authorize_command(
            parse_command("/reject"),
            actor="volunteer",
            requester="student",
            claimer="volunteer",
            status="status:submitted",
            issue_kind="student-request",
        )
        self.assertFalse(allowed)
        self.assertIn("原请求人", reason)

    def test_incomplete_done_is_sent_back(self):
        self._comment("volunteer", "/claim")
        self._comment("volunteer", INCOMPLETE_DONE)
        self.assertIn("status:claimed", self.gh.label_names(1))
        self.assertTrue(any("提交不完整" in body for body in self.gh.comment_bodies(1)))

    def test_bot_comments_are_ignored(self):
        self.engine.handle_comment_event(
            {
                "action": "created",
                "issue": self.gh.get_issue(1),
                "comment": {"body": "/claim", "user": {"login": "github-actions[bot]"}},
            }
        )
        self.assertIn("status:open", self.gh.label_names(1))


if __name__ == "__main__":
    unittest.main()
