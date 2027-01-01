#!/usr/bin/env python3
"""Deterministic gate: block proprietary blobs, firmware binaries, calibration files, and private keys."""
from __future__ import annotations

import argparse
import fnmatch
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
DEFAULT_ALLOWLIST_NAME = ".xring-blobs-allowlist"

PRIVATE_KEY_RE = re.compile(rb"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")
SKIP_DIRS = {".git", "__pycache__", ".venv", "venv", "node_modules"}


def load_allowlist(path: Path) -> list[str]:
    if not path.is_file():
        return []
    patterns: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        norm = line.replace("\\", "/").removeprefix("./")
        patterns.append(norm)
    return patterns


def is_allowlisted(rel_posix: str, patterns: list[str]) -> bool:
    return any(fnmatch.fnmatch(rel_posix, pat) for pat in patterns)


def _file_has_private_key(path: Path, chunk_size: int = 65536, overlap: int = 128) -> bool:
    prev = b""
    with path.open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                return False
            buf = prev + chunk
            if PRIVATE_KEY_RE.search(buf):
                return True
            prev = buf[-overlap:]


def scan_directory(
    root: Path,
    max_bytes: int = MAX_NON_IMAGE_BYTES,
    allowlist_patterns: list[str] | None = None,
) -> list[str]:
    violations: list[str] = []
    root = root.resolve()
    patterns = allowlist_patterns if allowlist_patterns is not None else load_allowlist(root / DEFAULT_ALLOWLIST_NAME)

    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(root)
        if any(part in SKIP_DIRS for part in rel.parts):
            continue
        rel_posix = rel.as_posix()
        name_lower = path.name.lower()
        ext_lower = path.suffix.lower()

        if name_lower in FORBIDDEN_FILENAMES:
            violations.append(f"[FORBIDDEN_FILE] {rel}: prohibited proprietary/credential filename")
            continue

        allowlisted = is_allowlisted(rel_posix, patterns)
        if allowlisted:
            if ext_lower not in ALLOWED_IMAGE_EXTS and _file_has_private_key(path):
                violations.append(f"[PRIVATE_KEY] {rel}: private key header detected")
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
    parser.add_argument(
        "--allowlist",
        default="",
        help=f"Optional glob allowlist file (defaults to <root>/{DEFAULT_ALLOWLIST_NAME} if present)",
    )
    args = parser.parse_args()

    root_path = Path(args.root)
    if args.allowlist:
        allow_path = Path(args.allowlist)
        if not allow_path.is_file():
            print(f"ERROR: allowlist file not found: {allow_path}", file=sys.stderr)
            return 2
        patterns = load_allowlist(allow_path)
    else:
        patterns = load_allowlist(root_path.resolve() / DEFAULT_ALLOWLIST_NAME)

    violations = scan_directory(root_path, max_bytes=args.max_bytes, allowlist_patterns=patterns)
    if violations:
        for item in violations:
            print(item, file=sys.stderr)
        print(f"FAIL: {len(violations)} blob/secret violation(s) found.", file=sys.stderr)
        return 1
    print(f"PASS: no forbidden blobs or secrets in {root_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
