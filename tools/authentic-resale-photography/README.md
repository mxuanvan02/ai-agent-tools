# authentic-resale-photography

Standard operating methodology for generating authentic, home-seller smartphone product photos and anti-industrial human listing copy for **Poshmark**, **Vinted**, and **Depop** — plus fail-closed visual physics and AI-metadata sanitization gates.

## Why this skill exists

Generic studio/AI mockups and 3-part commercial copy trigger buyer distrust and platform anti-dropship heuristics. This skill encodes five visual realism laws, multi-account anti-link isolation rules, a strict **Hoodie Drawstring Z-Order Gate** (catching 2D overlay artifacts where ink floats over drawstrings), and a mandatory **0 C2PA / 0 EXIF / 0 XMP** sanitization gate before any image is marked ready.

## Contents

- [`SKILL.md`](SKILL.md) — Five Visual Realism Laws, Poshmark 1–2 Angle Spatial Continuity Blueprint, Multi-Account Anti-Link Isolation Rules, Anti-Industrial Human Copy Rules, Hoodie Drawstring Z-Order Gate, and Metadata Sanitization Gate.
- [`scripts/public_hygiene_check.py`](scripts/public_hygiene_check.py) — Repository release hygiene gate.
- [`tests/test_skill_contract.py`](tests/test_skill_contract.py) — Offline contract tests verifying required safety gates and zero private leakage.

## Validation

```bash
python3 tools/authentic-resale-photography/scripts/public_hygiene_check.py
python3 -m py_compile tools/authentic-resale-photography/scripts/*.py tools/authentic-resale-photography/tests/*.py
python3 -m unittest discover -s tools/authentic-resale-photography/tests -v
```
