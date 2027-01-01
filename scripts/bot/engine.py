"""Board state machine. All decisions are rule-based."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Protocol

from .commands import authorize_command, current_status, parse_command
from .constants import LABEL_SPECS
from .forms import (
    deadline_label,
    parse_student_request,
    parse_student_result,
    parse_volunteer_card,
    vram_label,
)
from .llm import maybe_reword
from .matching import match_volunteers
from .messages import (
    HELP_TEXT,
    accepted_comment,
    claimed_comment,
    missing_fields_comment,
    opened_comment,
    optional_track_comment,
    pr_notice_comment,
    rejected_comment,
    result_incomplete_comment,
    rework_comment,
    stale_release_comment,
    submitted_comment,
    volunteer_registered_comment,
)
from .safety import as_untrusted_text, is_bot_login, sanitize_login
from .state import (
    claim_deadline,
    isoformat,
    is_stale_claim,
    parse_claim_meta,
    parse_iso,
    render_claim_meta,
    render_claim_release_meta,
)
from .stats import collect_stats, render_stats_comment


class BoardClient(Protocol):
    def get_issue(self, number: int) -> dict: ...
    def list_issues(self, *, state: str = "all", labels: str | None = None) -> list[dict]: ...
    def list_comments(self, number: int) -> list[dict]: ...
    def add_comment(self, number: int, body: str) -> Any: ...
    def add_labels(self, number: int, labels: list[str]) -> Any: ...
    def remove_label(self, number: int, label: str) -> None: ...
    def set_status(self, number: int, status: str, current_labels: list[str]) -> None: ...
    def assign(self, number: int, login: str) -> bool: ...
    def unassign(self, number: int, login: str) -> None: ...
    def close_issue(self, number: int, reason: str) -> None: ...
    def reopen_issue(self, number: int) -> None: ...
    def ensure_labels(self, names: list[str]) -> None: ...
    def create_issue(self, title: str, body: str, labels: list[str]) -> dict: ...
    def list_pull_files(self, number: int) -> list[dict]: ...


def issue_labels(issue: dict) -> list[str]:
    labels = []
    for item in issue.get("labels") or []:
        if isinstance(item, str):
            labels.append(item)
        elif isinstance(item, dict) and item.get("name"):
            labels.append(str(item["name"]))
    return labels


def issue_kind(issue: dict) -> str:
    labels = issue_labels(issue)
    title = as_untrusted_text(issue.get("title"))
    mapping = (
        ("type:student-request", "student-request"),
        ("type:volunteer", "volunteer"),
        ("type:student-result", "student-result"),
        ("type:stats", "stats"),
        ("type:unit", "unit"),
        ("type:request", "optional"),
        ("type:result", "optional"),
        ("type:dispute", "optional"),
    )
    for label, kind in mapping:
        if label in labels:
            return kind
    if title.startswith("[互助]"):
        return "student-request"
    if title.startswith("[志愿者]"):
        return "volunteer"
    if title.startswith("[结果]"):
        return "student-result"
    if title.startswith("[单元]"):
        return "unit"
    if title.startswith("[公益"):
        return "optional"
    return "unknown"


def actor_login(user: dict | None) -> str:
    if not user:
        return ""
    return as_untrusted_text(user.get("login"))


class Engine:
    def __init__(self, client: BoardClient, now: datetime | None = None):
        self.client = client
        self.now = now or datetime.now(timezone.utc)

    def bootstrap_labels(self) -> None:
        self.client.ensure_labels(list(LABEL_SPECS))

    def handle_event(self, event_name: str, payload: dict) -> None:
        self.bootstrap_labels()
        if event_name in {"issues"}:
            self.handle_issue_event(payload)
        elif event_name == "issue_comment":
            self.handle_comment_event(payload)
        elif event_name == "pull_request":
            self.handle_pull_request_event(payload)
        elif event_name in {"schedule", "workflow_dispatch"}:
            self.handle_schedule(payload)
        else:
            return

    def handle_issue_event(self, payload: dict) -> None:
        action = payload.get("action")
        issue = payload.get("issue") or {}
        if "pull_request" in issue:
            return
        if action not in {"opened", "edited", "reopened"}:
            return
        kind = issue_kind(issue)
        if kind == "student-request":
            self.triage_student_request(issue, announce=action != "edited" or current_status(issue_labels(issue)) in {None, "status:needs-info"})
        elif kind == "volunteer":
            self.triage_volunteer(issue)
        elif kind == "student-result":
            self.triage_student_result(issue)
        elif kind in {"optional", "unit"}:
            if action == "opened":
                self.client.add_comment(int(issue["number"]), optional_track_comment())

    def handle_comment_event(self, payload: dict) -> None:
        if payload.get("action") != "created":
            return
        comment = payload.get("comment") or {}
        issue = payload.get("issue") or {}
        if "pull_request" in issue:
            self.handle_pr_comment(issue, comment)
            return
        login = actor_login(comment.get("user"))
        if is_bot_login(login):
            return
        command = parse_command(comment.get("body"))
        if command is None:
            if issue_kind(issue) == "student-result":
                self.triage_student_result(issue)
            return
        self.handle_command(issue, comment, command)

    def handle_pr_comment(self, issue: dict, comment: dict) -> None:
        login = actor_login(comment.get("user"))
        if is_bot_login(login):
            return
        command = parse_command(comment.get("body"))
        if command and command.name == "help":
            self.client.add_comment(int(issue["number"]), HELP_TEXT)

    def handle_pull_request_event(self, payload: dict) -> None:
        action = payload.get("action")
        pr = payload.get("pull_request") or {}
        number = int(pr.get("number") or payload.get("number") or 0)
        if not number or action not in {"opened", "reopened", "synchronize"}:
            return
        sensitive = False
        try:
            files = self.client.list_pull_files(number)
        except Exception:
            files = []
        for item in files:
            path = as_untrusted_text(item.get("filename"))
            if path.startswith(".github/workflows/") or path.startswith("scripts/bot/"):
                sensitive = True
                break
        if action == "opened":
            self.client.add_comment(number, pr_notice_comment(sensitive))

    def handle_schedule(self, payload: dict) -> None:
        self.release_stale_claims()
        stamp = isoformat(self.now)
        # Post stats on the 00:00 UTC window or when manually dispatched.
        if payload.get("force_stats") or self.now.hour == 0:
            self.post_stats(stamp)

    def triage_student_request(self, issue: dict, announce: bool = True) -> None:
        number = int(issue["number"])
        parsed = parse_student_request(issue.get("body"))
        labels = issue_labels(issue)
        extra = ["type:student-request", f"task:{parsed['task_type']}", vram_label(parsed["vram_gb"])]
        dlabel = deadline_label(parsed.get("deadline"))
        if dlabel:
            extra.append(dlabel)
        self.client.ensure_labels(extra)
        self.client.add_labels(number, extra)
        if not parsed["complete"]:
            self.client.set_status(number, "status:needs-info", labels + extra)
            self.client.add_labels(number, ["needs-info"])
            if announce:
                text = missing_fields_comment(parsed["missing"], parsed["secret_like"])
                self.client.add_comment(number, maybe_reword("missing student request fields", text, issue.get("body") or ""))
            return
        self.client.remove_label(number, "needs-info")
        status = current_status(labels)
        if status in {None, "status:needs-info", "status:blocked"}:
            self.client.set_status(number, "status:open", labels + extra)
            mentions = self._match_for_request(parsed, actor_login(issue.get("user")))
            if announce:
                text = opened_comment(parsed["task_type"], vram_label(parsed["vram_gb"]), parsed.get("deadline"), mentions)
                self.client.add_comment(number, maybe_reword("request opened", text, issue.get("body") or ""))

    def triage_volunteer(self, issue: dict) -> None:
        number = int(issue["number"])
        parsed = parse_volunteer_card(issue.get("body"))
        labels = issue_labels(issue)
        extra = ["type:volunteer", vram_label(parsed["vram_gb"])]
        self.client.ensure_labels(extra)
        self.client.add_labels(number, extra)
        if not parsed["complete"]:
            self.client.set_status(number, "status:needs-info", labels + extra)
            self.client.add_comment(number, missing_fields_comment(parsed["missing"], parsed["secret_like"]))
            return
        self.client.set_status(number, "status:available", labels + extra)
        self.client.add_comment(number, volunteer_registered_comment())

    def triage_student_result(self, issue: dict) -> None:
        parsed = parse_student_result(issue.get("body"))
        number = int(issue["number"])
        if not parsed["complete"]:
            self.client.add_comment(number, result_incomplete_comment(parsed["missing"], parsed["secret_like"]))
            self.client.set_status(number, "status:needs-info", issue_labels(issue))
            return
        request_number = parsed.get("request_number")
        if not request_number:
            self.client.add_comment(number, result_incomplete_comment(["request_link"], False))
            return
        request = self.client.get_issue(int(request_number))
        if issue_kind(request) != "student-request":
            self.client.add_comment(number, "对应 Issue 不是学生互助请求。 / Linked issue is not a student request.")
            return
        submitter = actor_login(issue.get("user"))
        comments = self.client.list_comments(int(request_number))
        claimer, _deadline = parse_claim_meta(comments)
        assignees = [actor_login(item) for item in request.get("assignees") or []]
        if claimer and submitter != claimer and submitter not in assignees:
            self.client.add_comment(number, "只有当前认领人可以提交该请求的结果。 / Only the current claimer can submit this result.")
            return
        if not self._can_mark_submitted(request):
            self.client.add_comment(
                number,
                "对应请求当前不接受新的提交，已接受或已拒绝的决定不会被结果评论改写。 / "
                "The linked request is not awaiting a submission; accepted or rejected decisions are not overwritten.",
            )
            return
        self._mark_submitted(request, submitter)
        self.client.add_comment(number, submitted_comment(submitter))

    def handle_command(self, issue: dict, comment: dict, command) -> None:
        number = int(issue["number"])
        kind = issue_kind(issue)
        labels = issue_labels(issue)
        status = current_status(labels)
        requester = actor_login(issue.get("user"))
        actor = actor_login(comment.get("user"))
        comments = self.client.list_comments(number)
        claimer, _deadline = parse_claim_meta(comments)
        if not claimer:
            assignees = [sanitize_login(actor_login(item)) for item in issue.get("assignees") or []]
            claimer = next((item for item in assignees if item), None)
        allowed, reason = authorize_command(
            command,
            actor=actor,
            requester=requester,
            claimer=claimer,
            status=status,
            issue_kind=kind,
        )
        if command.name == "help":
            self.client.add_comment(number, HELP_TEXT)
            return
        if not allowed:
            self.client.add_comment(number, reason)
            return
        if command.name == "claim":
            self._do_claim(issue, actor)
        elif command.name == "unclaim":
            self._do_unclaim(issue, actor)
        elif command.name == "done":
            self._do_done(issue, comment, actor)
        elif command.name == "accept":
            self._do_accept(issue)
        elif command.name == "reject":
            self._do_reject(issue)
        elif command.name == "rework":
            self._do_rework(issue)

    def _do_claim(self, issue: dict, actor: str) -> None:
        number = int(issue["number"])
        parsed = parse_student_request(issue.get("body")) if issue_kind(issue) == "student-request" else {"deadline": None}
        deadline = claim_deadline(self.now, parsed.get("deadline"))
        assigned = self.client.assign(number, actor)
        self.client.set_status(number, "status:claimed", issue_labels(issue))
        meta = render_claim_meta(actor, deadline)
        note = claimed_comment(actor, isoformat(deadline), meta)
        if not assigned:
            note += "\n\n未能写入 GitHub assignee（对方可能还不是协作者），认领仍以本评论和标签为准。 / Could not set the GitHub assignee; the claim is still recorded by this comment and labels."
        self.client.add_comment(number, note)

    def _do_unclaim(self, issue: dict, actor: str) -> None:
        number = int(issue["number"])
        self.client.unassign(number, actor)
        self.client.set_status(number, "status:open", issue_labels(issue))
        self.client.add_comment(
            number,
            f"@{sanitize_login(actor) or 'unknown'} 已取消认领，请求回到开放队列。 / unclaimed; the request is open again.\n"
            f"{render_claim_release_meta()}",
        )

    def _do_done(self, issue: dict, comment: dict, actor: str) -> None:
        parsed = parse_student_result(comment.get("body"))
        if not parsed["complete"]:
            self.client.add_comment(int(issue["number"]), result_incomplete_comment(parsed["missing"], parsed["secret_like"]))
            return
        self._mark_submitted(issue, actor)

    def _can_mark_submitted(self, request: dict) -> bool:
        if request.get("state") == "closed":
            return False
        status = current_status(issue_labels(request))
        return status in {"status:claimed", "status:rework"}

    def _mark_submitted(self, request: dict, submitter: str) -> None:
        if not self._can_mark_submitted(request):
            return
        number = int(request["number"])
        self.client.set_status(number, "status:submitted", issue_labels(request))
        self.client.add_comment(number, submitted_comment(submitter))

    def _do_accept(self, issue: dict) -> None:
        number = int(issue["number"])
        self.client.set_status(number, "status:accepted", issue_labels(issue))
        self.client.add_comment(number, accepted_comment())
        self.client.close_issue(number, "accepted")

    def _do_reject(self, issue: dict) -> None:
        number = int(issue["number"])
        self.client.set_status(number, "status:rejected", issue_labels(issue))
        self.client.add_comment(number, rejected_comment())
        self.client.close_issue(number, "rejected")

    def _do_rework(self, issue: dict) -> None:
        number = int(issue["number"])
        comments = self.client.list_comments(number)
        claimer, _deadline = parse_claim_meta(comments)
        next_status = "status:rework" if claimer else "status:open"
        if issue.get("state") == "closed":
            self.client.reopen_issue(number)
        self.client.set_status(number, next_status, issue_labels(issue))
        self.client.add_comment(number, rework_comment())

    def _match_for_request(self, parsed: dict, requester: str) -> list[str]:
        cards = []
        for issue in self.client.list_issues(state="open", labels="type:volunteer"):
            card = parse_volunteer_card(issue.get("body"))
            card["login"] = actor_login(issue.get("user"))
            cards.append(card)
        return match_volunteers(parsed, cards, requester)

    def release_stale_claims(self) -> None:
        for issue in self.client.list_issues(state="open", labels="type:student-request"):
            labels = issue_labels(issue)
            status = current_status(labels)
            comments = self.client.list_comments(int(issue["number"]))
            claimer, deadline = parse_claim_meta(comments)
            updated = parse_iso(as_untrusted_text(issue.get("updated_at")))
            if is_stale_claim(now=self.now, status=status, claim_deadline_at=deadline, updated_at=updated):
                if claimer:
                    self.client.unassign(int(issue["number"]), claimer)
                self.client.set_status(int(issue["number"]), "status:open", labels)
                self.client.add_comment(
                    int(issue["number"]),
                    stale_release_comment(claimer) + "\n" + render_claim_release_meta(),
                )

    def post_stats(self, stamp: str) -> None:
        issues = []
        for issue in self.client.list_issues(state="all", labels="type:student-request"):
            comments = self.client.list_comments(int(issue["number"]))
            record = {
                "labels": issue_labels(issue),
                "created_at": issue.get("created_at"),
                "claimed_at": _first_comment_time(comments, "已认领"),
                "submitted_at": _first_comment_time(comments, "提交字段齐全"),
                "accepted_at": _first_comment_time(comments, "原请求人已接受"),
            }
            issues.append(record)
        body = render_stats_comment(collect_stats(issues), stamp)
        stats_issue = self._stats_issue()
        self.client.add_comment(int(stats_issue["number"]), body)

    def _stats_issue(self) -> dict:
        for issue in self.client.list_issues(state="open", labels="type:stats"):
            return issue
        self.client.ensure_labels(["type:stats"])
        return self.client.create_issue(
            "看板统计 / Board statistics",
            "机器人定期在此发布流程统计。不含个人分数或排名。 / Periodic flow statistics. No personal scores or rankings.",
            ["type:stats"],
        )


def _first_comment_time(comments: list[dict], needle: str) -> str | None:
    for comment in comments:
        if needle in as_untrusted_text(comment.get("body")):
            return comment.get("created_at")
    return None
