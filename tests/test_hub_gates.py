#!/usr/bin/env python3
"""Offline unit tests (positive + negative cases) for OpenXRing xring-o1-hub deterministic gates."""
from __future__ import annotations

import subprocess
import sys
import tempfile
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
        self.assertEqual(check_agents_budget.check_agents_file(ROOT / "AGENTS.md", max_lines=120), [])
        self.assertEqual(validate_devices_toml.validate_devices_toml(ROOT / "matrix" / "devices.toml"), [])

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

    def test_agents_budget_rejects_bloated_or_unsafe_file(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            bloated = Path(td) / "AGENTS.md"
            bloated.write_text("\n".join(["line"] * 125), encoding="utf-8")
            errs = check_agents_budget.check_agents_file(bloated, max_lines=120)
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
            "check_agents_budget:",
            "agents_path:",
            "max_agents_lines:",
            "RUNNER_TEMP",
        ):
            self.assertIn(token, wf)
        self.assertEqual((ROOT / ".github" / "CODEOWNERS").read_text(encoding="utf-8").strip(), "* @OpenXRing/maintainers")
        self.assertTrue((ROOT / ".gitignore").is_file())
        license_lines = (ROOT / "LICENSE").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(license_lines), 201)
        self.assertIn("Apache License", license_lines[0])


if __name__ == "__main__":
    unittest.main()
