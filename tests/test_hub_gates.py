#!/usr/bin/env python3
"""Offline unit tests (positive + negative cases) for OpenXRing xring-o1-hub deterministic gates."""
from __future__ import annotations

import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import check_agents_budget  # noqa: E402
import check_dco  # noqa: E402
import check_no_blobs  # noqa: E402
import validate_devices_toml  # noqa: E402


class TestHubGates(unittest.TestCase):
    def test_repo_self_checks_pass(self) -> None:
        self.assertEqual(check_no_blobs.scan_directory(ROOT), [])
        self.assertEqual(
            check_agents_budget.check_agents_file(
                ROOT / "AGENTS.md",
                max_lines=200,
                require_redlines=True,
            ),
            [],
        )
        self.assertEqual(validate_devices_toml.validate_devices_toml(ROOT / "matrix" / "devices.toml"), [])

    def test_devices_toml_has_licenses_and_violin_disambiguation(self) -> None:
        data = tomllib.loads((ROOT / "matrix" / "devices.toml").read_text(encoding="utf-8"))
        tracks = {t["id"]: t for t in data["tracks"]}
        self.assertEqual(tracks["hmos-paeoniaos"]["status"], "host-verified")
        self.assertIn("unixnu-shared-core", tracks)
        self.assertIn("https://github.com/ayyy7128/UniXNU-violin", tracks["macos-unixnu-xring"]["repos"])
        self.assertIn("UniXNU-violin", tracks["macos-unixnu-xring"]["disambiguation"])
        self.assertIn("UniXNU-dijun", tracks["macos-unixnu-xring"]["disambiguation"])
        self.assertIn("liang1228", tracks["linux-android-recovery"]["maintainers"])
        self.assertNotIn("ChaYeWuu", tracks["linux-android-recovery"]["maintainers"])
        self.assertIn("https://github.com/liang1228/orangefox-violin-experimental", tracks["linux-android-recovery"]["repos"])
        self.assertIn("https://github.com/ayyy7128/ghostlock-xringo1", tracks["community-references"]["repos"])
        for tid, track in tracks.items():
            self.assertIn("repo_licenses", track, msg=f"missing repo_licenses in {tid}")

    def test_devices_toml_validates_repo_licenses(self) -> None:
        sample = """
schema_version = 1
[devices.dijun]
marketing_name = "Xiaomi 15S Pro"
[[tracks]]
id = "a"
devices = ["dijun"]
status = "host-verified"
repos = ["https://github.com/org1/demo-repo"]
[tracks.repo_licenses]
"org1/other-repo" = ""
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "devices.toml"
            p.write_text(sample, encoding="utf-8")
            errs = validate_devices_toml.validate_devices_toml(p)
            joined = "\n".join(errs)
            self.assertIn("LICENSES:a", joined)
            self.assertIn("missing license entries", joined)
            self.assertIn("unexpected license entries", joined)
            self.assertIn("non-empty string", joined)

    def test_no_blobs_rejects_firmware_and_private_key(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            (base / "ok.md").write_text("# clean doc\n", encoding="utf-8")
            (base / "reefs.bin").write_bytes(b"calib")
            (base / "driver.sys").write_bytes(b"MZ")
            fake_key = "-----BEGIN " + "OPENSSH PRIVATE KEY-----\nabc\n"
            (base / "leak.txt").write_text(fake_key, encoding="utf-8")
            violations = check_no_blobs.scan_directory(base)
            joined = "\n".join(violations)
            self.assertIn("FORBIDDEN_FILE", joined)
            self.assertIn("FORBIDDEN_EXT", joined)
            self.assertIn("PRIVATE_KEY", joined)

    def test_no_blobs_allowlist_skips_fixture_but_blocks_private_key(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            fixtures = base / "tests" / "fixtures"
            fixtures.mkdir(parents=True)
            (fixtures / "sample.bin").write_bytes(b"\x00\x01fixture")
            (fixtures / "big.txt").write_text("x" * (600 * 1024), encoding="utf-8")
            fake_key = "-----BEGIN " + "RSA PRIVATE KEY-----\nsecret\n"
            (fixtures / "key_in_fixture.txt").write_text(fake_key, encoding="utf-8")
            (base / ".xring-blobs-allowlist").write_text(
                "# Allow test fixtures\ntests/fixtures/*\n",
                encoding="utf-8",
            )
            violations = check_no_blobs.scan_directory(base)
            joined = "\n".join(violations)
            self.assertNotIn("sample.bin", joined)
            self.assertNotIn("big.txt", joined)
            self.assertIn("PRIVATE_KEY", joined)
            self.assertIn("key_in_fixture.txt", joined)

    def test_no_blobs_explicit_allowlist_cli(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            (base / "data.bin").write_bytes(b"\x00\x02")
            allow = base / "custom-allow.txt"
            allow.write_text("data.bin\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts" / "check_no_blobs.py"), str(base), "--allowlist", str(allow)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)

    def test_agents_budget_allows_middle_dot_and_optional_redlines(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            agents = Path(td) / "AGENTS.md"
            agents.write_text(
                "# Project Notes\n"
                "Entry A \u00b7 Entry B \u30fb Entry C\n"
                "line 3\n"
                "line 4\n"
                "line 5\n",
                encoding="utf-8",
            )
            # Default mode: allows middle dot and does not require redline keywords.
            self.assertEqual(check_agents_budget.check_agents_file(agents), [])
            # Explicit require_redlines catches missing keywords.
            errs = check_agents_budget.check_agents_file(agents, require_redlines=True)
            self.assertTrue(any("MISSING_SECTION" in e for e in errs))
            # CLI --warn-only exits 0 even with missing sections.
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(ROOT / "scripts" / "check_agents_budget.py"),
                    str(agents),
                    "--require-redlines",
                    "--warn-only",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertIn("WARN:", proc.stderr)

    def test_agents_budget_rejects_bloated_or_unsafe_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bloated = Path(td) / "AGENTS.md"
            bloated.write_text("\n".join(["line"] * 205), encoding="utf-8")
            errs = check_agents_budget.check_agents_file(bloated, max_lines=200, require_redlines=True)
            joined = "\n".join(errs)
            self.assertIn("BLOATED", joined)
            self.assertIn("MISSING_SECTION", joined)

    def test_devices_toml_requires_disambiguation_on_duplicate_repo_name(self) -> None:
        sample = """
