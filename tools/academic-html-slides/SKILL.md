---
name: academic-html-slides
description: >-
  Global primary template for creating Pure-White Clean Academic Beamer HTML slide decks (1280x720) with progressive beat-by-beat reveal, visible inquiry prompts, private speaker notes, built-in countdown timer, offline phone remote control, and Playwright overflow/leak verification. Use whenever creating, designing, or converting presentations/lectures unless the user explicitly asks for PowerPoint (.pptx), Google Slides, or Canva.
when_to_use: >-
  Primary default slide template for lectures, seminars, conference talks, defense decks, workshops, and K12/university teaching slides. Skip only if the user explicitly requests .pptx, Google Slides, or Canva.
version: 1.1.0
---

# Academic HTML Slides — Pure-White Beamer Template

> Single-file interactive `1280×720` HTML decks with academic white clarity, full-lit overview TOC + Beamer section-lit dividers, smart progressive reveal, visible inquiry prompts before answers, private speaker notes, built-in countdown timer, and automated Playwright layout + leak verification.

## 1. Visual Design System & Deck Architecture
- **Canvas:** `1280×720` centered stage (`#deck`) scaled dynamically via `fitStage()` inside `#stage-viewport`, above a compact `44px` `#presenter-bar` (`position: fixed; bottom: 0`).
- **Palette (Light Academic Beamer Only — No Dark Slop, No Neon Gradients, No Emojis):**
  - Background: `#FFFFFF` (viewport backdrop `#F1F5F9` outside fullscreen)
  - Primary Ink: `#111111` · Muted Slate: `#555555` · Borders: `#E2E8F0` / `#CBD5E1`
  - Primary Accent Navy: `--hue-blue: #00549F` (`--hue-blue-bg: #EBF3FA`)
  - Secondary Accent Orange: `--hue-orange: #F37021` (`--hue-orange-bg: #FFF7ED`)
  - Semantic Alerts: `--hue-red: #DC2626` (`#FEF2F2`) · `--hue-green: #047857` (`#ECFDF5`)
- **Typography:** `Be Vietnam Pro` (sans) + `JetBrains Mono` (code/timers); title `--hero-title: 32px–42px`, frame heading `--h2: 30px–34px`, block heading `--h3: 22px`, body `--body: 18px–21px`, compact tables `15px–18px`.
- **Header Chrome:** Every content slide has `.beamer-header` (`74px` tall, `4px` bottom `--hue-orange` rule, left/right org logos, centered uppercase `.hdr-org`). Adapt `.hdr-org` and left/right institutional logos to match the actual university, institute, or conference.
- **Mandatory Overview + Section-Lit TOC Cadence (Beamer Standard):**
  - **Slide 01:** Centered cover slide (institutional logos, `--hue-orange` divider rule, kicker, title, subtitle, authors/affiliations).
  - **Slide 02 (`Nội dung trình bày` — Tổng quan):** ALWAYS include a full-lit overview TOC immediately after the cover slide where **all** major sections are lit equally in `--hue-blue` (no `.faded`), giving the audience the big-picture roadmap before diving into Section 1.
  - **Section Dividers (`Phần 1 → Phần K`):** Before each major section, insert a Beamer section-lit TOC slide using `.num-list.toc-list` + `.num-badge` where **only the active section is lit** (`.num-item`) and all other sections are dimmed (`.num-item.faded`, `opacity: 0.24–0.25`). Never skip the initial full-lit overview or drop the template's highlighted TOC transitions.
- **Visual-First, Low-Text Discipline:** Every content slide should anchor on a real visual (original paper figure, crisp inline `<svg>` diagram/chart, or structured comparison table) paired with concise, scannable prose — no text walls, no heavy redundant boxes.

## 2. Pedagogical & Interactive Rules (Iron Rules)
1. **Smart Progressive Beat-by-Beat Reveal (`slideMaxBeat` + `applySlideBeat(idx, beat)`):**
   - Use progressive reveal when genuinely holding back answers, analysis-table rows, or guided discussion steps (`0 -> maxBeatFor(idx)`).
   - **No Half-Blank Beat 0 on Informational Slides:** On 2-column informational/overview/methodology slides (e.g., Context & Problem, Objectives & Contributions, Conclusions), show the full balanced layout immediately on Beat 0 instead of leaving half the canvas empty.
   - `ArrowRight` / `PageDown` / `Space` calls `nextSlide()`, advancing `currentBeat` (`0 -> maxBeatFor(idx)`) before advancing to the next slide. `ArrowLeft` / `PageUp` calls `prevSlide()`, stepping backward through beats cleanly.
   - Support direct button/tab clicks (`advanceSlideBeat()`, `setSlideBeat(idx, beat)`) for interactive exploration.
