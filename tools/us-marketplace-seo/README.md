# us-marketplace-seo

US Marketplace & E-Commerce SEO workflow and zero-dependency Python tooling for **Poshmark US**, **Vinted US**, and **TikTok Shop US**.

Marketplace search behaves differently from blog SEO: ranking depends on buyer search intent, structured filters (`My Size`, `Category`, `Color`, `Style Tags`), mobile cover-photo CTR, fulfillment health (`SPS` / `LDR`), and fail-closed IP/trademark hygiene.

## Contents

- [`SKILL.md`](SKILL.md) — Two-tier US keyword discovery (Semrush MCP US with automatic zero-cost Google US Autocomplete fallback), platform playbooks, and fail-closed IP/trademark gates.
- [`references/tiktok-shop-us-seo-playbook.md`](references/tiktok-shop-us-seo-playbook.md) — 4-Surface TikTok Shop US SEO architecture (Product Card, OCR/ASR Video Search, Search Conversion, Fulfillment Gate), 3-tier micro-tribe keyword taxonomy, and 30-day launch + micro-creator affiliate loop.
- [`scripts/us_seo_engine.py`](scripts/us_seo_engine.py) — Standalone US SEO metadata generator across 29 curated IP-safe US buyer niches (Poshmark style tags, multi-word US buyer phrases, deduplicated TikTok Shop US titles & hashtags, garment-aware hat vs. apparel separation).
- [`scripts/us_keyword_scout.py`](scripts/us_keyword_scout.py) — Live Google US Autocomplete (`gl=us&hl=en`) scout with automatic IP, trademark, franchise, and retailer filtering.
- [`scripts/public_hygiene_check.py`](scripts/public_hygiene_check.py) — Repository release hygiene gate.
- [`tests/test_us_marketplace_seo.py`](tests/test_us_marketplace_seo.py) — Offline unit tests proving IP filters, garment separation, and title deduplication gates work.

## Quick start

```bash
# 1. Scout live US buyer phrases (zero API cost, automatic IP/brand filtering)
python3 tools/us-marketplace-seo/scripts/us_keyword_scout.py \
  --seeds "coastal cowgirl sweatshirt,sourdough sweatshirt,pilates crewneck" \
  --limit 8

# 2. Generate synchronized Poshmark + TikTok Shop US SEO metadata
python3 tools/us-marketplace-seo/scripts/us_seo_engine.py \
  --niche baking --keyword "sourdough social club" --blank-type crewneck --color Sand
```

## Validation

```bash
python3 tools/us-marketplace-seo/scripts/public_hygiene_check.py
python3 -m py_compile tools/us-marketplace-seo/scripts/*.py tools/us-marketplace-seo/tests/*.py
python3 -m unittest discover -s tools/us-marketplace-seo/tests -v
```
