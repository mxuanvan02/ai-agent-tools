from __future__ import annotations

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROSE_FILES = (
    ROOT / "SKILL.md",
    ROOT / "references" / "close-reading-and-comparative.md",
    ROOT / "references" / "philology-and-intellectual-history.md",
)


class LiteraryProseContractTests(unittest.TestCase):
    def test_required_files_exist(self) -> None:
        required = (
            "SKILL.md",
            "README.md",
            "LICENSE",
            "references/close-reading-and-comparative.md",
            "references/philology-and-intellectual-history.md",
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
        self.assertRegex(block, r"(?m)^name:\s*literary-prose\s*$")
        self.assertRegex(block, r'(?m)^version:\s*"\d+\.\d+\.\d+"\s*$')
        self.assertRegex(block, r"(?m)^description:\s*")

    def test_compact_byte_budgets(self) -> None:
        skill_bytes = (ROOT / "SKILL.md").stat().st_size
        track_a_bytes = (ROOT / "references" / "close-reading-and-comparative.md").stat().st_size
        track_b_bytes = (ROOT / "references" / "philology-and-intellectual-history.md").stat().st_size
        total = skill_bytes + track_a_bytes + track_b_bytes
        self.assertLess(skill_bytes, 6000)
        self.assertLess(track_a_bytes, 5000)
        self.assertLess(track_b_bytes, 5000)
        self.assertLess(total, 14000)

    def test_relative_links_resolve_inside_tool(self) -> None:
        link_re = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
        checked = 0
        for path in PROSE_FILES:
            text = path.read_text(encoding="utf-8")
            for target in link_re.findall(text):
                if target.startswith(("http://", "https://", "#")):
                    continue
                resolved = (path.parent / target.split("#", 1)[0]).resolve()
                checked += 1
                with self.subTest(source=str(path.relative_to(ROOT)), target=target):
                    self.assertTrue(resolved.is_file())
                    self.assertIn(ROOT.resolve(), resolved.parents)
        self.assertGreaterEqual(checked, 4)

    def test_no_robotic_pseudocode_tokens(self) -> None:
        patterns = (
            r"\bOP_[A-Z_]+\b",
            r"\bREWRITE_OP\b",
            r"Eval\(unit\)",
            r"\bP_(?:EVIDENCE|SYNTAX|LEXICON|FORCE|PERSONA|PUNCTUATION)\b",
        )
        for path in PROSE_FILES:
            text = path.read_text(encoding="utf-8")
            for pat in patterns:
                with self.subTest(path=str(path.relative_to(ROOT)), pattern=pat):
                    self.assertIsNone(re.search(pat, text))

    def test_no_case_study_or_dangling_cross_skill_tokens(self) -> None:
        patterns = (
            r"\bOvid\b",
            r"Han Kang",
            r"\bFoucault\b",
            r"\bGenette\b",
            r"Metamorphoses",
            r"document-skills",
            r"ai-pattern-vietnamese",
            r"64 trường hợp",
        )
        for path in PROSE_FILES:
            text = path.read_text(encoding="utf-8")
            for pat in patterns:
                with self.subTest(path=str(path.relative_to(ROOT)), pattern=pat):
                    self.assertIsNone(re.search(pat, text, re.I))


if __name__ == "__main__":
    unittest.main()
