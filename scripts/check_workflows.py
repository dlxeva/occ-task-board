#!/usr/bin/env python3
"""Static checks that manager workflows stay least-privilege and do not execute user text."""

from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MANAGER = ROOT / ".github" / "workflows" / "manager.yml"
VALIDATE = ROOT / ".github" / "workflows" / "validate.yml"


def fail(message: str) -> None:
    print(f"FAIL: {message}", file=sys.stderr)
    raise SystemExit(1)


def main() -> None:
    manager = MANAGER.read_text(encoding="utf-8")
    validate = VALIDATE.read_text(encoding="utf-8")
    if "pull_request_target" in manager or "pull_request_target" in validate:
        fail("pull_request_target is not allowed")
    if "contents: write" in manager:
        fail("manager workflow must not request contents: write")
    if "python3 scripts/bot/main.py" not in manager:
        fail("manager workflow must invoke the bot entry point")
    forbidden = (
        "${{ github.event.comment.body }}",
        "${{ github.event.issue.body }}",
        "${{ github.event.pull_request.body }}",
        "${{ github.event.issue.title }}",
    )
    for snippet in forbidden:
        if snippet in manager:
            fail(f"manager workflow interpolates untrusted text: {snippet}")
    if "ref: ${{ github.event.repository.default_branch }}" not in manager:
        fail("manager workflow must check out the default branch, not a pull-request head")
    if "persist-credentials: false" not in manager:
        fail("manager checkout must disable persisted credentials")
    print("Workflow safety checks passed.")


if __name__ == "__main__":
    main()
