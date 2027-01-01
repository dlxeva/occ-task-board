#!/usr/bin/env python3
"""Dependency-free subset of the result-envelope schema; not semantic validation."""
import json
import math
import pathlib
import re
import sys

KEYS = {"synthetic", "unit_issue", "attempt_id", "tool_locus", "work_minutes", "output", "evidence", "self_check"}
LOCI = {"participant_local", "third_party_api", "mixed", "manual"}

def check(path):
    if path.is_symlink() or any(parent.is_symlink() for parent in path.parents):
        raise ValueError("symlink not allowed")
    if path.stat().st_size > 1_000_000:
        raise ValueError("JSON exceeds one megabyte")
    obj = json.loads(path.read_text(encoding="utf-8"), parse_constant=lambda s: (_ for _ in ()).throw(ValueError("non-finite JSON")))
    if not isinstance(obj, dict) or set(obj) != KEYS:
        raise ValueError("wrong or missing fields")
    if type(obj["synthetic"]) is not bool or type(obj["unit_issue"]) is not int or obj["unit_issue"] < 1:
        raise ValueError("invalid synthetic flag or unit")
    if not isinstance(obj["attempt_id"], str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", obj["attempt_id"]):
        raise ValueError("invalid attempt ID")
    if not isinstance(obj["tool_locus"], str) or obj["tool_locus"] not in LOCI:
        raise ValueError("invalid tool locus")
    n = obj["work_minutes"]
    if type(n) not in (int, float) or not math.isfinite(n) or n < 0:
        raise ValueError("invalid work time")
    if not isinstance(obj["output"], dict) or not obj["output"]:
        raise ValueError("empty or invalid output")
    if not isinstance(obj["evidence"], list) or not obj["evidence"] or any(not isinstance(s, str) or not s.strip() for s in obj["evidence"]):
        raise ValueError("missing evidence")
    if not isinstance(obj["self_check"], str) or not obj["self_check"].strip():
        raise ValueError("missing self-check")
    if path.parent.name.startswith("unit-"):
        if obj["synthetic"] or path.parent.name != f"unit-{obj['unit_issue']}" or path.stem != obj["attempt_id"]:
            raise ValueError("live result must match path and be non-synthetic")
    return obj

def main(args):
    count = 0
    for raw in args:
        root = pathlib.Path(raw)
        if root.is_symlink() or not root.exists():
            raise ValueError("missing or symlink input")
        files = sorted(root.glob("unit-*/*.json")) if root.is_dir() else [root]
        for path in files:
            check(path)
            count += 1
    print(f"Structure checks passed ({count} JSON envelopes); no semantic acceptance implied.")

if __name__ == "__main__":
    try:
        main(sys.argv[1:])
    except (ValueError, OSError, OverflowError) as err:
        print(f"FAIL: {err}", file=sys.stderr)
        sys.exit(1)
