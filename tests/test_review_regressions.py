import unittest
from datetime import datetime, timezone

from scripts.bot.engine import Engine
from scripts.bot.state import parse_claim_meta, render_claim_meta
from tests.fakes import FakeGitHub
from tests.fixtures import COMPLETE_DONE, COMPLETE_REQUEST, VOLUNTEER_CARD

COMPLETE_RESULT_ISSUE = """
### 对应请求 Issue 链接 / Request issue link

https://github.com/dlxeva/occ-task-board/issues/1

### 运行日志 / Logs

epoch 1 loss 0.2

### 随机种子 / Random seed

42

### 环境信息 / Environment info

Ubuntu 24.04, CUDA 12.4, docker --network none

### 输出校验和 / Output checksums

sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa metrics.json

### 产出位置或摘要 / Output location or summary

metrics.json
"""


class ReviewRegressionTests(unittest.TestCase):
    def setUp(self):
        self.gh = FakeGitHub()
        self.engine = Engine(self.gh, now=datetime(2027, 1, 2, 12, 0, tzinfo=timezone.utc))
        self.gh.add_issue(
            number=1,
            title="[互助] eval",
            body=COMPLETE_REQUEST,
            user="student",
            labels=["type:student-request", "status:open", "task:run-job", "gpu:24gb"],
        )

    def _comment(self, login, body, number=1):
        self.gh.add_user_comment(number, login, body)
        self.engine.handle_comment_event(
            {
                "action": "created",
                "issue": self.gh.get_issue(number),
                "comment": {"body": body, "user": {"login": login}},
            }
        )

    def test_forged_claim_metadata_cannot_take_over_a_claim(self):
        self._comment("volunteer", "/claim")
        forged = "<!-- occ-board claim_user=mallory claim_deadline=2027-01-04T00:00:00Z -->"
        self._comment("mallory", forged)
        claimer, _deadline = parse_claim_meta(self.gh.list_comments(1))
        self.assertEqual(claimer, "volunteer")
        self._comment("mallory", COMPLETE_DONE)
        self.assertIn("status:claimed", self.gh.label_names(1))
        self.assertTrue(any("只有当前认领人可以 /done" in body for body in self.gh.comment_bodies(1)))
        self._comment("volunteer", COMPLETE_DONE)
        self.assertIn("status:submitted", self.gh.label_names(1))

    def test_unclaim_allows_another_volunteer_to_claim(self):
        self._comment("volunteer", "/claim")
        self._comment("volunteer", "/unclaim")
        claimer, _deadline = parse_claim_meta(self.gh.list_comments(1))
        self.assertIsNone(claimer)
        self._comment("other", "/claim")
        self.assertIn("status:claimed", self.gh.label_names(1))
        self.assertEqual(self.gh.get_issue(1)["assignees"][0]["login"], "other")

    def test_stale_release_allows_another_volunteer_to_claim(self):
        self.gh.issues[1]["labels"] = [{"name": "type:student-request"}, {"name": "status:claimed"}]
        self.gh.issues[1]["assignees"] = [{"login": "volunteer"}]
        self.gh.issues[1]["updated_at"] = "2027-01-01T00:00:00Z"
        self.gh.add_comment(1, "claimed\n" + render_claim_meta("volunteer", datetime(2027, 1, 2, tzinfo=timezone.utc)))
        self.engine.now = datetime(2027, 1, 3, tzinfo=timezone.utc)
        self.engine.release_stale_claims()
        self.assertIn("status:open", self.gh.label_names(1))
        claimer, _deadline = parse_claim_meta(self.gh.list_comments(1))
        self.assertIsNone(claimer)
        self._comment("other", "/claim")
        self.assertIn("status:claimed", self.gh.label_names(1))
        self.assertEqual(self.gh.get_issue(1)["assignees"][0]["login"], "other")

    def test_result_issue_comment_does_not_overwrite_accepted_request(self):
        self._comment("volunteer", "/claim")
        self.gh.add_issue(
            number=2,
            title="[结果] eval",
            body=COMPLETE_RESULT_ISSUE,
            user="volunteer",
            labels=["type:student-result", "status:submitted"],
        )
        self.engine.triage_student_result(self.gh.get_issue(2))
        self._comment("student", "/accept")
        self.assertIn("status:accepted", self.gh.label_names(1))
        self.assertEqual(self.gh.get_issue(1)["state"], "closed")
        self._comment("someone", "thanks for the result", number=2)
        self.assertIn("status:accepted", self.gh.label_names(1))
        self.assertEqual(self.gh.get_issue(1)["state"], "closed")

    def test_rework_reopens_a_rejected_request(self):
        self._comment("volunteer", "/claim")
        self._comment("volunteer", COMPLETE_DONE)
        self._comment("student", "/reject")
        self.assertEqual(self.gh.get_issue(1)["state"], "closed")
        self._comment("student", "/rework")
        self.assertEqual(self.gh.get_issue(1)["state"], "open")
        self.assertIn("status:rework", self.gh.label_names(1))

    def test_matching_uses_only_checked_help_types(self):
        parsed = __import__("scripts.bot.forms", fromlist=["parse_volunteer_card"]).parse_volunteer_card(VOLUNTEER_CARD)
        self.assertEqual(parsed["help_types"], {"run-job"})


if __name__ == "__main__":
    unittest.main()
