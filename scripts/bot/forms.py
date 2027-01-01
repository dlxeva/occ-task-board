"""Parse GitHub issue-form markdown as data."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from typing import Iterable

from .constants import (
    REQUIRED_STUDENT_REQUEST,
    REQUIRED_STUDENT_RESULT,
    REQUIRED_VOLUNTEER,
    STUDENT_REQUEST_FIELDS,
    STUDENT_RESULT_FIELDS,
    VOLUNTEER_FIELDS,
    VRAM_BUCKETS,
)
from .safety import as_untrusted_text, looks_like_secret

HEADING_RE = re.compile(r"^###\s+(.+?)\s*$", re.M)
CHECKED_RE = re.compile(r"^\s*[-*]\s*\[(?:x|X)\]\s*(.+)$", re.M)
UNCHECKED_RE = re.compile(r"^\s*[-*]\s*\[\s\]\s*(.+)$", re.M)
ISSUE_NUM_RE = re.compile(r"(?:/issues/|#)(\d+)\b")
DATE_RE = re.compile(r"\b(20\d{2}-\d{2}-\d{2})\b")
HOURS_RE = re.compile(r"(\d+(?:\.\d+)?)")


def parse_sections(body: object) -> dict[str, str]:
    text = as_untrusted_text(body)
    matches = list(HEADING_RE.finditer(text))
    sections: dict[str, str] = {}
    if not matches:
        sections["_raw"] = text.strip()
        return sections
    preamble = text[: matches[0].start()].strip()
    if preamble:
        sections["_preamble"] = preamble
    for index, match in enumerate(matches):
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        heading = match.group(1).strip()
        sections[heading] = text[start:end].strip()
    return sections


def _heading_matches(heading: str, aliases: Iterable[str]) -> bool:
    lowered = heading.lower()
    return any(alias.lower() in lowered for alias in aliases)


def extract_fields(body: object, field_map: dict[str, tuple[str, ...]]) -> dict[str, str]:
    sections = parse_sections(body)
    found: dict[str, str] = {}
    for field, aliases in field_map.items():
        for heading, value in sections.items():
            if heading.startswith("_"):
                continue
            if _heading_matches(heading, aliases):
                found[field] = value.strip()
                break
    return found


def checked_items(body: object) -> list[str]:
    return [item.strip() for item in CHECKED_RE.findall(as_untrusted_text(body))]


def unchecked_items(body: object) -> list[str]:
    return [item.strip() for item in UNCHECKED_RE.findall(as_untrusted_text(body))]


def _blank(value: str | None) -> bool:
    if value is None:
        return True
    stripped = value.strip()
    return stripped == "" or stripped.lower() in {"_no response_", "no response", "无回复"}


def missing_required(fields: dict[str, str], required: Iterable[str]) -> list[str]:
    return [name for name in required if _blank(fields.get(name))]


def parse_vram_gb(value: object) -> int:
    text = as_untrusted_text(value).lower()
    if not text or "不需要" in text or "no gpu" in text or text.strip() in {"无", "none", "cpu", "cpu only"}:
        return 0
    match = re.search(r"(\d+)\s*gb", text)
    if match:
        return int(match.group(1))
    match = re.search(r"(\d+)", text)
    if match:
        return int(match.group(1))
    return 0


def vram_label(gb: int) -> str:
    chosen = VRAM_BUCKETS[0][1]
    for threshold, label in VRAM_BUCKETS:
        if gb >= threshold:
            chosen = label
    if gb >= 80:
        return "gpu:80gb"
    return chosen


def parse_task_type(value: object) -> str:
    text = as_untrusted_text(value).lower()
    if "pr-help" in text or "协助 pr" in text or "修代码" in text:
        return "pr-help"
    if "run-job" in text or "运行作业" in text:
        return "run-job"
    return "other"


def parse_help_types(value: object) -> set[str]:
    text = as_untrusted_text(value).lower()
    found: set[str] = set()
    if "run-job" in text or "运行作业" in text:
        found.add("run-job")
    if "pr-help" in text or "协助 pr" in text or "修代码" in text:
        found.add("pr-help")
    if re.search(r"\bother\b", text) or "其他" in text:
        found.add("other")
    return found


def parse_deadline(value: object) -> str | None:
    match = DATE_RE.search(as_untrusted_text(value))
    if not match:
        return None
    raw = match.group(1)
    try:
        datetime.strptime(raw, "%Y-%m-%d")
    except ValueError:
        return None
    return raw


def parse_hours(value: object) -> float | None:
    match = HOURS_RE.search(as_untrusted_text(value))
    if not match:
        return None
    try:
        hours = float(match.group(1))
    except ValueError:
        return None
    if hours < 0:
        return None
    return hours


def parse_issue_number(value: object) -> int | None:
    match = ISSUE_NUM_RE.search(as_untrusted_text(value))
    if not match:
        return None
    number = int(match.group(1))
    return number if number >= 1 else None


def deadline_label(deadline: str | None) -> str | None:
    if not deadline:
        return None
    return f"deadline:{deadline}"


def student_request_confirmations_ok(body: object) -> list[str]:
    text = as_untrusted_text(body)
    missing = []
    checks = (
        ("可以公开" in text or "rights to share" in text.lower() or "有权分享" in text, "share_rights"),
        ("课程或导师允许" in text or "course or advisor" in text.lower(), "course_allowed"),
        ("没有提交密钥" in text or "have not included secrets" in text.lower(), "no_secrets"),
    )
    checked = "\n".join(checked_items(text)).lower()
    labels = {
        "share_rights": ("可以公开", "rights to share", "有权分享"),
        "course_allowed": ("课程或导师允许", "course or advisor"),
        "no_secrets": ("没有提交密钥", "have not included secrets"),
    }
    for _present, key in checks:
        aliases = labels[key]
        if not any(alias.lower() in checked for alias in aliases):
            missing.append(key)
    return missing


def volunteer_confirmations_ok(body: object) -> list[str]:
    checked = "\n".join(checked_items(body)).lower()
    missing = []
    rules = (
        ("own hardware", "自有硬件", "consumer ai subscription", "消费级"),
        ("credentials", "账号凭证"),
        ("docker", "关闭网络", "networking off"),
    )
    keys = ("resource_ok", "no_credentials", "docker_default")
    for aliases, key in zip(rules, keys):
        if not any(alias.lower() in checked for alias in aliases):
            missing.append(key)
    return missing


def parse_student_request(body: object) -> dict:
    fields = extract_fields(body, STUDENT_REQUEST_FIELDS)
    missing = missing_required(fields, REQUIRED_STUDENT_REQUEST)
    missing.extend(student_request_confirmations_ok(body))
    deadline = parse_deadline(fields.get("deadline", ""))
    if fields.get("deadline") and not deadline:
        missing.append("deadline_format")
    hours = parse_hours(fields.get("est_hours", ""))
    if fields.get("est_hours") and hours is None:
        missing.append("est_hours_format")
    vram_gb = parse_vram_gb(fields.get("vram", ""))
    task_type = parse_task_type(fields.get("task_type", ""))
    secret = looks_like_secret(as_untrusted_text(body))
    return {
        "fields": fields,
        "missing": missing,
        "task_type": task_type,
        "vram_gb": vram_gb,
        "deadline": deadline,
        "est_hours": hours,
        "secret_like": secret,
        "complete": not missing and not secret,
    }


def parse_volunteer_card(body: object) -> dict:
    fields = extract_fields(body, VOLUNTEER_FIELDS)
    missing = missing_required(fields, REQUIRED_VOLUNTEER)
    help_types = parse_help_types(fields.get("help_types", "") + "\n" + as_untrusted_text(body))
    if not help_types:
        missing.append("help_types")
    missing.extend(volunteer_confirmations_ok(body))
    hours = parse_hours(fields.get("hours_per_week", ""))
    if fields.get("hours_per_week") and hours is None:
        missing.append("hours_per_week_format")
    secret = looks_like_secret(as_untrusted_text(body))
    return {
        "fields": fields,
        "missing": missing,
        "help_types": help_types,
        "vram_gb": parse_vram_gb(fields.get("vram", "")),
        "gpu_type": fields.get("gpu_type", ""),
        "hours_per_week": hours,
        "secret_like": secret,
        "complete": not missing and not secret,
    }


def parse_student_result(body: object) -> dict:
    fields = extract_fields(body, STUDENT_RESULT_FIELDS)
    # Allow free-form /done comments that use the same headings or key: value lines.
    raw = as_untrusted_text(body)
    if _blank(fields.get("logs")):
        fields["logs"] = _loose_field(raw, ("logs", "日志", "运行日志"))
    if _blank(fields.get("seed")):
        fields["seed"] = _loose_field(raw, ("seed", "随机种子"))
    if _blank(fields.get("environment")):
        fields["environment"] = _loose_field(raw, ("environment", "环境信息", "env"))
    if _blank(fields.get("checksums")):
        fields["checksums"] = _loose_field(raw, ("checksums", "校验和", "sha256"))
    if _blank(fields.get("outputs")):
        fields["outputs"] = _loose_field(raw, ("outputs", "产出"))
    if _blank(fields.get("request_link")):
        fields["request_link"] = _loose_field(raw, ("request", "请求"))
    missing = missing_required(fields, ("logs", "seed", "environment", "checksums"))
    if _blank(fields.get("checksums")) or not _checksums_look_real(fields.get("checksums", "")):
        if "checksums" not in missing:
            missing.append("checksums")
    secret = looks_like_secret(raw)
    return {
        "fields": fields,
        "missing": missing,
        "request_number": parse_issue_number(fields.get("request_link", "") or raw),
        "secret_like": secret,
        "complete": not missing and not secret,
    }


def _loose_field(text: str, aliases: tuple[str, ...]) -> str:
    for alias in aliases:
        pattern = re.compile(rf"(?im)^(?:#+\s*)?(?:{re.escape(alias)})\s*[:：]\s*(.+)$")
        match = pattern.search(text)
        if match and match.group(1).strip():
            return match.group(1).strip()
    if any(alias.lower() in text.lower() for alias in aliases) and "sha256" in text.lower():
        return text
    return ""


def _checksums_look_real(value: str) -> bool:
    text = as_untrusted_text(value).lower()
    if "sha256" in text or "sha-256" in text:
        return bool(re.search(r"\b[a-f0-9]{64}\b", text))
    return bool(re.search(r"\b[a-f0-9]{64}\b", text))


def utc_now() -> datetime:
    return datetime.now(timezone.utc)
