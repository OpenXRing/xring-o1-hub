#!/usr/bin/env python3
"""Deterministic gate: keep AGENTS.md lean (<= 120 lines) with mandatory safety and verify sections."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REQUIRED_GROUPS = {
    "verify_commands": ("验证", "测试", "check", "test", "verify"),
    "safety_redlines": ("红线", "安全", "严禁", "禁止", "safety", "forbidden"),
}


def check_agents_file(path: Path, max_lines: int = 120) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"[MISSING] {path} does not exist"]
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) > max_lines:
        errors.append(
            f"[BLOATED] {path} has {len(lines)} lines (limit {max_lines}); "
            "keep AGENTS.md as a lean map and move details into docs/."
        )
    if len(lines) < 10:
        errors.append(f"[TOO_SHORT] {path} has only {len(lines)} lines")

    lower = text.lower()
    for group_name, keywords in REQUIRED_GROUPS.items():
        if not any(kw in lower for kw in keywords):
            errors.append(f"[MISSING_SECTION] {path} missing required '{group_name}' guidance")

    if "\u00b7" in text or "\u30fb" in text:
        errors.append(f"[STYLE] {path} contains forbidden middle-dot character")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AGENTS.md line budget and required redlines.")
    parser.add_argument("path", nargs="?", default="AGENTS.md")
    parser.add_argument("--max-lines", type=int, default=120)
    args = parser.parse_args()

    errors = check_agents_file(Path(args.path), max_lines=args.max_lines)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    line_count = len(Path(args.path).read_text(encoding="utf-8").splitlines())
    print(f"PASS: {args.path} ({line_count}/{args.max_lines} lines) satisfies budget and redline gates.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
