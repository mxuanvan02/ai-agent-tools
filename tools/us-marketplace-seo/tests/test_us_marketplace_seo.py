"""Offline unit tests for us-marketplace-seo scripts and skill contract."""
from __future__ import annotations

import importlib.util
from pathlib import Path
import tempfile
import unittest

TOOL_DIR = Path(__file__).resolve().parents[1]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


SEO = _load("us_seo_engine", TOOL_DIR / "scripts" / "us_seo_engine.py")
SCOUT = _load("us_keyword_scout", TOOL_DIR / "scripts" / "us_keyword_scout.py")


class TestUSMarketplaceSEO(unittest.TestCase):
    def test_skill_frontmatter_and_playbook_exist(self) -> None:
        skill = (TOOL_DIR / "SKILL.md").read_text(encoding="utf-8")
        self.assertTrue(skill.startswith("---\nname: us-marketplace-seo\n"))
        self.assertTrue((TOOL_DIR / "references" / "tiktok-shop-us-seo-playbook.md").is_file())

    def test_ip_and_franchise_filter_blocks_risky_queries(self) -> None:
        candidates = [
            "pilates princess crewneck",
            "club pilates crewneck",
            "jetset pilates crewneck",
            "nfl game day hoodie",
            "disney vintage sweatshirt",
            "christian dior crewneck sweatshirt",
            "joola pickleball hoodie",
            "sourdough era sweatshirt",
            "sourdough sweatshirt target",
        ]
        safe, rejected = SCOUT.filter_safe_buyer_keywords(candidates)
        self.assertEqual(safe, ["pilates princess crewneck", "sourdough era sweatshirt"])
        self.assertIn("club pilates crewneck", rejected)
        self.assertIn("nfl game day hoodie", rejected)
        self.assertIn("christian dior crewneck sweatshirt", rejected)
        self.assertIn("joola pickleball hoodie", rejected)
        self.assertIn("sourdough sweatshirt target", rejected)

    def test_hat_seo_never_leaks_apparel_words(self) -> None:
        bundle = SEO.build_product_seo_bundle(
            niche="vinted",
            keyword="wiener rides dachshund",
            blank_type="hat",
            color="Black",
            gender="Unisex",
        )
        joined_kw = " ".join(bundle["keywords"]).lower()
        self.assertNotIn("sweatshirt", joined_kw)
        self.assertNotIn("pullover", joined_kw)
        self.assertNotIn("#cozycrewneck", bundle["tiktok_hashtags"].lower())
        self.assertIn("#truckerhat", bundle["tiktok_hashtags"].lower())

    def test_tiktok_title_deduplicates_and_respects_length_limit(self) -> None:
        bundle = SEO.build_product_seo_bundle(
            niche="mahjong",
            keyword="mahjong social club",
            blank_type="crewneck",
            color="Navy",
            gender="Women",
        )
        title = bundle["tiktok_title"]
        self.assertLessEqual(len(title), 120)
        words = [w.lower() for w in title.split()]
        self.assertEqual(words.count("mahjong"), 1)
        self.assertEqual(words.count("club"), 1)
        self.assertEqual(bundle["style_tags"], ["preppy", "retro", "cozy"])

    def test_append_trends_csv_deduplicates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "trends_log.csv"
            added1 = SCOUT.append_keywords_to_trends_log(
                csv_path,
                ["coastal cowgirl sweatshirt", "sourdough era sweatshirt"],
                niche="western",
                peak_window="Mar-Jun",
            )
            added2 = SCOUT.append_keywords_to_trends_log(
                csv_path,
                ["coastal cowgirl sweatshirt", "mahjong sweatshirt women"],
                niche="mahjong",
                peak_window="Year-round",
            )
            self.assertEqual(added1, 2)
            self.assertEqual(added2, 1)


if __name__ == "__main__":
    unittest.main()
