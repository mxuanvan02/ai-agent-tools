#!/usr/bin/env python3
"""Integrity tests for this package, including proof that every gate can FAIL.

A gate that has never been observed to fail is a proposal, not a control. So the
tests below do not only assert a green run; each one copies the package to a
temporary directory, plants the specific defect the gate exists for, and asserts a
non-zero exit *and* a message naming the mechanism. That makes the negative case part
of the CI run instead of a manual step someone skips.

Run: python3 -m unittest discover -s tests -v
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOL_DIR = Path(__file__).resolve().parents[1]
SCRIPTS = TOOL_DIR / "scripts"
ASSET_REL = Path("assets") / "playbooks.json"


def run(script: str, *args: str, tool_dir: Path | None = None) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(SCRIPTS / script)]
    if tool_dir is not None:
        command += ["--tool-dir", str(tool_dir)]
    command += list(args)
    return subprocess.run(command, capture_output=True, text=True, timeout=180)


def run_in_place(tool_dir: Path, script: str) -> subprocess.CompletedProcess[str]:
    """Run a copy of a script that derives its own directory from ``__file__``.

    ``public_hygiene_check.py`` ships byte-identically in every tool and takes no
    arguments -- it scans the directory above itself. Testing it against a mutated
    copy therefore requires executing the copy inside that copy. Invoking the original
    would scan the clean package and report PASS, which reads as "the gate cannot
    fail" rather than "the test looked at the wrong tree".
    """
    return subprocess.run(
        [sys.executable, str(tool_dir / "scripts" / script)],
        capture_output=True,
        text=True,
        timeout=180,
    )


def read_asset(tool_dir: Path = TOOL_DIR) -> dict:
    with (tool_dir / ASSET_REL).open(encoding="utf-8") as handle:
        return json.load(handle)


def write_asset(asset: dict, tool_dir: Path) -> None:
    with (tool_dir / ASSET_REL).open("w", encoding="utf-8") as handle:
        json.dump(asset, handle, ensure_ascii=False, indent=2)


def frontmatter(path: Path) -> dict[str, str]:
    """Minimal parser for the flat ``key: value`` keys this package needs.

    Deliberately not PyYAML: the gate must run on a bare interpreter, and a missing
    optional dependency turning into a skipped test is exactly how a package loses a
    gate without anyone noticing.
    """
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        raise AssertionError("SKILL.md must start with YAML frontmatter")
    end = text.find("\n---\n", 4)
    if end == -1:
        raise AssertionError("SKILL.md frontmatter is not closed")
    data: dict[str, str] = {}
    for line in text[4:end].splitlines():
        if not line or line.startswith((" ", "\t", "#")) or ":" not in line:
            continue
        key, _, value = line.partition(":")
        data[key.strip()] = value.strip().strip('"')
    return data


class GreenPath(unittest.TestCase):
    def test_build_check_reports_no_drift(self) -> None:
        result = run("build_playbooks.py", "--check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_validate_reports_gates_pass(self) -> None:
        result = run("validate_playbooks.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASS", result.stdout)

    def test_hygiene_reports_clean(self) -> None:
        result = run("public_hygiene_check.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_frontmatter_declares_field_category(self) -> None:
        data = frontmatter(TOOL_DIR / "SKILL.md")
        self.assertEqual(data.get("name"), "vietnamese-instructional-design")
        self.assertEqual(data.get("license"), "MIT")
        body = (TOOL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("category: giao-duc", body)


class Structure(unittest.TestCase):
    def test_router_points_at_the_index(self) -> None:
        body = (TOOL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("references/index.md", body)

    def test_index_lists_every_playbook(self) -> None:
        index = (TOOL_DIR / "references" / "index.md").read_text(encoding="utf-8")
        for pb in read_asset()["playbooks"]:
            target = f"{pb['domain']}/{pb['id']}.md"
            self.assertIn(target, index, f"index.md thiếu {target}")

    def test_every_playbook_file_exists(self) -> None:
        asset = read_asset()
        for pb in asset["playbooks"]:
            path = TOOL_DIR / "references" / pb["domain"] / f"{pb['id']}.md"
            self.assertTrue(path.is_file(), f"thiếu {path.relative_to(TOOL_DIR)}")

    def test_no_link_escapes_the_package(self) -> None:
        for path in sorted((TOOL_DIR / "references").rglob("*.md")):
            for line in path.read_text(encoding="utf-8").splitlines():
                if "](" not in line:
                    continue
                for piece in line.split("](")[1:]:
                    target = piece.split(")")[0]
                    self.assertFalse(
                        target.startswith(("/", "..", "file:")),
                        f"{path.name}: link trỏ ra ngoài gói: {target}",
                    )


class GatesBite(unittest.TestCase):
    """Each test plants the defect the gate exists for and expects a red run."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name) / "pkg"
        shutil.copytree(TOOL_DIR, self.tmp)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_missing_doi_on_strong_claim_fails(self) -> None:
        asset = read_asset(self.tmp)
        target = asset["playbooks"][0]
        self.assertEqual(target["evidence_strength"], "strong")
        target["sources"] = []
        write_asset(asset, self.tmp)
        result = run("validate_playbooks.py", tool_dir=self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("DOI", result.stdout)

    def test_wrong_doi_title_shape_fails(self) -> None:
        asset = read_asset(self.tmp)
        asset["playbooks"][0]["sources"][0]["id"] = "not-a-doi"
        write_asset(asset, self.tmp)
        result = run("validate_playbooks.py", tool_dir=self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("DOI", result.stdout)

    def test_empty_vi_fit_fails(self) -> None:
        asset = read_asset(self.tmp)
        asset["playbooks"][1]["vi_fit"] = []
        write_asset(asset, self.tmp)
        result = run("validate_playbooks.py", tool_dir=self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("vi_fit", result.stdout)

    def test_unknown_chain_target_fails(self) -> None:
        asset = read_asset(self.tmp)
        asset["playbooks"][2]["chains_with"] = ["khong-ton-tai"]
        write_asset(asset, self.tmp)
        result = run("validate_playbooks.py", tool_dir=self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("khong-ton-tai", result.stdout)

    def test_oversized_reference_fails(self) -> None:
        target = self.tmp / "references" / "vi-context.md"
        target.write_text("x" * 4000, encoding="utf-8")
        result = run("validate_playbooks.py", tool_dir=self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("quá cỡ", result.stdout)

    def test_hand_edited_reference_is_drift(self) -> None:
        asset = read_asset(self.tmp)
        pb = asset["playbooks"][0]
        path = self.tmp / "references" / pb["domain"] / f"{pb['id']}.md"
        path.write_text(path.read_text(encoding="utf-8") + "\nthêm tay\n", encoding="utf-8")
        result = run("build_playbooks.py", "--check", tool_dir=self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("drift", result.stdout)

    def test_orphan_reference_is_reported(self) -> None:
        orphan = self.tmp / "references" / "hoc-tap-tri-nho" / "la.md"
        orphan.write_text("# lạ\n", encoding="utf-8")
        result = run("build_playbooks.py", "--check", tool_dir=self.tmp)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("orphan", result.stdout)

    def test_hygiene_catches_internal_path(self) -> None:
        target = self.tmp / "references" / "vi-context.md"
        # Assembled at runtime so this test file does not trip the gate it tests.
        leak = "/" + "home/" + "van" + "/du-lieu"
        target.write_text(target.read_text(encoding="utf-8") + f"\n{leak}\n", encoding="utf-8")
        result = run_in_place(self.tmp, "public_hygiene_check.py")
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn("internal-path", result.stdout)


class Counters(unittest.TestCase):
    def test_playbook_count_matches_generated_files(self) -> None:
        asset = read_asset()
        generated = [
            p
            for p in (TOOL_DIR / "references").rglob("*.md")
            if p.name not in {"index.md", "vi-context.md"}
        ]
        self.assertEqual(len(generated), len(asset["playbooks"]))


if __name__ == "__main__":
    unittest.main()
