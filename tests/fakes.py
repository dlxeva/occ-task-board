"""In-memory GitHub stand-in for bot tests."""

from __future__ import annotations

from copy import deepcopy


class FakeGitHub:
    def __init__(self):
        self.issues: dict[int, dict] = {}
        self.comments: dict[int, list[dict]] = {}
        self.labels_ensured: list[str] = []
        self.next_issue = 1
        self.pull_files: dict[int, list[dict]] = {}
        self.closed: dict[int, str] = {}

    def add_issue(self, **kwargs) -> dict:
        number = kwargs.pop("number", None) or self.next_issue
        self.next_issue = max(self.next_issue, number + 1)
        issue = {
            "number": number,
            "title": kwargs.get("title", ""),
            "body": kwargs.get("body", ""),
            "user": {"login": kwargs.get("user", "student")},
            "labels": [{"name": name} for name in kwargs.get("labels", [])],
            "assignees": [{"login": name} for name in kwargs.get("assignees", [])],
            "state": kwargs.get("state", "open"),
            "created_at": kwargs.get("created_at", "2027-01-01T00:00:00Z"),
            "updated_at": kwargs.get("updated_at", "2027-01-01T00:00:00Z"),
        }
        self.issues[number] = issue
        self.comments.setdefault(number, [])
        return deepcopy(issue)

    def get_issue(self, number: int) -> dict:
        return deepcopy(self.issues[int(number)])

    def list_issues(self, *, state: str = "all", labels: str | None = None) -> list[dict]:
        items = []
        for issue in self.issues.values():
            if state != "all" and issue.get("state") != state:
                continue
            names = [item["name"] if isinstance(item, dict) else item for item in issue.get("labels") or []]
            if labels and labels not in names:
                continue
            items.append(deepcopy(issue))
        return items

    def list_comments(self, number: int) -> list[dict]:
        return deepcopy(self.comments.get(int(number), []))

    def add_comment(self, number: int, body: str) -> dict:
        comment = {
            "body": body,
            "user": {"login": "github-actions[bot]"},
            "created_at": "2027-01-01T01:00:00Z",
        }
        self.comments.setdefault(int(number), []).append(comment)
        return comment

    def add_labels(self, number: int, labels: list[str]) -> None:
        issue = self.issues[int(number)]
        existing = {item["name"] for item in issue["labels"]}
        for label in labels:
            if label not in existing:
                issue["labels"].append({"name": label})

    def remove_label(self, number: int, label: str) -> None:
        issue = self.issues[int(number)]
        issue["labels"] = [item for item in issue["labels"] if item["name"] != label]

    def set_status(self, number: int, status: str, current_labels: list[str]) -> None:
        issue = self.issues[int(number)]
        issue["labels"] = [item for item in issue["labels"] if not item["name"].startswith("status:")]
        issue["labels"].append({"name": status})

    def assign(self, number: int, login: str) -> bool:
        issue = self.issues[int(number)]
        issue["assignees"] = [{"login": login}]
        return True

    def unassign(self, number: int, login: str) -> None:
        issue = self.issues[int(number)]
        issue["assignees"] = [item for item in issue["assignees"] if item["login"] != login]

    def close_issue(self, number: int, reason: str) -> None:
        self.issues[int(number)]["state"] = "closed"
        self.closed[int(number)] = reason

    def reopen_issue(self, number: int) -> None:
        self.issues[int(number)]["state"] = "open"
        self.closed.pop(int(number), None)

    def add_user_comment(self, number: int, login: str, body: str) -> dict:
        comment = {
            "body": body,
            "user": {"login": login},
            "created_at": "2027-01-01T02:00:00Z",
        }
        self.comments.setdefault(int(number), []).append(comment)
        return comment

    def ensure_labels(self, names: list[str]) -> None:
        self.labels_ensured.extend(names)

    def create_issue(self, title: str, body: str, labels: list[str]) -> dict:
        return self.add_issue(title=title, body=body, labels=labels, user="github-actions[bot]")

    def list_pull_files(self, number: int) -> list[dict]:
        return deepcopy(self.pull_files.get(int(number), []))

    def label_names(self, number: int) -> list[str]:
        return [item["name"] for item in self.issues[int(number)]["labels"]]

    def comment_bodies(self, number: int) -> list[str]:
        return [item["body"] for item in self.comments.get(int(number), [])]
