"""Minimal GitHub REST client. JSON bodies only; never a shell."""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

from .constants import LABEL_SPECS
from .safety import as_untrusted_text, sanitize_login


class GitHubError(RuntimeError):
    def __init__(self, status: int, message: str):
        super().__init__(f"GitHub API {status}: {message}")
        self.status = status
        self.message = message


class GitHubClient:
    def __init__(self, repo: str, token: str, api_base: str = "https://api.github.com"):
        if "/" not in repo:
            raise ValueError("repo must be owner/name")
        self.repo = repo
        self.token = token
        self.api_base = api_base.rstrip("/")

    def _request(self, method: str, path: str, payload: dict | None = None, query: dict | None = None) -> Any:
        url = self.api_base + path
        if query:
            url += "?" + urllib.parse.urlencode(query)
        data = None
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "occ-task-board-manager",
        }
        if payload is not None:
            data = json.dumps(payload).encode("utf-8")
            headers["Content-Type"] = "application/json"
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read()
                if not raw:
                    return None
                return json.loads(raw.decode("utf-8"))
        except urllib.error.HTTPError as err:
            detail = err.read().decode("utf-8", errors="replace")
            raise GitHubError(err.code, detail[:500]) from err

    def get_issue(self, number: int) -> dict:
        return self._request("GET", f"/repos/{self.repo}/issues/{int(number)}")

    def list_issues(self, *, state: str = "all", labels: str | None = None) -> list[dict]:
        items: list[dict] = []
        page = 1
        while page <= 10:
            query = {"state": state, "per_page": "100", "page": str(page)}
            if labels:
                query["labels"] = labels
            batch = self._request("GET", f"/repos/{self.repo}/issues", query=query) or []
            items.extend(item for item in batch if "pull_request" not in item)
            if len(batch) < 100:
                break
            page += 1
        return items

    def list_comments(self, number: int) -> list[dict]:
        items: list[dict] = []
        page = 1
        while page <= 10:
            batch = self._request(
                "GET",
                f"/repos/{self.repo}/issues/{int(number)}/comments",
                query={"per_page": "100", "page": str(page)},
            ) or []
            items.extend(batch)
            if len(batch) < 100:
                break
            page += 1
        return items

    def add_comment(self, number: int, body: str) -> dict:
        return self._request(
            "POST",
            f"/repos/{self.repo}/issues/{int(number)}/comments",
            payload={"body": as_untrusted_text(body)},
        )

    def add_labels(self, number: int, labels: list[str]) -> Any:
        clean = [as_untrusted_text(label, limit=50) for label in labels if label]
        if not clean:
            return None
        return self._request(
            "POST",
            f"/repos/{self.repo}/issues/{int(number)}/labels",
            payload={"labels": clean},
        )

    def remove_label(self, number: int, label: str) -> None:
        encoded = urllib.parse.quote(label, safe="")
        try:
            self._request("DELETE", f"/repos/{self.repo}/issues/{int(number)}/labels/{encoded}")
        except GitHubError as err:
            if err.status != 404:
                raise

    def set_status(self, number: int, status: str, current_labels: list[str]) -> None:
        for label in current_labels:
            if label.startswith("status:") and label != status:
                self.remove_label(number, label)
        self.add_labels(number, [status])

    def assign(self, number: int, login: str) -> bool:
        clean = sanitize_login(login)
        if not clean:
            return False
        try:
            self._request(
                "POST",
                f"/repos/{self.repo}/issues/{int(number)}/assignees",
                payload={"assignees": [clean]},
            )
            return True
        except GitHubError:
            return False

    def unassign(self, number: int, login: str) -> None:
        clean = sanitize_login(login)
        if not clean:
            return
        try:
            self._request(
                "DELETE",
                f"/repos/{self.repo}/issues/{int(number)}/assignees",
                payload={"assignees": [clean]},
            )
        except GitHubError:
            return

    def close_issue(self, number: int, reason: str) -> None:
        state_reason = "completed" if reason == "accepted" else "not_planned"
        self._request(
            "PATCH",
            f"/repos/{self.repo}/issues/{int(number)}",
            payload={"state": "closed", "state_reason": state_reason},
        )

    def reopen_issue(self, number: int) -> None:
        self._request(
            "PATCH",
            f"/repos/{self.repo}/issues/{int(number)}",
            payload={"state": "open"},
        )

    def ensure_label(self, name: str) -> None:
        spec = LABEL_SPECS.get(name)
        color, description = spec if spec else ("C5DEF5", "")
        try:
            self._request(
                "POST",
                f"/repos/{self.repo}/labels",
                payload={"name": name, "color": color, "description": description},
            )
        except GitHubError as err:
            if err.status not in {409, 422}:
                raise

    def ensure_labels(self, names: list[str]) -> None:
        for name in names:
            self.ensure_label(name)

    def create_issue(self, title: str, body: str, labels: list[str]) -> dict:
        return self._request(
            "POST",
            f"/repos/{self.repo}/issues",
            payload={"title": title, "body": body, "labels": labels},
        )

    def list_pull_files(self, number: int) -> list[dict]:
        return self._request("GET", f"/repos/{self.repo}/pulls/{int(number)}/files") or []


def client_from_env() -> GitHubClient:
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    if not repo or not token:
        raise RuntimeError("GITHUB_REPOSITORY and GITHUB_TOKEN are required")
    return GitHubClient(repo, token)
