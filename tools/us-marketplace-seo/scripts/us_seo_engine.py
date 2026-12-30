#!/usr/bin/env python3
"""Shared US Marketplace SEO Engine for Poshmark, Vinted & TikTok Shop US.

Generates IP-safe, US-buyer-aligned:
- Poshmark aesthetic Style Tags (max 3, matching search filters)
- Multi-word US buyer search phrases (never broken single stopwords)
- Garment-aware separation (hats never inherit sweatshirt/pullover terms)
- Deduplicated TikTok Shop US SEO Title (<=120 chars) & tight Hashtags

Usage:
    python3 us_seo_engine.py --niche baking --keyword "sourdough social club" --blank-type crewneck --color Sand
"""
from __future__ import annotations

import argparse
import json
import re
from typing import Any

# Curated US buyer SEO profiles by niche (100% IP-safe, zero trademarked brands/leagues)
NICHE_SEO_PROFILES: dict[str, dict[str, Any]] = {
    "bookish": {
        "style_tags": ["cozy", "academia", "vintage"],
        "phrases": ["book lover gift", "cozy reading sweatshirt", "bookish aesthetic", "introvert reader"],
        "tiktok_vibe": "Cozy Bookish Academia Vintage",
        "tiktok_tags": ["#booktok", "#bookishstyle", "#cozyreader", "#academiaaesthetic"],
    },
    "coffee": {
        "style_tags": ["cozy", "retro", "minimalist"],
        "phrases": ["coffee lover sweatshirt", "sunday coffee aesthetic", "cafe graphic pullover", "cozy morning vibe"],
        "tiktok_vibe": "Cozy Cafe Minimalist Retro",
        "tiktok_tags": ["#coffeelover", "#cozycrewneck", "#slowmornings", "#cafeaesthetic"],
    },
    "socialclub": {
        "style_tags": ["cozy", "retro", "minimalist"],
        "phrases": ["social club sweatshirt", "retro varsity pullover", "cozy weekend style", "minimalist graphic"],
        "tiktok_vibe": "Retro Social Club Cozy Minimalist",
        "tiktok_tags": ["#cozystyle", "#retrocrewneck", "#weekendwear", "#minimalistaesthetic"],
    },
    "faith": {
        "style_tags": ["cozy", "minimalist", "casual"],
        "phrases": ["christian crewneck sweatshirt", "minimalist faith apparel", "encouraging quote gift", "cozy everyday pullover"],
        "tiktok_vibe": "Minimalist Faith Cozy Christian",
        "tiktok_tags": ["#faithapparel", "#christianstyle", "#cozycrewneck", "#minimalistfashion"],
    },
    "wellness": {
        "style_tags": ["cozy", "athleisure", "minimalist"],
        "phrases": ["pilates crewneck sweatshirt", "matcha lover gift", "clean girl athleisure", "wellness club pullover"],
        "tiktok_vibe": "Clean Girl Athleisure Cozy Wellness",
        "tiktok_tags": ["#pilatesgirl", "#matchalover", "#athleisurestyle", "#cozycrewneck"],
    },
    "valentine": {
        "style_tags": ["cozy", "cute", "casual"],
        "phrases": ["cute valentine sweatshirt", "galentines day gift", "cozy love pullover", "women valentine crewneck"],
        "tiktok_vibe": "Cute Cozy Valentine Gift",
        "tiktok_tags": ["#valentinesoutfit", "#galentinesday", "#cozycrewneck", "#giftforher"],
    },
    "pet": {
        "style_tags": ["cozy", "cute", "casual"],
        "phrases": ["dog mom crewneck", "pet lover gift", "cute animal sweatshirt", "cozy casual pullover"],
        "tiktok_vibe": "Cute Cozy Pet Mom Gift",
        "tiktok_tags": ["#dogmom", "#catmom", "#petlovergift", "#cozycrewneck"],
    },
    "dog": {
        "style_tags": ["cozy", "cute", "casual"],
        "phrases": ["dog mom crewneck", "dog lover gift", "puppy graphic sweatshirt", "cozy pet parent"],
        "tiktok_vibe": "Cute Cozy Dog Mom Gift",
        "tiktok_tags": ["#dogmom", "#doglover", "#cozycrewneck", "#petparent"],
    },
    "cat": {
        "style_tags": ["cozy", "cute", "casual"],
        "phrases": ["cat mom crewneck", "cat lover gift", "cute kitty sweatshirt", "cozy pet parent"],
        "tiktok_vibe": "Cute Cozy Cat Mom Gift",
        "tiktok_tags": ["#catmom", "#catlover", "#cozycrewneck", "#petparent"],
    },
    "western": {
        "style_tags": ["western", "boho", "vintage"],
        "phrases": ["coastal cowgirl sweatshirt", "western boho pullover", "vintage rodeo aesthetic", "country concert top"],
        "tiktok_vibe": "Vintage Coastal Cowgirl Western Boho",
        "tiktok_tags": ["#coastalcowgirl", "#westernstyle", "#bohosweatshirt", "#countrystyle"],
    },
    "cowgirl": {
        "style_tags": ["western", "boho", "vintage"],
        "phrases": ["coastal cowgirl sweatshirt", "western graphic top", "vintage country vibe", "boho cowgirl gift"],
        "tiktok_vibe": "Vintage Coastal Cowgirl Western",
        "tiktok_tags": ["#coastalcowgirl", "#westernwear", "#cowgirlstyle", "#vintagevibes"],
    },
    "botanical": {
        "style_tags": ["boho", "outdoorsy", "vintage"],
        "phrases": ["wildflower crewneck sweatshirt", "botanical line art", "granola girl aesthetic", "nature lover gift"],
        "tiktok_vibe": "Vintage Botanical Wildflower Nature",
        "tiktok_tags": ["#granolagirl", "#wildflower", "#botanicalstyle", "#naturelover"],
    },
    "outdoor": {
        "style_tags": ["outdoorsy", "vintage", "casual"],
        "phrases": ["retro outdoor hoodie", "hiking camp gift", "nature adventure apparel", "vintage trail vibe"],
        "tiktok_vibe": "Retro Outdoor Hiking Adventure",
        "tiktok_tags": ["#outdoorstyle", "#hikinglife", "#campingvibes", "#retrohoodie"],
    },
    "camping": {
        "style_tags": ["outdoorsy", "vintage", "casual"],
        "phrases": ["vintage camping sweatshirt", "outdoor trail gift", "lake life pullover", "nature lover top"],
        "tiktok_vibe": "Vintage Camping Outdoor Adventure",
        "tiktok_tags": ["#campinglife", "#outdoorgear", "#lakelife", "#cozyhoodie"],
    },
    "gameday": {
        "style_tags": ["sporty", "retro", "casual"],
        "phrases": ["game day sweatshirt women", "tailgate watch party", "sunday football humor", "retro varsity pullover"],
        "tiktok_vibe": "Retro Game Day Tailgate Cozy",
        "tiktok_tags": ["#gamedayoutfit", "#tailgatestyle", "#footballseason", "#cozycrewneck"],
    },
    "sports": {
        "style_tags": ["sporty", "retro", "casual"],
        "phrases": ["retro sports club", "pickleball social club", "preppy athletic pullover", "casual weekend wear"],
        "tiktok_vibe": "Preppy Retro Athletic Club",
        "tiktok_tags": ["#sportystyle", "#pickleballlife", "#preppyaesthetic", "#retrocrewneck"],
    },
    "basketball": {
        "style_tags": ["sporty", "retro", "casual"],
        "phrases": ["retro hoops sweatshirt", "basketball watch party", "vintage court graphic", "sporty casual pullover"],
        "tiktok_vibe": "Retro Hoops Vintage Sporty",
        "tiktok_tags": ["#hoopsstyle", "#gamedayoutfit", "#retrocrewneck", "#sportycasual"],
    },
    "baseball": {
        "style_tags": ["sporty", "retro", "casual"],
        "phrases": ["retro ballpark top", "baseball mom dad gift", "vintage summer sport", "casual game day"],
        "tiktok_vibe": "Vintage Ballpark Summer Sporty",
        "tiktok_tags": ["#ballparkstyle", "#baseballmom", "#summertee", "#retrocap"],
    },
    "stpatricks": {
        "style_tags": ["cozy", "holiday", "retro"],
        "phrases": ["subtle st patricks sweatshirt", "lucky clover pullover", "retro lucky aesthetic", "spring green cozy"],
        "tiktok_vibe": "Subtle Retro Lucky Clover",
        "tiktok_tags": ["#stpatricksday", "#luckyvibes", "#cozycrewneck", "#springstyle"],
    },
    "xmas": {
        "style_tags": ["cozy", "holiday", "retro"],
        "phrases": ["funny christmas hoodie", "holiday gift sweatshirt", "cozy winter pullover", "retro festive wear"],
        "tiktok_vibe": "Cozy Retro Holiday Gift",
        "tiktok_tags": ["#christmasoutfit", "#holidaygift", "#cozyhoodie", "#winterstyle"],
    },
    "halloween": {
        "style_tags": ["cozy", "holiday", "retro"],
        "phrases": ["retro spooky sweatshirt", "cute ghost pullover", "fall cozy hoodie", "autumn graphic wear"],
        "tiktok_vibe": "Retro Spooky Cozy Fall",
        "tiktok_tags": ["#spookyseason", "#falloutfits", "#cozyhoodie", "#halloweenvibes"],
    },
    "easter": {
        "style_tags": ["cozy", "holiday", "cute"],
        "phrases": ["easter crewneck sweatshirt", "pastel spring pullover", "cute floral bunny", "spring brunch outfit"],
        "tiktok_vibe": "Pastel Spring Cozy Easter",
        "tiktok_tags": ["#easteroutfit", "#springstyle", "#pastelcrewneck", "#cozyvibes"],
    },
    "mama": {
        "style_tags": ["cozy", "minimalist", "casual"],
        "phrases": ["mama crewneck sweatshirt", "mothers day gift", "minimalist mom pullover", "cozy mom life"],
        "tiktok_vibe": "Minimalist Cozy Mama Gift",
        "tiktok_tags": ["#momlife", "#mothersdaygift", "#mamasweatshirt", "#cozycrewneck"],
    },
    "teacher": {
        "style_tags": ["cozy", "minimalist", "casual"],
        "phrases": ["teacher crewneck sweatshirt", "teacher appreciation gift", "back to school top", "cute floral teacher"],
        "tiktok_vibe": "Cute Cozy Teacher Appreciation",
        "tiktok_tags": ["#teacherlife", "#teachergift", "#backtoschool", "#cozycrewneck"],
    },
    "nurse": {
        "style_tags": ["cozy", "minimalist", "casual"],
        "phrases": ["nurse life sweatshirt", "nurses week gift", "cozy scrub layer", "minimalist healthcare pullover"],
        "tiktok_vibe": "Cozy Minimalist Nurse Gift",
        "tiktok_tags": ["#nurselife", "#nursesweek", "#nursegift", "#cozycrewneck"],
    },
    "baking": {
        "style_tags": ["cozy", "cottagecore", "vintage"],
        "phrases": ["sourdough sweatshirt", "sourdough era sweatshirt", "artisan baker gift", "slow kitchen pullover"],
        "tiktok_vibe": "Cozy Sourdough Cottagecore Vintage",
        "tiktok_tags": ["#sourdough", "#sourdoughbaking", "#cottagecorestyle", "#cozycrewneck"],
    },
    "mahjong": {
        "style_tags": ["preppy", "retro", "cozy"],
        "phrases": ["mahjong sweatshirt women", "mahjong club crewneck", "game night gift", "preppy social club pullover"],
        "tiktok_vibe": "Preppy Modern Mahjong Social Club",
        "tiktok_tags": ["#mahjong", "#mahjongclub", "#gamenightoutfit", "#preppystyle"],
    },
    "pickleball": {
        "style_tags": ["sporty", "preppy", "retro"],
        "phrases": ["pickleball club hoodie", "pickleball hoodie women", "preppy court sweatshirt", "retro pickleball gift"],
        "tiktok_vibe": "Preppy Retro Pickleball Club",
        "tiktok_tags": ["#pickleball", "#pickleballlife", "#preppyathletic", "#cozyhoodie"],
    },
    "runclub": {
        "style_tags": ["athleisure", "retro", "cozy"],
        "phrases": ["run club sweatshirt", "runners club sweatshirt", "post run coffee pullover", "retro athletic crewneck"],
        "tiktok_vibe": "Retro Run Club Athleisure Cozy",
        "tiktok_tags": ["#runclub", "#runningcommunity", "#athleisurestyle", "#cozycrewneck"],
    },
}

