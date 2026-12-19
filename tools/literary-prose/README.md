# Literary Prose

Standalone skill for writing, revising, translating, and auditing Vietnamese and bilingual Vietnamese–English scholarly prose in literary studies, comparative criticism, classical philology (Hán Nôm), and intellectual history.

Kept strictly separate from `academic-prose` (which owns STEM, quantitative, empirical, biomedical, economics, computing, and legal manuscripts) so humanities diction, cadence, and citation rules never mix with empirical reporting rules.

## Structure

- `SKILL.md` — routing contract, literary terminology and natural cadence habits, six self-check invariants, and the four-stage composition loop.
- `references/close-reading-and-comparative.md` — **Track A**: fiction, poetry, close reading, narratology, comparative criticism, and institutional reception.
- `references/philology-and-intellectual-history.md` — **Track B**: pre-modern literature, Hán Nôm textual criticism, commentary traditions, and intellectual history.
- `scripts/public_hygiene_check.py` — repository hygiene gate.
- `tests/test_literary_prose.py` — stdlib-only contract tests covering layout, frontmatter, byte budgets, internal links, voice cleanliness, and absence of case-study bloat.

## Validation

```bash
python3 tools/literary-prose/scripts/public_hygiene_check.py
python3 -m py_compile tools/literary-prose/scripts/*.py tools/literary-prose/tests/*.py
python3 -m unittest discover -s tools/literary-prose/tests -v
```

## License

MIT — see `LICENSE`.
