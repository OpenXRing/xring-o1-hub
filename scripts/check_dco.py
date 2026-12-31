#!/usr/bin/env python3
"""Deterministic gate: verify git commits carry a valid DCO Signed-off-by trailer."""
from __future__ import annotations

import argparse
import re
import subprocess
import sys

DCO_RE = re.compile(r"^Signed-off-by:\s+.+\s+<[^@\s]+@[^@\s]+>$", re.MULTILINE)


def check_commit_message(message: str) -> bool:
    return bool(DCO_RE.search(message))


def check_git_range(rev_range: str, cwd: str = ".") -> list[str]:
    proc = subprocess.run(
        ["git", "rev-list", "--no-merges", rev_range],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=True,
    )
    shas = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    missing: list[str] = []
    for sha in shas:
        msg = subprocess.run(
            ["git", "log", "-1", "--format=%B", sha],
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        if not check_commit_message(msg):
            subject = msg.splitlines()[0] if msg.splitlines() else "(empty)"
            missing.append(f"{sha[:10]}: missing 'Signed-off-by: Name <email>' ({subject})")
    return missing


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify DCO Signed-off-by trailers.")
    parser.add_argument("rev_range", nargs="?", default="HEAD~1..HEAD", help="Git revision range")
    parser.add_argument("--cwd", default=".", help="Repository path")
    args = parser.parse_args()

    try:
        missing = check_git_range(args.rev_range, cwd=args.cwd)
    except subprocess.CalledProcessError as exc:
        print(f"ERROR: git failed: {exc.stderr.strip()}", file=sys.stderr)
        return 2

    if missing:
        for item in missing:
            print(item, file=sys.stderr)
        print(f"FAIL: {len(missing)} commit(s) missing DCO Signed-off-by.", file=sys.stderr)
        return 1
    print(f"PASS: all non-merge commits in {args.rev_range} carry valid DCO.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