DEFAULT_PROFILE: dict[str, Any] = {
    "style_tags": ["cozy", "retro", "casual"],
    "phrases": ["cozy oversized sweatshirt", "vintage everyday wear", "casual weekend gift", "soft fleece pullover"],
    "tiktok_vibe": "Cozy Vintage Everyday",
    "tiktok_tags": ["#cozycrewneck", "#vintagestyle", "#everydayoutfit", "#casualwear"],
}

GARMENT_SEARCH_NAMES: dict[str, str] = {
    "crewneck": "crewneck sweatshirt",
    "hoodie": "pullover hoodie",
    "tee": "graphic t-shirt",
    "hat": "dad hat cap",
}

_FORBIDDEN_SEO_RE = re.compile(
    r"\b(print|printed|pod|dropship|nfl|nba|mlb|nhl|ncaa|super\s*bowl|march\s*madness|"
    r"coachella|disney|marvel|snoopy|hello\s*kitty|nike|carhartt|taylor\s*swift)\b",
    re.IGNORECASE,
)
_HAT_GARMENT_RE = re.compile(r"\b(crewneck\s+sweatshirt|sweatshirt|crewneck|hoodie|pullover)\b", re.IGNORECASE)
_HAT_TAG_RE = re.compile(r"#(cozycrewneck|retrocrewneck|cozyhoodie|retrohoodie|bohosweatshirt|mamasweatshirt)\b", re.IGNORECASE)

