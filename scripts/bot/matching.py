"""Match volunteer cards to student requests. Hardware fit only; no ranking."""

from __future__ import annotations

from .constants import MAX_VOLUNTEER_MENTIONS
from .safety import sanitize_login


def volunteer_fits(request: dict, volunteer: dict) -> bool:
    if not volunteer.get("complete"):
        return False
    task_type = request.get("task_type") or "other"
    help_types = volunteer.get("help_types") or set()
    if task_type not in help_types and "other" not in help_types:
        return False
    needed = int(request.get("vram_gb") or 0)
    offered = int(volunteer.get("vram_gb") or 0)
    if needed > 0 and offered < needed:
        return False
    return True


def match_volunteers(request: dict, volunteers: list[dict], requester: str) -> list[str]:
    matched: list[str] = []
    requester_login = sanitize_login(requester)
    for card in volunteers:
        login = sanitize_login(card.get("login"))
        if not login or login == requester_login:
            continue
        if volunteer_fits(request, card):
            matched.append(login)
        if len(matched) >= MAX_VOLUNTEER_MENTIONS:
            break
    return matched
