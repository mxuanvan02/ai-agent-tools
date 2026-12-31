# academic-html-slides

Pure-White Clean Academic Beamer HTML slide deck template (`1280×720`) for lectures, seminars, conference talks, defense decks, and university/K12 teaching.

## Key Features
- **Pure-White Academic Beamer Canvas (`1280×720`):** Crisp `#FFFFFF` stage scaled cleanly inside `#stage-viewport` with `74px` institutional header, `4px` `#F37021` accent rule, and balanced left/right logos.
- **Full Overview TOC + Beamer Section-Lit Dividers:** Starts immediately after the cover with a full-lit `Nội dung trình bày` overview slide (all sections lit), followed by section-lit TOC divider slides (`1 → 2 → … → K`) before each major section.
- **Smart Progressive Reveal & Zero-Leak Tables:** Step-by-step beats (`slideMaxBeat`) for answers/analysis tables with CSS specificity immunity (`tr.step-hidden td.step-ans`), while keeping 2-column informational slides balanced on Beat 0.
- **Built-in Presenter Chrome:** Interactive TOC modal, countdown timer with WebAudio chime, private speaker notes drawer (`N`), fullscreen (`F`), and optional offline phone remote control (`scripts/remote_server.py`).
- **Automated Playwright QA (`scripts/verify_deck.py`):** Verifies `errors=0`, `broken=0`, `overflows=0`, `hygiene=0`, and `leaks=0` across both `1440×900` and `1280×720` viewports and captures slide screenshots for visual review.

## Layout
```text
tools/academic-html-slides/
├── SKILL.md
├── README.md
├── resources/
│   └── base-template.html
└── scripts/
    ├── verify_deck.py
    ├── remote_server.py
    ├── Mo_Dieu_Khien_Dien_Thoai.command
    └── public_hygiene_check.py
```

## Quick Validation
```bash
python3 tools/academic-html-slides/scripts/public_hygiene_check.py
python3 -m py_compile tools/academic-html-slides/scripts/*.py
python3 tools/academic-html-slides/scripts/verify_deck.py tools/academic-html-slides/resources/base-template.html
```