schema_version = 1
[devices.dijun]
marketing_name = "Xiaomi 15S Pro"
[[tracks]]
id = "a"
devices = ["dijun"]
status = "hardware-verified"
repos = ["https://github.com/org1/UniXNU-dijun"]
[[tracks]]
id = "b"
devices = ["dijun"]
status = "hardware-verified"
repos = ["https://github.com/org2/UniXNU-dijun"]
"""
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "devices.toml"
            p.write_text(sample, encoding="utf-8")
            errs = validate_devices_toml.validate_devices_toml(p)
            self.assertTrue(any("DISAMBIGUATION" in e for e in errs))

    def test_dco_validator_positive_and_negative(self) -> None:
        self.assertTrue(check_dco.check_commit_message("docs: init\n\nSigned-off-by: Dev <dev@example.com>\n"))
        self.assertFalse(check_dco.check_commit_message("docs: forgot signoff\n"))
        with tempfile.TemporaryDirectory() as td:
            subprocess.run(["git", "init", "-q", "-b", "main"], cwd=td, check=True)
            subprocess.run(["git", "config", "user.name", "Test User"], cwd=td, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=td, check=True)
            f = Path(td) / "a.txt"
            f.write_text("1\n", encoding="utf-8")
            subprocess.run(["git", "add", "a.txt"], cwd=td, check=True)
            subprocess.run(["git", "commit", "-q", "-s", "-m", "feat: first"], cwd=td, check=True)
            f.write_text("2\n", encoding="utf-8")
            subprocess.run(["git", "add", "a.txt"], cwd=td, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "feat: unsigned"], cwd=td, check=True)
            self.assertEqual(check_dco.check_git_range("HEAD~1..HEAD", cwd=td).__len__(), 1)

    def test_reusable_workflow_and_governance_files_present(self) -> None:
        wf = (ROOT / ".github" / "workflows" / "reusable-xring-gates.yml").read_text(encoding="utf-8")
        for token in (
            "workflow_call:",
            "check_dco:",
            "check_no_blobs:",
            "blob_allowlist:",
            "check_agents_budget:",
            "agents_path:",
            "max_agents_lines:",
            "RUNNER_TEMP",
        ):
            self.assertIn(token, wf)
        self.assertRegex(wf, re.compile(r"check_agents_budget:[\s\S]*?default:\s*false"))
        self.assertRegex(wf, re.compile(r"max_agents_lines:[\s\S]*?default:\s*200"))
        self.assertEqual((ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8").strip(), "* @OpenXRing/maintainers")
        self.assertTrue((ROOT / ".gitignore").is_file())
        license_lines = (ROOT / "LICENSE").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(license_lines), 201)
        self.assertIn("Apache License", license_lines[0])


if __name__ == "__main__":
    unittest.main()