_KEYWORD_NICHE_HINTS: tuple[tuple[tuple[str, ...], str], ...] = (
    (("dachshund", "wiener", "golden retriever", "golden era", "puppy", "paw", "dog"), "dog"),
    (("cat", "kitty", "meow"), "cat"),
    (("sourdough", "baker", "baking", "bread", "kitchen"), "baking"),
    (("mahjong", "bam crak", "tile"), "mahjong"),
    (("pickleball", "dink", "paddle"), "pickleball"),
    (("run club", "runners club", "slow miles", "marathon"), "runclub"),
    (("duck", "deer", "antler", "camo", "hike", "trail", "blue collar", "dirty hands", "camp"), "outdoor"),
    (("god", "faith", "grace", "jesus", "cross", "bless"), "faith"),
    (("pilates", "matcha", "yoga", "wellness"), "wellness"),
    (("cowgirl", "rodeo", "western", "boots"), "western"),
)


def resolve_niche_profile(norm_niche: str, kw_clean: str = "") -> dict[str, Any]:
    n = norm_niche.strip().lower()
    k = kw_clean.strip().lower()
    for triggers, mapped in _KEYWORD_NICHE_HINTS:
        if any(t in k for t in triggers) and (not n or n in {"socialclub", "hat", "hats", "vinted", "other", "general"}):
            return NICHE_SEO_PROFILES[mapped]
    if n in NICHE_SEO_PROFILES:
        return NICHE_SEO_PROFILES[n]
    for key, prof in NICHE_SEO_PROFILES.items():
        if key in n or key in k:
            return prof
    return DEFAULT_PROFILE


