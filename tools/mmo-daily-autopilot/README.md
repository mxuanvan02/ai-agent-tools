# mmo-daily-autopilot

Three-mode daily operations runbook (**Daily Brief**, **Full Daily Build**, **Close Loop & Weekly Audit**) for orchestrating a 3-platform US e-commerce workspace across **Poshmark**, **Vinted**, and **TikTok Shop US** with fail-closed safety gates.

## Core Guardrails

- **Account Health Gate (`GREEN / YELLOW / RED`):** Automatically freezes new listing creation on any `RED` platform and switches to remediation mode until cleared.
- **Zero-Oversell & Anti-Link Gate:** Flags `qty=0` active listings, `high_risk` IP items, and duplicate active SKUs across multi-account queues before publishing.
- **Clean Image Metadata Gate:** Blocks any generated product photo from reaching ready-to-post bundles until stripped of `C2PA / EXIF / XMP / IPTC`.
- **Works With:** Pairs directly with [`us-marketplace-seo`](../us-marketplace-seo/) and [`authentic-resale-photography`](../authentic-resale-photography/).

## Contents

- [`SKILL.md`](SKILL.md) — 3-mode routing contract, 3-platform daily execution steps, and weekly Sunday scorecard audit loop.
- [`scripts/public_hygiene_check.py`](scripts/public_hygiene_check.py) — Repository release hygiene gate.
- [`tests/test_skill_contract.py`](tests/test_skill_contract.py) — Offline contract tests verifying 3-mode routing, fail-closed `RED` gate, and zero private leakage.

## Validation

```bash
python3 tools/mmo-daily-autopilot/scripts/public_hygiene_check.py
python3 -m py_compile tools/mmo-daily-autopilot/scripts/*.py tools/mmo-daily-autopilot/tests/*.py
python3 -m unittest discover -s tools/mmo-daily-autopilot/tests -v
```
