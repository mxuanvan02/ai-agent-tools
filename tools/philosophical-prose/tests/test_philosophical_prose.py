from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class PhilosophicalProseContractTests(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = (
            "SKILL.md",
            "README.md",
            "LICENSE",
            "scripts/public_hygiene_check.py",
        )
        for rel in required:
            with self.subTest(path=rel):
                self.assertTrue((ROOT / rel).is_file())

    def test_frontmatter_metadata(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertIsNotNone(m, "Missing YAML frontmatter block")
        block = m.group(1)
        self.assertRegex(block, r"(?m)^name:\s*philosophical-prose\s*$")
        self.assertRegex(block, r'(?m)^version:\s*"\d+\.\d+\.\d+"\s*$')
        self.assertRegex(block, r"(?m)^description:\s*")

    def test_compact_byte_budget(self) -> None:
        self.assertLess((ROOT / "SKILL.md").stat().st_size, 6000)

    def test_required_sections_present(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for heading in (
            "## 1. Core Three-Part Criterion",
            "## 2. Five Structural Sentence Checks",
            "## 3. Argumentation Standards",
            "## 4. Epistemic Hedging Matrix",
            "## 5. Problem-Driven Title Standard",
        ):
            with self.subTest(heading=heading):
                self.assertIn(heading, text)

    def test_no_robotic_pseudocode_or_leaks(self) -> None:
        text = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        for pat in (
            r"\bOP_[A-Z_]+\b",
            r"\bREWRITE_OP\b",
            r"Eval\(unit\)",
            r"/Users/" + r"van",
            r"document-skills",
        ):
            with self.subTest(pattern=pat):
                self.assertIsNone(re.search(pat, text))


if __name__ == "__main__":
    unittest.main()