def _clean_phrase(text: str) -> str:
    clean = " ".join(text.strip().lower().split())
    if not clean or _FORBIDDEN_SEO_RE.search(clean):
        return ""
    return clean


def _dedupe_phrases(items: list[str], limit: int = 5) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for raw in items:
        p = _clean_phrase(raw)
        if not p or p in seen:
            continue
        seen.add(p)
        out.append(p)
        if len(out) >= limit:
            break
    return out


def build_product_seo_bundle(
    *,
    niche: str,
    keyword: str,
    blank_type: str = "crewneck",
    color: str = "",
    gender: str = "Women",
) -> dict[str, Any]:
    """Build synchronized US Marketplace SEO metadata for a single product/variant."""
    norm_niche = niche.strip().lower()
    kw_clean = " ".join(keyword.strip().lower().split())
    prof = resolve_niche_profile(norm_niche, kw_clean)

    garment_name = GARMENT_SEARCH_NAMES.get(blank_type.strip().lower(), "sweatshirt")
    short_garment = (
        "hoodie" if blank_type == "hoodie"
        else ("tee" if blank_type == "tee" else ("hat" if blank_type == "hat" else "sweatshirt"))
    )
    color_clean = color.strip().lower()

    candidates: list[str] = []
    if kw_clean:
        candidates.append(kw_clean)
        if short_garment not in kw_clean and "crewneck" not in kw_clean:
            candidates.append(f"{kw_clean} {short_garment}")
    if color_clean and color_clean != "multi":
        candidates.append(f"{color_clean} {garment_name}")
    prof_phrases = [
        _HAT_GARMENT_RE.sub("trucker hat", p) if blank_type == "hat" else p
        for p in prof["phrases"]
    ]
    candidates.extend(prof_phrases)

    if "dog" in kw_clean and blank_type != "hat":
        candidates.insert(2, "dog mom crewneck")
    elif "cat" in kw_clean and blank_type != "hat":
        candidates.insert(2, "cat mom crewneck")

    keywords = _dedupe_phrases(candidates, limit=5)

    kw_title = kw_clean.title() if kw_clean else norm_niche.title()
    fit_word = "Unstructured" if blank_type == "hat" else "Oversized"
    gender_word = "Women" if gender.strip().lower() == "women" else "Unisex"
    raw_tt = f"{fit_word} {kw_title} {garment_name.title()} {prof['tiktok_vibe']} {gender_word}"

    words: list[str] = []
    seen_w: set[str] = set()
    keep_dupes = {"in", "my", "for", "of", "the", "and", "to", "by", "is"}
    for w in raw_tt.split():
        wl = w.lower()
        if wl in seen_w and wl not in keep_dupes:
            continue
        seen_w.add(wl)
        words.append(w)
    tt_title = " ".join(words)[:120].rstrip()
    if _FORBIDDEN_SEO_RE.search(tt_title):
        tt_title = _FORBIDDEN_SEO_RE.sub("", tt_title)
        tt_title = " ".join(tt_title.split())

    tt_tags = [
        _HAT_TAG_RE.sub("#truckerhat", t) if blank_type == "hat" else t
        for t in prof["tiktok_tags"][:4]
    ]
    return {
        "style_tags": list(prof["style_tags"][:3]),
        "keywords": keywords,
        "tiktok_title": tt_title,
        "tiktok_hashtags": " ".join(tt_tags),
    }


def needs_keyword_upgrade(keywords: Any) -> bool:
    """Detect broken single-word split keywords that need multi-word US phrase enrichment."""
    if not isinstance(keywords, list) or len(keywords) < 3:
        return True
    multi_word = sum(1 for k in keywords if isinstance(k, str) and " " in k.strip())
    return multi_word < 2


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate synchronized US Marketplace SEO metadata.")
    parser.add_argument("--niche", required=True, help="Target niche (e.g. baking, western, mahjong, dog)")
    parser.add_argument("--keyword", required=True, help="Primary US buyer search keyword")
    parser.add_argument("--blank-type", default="crewneck", choices=["crewneck", "hoodie", "tee", "hat"])
    parser.add_argument("--color", default="", help="Garment color (e.g. Sand, Navy, Forest Green)")
    parser.add_argument("--gender", default="Women", choices=["Women", "Unisex", "Men"])
    args = parser.parse_args(argv)
    bundle = build_product_seo_bundle(
        niche=args.niche,
        keyword=args.keyword,
        blank_type=args.blank_type,
        color=args.color,
        gender=args.gender,
    )
    print(json.dumps(bundle, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
