"""Parse and authorize the fixed slash-command set."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .constants import COMMANDS
from .safety import as_untrusted_text, is_bot_login, sanitize_login

COMMAND_RE = re.compile(
    r"(?im)^\s*/(" + "|".join(COMMANDS) + r")\b(.*)$"
)


@dataclass(frozen=True)
class Command:
    name: str
    argument: str
    raw_line: str


def parse_command(body: object) -> Command | None:
    text = as_untrusted_text(body)
    match = COMMAND_RE.search(text)
    if not match:
        return None
    return Command(name=match.group(1).lower(), argument=match.group(2).strip(), raw_line=match.group(0).strip())


def current_status(labels: list[str]) -> str | None:
    statuses = [label for label in labels if label.startswith("status:")]
    if not statuses:
        return None
    return statuses[0]


def authorize_command(
    command: Command,
    *,
    actor: str,
    requester: str,
    claimer: str | None,
    status: str | None,
    issue_kind: str,
) -> tuple[bool, str]:
    actor_login = sanitize_login(actor)
    requester_login = sanitize_login(requester)
    if actor_login is None or is_bot_login(actor):
        return False, "机器人或其他 bot 账号不能执行看板命令。 / Bots cannot run board commands."
    if issue_kind not in {"student-request", "unit"}:
        return False, "该 Issue 不接受这些命令。 / This issue does not accept board commands."

    if command.name == "help":
        return True, ""

    if command.name == "claim":
        if actor_login == requester_login:
            return False, "请求人不能认领自己的请求。 / The requester cannot claim their own request."
        if status not in {"status:open", "status:rework", None}:
            if status == "status:claimed" and claimer == actor_login:
                return False, "你已经认领了该请求。 / You already claimed this request."
            return False, "当前状态不可认领。 / This request is not open for claims."
        if claimer and claimer != actor_login:
            return False, "该请求已被其他人认领。 / This request is already claimed."
        return True, ""

    if command.name == "unclaim":
        if not claimer or actor_login != claimer:
            return False, "只有当前认领人可以 /unclaim。 / Only the current claimer can /unclaim."
        if status not in {"status:claimed", "status:rework"}:
            return False, "当前状态不可取消认领。 / Cannot unclaim in the current status."
        return True, ""

    if command.name == "done":
        if not claimer or actor_login != claimer:
            return False, "只有当前认领人可以 /done。 / Only the current claimer can /done."
        if status not in {"status:claimed", "status:rework"}:
            return False, "请先认领再提交完成。 / Claim the request before /done."
        return True, ""

    if command.name in {"accept", "reject", "rework"}:
        if actor_login != requester_login:
            return False, "只有原请求人可以验收。 / Only the original requester can accept, reject, or ask for rework."
        if status != "status:submitted" and command.name in {"accept", "reject"}:
            return False, "需要先有完整提交，才能 /accept 或 /reject。 / A complete submission is required before /accept or /reject."
        if command.name == "rework" and status not in {"status:submitted", "status:rejected"}:
            return False, "只有已提交或已拒绝的请求可以 /rework。 / /rework is only valid after a submission or rejection."
        return True, ""

    return False, "未知命令。 / Unknown command."
