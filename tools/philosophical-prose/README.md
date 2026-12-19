# Philosophical Prose

Standalone skill for writing, revising, translating, and auditing Vietnamese and bilingual Vietnamese–English scholarly prose in philosophy and conceptual argumentation.

Kept strictly separate from `academic-prose` (STEM, quantitative, and empirical manuscripts) and `literary-prose` (close reading, comparative literature, and classical philology) so conceptual-argumentation tests never dilute empirical reporting rules or literary cadence.

## Structure

- `SKILL.md` — domain boundary, core three-part criterion, five structural sentence checks, argumentation standards, epistemic hedging matrix, and problem-driven title standard.
- `scripts/public_hygiene_check.py` — repository hygiene gate (byte-identical copy).
- `tests/test_philosophical_prose.py` — stdlib-only contract tests covering layout, frontmatter, byte budget, required sections, and absence of pseudo-code tokens.

## Validation

```bash
python3 tools/philosophical-prose/scripts/public_hygiene_check.py
python3 -m py_compile tools/philosophical-prose/scripts/*.py tools/philosophical-prose/tests/*.py
python3 -m unittest discover -s tools/philosophical-prose/tests -v
```

## License

MIT — see `LICENSE`.
