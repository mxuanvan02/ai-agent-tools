---
name: mmo-daily-autopilot
description: >-
  End-to-end daily operations autopilot for a 3-platform US e-commerce
  workspace (Poshmark apparel, Vinted accessories/hats, TikTok Shop US).
  Use whenever the user asks what to do today ("daily brief"), asks to
  execute/build today's batch, or reports daily/weekly completion and
  account-health audits.
---

# MMO Daily Autopilot — 3-Platform Autonomous Runbook

> One short message from the user -> full daily plan, account-health safety gate, asset build, and ready-to-post bundles across **Poshmark**, **Vinted**, and **TikTok Shop US**.

## Mode Detection (Pick Automatically From User Message)

| User Intent / Trigger Phrases | Mode | What To Execute |
|---|---|---|
| `"what to do today"`, `"daily brief"`, `"today's plan"` | **Mode A — Daily Brief** | Step 1 only -> return compact 3-platform action table + ask 1-line confirmation to build. |
| `"run today's batch"`, `"build today"`, `"prep listings"` | **Mode B — Full Daily Build** | Step 1 -> Step 2 (Poshmark + Vinted + TikTok packs) -> Step 4 verification. |
| `"posted <SKU>"`, `"update inventory"`, `"sunday audit"`, `"account health"` | **Mode C — Close Loop & Audit** | Step 3 (update state files + log weekly scorecard) -> Step 4 verification. |

---

## Step 1 — Run Daily State & Fail-Closed Safety Gate (Always First)

Determine today's `YYYYMMDD` date and run the workspace's daily autopilot brief generator:

```bash
python3 05_scripts/daily_autopilot.py --date <YYYYMMDD> --write-brief
```

Inspect the output before doing any production work:
1. **Check Account Health Gates (`GREEN` / `YELLOW` / `RED`):**
   - If a platform is **`RED`**: **FREEZE** new listings and ads immediately for that platform. Put remediation steps at the top of the reply.
   - If a platform is **`YELLOW`**: Hold listing volume; prioritize resolving yellow risk factors first.
2. **Check Workspace Alerts (`[CRITICAL]`):**
   - Flag immediately any out-of-stock (`qty=0`) SKU still `listed`/`ready`, any active `high_risk` IP listing, or any duplicate active SKU assigned across multiple accounts (anti-link violation).
3. **Check 14-Day Cutoff Radar:** Highlight any `Hard POD Shipping Cutoff` or peak US holiday within 14 days (prep seasonal waves 45–60 days ahead).

If in **Mode A**, stop here: present a tight 3-platform table referencing `04_exports/daily_brief_<YYYYMMDD>.md`, list ready-to-post folders, and ask if the user wants to execute **Mode B**.

---

## Step 2 — Full Daily Build (Mode B)

Execute only for platforms whose Health Gate is `GREEN` (or capped `YELLOW` maintenance):

### 2A. Poshmark (Apparel — Target 1–2 Clean Ready Bundles per Active Account)
1. Discover active, posting-enabled accounts dynamically from `00_ops/poshmark_accounts/*/persona.yaml` (`status == active` and `posting_enabled == true`; skip `suspended`, `archived`, and template accounts).
2. Pull the next unassigned `safe` design matching the account's Bundle Cluster and release wave from `02_design_vault/design_registry.csv` (or scout new US keywords via `us-marketplace-seo`). Enforce `1 Design = 1 Account` and verify zero duplicate print text/hashes.
3. Balance sizes across the closet (`M 30% · L 40% · XL 20% · 2XL 10%`) and build 3–5 cohesive-vibe SKUs per account to drive multi-item Bundles.
4. Prepare a 300 DPI transparent print PNG, generate natural home-seller mockup photos following `authentic-resale-photography` (including the Hoodie Drawstring Z-Order Gate), and run the mandatory image metadata sanitizer (`0 C2PA / 0 EXIF / 0 XMP`).
5. Package, sync catalog, export with fail-closed IP/copy checks, and update `design_registry.csv` + `trends_log.csv`.

### 2B. Vinted (Accessories / Hats — Multi-Account Personal US Cadence)
1. Sync master stock inventory first and surface any `qty=0` oversell alerts immediately.
2. Discover active, posting-enabled accounts dynamically from `06_vinted_hats/02_accounts/*/persona.yaml`. Enforce slow warmup cadence on new/probation accounts (`0` posts Days 1–7 -> 1 post every 2–3 days Week 2 -> max 1/day, `<= 5/week`).
3. Enforce exclusive SKU ownership (`1 SKU = 1 active account`) and unique per-account home surfaces (`persona.yaml` + `reference_bg.jpg`).
4. Generate lean 2 exterior angles (`01_front` + `02_side` or `02_back_side`) chained from `01_front`, strip 100% metadata via `clean_images.py`, and export per-account staging CSVs.

### 2C. TikTok Shop US (Scale Pillar — MTO POD + Video Search SEO + Affiliate)
1. Generate the daily execution pack (`--build-tiktok-pack`) aligned to active and T-45 prep waves.
2. Verify **Made-to-Order (MTO)** handling time matches real US fulfillment + 1-day buffer (`LDR < 4%`, `SPS >= 4.0`).
3. Bundle every TikTok Product Card with `01_front.jpg` (high-contrast legible cover) + `02_size_chart.jpg` (exact inch measurements, metadata stripped), deduplicated SEO title (`<=120` chars), 0–3s OCR video hooks, and micro-creator affiliate outreach templates.

---

## Step 3 — Close Loop & Weekly Sunday Audit (Mode C)

- **When user reports `"posted <SKU>"`:**
  1. Update `status: listed` and `listed_at: <YYYY-MM-DD>` in the SKU's `meta.yaml` (or Vinted `queue.csv`).
  2. Append a tracking row to `01_trends/performance_log.csv` and re-sync `catalog.csv`.
- **When user reports weekly metrics / Sunday audit:**
  1. Update real metrics in `00_ops/account_health_scorecard.yaml`.
  2. Run strict workspace & health audit:
     ```bash
     python3 05_scripts/weekly_ops_audit.py --all --log --strict
     ```
  3. Report updated `GREEN / YELLOW / RED` gates and next week's scaling permission.

---

## Step 4 — Verification Before Final Reply

- Confirm `0` metadata issues on newly produced images and `0` `[CRITICAL]` workspace findings (`IP`, `qty=0`, `duplicate active SKU`).
- Reply concisely with:
  1. **Status Bar:** Health Gates (`Poshmark / Vinted / TikTok`) + nearest shipping cutoff.
  2. **Ready-to-Post Today:** Clickable paths to ready listing folders and daily brief/pack files.
  3. **User Manual Actions Left:** Only the physical steps the agent cannot click (app upload, shipping, live buyer replies).
