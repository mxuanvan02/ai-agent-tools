# PDF Translate Integration

`academic-prose` owns language decisions. The PDF translation component owns PDF extraction, formula placeholders, page layout, and reconstruction. The concrete component name and invocation syntax depend on the host environment.

## Recommended Flow

1. Run the PDF translation component in handoff extraction mode to produce source segments.
2. Inspect representative segments and establish one document profile and glossary before bulk translation.
3. Translate each `src` exactly once with `academic-prose`, using surrounding segments for discourse context.
4. Preserve each placeholder such as `<b0></b0>` with identical identity, count, and order.
5. Write `{"src":"...","dst":"..."}` JSONL records; copy `src` byte-for-byte from extraction.
6. Rebuild with the PDF translation component, emit missing segments, and resolve or report every miss.
7. Verify text fidelity first, then page count, formulas, glyphs, clipping, overlap, tables, figures, citations, and URLs.

## Boundaries

- Never use the Google draft as authoritative terminology.
- Never alter a placeholder to improve Vietnamese word order; restructure text around it.
- A protected table/figure may remain untranslated due to PDF rules; report this as a partial result.
- For long papers, profile the complete abstract/introduction plus representative methods/results/discussion segments before locking the glossary.

## Bilingual Outputs & Extraction Safeguards (VI-Translate v0.4+)

- **Bilingual verification copies (`--bilingual side-by-side|alternating|layers`):** optionally emit `*-vi-dual.pdf` alongside the translated PDF without altering the primary translated file. Prefer `layers` (toggleable **Original** layer in Acrobat/Reader, Foxit, and Firefox) when auditing formulas, tables, citations, and epistemic stance directly against the source.
- **Numeric-only segments, mixed plot labels & multiline table cells:** skip purely numeric segments from machine translation so decimal notation (for example `0.62`) is never silently converted to `0,62`; keep multiline table-cell line breaks and mixed figure/plot labels intact.
- **Partial completion accounting:** when a PDF exports successfully with remaining untranslated segments, record it as a **partial completion** with an explicit warning and exact untranslated segment count — never report it as a clean full translation.

## Prompt

```text
Use the available PDF translation component in handoff mode and academic-prose for translation.
Build one document-level glossary, preserve scientific stance and all placeholders,
audit blocking failures, then rebuild and visually verify the PDF.
```
