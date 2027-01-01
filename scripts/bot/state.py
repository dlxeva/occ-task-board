"""Claim metadata stored in bot HTML comments; labels remain the public state."""

from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

from .constants import CLAIM_HOURS_DEFAULT, STALE_IDLE_HOURS
from .forms import parse_deadline
from .safety import as_untrusted_text, is_bot_login, sanitize_login

META_RE = re.compile(
    r"<!--\s*occ-board\s+claim_user=(?P<user>[A-Za-z0-9-]+)\s+"
    r"claim_deadline=(?P<deadline>[0-9T:\-Z]+)\s*-->"
)
RELEASE_RE = re.compile(r"<!--\s*occ-board\s+claim_released=1\s*-->")


def isoformat(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_iso(value: str) -> datetime | None:
    text = as_untrusted_text(value).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def claim_deadline(now: datetime, request_deadline: str | None, hours: int = CLAIM_HOURS_DEFAULT) -> datetime:
    candidate = now + timedelta(hours=hours)
    if request_deadline:
        try:
            day = datetime.strptime(request_deadline, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            end_of_day = day + timedelta(days=1) - timedelta(seconds=1)
            if end_of_day < candidate:
                candidate = end_of_day
        except ValueError:
            pass
    return candidate


def render_claim_meta(user: str, deadline: datetime) -> str:
    login = sanitize_login(user) or "unknown"
    return f"<!-- occ-board claim_user={login} claim_deadline={isoformat(deadline)} -->"


def render_claim_release_meta() -> str:
    return "<!-- occ-board claim_released=1 -->"


def _comment_login(comment: dict) -> str:
    user = comment.get("user") or {}
    if isinstance(user, dict):
        return as_untrusted_text(user.get("login"))
    return ""


def parse_claim_meta(comments: list[dict]) -> tuple[str | None, datetime | None]:
    """Read claim state only from the manager bot. Later release markers clear it."""
    user = None
    deadline = None
    for comment in comments:
        if not is_bot_login(_comment_login(comment)):
            continue
        body = as_untrusted_text(comment.get("body"))
        if RELEASE_RE.search(body):
            user = None
            deadline = None
            continue
        match = META_RE.search(body)
        if match:
            user = sanitize_login(match.group("user"))
            deadline = parse_iso(match.group("deadline"))
    return user, deadline


def is_stale_claim(
    *,
    now: datetime,
    status: str | None,
    claim_deadline_at: datetime | None,
    updated_at: datetime | None,
    idle_hours: int = STALE_IDLE_HOURS,
) -> bool:
    if status not in {"status:claimed", "status:rework"}:
        return False
    if claim_deadline_at and now >= claim_deadline_at:
        return True
    if updated_at and now - updated_at >= timedelta(hours=idle_hours):
        return True
    return False


def request_deadline_passed(now: datetime, deadline: str | None) -> bool:
    parsed = parse_deadline(deadline or "")
    if not parsed:
        return False
    day = datetime.strptime(parsed, "%Y-%m-%d").replace(tzinfo=timezone.utc)
    return now >= day + timedelta(days=1)
