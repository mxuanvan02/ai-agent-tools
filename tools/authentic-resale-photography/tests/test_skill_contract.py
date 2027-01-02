"""Offline contract tests for authentic-resale-photography."""
from __future__ import annotations

from pathlib import Path
import unittest

TOOL_DIR = Path(__file__).resolve().parents[1]


class TestAuthenticResalePhotographyContract(unittest.TestCase):
    def test_frontmatter_and_core_gates(self) -> None:
        text = (TOOL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: authentic-resale-photography\n"))
        for required in (
            "Five Visual Realism Laws",
            "Spatial Continuity & Color Parity Law",
            "Seven Proven Product States",
            "Platform Split Rule",
            "Hoodie Drawstring & Print Placement Gate",
            "Metadata Sanitization Gate",
            "Anti-Industrial Human Listing Copy Rules",
            "Quarantine Burned Backgrounds",
        ):
            self.assertIn(required, text)

    def test_no_private_paths_or_internal_domains(self) -> None:
        text = (TOOL_DIR / "SKILL.md").read_text(encoding="utf-8").lower()
        for forbidden in ("/users/", "37ecom", "127.0.0.1"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
