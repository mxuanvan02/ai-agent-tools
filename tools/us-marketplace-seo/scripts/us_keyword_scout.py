#!/usr/bin/env python3
"""Zero-cost US Marketplace Keyword Scout (Google US Autocomplete + IP/Brand Filter).

Designed as the free live companion/fallback to Semrush MCP when API units are 0.
Queries US Google Autocomplete (`gl=us&hl=en`), strips trademarked brands, franchises,
sports leagues, and retail stores, and optionally appends clean `safe` keywords to a CSV log.

Usage:
    python3 us_keyword_scout.py --seeds "coastal cowgirl sweatshirt,dog mom crewneck"
    python3 us_keyword_scout.py --seeds "sourdough sweatshirt" --niche baking --peak "Year-round" --append --trends-csv trends_log.csv
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import json
from pathlib import Path
import re
import sys
import urllib.parse
import urllib.request

AUTOCOMPLETE_URL = "https://suggestqueries.google.com/complete/search?client=firefox&gl=us&hl=en&q={query}"

# Retail stores, big brands, sports IP, franchises, and informational noise to strip automatically
NOISE_OR_IP_PATTERNS: tuple[str, ...] = (
    r"\bamazon\b", r"\betsy\b", r"\bwalmart\b", r"\btarget\b", r"\bebay\b",
    r"\bposhmark\b", r"\btemu\b", r"\bshein\b", r"\bnear me\b", r"\bwholesale\b",
    r"\bblank\b", r"\bdiy\b", r"\bwhat is\b", r"\bwhat to wear\b", r"\bhow to\b",
    r"\bvs\b", r"\bbenefits\b", r"\buses\b", r"\bdifference between\b",
    r"\bdisney\b", r"\bmarvel\b", r"\bpokemon\b", r"\bsanrio\b", r"\bhello kitty\b",
    r"\bsnoopy\b", r"\bpeanuts\b", r"\bnike\b", r"\badidas\b", r"\bcarhartt\b",
    r"\babercrombie\b", r"\burban outfitters\b", r"\banthropologie\b", r"\bfree people\b",
    r"\bamerican eagle\b", r"\bnext\b", r"\bindigo\b", r"\bdandy\b",
    r"\bclub pilates\b", r"\bjetset pilates\b", r"\blululemon\b", r"\balo yoga\b", r"\bsporty\s*&\s*rich\b",
    r"\bdior\b", r"\bbarstool\b", r"\bjoola\b", r"\bqueen of sparkles\b", r"\blskd\b",
    r"\bnfl\b", r"\bnba\b", r"\bmlb\b", r"\bncaa\b", r"\bsuper\s*bowl\b",
    r"\bmarch\s*madness\b", r"\bcoachella\b", r"\btaylor swift\b",
)
_NOISE_RE = re.compile("|".join(NOISE_OR_IP_PATTERNS), re.IGNORECASE)


def fetch_us_autocomplete(seed: str, timeout: int = 8) -> list[str]:
    url = AUTOCOMPLETE_URL.format(query=urllib.parse.quote(seed.strip()))
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (compatible; USMarketplaceSEO/1.0)"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    if isinstance(payload, list) and len(payload) >= 2 and isinstance(payload[1], list):
        return [str(x).strip() for x in payload[1] if str(x).strip()]
    return []


def filter_safe_buyer_keywords(candidates: list[str]) -> tuple[list[str], list[str]]:
    """Split candidates into (safe_keywords, rejected_keywords) removing IP/brand/informational noise."""
    safe: list[str] = []
    rejected: list[str] = []
    seen: set[str] = set()
    for raw in candidates:
        clean = " ".join(raw.strip().lower().split())
        if not clean or clean in seen:
            continue
        seen.add(clean)
        if _NOISE_RE.search(clean):
            rejected.append(clean)
        else:
            safe.append(clean)
    return safe, rejected


def append_keywords_to_trends_log(
    trends_path: Path,
    keywords: list[str],
    *,
    niche: str,
    peak_window: str,
    source: str = "google_trends",
    notes: str = "US Google Autocomplete verified safe buyer query.",
) -> int:
    fieldnames = [
        "date", "source", "region", "keyword", "niche",
        "peak_window", "ip_risk", "status", "linked_sku", "notes",
    ]
    existing: set[str] = set()
    if trends_path.is_file():
        with trends_path.open("r", encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                kw = (row.get("keyword") or "").strip().lower()
                if kw:
                    existing.add(kw)

    today = dt.date.today().isoformat()
    to_add = [k for k in keywords if k.lower() not in existing]
    if not to_add:
        return 0

    trends_path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not trends_path.is_file() or trends_path.stat().st_size == 0
    with trends_path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if write_header:
            writer.writeheader()
        for kw in to_add:
            writer.writerow(
                {
                    "date": today,
                    "source": source,
                    "region": "US",
                    "keyword": kw,
                    "niche": niche,
                    "peak_window": peak_window,
                    "ip_risk": "safe",
                    "status": "researched",
                    "linked_sku": "",
                    "notes": notes,
                }
            )
    return len(to_add)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Zero-cost US Marketplace Keyword Scout (Google US Autocomplete + IP filter).")
    parser.add_argument("--seeds", required=True, help="Comma-separated seed phrases (e.g. 'dog mom crewneck,coastal cowgirl sweatshirt')")
    parser.add_argument("--niche", default="general", help="Niche label when appending to trends CSV")
    parser.add_argument("--peak", default="Year-round", help="Peak buying window (e.g. 'Feb-Mar')")
    parser.add_argument("--append", action="store_true", help="Append verified safe keywords into --trends-csv")
    parser.add_argument("--trends-csv", type=Path, default=Path("trends_log.csv"), help="Destination CSV path for --append")
    parser.add_argument("--limit", type=int, default=8, help="Max safe keywords kept per seed")
    args = parser.parse_args(argv)

    seeds = [s.strip() for s in args.seeds.split(",") if s.strip()]
    all_safe: list[str] = []
    for seed in seeds:
        try:
            raw = fetch_us_autocomplete(seed)
        except Exception as exc:
            print(f"[WARN] Failed seed '{seed}': {exc}", file=sys.stderr)
            continue
        safe, rejected = filter_safe_buyer_keywords(raw)
        safe = safe[: args.limit]
        print(f"\nSeed: {seed}")
        print(f"  SAFE ({len(safe)}): {', '.join(safe) if safe else '(none)'}")
        if rejected:
            print(f"  BLOCKED ({len(rejected)}): {', '.join(rejected)}")
        all_safe.extend(safe)

    if args.append and all_safe:
        added = append_keywords_to_trends_log(
            args.trends_csv,
            all_safe,
            niche=args.niche,
            peak_window=args.peak,
        )
        print(f"\n[SAVED] Appended {added} new safe US keyword(s) -> {args.trends_csv}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
