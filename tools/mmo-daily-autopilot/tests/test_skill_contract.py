"""Offline contract tests for mmo-daily-autopilot."""
from __future__ import annotations

from pathlib import Path
import unittest

TOOL_DIR = Path(__file__).resolve().parents[1]


class TestMMODailyAutopilotContract(unittest.TestCase):
    def test_frontmatter_and_three_modes(self) -> None:
        text = (TOOL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("---\nname: mmo-daily-autopilot\n"))
        for required in (
            "Mode A — Daily Brief",
            "Mode B — Full Daily Build",
            "Mode C — Close Loop & Audit",
            "Account Health Gates",
            "Made-to-Order (MTO)",
            "1 SKU = 1 active account",
        ):
            self.assertIn(required, text)

    def test_no_private_paths_or_internal_domains(self) -> None:
        text = (TOOL_DIR / "SKILL.md").read_text(encoding="utf-8").lower()
        for forbidden in ("/users/", "37ecom", "127.0.0.1"):
            self.assertNotIn(forbidden, text)


if __name__ == "__main__":
    unittest.main()
