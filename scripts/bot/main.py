#!/usr/bin/env python3
"""GitHub Actions entry point. Reads the event JSON file; never shells out user text."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

# Allow `python3 scripts/bot/main.py` from the repository root.
SCRIPTS = Path(__file__).resolve().parents[1]
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from bot.engine import Engine  # noqa: E402
from bot.github_api import client_from_env  # noqa: E402


def load_event() -> tuple[str, dict]:
    event_name = os.environ.get("GITHUB_EVENT_NAME", "")
    event_path = os.environ.get("GITHUB_EVENT_PATH", "")
    if not event_name:
        raise RuntimeError("GITHUB_EVENT_NAME is required")
    if event_name in {"schedule", "workflow_dispatch"}:
        payload = {}
        if event_path and Path(event_path).is_file():
            payload = json.loads(Path(event_path).read_text(encoding="utf-8"))
        if event_name == "workflow_dispatch":
            payload["force_stats"] = True
        return event_name, payload
    if not event_path:
        raise RuntimeError("GITHUB_EVENT_PATH is required")
    payload = json.loads(Path(event_path).read_text(encoding="utf-8"))
    return event_name, payload


def main() -> int:
    event_name, payload = load_event()
    engine = Engine(client_from_env())
    engine.handle_event(event_name, payload)
    print(f"manager bot handled event={event_name}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as err:  # noqa: BLE001 — Actions should fail visibly
        print(f"manager bot failed: {err}", file=sys.stderr)
        raise SystemExit(1)
