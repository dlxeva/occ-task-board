"""Aggregate board counts and median times. No personal scores or rankings."""

from __future__ import annotations

from datetime import datetime, timezone
from statistics import median

from .safety import as_untrusted_text
from .state import parse_iso


def _hours_between(start: str | None, end: str | None) -> float | None:
    if not start or not end:
        return None
    a = parse_iso(start) if "T" in start else None
    b = parse_iso(end) if "T" in end else None
    if a is None:
        try:
            a = datetime.fromisoformat(start.replace("Z", "+00:00"))
        except ValueError:
            return None
    if b is None:
        try:
            b = datetime.fromisoformat(end.replace("Z", "+00:00"))
        except ValueError:
            return None
    if a.tzinfo is None:
        a = a.replace(tzinfo=timezone.utc)
    if b.tzinfo is None:
        b = b.replace(tzinfo=timezone.utc)
    delta = (b - a).total_seconds() / 3600.0
    return delta if delta >= 0 else None


def _median(values: list[float]) -> float | None:
    if not values:
        return None
    return float(median(values))


def collect_stats(issues: list[dict]) -> dict:
    opened = claimed = submitted = accepted = rejected = 0
    claim_hours: list[float] = []
    submit_hours: list[float] = []
    accept_hours: list[float] = []

    for issue in issues:
        labels = issue.get("labels") or []
        if "type:student-request" not in labels:
            continue
        opened += 1
        if "status:claimed" in labels or "status:rework" in labels:
            claimed += 1
        if "status:submitted" in labels:
            submitted += 1
        if "status:accepted" in labels:
            accepted += 1
        if "status:rejected" in labels:
            rejected += 1
        created = issue.get("created_at")
        claimed_at = issue.get("claimed_at")
        submitted_at = issue.get("submitted_at")
        accepted_at = issue.get("accepted_at")
        hours = _hours_between(created, claimed_at)
        if hours is not None:
            claim_hours.append(hours)
        hours = _hours_between(claimed_at, submitted_at)
        if hours is not None:
            submit_hours.append(hours)
        hours = _hours_between(submitted_at, accepted_at)
        if hours is not None:
            accept_hours.append(hours)

    return {
        "opened": opened,
        "claimed": claimed,
        "submitted": submitted,
        "accepted": accepted,
        "rejected": rejected,
        "median_hours_to_claim": _median(claim_hours),
        "median_hours_to_submit": _median(submit_hours),
        "median_hours_to_accept": _median(accept_hours),
    }


def _fmt_median(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value:.1f} h"


def render_stats_comment(stats: dict, generated_at: str) -> str:
    return (
        "## 看板统计 / Board statistics\n\n"
        f"生成时间 / Generated at: `{as_untrusted_text(generated_at)}`\n\n"
        "这些数字只描述流程，不含个人分数或排名。 / Counts describe the queue only; no personal scores or rankings.\n\n"
        f"- 已打开请求 / opened: **{stats['opened']}**\n"
        f"- 当前已认领 / claimed: **{stats['claimed']}**\n"
        f"- 当前已提交 / submitted: **{stats['submitted']}**\n"
        f"- 已接受 / accepted: **{stats['accepted']}**\n"
        f"- 已拒绝 / rejected: **{stats['rejected']}**\n"
        f"- 打开到认领的中位时间 / median time to claim: **{_fmt_median(stats['median_hours_to_claim'])}**\n"
        f"- 认领到提交的中位时间 / median time to submit: **{_fmt_median(stats['median_hours_to_submit'])}**\n"
        f"- 提交到接受的中位时间 / median time to accept: **{_fmt_median(stats['median_hours_to_accept'])}**\n\n"
        "本看板仍是实验性质，目前没有活跃用户，也没有已完成的试点结果。 / "
        "This board is still experimental: no active users yet, and no completed pilot results.\n"
    )
