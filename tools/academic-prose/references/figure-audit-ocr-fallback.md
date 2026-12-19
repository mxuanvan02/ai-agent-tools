# Vision Tool Fallback for Figure Auditing (OCR)

When auditing manuscript figures (pipeline diagrams, data plots, architecture charts), a vision tool may be unavailable (rate limit, timeout, or missing account). Do not skip figure verification or infer figure contents from captions alone; fall back to local OCR to inspect embedded text verbatim.

## Setup & Run Recipe

```bash
# One-time setup
uv venv /tmp/ocrenv --python 3.11
uv pip install --python /tmp/ocrenv/bin/python rapidocr-onnxruntime pillow

# Run OCR (outputs y/x/confidence/text per detected region, sorted top-to-bottom)
/tmp/ocrenv/bin/python -c "
from rapidocr_onnxruntime import RapidOCR
ocr = RapidOCR()
result, _ = ocr('path/to/image.png')
if result:
    rows = sorted([(min(p[1] for p in b), min(p[0] for p in b), c, t) for b,t,c in result])
    for y, x, conf, text in rows:
        print(f'y={y:6.0f} x={x:6.0f} conf={conf:.2f} | {text}')
else:
    print('NO TEXT DETECTED')
"
```

## Operational Caveats

1. **Verbatim text only:** OCR checks labels, stage titles, tool names, and printed numerals — not layout aesthetics or semantic relationships.
2. **Diacritic verification:** Non-ASCII diacritics (such as Vietnamese `ư`/`u` or `ơ`/`o`) may degrade; cross-check flagged labels against the manuscript source or plotting script.
3. **Implementation adjudicates mismatches:** If OCR reveals a discrepancy between a figure label and its `\caption{}` or Methods description, inspect the generating script and implementation source before editing either artifact.
4. **Audit-only scope:** Use this fallback solely to inspect existing rendered figures, never to regenerate them.
5. **Empty vision replies are failures:** A blank response from a vision tool does not certify cleanliness. Require an explicit literal status token (`SẠCH` / `ỔN`) when no defect is found so "no defects" stays distinguishable from "no output".
