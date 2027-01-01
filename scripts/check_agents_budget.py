#!/usr/bin/env python3
"""Deterministic gate: check AGENTS.md line budget (default <= 200 lines) and optional redlines."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

REQUIRED_GROUPS = {
    "verify_commands": ("验证", "测试", "check", "test", "verify"),
    "safety_redlines": ("红线", "安全", "严禁", "禁止", "safety", "forbidden"),
}


def check_agents_file(
    path: Path,
    max_lines: int = 200,
    require_redlines: bool = False,
) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"[MISSING] {path} does not exist"]
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) > max_lines:
        errors.append(
            f"[BLOATED] {path} has {len(lines)} lines (limit {max_lines}); "
            "keep AGENTS.md concise and move long details into docs/."
        )
    if len(lines) < 5:
        errors.append(f"[TOO_SHORT] {path} has only {len(lines)} lines")

    if require_redlines:
        lower = text.lower()
        for group_name, keywords in REQUIRED_GROUPS.items():
            if not any(kw in lower for kw in keywords):
                errors.append(f"[MISSING_SECTION] {path} missing required '{group_name}' guidance")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate AGENTS.md line budget and optional redlines.")
    parser.add_argument("path", nargs="?", default="AGENTS.md")
    parser.add_argument("--max-lines", type=int, default=200)
    parser.add_argument(
        "--require-redlines",
        action="store_true",
        help="Require verify/safety guidance keywords in AGENTS.md",
    )
    parser.add_argument(
        "--warn-only",
        action="store_true",
        help="Report issues as warnings and exit 0",
    )
    args = parser.parse_args()

    errors = check_agents_file(
        Path(args.path),
        max_lines=args.max_lines,
        require_redlines=args.require_redlines,
    )
    if errors:
        prefix = "WARN: " if args.warn_only else ""
        for err in errors:
            print(f"{prefix}{err}", file=sys.stderr)
        return 0 if args.warn_only else 1
    line_count = len(Path(args.path).read_text(encoding="utf-8").splitlines())
    print(f"PASS: {args.path} ({line_count}/{args.max_lines} lines) satisfies budget gate.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
