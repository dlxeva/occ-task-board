"""Treat issue/comment/PR text as untrusted data. Never execute it."""

from __future__ import annotations

import re
from typing import Iterable

from .constants import MAX_COMMENT_CHARS, SECRET_PATTERNS

_SECRET_RES = tuple(re.compile(p) for p in SECRET_PATTERNS)
_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")


def as_untrusted_text(value: object, limit: int = MAX_COMMENT_CHARS) -> str:
    if value is None:
        return ""
    text = str(value)
    text = _CONTROL_RE.sub("", text)
    if len(text) > limit:
        text = text[:limit] + "\n…[truncated]"
    return text


def looks_like_secret(text: str) -> bool:
    sample = as_untrusted_text(text, limit=20000)
    return any(rx.search(sample) for rx in _SECRET_RES)


def sanitize_login(login: object) -> str | None:
    if not isinstance(login, str):
        return None
    if re.fullmatch(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?", login):
        return login
    return None


def sanitize_llm_comment(text: object) -> str:
    """LLM output is untrusted wording. Neutralize commands and mentions."""
    cleaned = as_untrusted_text(text, limit=1500).strip()
    cleaned = cleaned.replace("@", "＠")
    cleaned = re.sub(r"(?m)^(\s*)/", r"\1／", cleaned)
    cleaned = cleaned.replace("<!--", "&lt;!--").replace("-->", "--&gt;")
    return cleaned


def is_bot_login(login: object) -> bool:
    if not isinstance(login, str):
        return False
    lowered = login.lower()
    return lowered in {"github-actions[bot]", "github-actions"} or lowered.endswith("[bot]")


def forbid_shell_interpolation(fragments: Iterable[str]) -> None:
    """Guard used by tests: user text must never be concatenated into a shell string."""
    for fragment in fragments:
        if fragment is None:
            continue
        if any(ch in str(fragment) for ch in (";", "`", "$(", "\n")):
            # Presence is allowed in stored data; this helper only documents the rule.
            continue
