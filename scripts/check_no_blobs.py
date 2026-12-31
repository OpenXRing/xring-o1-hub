#!/usr/bin/env python3
"""Deterministic gate: block proprietary blobs, firmware binaries, calibration files, and private keys."""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FORBIDDEN_EXTS = {
    ".ipsw",
    ".dmg",
    ".sys",
    ".fw",
    ".ta",
    ".bin",
    ".img",
    ".mbn",
    ".elf",
    ".ko",
    ".dylib",
    ".so",
    ".dll",
    ".exe",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".mobileprovision",
}

FORBIDDEN_FILENAMES = {
    "reefs.bin",
    "credential.bin",
    "adi.pb",
    "sc info.sidb",
    "secrets.json",
    "credentials.json",
    ".env",
    ".env.local",
}

ALLOWED_IMAGE_EXTS = {".png", ".svg", ".jpg", ".jpeg", ".webp"}
MAX_NON_IMAGE_BYTES = 512 * 1024

PRIVATE_KEY_RE = re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}


def scan_directory(root: Path, max_bytes: int = MAX_NON_IMAGE_BYTES) -> list[str]:
    violations: list[str] = []
    root = root.resolve()
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        name_lower = path.name.lower()
        ext_lower = path.suffix.lower()

        if name_lower in FORBIDDEN_FILENAMES:
            violations.append(f"[FORBIDDEN_FILE] {rel}: prohibited proprietary/credential filename")
            continue
        if ext_lower in FORBIDDEN_EXTS:
            violations.append(f"[FORBIDDEN_EXT] {rel}: prohibited binary/secret extension '{ext_lower}'")
            continue

        size = path.stat().st_size
        if ext_lower not in ALLOWED_IMAGE_EXTS and size > max_bytes:
            violations.append(
                f"[TOO_LARGE] {rel}: {size} bytes exceeds {max_bytes}-byte non-image limit"
            )
            continue

        if ext_lower not in ALLOWED_IMAGE_EXTS and size <= max_bytes:
            data = path.read_bytes()
            if b"\x00" in data[:4096]:
                violations.append(f"[BINARY_NUL] {rel}: unexpected binary NUL byte in tracked file")
            elif PRIVATE_KEY_RE.search(data):
                violations.append(f"[PRIVATE_KEY] {rel}: private key header detected")

    return violations


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan repository for forbidden blobs and secrets.")
    parser.add_argument("root", nargs="?", default=".", help="Directory to scan")
    parser.add_argument("--max-bytes", type=int, default=MAX_NON_IMAGE_BYTES)
    args = parser.parse_args()

    violations = scan_directory(Path(args.root), max_bytes=args.max_bytes)
    if violations:
        for item in violations:
            print(item, file=sys.stderr)
        print(f"FAIL: {len(violations)} blob/secret violation(s) found.", file=sys.stderr)
        return 1
    print(f"PASS: no forbidden blobs or secrets in {Path(args.root).resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
