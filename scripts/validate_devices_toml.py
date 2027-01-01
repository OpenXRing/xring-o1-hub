#!/usr/bin/env python3
"""Deterministic gate: validate matrix/devices.toml schema, URLs, repo_licenses, and disambiguation."""
from __future__ import annotations

import argparse
import sys
import tomllib
from pathlib import Path

VALID_STATUSES = {"hardware-verified", "host-verified", "wip", "reference"}


def extract_owner_repo(url: str) -> str | None:
    if not isinstance(url, str) or not url.startswith("https://github.com/"):
        return None
    rest = url.removeprefix("https://github.com/").strip("/")
    parts = rest.split("/")
    if len(parts) < 2 or not parts[0] or not parts[1]:
        return None
    repo_name = parts[1].removesuffix(".git")
    if not repo_name:
        return None
    return f"{parts[0]}/{repo_name}"


def validate_devices_toml(path: Path) -> list[str]:
    errors: list[str] = []
    if not path.is_file():
        return [f"[MISSING] {path} does not exist"]
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as exc:
        return [f"[TOML_SYNTAX] {path}: {exc}"]

    if data.get("schema_version") != 1:
        errors.append("[SCHEMA] schema_version must equal 1")

    devices = data.get("devices")
    if not isinstance(devices, dict) or not devices:
        errors.append("[DEVICES] top-level [devices] table is required")
        known_devices: set[str] = set()
    else:
        known_devices = set(devices.keys())

    tracks = data.get("tracks")
    if not isinstance(tracks, list) or not tracks:
        errors.append("[TRACKS] at least one [[tracks]] entry is required")
        return errors

    seen_ids: set[str] = set()
    seen_repo_names: dict[str, list[tuple[str, str]]] = {}

    for idx, track in enumerate(tracks):
        tid = track.get("id", f"<index-{idx}>")
        if not isinstance(track.get("id"), str) or not track["id"].strip():
            errors.append(f"[TRACK:{idx}] missing non-empty 'id'")
        elif tid in seen_ids:
            errors.append(f"[TRACK:{tid}] duplicate track id")
        else:
            seen_ids.add(tid)

        status = track.get("status")
        if status not in VALID_STATUSES:
            errors.append(f"[TRACK:{tid}] invalid status '{status}' (allowed: {sorted(VALID_STATUSES)})")

        t_devices = track.get("devices")
        if not isinstance(t_devices, list) or not t_devices:
            errors.append(f"[TRACK:{tid}] 'devices' must be a non-empty list")
        else:
            unknown = set(t_devices) - known_devices
            if unknown:
                errors.append(f"[TRACK:{tid}] unknown devices: {sorted(unknown)}")

        repos = track.get("repos")
        expected_owner_repos: set[str] = set()
        if not isinstance(repos, list) or not repos:
            errors.append(f"[TRACK:{tid}] 'repos' must be a non-empty list")
        else:
            for url in repos:
                owner_repo = extract_owner_repo(url) if isinstance(url, str) else None
                if not owner_repo:
                    errors.append(f"[TRACK:{tid}] invalid GitHub URL '{url}'")
                    continue
                expected_owner_repos.add(owner_repo)
                repo_basename = owner_repo.split("/", 1)[1]
                seen_repo_names.setdefault(repo_basename, []).append(
                    (tid, str(track.get("disambiguation", "")).strip())
                )

        if "repo_licenses" in track:
            repo_licenses = track["repo_licenses"]
            if not isinstance(repo_licenses, dict):
                errors.append(f"[LICENSES:{tid}] 'repo_licenses' must be a table/dict")
            else:
                license_keys = set(repo_licenses.keys())
                missing = sorted(expected_owner_repos - license_keys)
                extra = sorted(license_keys - expected_owner_repos)
                if missing:
                    errors.append(f"[LICENSES:{tid}] missing license entries for: {missing}")
                if extra:
                    errors.append(f"[LICENSES:{tid}] unexpected license entries for: {extra}")
                for key, val in repo_licenses.items():
                    if not isinstance(val, str) or not val.strip():
                        errors.append(f"[LICENSES:{tid}] license for '{key}' must be a non-empty string")

    for repo_name, owners in seen_repo_names.items():
        if len(owners) > 1:
            for tid, disambig in owners:
                if not disambig:
                    errors.append(
                        f"[DISAMBIGUATION] repo name '{repo_name}' appears in multiple tracks; "
                        f"track '{tid}' must set 'disambiguation'"
                    )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate matrix/devices.toml.")
    parser.add_argument("path", nargs="?", default="matrix/devices.toml")
    args = parser.parse_args()

    errors = validate_devices_toml(Path(args.path))
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print(f"PASS: {args.path} schema, statuses, URLs, repo_licenses, and disambiguation checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