2. **Inquiry-First Visible Prompts (Beat 0 Rule):**
   - Whenever a slide shows a case study, table, scenario cards, or evidence for analysis before revealing answers, MUST include a clear visible blue prompt right above/below the stimulus on Beat 0 (`Câu hỏi: ...` in `color: var(--hue-blue); font-weight: 700;`).
3. **Zero Premature Answer Leaks:**
   - All hidden table cells MUST enforce CSS specificity immunity against inline styles:
     ```css
     tr.step-hidden td.step-ans,
     tr.step-hidden td.step-ans * {
       color: transparent !important;
       background: transparent !important;
       border-color: transparent !important;
       user-select: none;
     }
     tr.step-hidden td.step-ans { position: relative; }
     tr.step-hidden td.step-ans::after {
       content: "—";
       color: #94A3B8 !important;
       position: absolute;
       left: 0.65rem;
       top: 50%;
       transform: translateY(-50%);
     }
     ```
   - Never apply inline highlights (`color: var(--hue-red)`) until `i < revealedSteps`.
4. **Visible Slide Hygiene (Strictly Audience-Facing):**
   - **FORBIDDEN on `.slide`:** internal codes (`YCCĐ`, `12.A1.x`, `PL12.`, `HĐ1`, `SP`, `MC`), clipped abbreviations (`GV`, `HS`, `GVCN`, `PHT`, `BGH`, `TB`, `HTX`), emojis, reading-order instructions (`đọc theo thứ tự 1 → 2 → 3 từ trái sang phải`), facilitation logistics (`Quy ước giảng đường`, `cặp đôi 2 phút`, `Phiếu học tập`, `Mặt 1/2`, `Nhấn để mở...`), and meta tags like `(giả định)`, `(giả lập)`, `(tình huống giả định)`, `(để ngỏ đến cuối bài)`.
   - **Put ALL facilitation cues, timing, and hypothetical-case disclaimers inside `speakerNotes` (key `N`)**, aligned 1-to-1 with `slides.length`.
   - Write pure, natural academic prose (especially titles, research questions, and table headers) free of stiff translation calques or clipped fragments; verify every citation and figure against the source manuscript/bibliography.
   - Ground examples in realistic local context instead of fictional placeholder names.
5. **Built-in Presenter Controls (`#presenter-bar`):**
   - Left: `Mục lục` (`#toc-modal`), counter `01 / N`, live beat pill (`#step-indicator`).
   - Center: Countdown timer (`02:00`, `Chạy (T)`, `1p`, `2p`, `5p`, `Đặt lại`, WebAudio `Chuông`).
   - Right: `Trước`, `Tiếp`, private `Ghi chú GV (N)`, `Toàn màn hình (F)`.

## 3. Build Workflow
1. Copy and adapt `resources/base-template.html` into the target project folder.
2. Add slides (`<section class="slide" data-title="..." data-act="...">`), update `slideMaxBeat`, `applySlideBeat(idx, beat)`, and matching `speakerNotes` array (`speakerNotes.length === slides.length`).
3. Keep diagrams vector-crisp (clean inline `<svg>` or external `assets/*.svg` flat-editorial illustrations with explicit `max-height` / `max-width` inside `.illus-wrap`).
4. **Mandatory Playwright Verification:**
   ```bash
   python3 scripts/verify_deck.py /abs/path/to/deck.html --shots /tmp/shots
   ```
   Require `errors=0`, `broken=0`, `overflows=0`, `hygiene=0`, `leaks=0` at both `1440×900` and `1280×720`, then **visually inspect rendered screenshots** via `read_file` to catch orphan line wraps, unbalanced whitespace, or alignment drift before delivery.
5. **Standalone Distribution & Optional Phone Remote Control:**
   - For Google Drive / USB sharing, inline all local PNG/SVG `src="assets/..."` references as base64 `data:` URIs.
   - To enable phone remote control (tap empty right/left space to advance/back, synced buttons/timer, private phone `Ghi chú GV`, offline QR code), copy `scripts/remote_server.py` and `scripts/Mo_Dieu_Khien_Dien_Thoai.command` next to the slide `.html` files (`chmod +x Mo_Dieu_Khien_Dien_Thoai.command`).
