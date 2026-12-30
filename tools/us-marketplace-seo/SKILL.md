---
name: us-marketplace-seo
description: >-
  US Marketplace & E-Commerce SEO skill tailored for Poshmark US, Vinted US,
  and TikTok Shop US (plus Etsy/Google US keyword discovery). Integrates
  Semrush MCP live US data (when API units exist) with zero-cost US Google
  Autocomplete, Google Trends US, and live sports colorway signals. Use
  whenever researching US keywords, optimizing listing titles/descriptions/tags,
  auditing marketplace search ranking, or expanding seasonal US niches.
---

# US Marketplace SEO — Poshmark · Vinted · TikTok Shop US

> **Core Distinction:** Marketplace SEO is NOT Google blog SEO. On US marketplaces, ranking is driven by **buyer search intent + structured filters (`My Size`, `Category`, `Color`, `Style Tags`) + cover-photo CTR + conversion/fulfillment velocity + strict IP hygiene**.

---

## 1. Two-Tier US Keyword Discovery Pipeline

Always start by checking which live data tier is available:

### Tier 1 — Semrush MCP (`semrush_mcp`, `database="us"`)
1. Call `keyword_research` (discovery) first to check `"available": true/false` on the user's account.
2. If `"available": true`, fetch schema via `get_report_schema` and run `execute_report` with `database="us"` and tight `display_limit` (15–30 rows to save API units):
   - `phrase_this` / `phrase_these` → verify US monthly search volume & competition on candidate phrases.
   - `phrase_fullsearch` / `phrase_related` → expand long-tail US buyer variations.
   - `shopping_research` (`domain_shopping`) → inspect active US Google Shopping PLA titles & price bands.
3. If `"available": false` (e.g., `0 API units left`), notify the user once and **immediately execute Tier 2** without stalling.

### Tier 2 — Zero-Cost Live US Signals (Always Available)
1. **Live US Buyer Autocomplete + Auto IP Filter (`scripts/us_keyword_scout.py`):**
   ```bash
   python3 scripts/us_keyword_scout.py \
     --seeds "coastal cowgirl sweatshirt,dog mom crewneck,sourdough sweatshirt" \
     --niche western --peak "Mar-Jun" --append --trends-csv trends_log.csv
   ```
2. **Live US Sports & Google Trends Radar:** Track real-time US sports/event search surges and map them strictly to **neutral garment colorways + IP-safe fan humor phrases** (never team or league names).
3. **Timing Rule (Lead-Time Back-Planning):** Always research seasonal keywords **45–60 days before peak US buying dates** so listings index and capture early shoppers before shipping cutoffs.

---

## 2. Platform-Specific US SEO Playbooks

### A. Poshmark US (70–80% Women, Ages 25–44 — Intent + Filter Search)
- **Title Formula (Sentence case, 4–7 words, ≤55 chars):**
  `[Theme / Aesthetic] [Color] [Garment]`
  - Good: `Coastal cowgirl sand crewneck sweatshirt`, `Retro lucky clover green hoodie`, `Dog mom ash grey crewneck`
  - Bad: Title Case bot spam, keyword stuffing, POD words (`printed`, `custom`, `POD`), or brand/team names.
- **Structured Filter Mastery (Where 70%+ of Poshmark traffic filters):**
  - **Category:** Default `Women > Tops > Sweatshirts & Hoodies` (or `Tees - Short Sleeve`) for female/unisex designs.
  - **My Size Distribution:** Balance closet across `M (30%) · L (40%) · XL (20%) · 2XL (10%)`.
  - **Brand:** Put exact blank brand (e.g., `Gildan`) in the Brand dropdown — buyers trust heavyweight cotton-poly blanks.
  - **Style Tags (Max 3, Niche-Matched):** Auto-assigned by `scripts/us_seo_engine.py` (`cozy, academia, vintage`, `western, boho, vintage`, `outdoorsy, vintage, casual`, `sporty, preppy, retro`, `cozy, cottagecore, vintage`).
- **Conversion-Oriented Copy (Zero Industrial Fluff):**
  - Line 1: Tactile fabric + cozy/oversized/relaxed fit cue.
  - Line 2: Exact flat measurements (`Approx. 24" pit to pit, 29" length.`) — eliminates *"no returns for fit"* friction.
  - **Bundle SEO:** Publish cohesive 3–5 item aesthetic clusters per closet so buyers bundle multiple items under one shipping label.

### B. Vinted US (C2C Personal Thrift Search — Anti-Commercial SEO)
- **Title Formula (Natural lowercase or casual sentence case, ≤65 chars):**
  `[design/theme] [pattern/color] [exact hat silhouette]`
  - Good: `deer antlers woodland camo adjustable trucker hat`, `vintage washed navy coffee club dad hat`
  - Never mislabel a mesh trucker hat as `dad hat`, never stuff 10 synonyms, and avoid artificial `style cap` padding.
- **Description & Hashtags:**
  - Single short natural sentence (`6–14 words`) matching the account's persona voice.
  - `0` hashtags on minimalist accounts; max `1–2` exact tags (`#truckerhat #camohat`) on closet-clearout accounts.
  - Never repeat dropdown values (`One Size`, `New without tags`) or commercial phrases (`in stock`, `bulk`, `made to order`).

### C. TikTok Shop US (4-Surface Alignment + Micro-Tribe Search + Affiliate)
See `references/tiktok-shop-us-seo-playbook.md` for the full 30-day execution blueprint:
1. **Product Card (Shop Tab SEO):** Title `≤120` chars front-loaded with primary US search intent and zero duplicated content words; 100% structured attributes filled; Cover #1 readable in 0.5s; Photo #2 exact inch size chart.
2. **Video Search (OCR + ASR + Caption):** Put the exact target US search phrase visibly on screen in the first `0–3s`, speak it aloud for auto-captions, and keep hashtags tight (`3–5` tags: 1 broad + 2 micro-tribe + 1 occasion).
3. **Search Conversion Signals:** Drive `Search CTR > 3.5%` and comments containing sizing/niche keywords; seed 10–15 Micro-Creators (`3K–35K` followers) per niche to earn Shop Tab `Best Match` authority.
4. **Fulfillment SEO Guardrail:** On TikTok Shop, **Late Dispatch Rate (>4%)** or low **SPS (<3.5)** immediately throttles organic search visibility — always enable **Made-to-Order (MTO)** with real US tracking before scaling keywords.

---

## 3. Fail-Closed Negative Keyword & IP Gate (US Market)

Before saving any keyword to a trends log or exporting listings:
1. **Zero Trademark / Sports / Pop-Culture / Franchise Terms:** Block `NFL`, `NBA`, `MLB`, `NCAA`, `Super Bowl`, `March Madness`, `Coachella`, all pro/college team names, `Disney`, `Marvel`, `Snoopy`, `Hello Kitty`, `Taylor Swift`, `Barbie`, franchise/brand traps (`Club Pilates`, `JetSet Pilates`, `Lululemon`, `Alo Yoga`, `Dior`, `Joola`, `Barstool`, `Anthropologie`, `Free People`, `Urban Outfitters`, `Abercrombie`), and retail store names (`Amazon`, `Etsy`, `Target`, `Walmart`).
2. **Zero POD/Dropship Leakage Terms (Poshmark & Vinted):** Block `print`, `printed`, `pod`, `made to order`, `dropship`, `custom printed`.
3. **Garment-Aware SEO Separation:** Hat/cap listings must never inherit apparel words (`sweatshirt`, `pullover`, `#cozycrewneck`) from niche profiles.
