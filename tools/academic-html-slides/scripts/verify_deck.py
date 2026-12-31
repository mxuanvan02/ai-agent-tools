#!/usr/bin/env python3
"""
CLI Playwright verifier for Pure-White Academic Beamer HTML slide decks.
Checks every slide & sequential beat at 1440x900 and 1280x720 for:
- JS page errors
- Broken images / SVGs
- Overflow / viewport clipping / presenter-bar collision
- Visible slide hygiene (internal jargon, abbreviations, emojis, meta clutter)
- Premature hidden-answer leaks (computed style check on tr.step-hidden & beat blocks)
- 1-to-1 speakerNotes count parity
"""

import argparse
import os
import sys
from playwright.sync_api import sync_playwright


def inspect_deck_state(page):
    return page.evaluate("""() => {
        const idx = currentIndex;
        const beat = currentBeat;
        const slide = document.querySelectorAll('.slide')[idx];
        const body = slide.querySelector('.slide-body') || slide.querySelector('.cover-wrap');
        const deckRect = document.getElementById('deck').getBoundingClientRect();
        const barRect = document.getElementById('presenter-bar').getBoundingClientRect();
        const brokenImgs = Array.from(slide.querySelectorAll('img'))
            .filter(img => !img.complete || img.naturalWidth === 0)
            .map(img => img.getAttribute('src'));

        const hiddenLeaks = [];
        for (const td of slide.querySelectorAll('tr.step-hidden td.step-ans')) {
            const cs = getComputedStyle(td);
            const isTrans = cs.color === 'rgba(0, 0, 0, 0)' || cs.color === 'transparent' || cs.opacity === '0' || cs.visibility === 'hidden';
            if (!isTrans && td.textContent.trim()) {
                hiddenLeaks.push(`step-ans(${cs.color}): ${td.textContent.trim().slice(0, 40)}`);
            }
            for (const ch of td.querySelectorAll('*')) {
                const ccs = getComputedStyle(ch);
                const chTrans = ccs.color === 'rgba(0, 0, 0, 0)' || ccs.color === 'transparent' || ccs.opacity === '0' || ccs.visibility === 'hidden';
                if (!chTrans && ch.textContent.trim()) {
                    hiddenLeaks.push(`step-ans>* (${ccs.color}): ${ch.textContent.trim().slice(0, 40)}`);
                }
            }
        }
        if (beat === 0) {
            for (const el of slide.querySelectorAll('.beat-hidden:not(.beat-shown), .hidden-block:not(.open), .beat-collapse:not(.beat-shown)')) {
                const cs = getComputedStyle(el);
                if (cs.display !== 'none' && parseFloat(cs.opacity) > 0.05 && cs.visibility !== 'hidden') {
                    hiddenLeaks.push(`hidden-block: ${el.textContent.trim().slice(0, 40)}`);
                }
            }
            for (const el of slide.querySelectorAll('.chk-ans-cell')) {
                const cs = getComputedStyle(el);
                if (cs.display !== 'none' && parseFloat(cs.opacity) > 0.05 && cs.visibility !== 'hidden') {
                    hiddenLeaks.push(`chk-ans-cell: ${el.textContent.trim().slice(0, 40)}`);
                }
            }
        }
        return {
            slideNum: idx + 1,
            beat,
            totalSlides: document.querySelectorAll('.slide').length,
            notesLen: Array.isArray(speakerNotes) ? speakerNotes.length : -1,
            slideScrollH: slide.scrollHeight,
            slideScrollW: slide.scrollWidth,
            bodyScrollH: body ? body.scrollHeight : 0,
            bodyClientH: body ? body.clientHeight : 0,
            deckClipsTop: deckRect.top < -1,
            deckOverlapsBar: deckRect.bottom > barRect.top + 1,
            brokenImgs,
            hiddenLeaks,
        };
    }""")


def main():
    parser = argparse.ArgumentParser(description="Verify Academic HTML Slide decks via Playwright")
    parser.add_argument("files", nargs="+", help="HTML slide files to verify")
    parser.add_argument("--shots", default=None, help="Optional directory to save first/key screenshots")
    args = parser.parse_args()

    if args.shots:
        os.makedirs(args.shots, exist_ok=True)

    all_ok = True
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=True,
            executable_path="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        )
        for fpath in args.files:
            abs_path = os.path.abspath(fpath)
            bn = os.path.basename(abs_path)
            url = "file://" + abs_path
            for vp_name, vp in [("1440x900", {"width": 1440, "height": 900}), ("1280x720", {"width": 1280, "height": 720})]:
                page = browser.new_page(viewport=vp)
                page_errors = []
                page.on("pageerror", lambda e: page_errors.append(str(e)))
                page.goto(url, wait_until="load")
                page.wait_for_timeout(150)

                overflows, broken, leaks = [], [], []
                steps = 0
                meta = inspect_deck_state(page)
                total_slides = meta["totalSlides"]
                notes_len = meta["notesLen"]

                while True:
                    page.wait_for_timeout(60)
                    st = inspect_deck_state(page)
                    if st["brokenImgs"]:
                        broken.append((st["slideNum"], st["beat"], st["brokenImgs"]))
                    if st["hiddenLeaks"]:
                        leaks.append((st["slideNum"], st["beat"], st["hiddenLeaks"]))
                    bad = (
                        st["slideScrollH"] > 722
                        or st["slideScrollW"] > 1282
                        or st["bodyScrollH"] > st["bodyClientH"] + 2
                        or st["deckClipsTop"]
                        or st["deckOverlapsBar"]
                    )
                    if bad:
                        overflows.append({
                            "slide": st["slideNum"], "beat": st["beat"],
                            "sH": st["slideScrollH"], "sW": st["slideScrollW"],
                            "bSH": st["bodyScrollH"], "bCH": st["bodyClientH"],
                        })
                    if args.shots and vp_name == "1440x900" and st["beat"] == 0:
                        page.wait_for_timeout(200)
                        page.screenshot(path=os.path.join(args.shots, f"{bn}_s{st['slideNum']:02d}.png"))

                    if st["slideNum"] == total_slides and st["beat"] >= page.evaluate("maxBeatFor(totalSlides - 1)"):
                        break
                    page.keyboard.press("ArrowRight")
                    steps += 1
                    if steps > max(120, total_slides * 10):
                        raise RuntimeError(f"{bn} exceeded step cap ({steps})")

                bad_strings = page.evaluate("""() => {
                    const slides = Array.from(document.querySelectorAll('.slide'));
                    const reJargon = /(12\\.[A-D]\\d|PL12\\.|Phiếu 12\\.|\\bYCCĐ\\b|\\bHĐ\\s*\\d|\\bSP\\b|\\bMC\\b|[🚨🔍📌✅❌💡🔥])/u;
                    const reAbbr = /(\\bGV\\b|\\bHS\\b|\\bGVCN\\b|\\bPHT\\b|\\bBGH\\b|\\bTB\\b|\\bHTX\\b)/;
                    const reLogistics = /(Quy ước giảng đường|Phiếu học tập|Biểu quyết nhanh|Biểu quyết tay|đọc theo thứ tự|từ trái sang phải|từ trên xuống dưới|để ngỏ đến cuối bài|Nhấn để mở|\\(giả lập\\)|\\(giả định\\)|\\(tình huống giả định\\)|Đọc kĩ chi tiết)/i;
                    return slides.map((s, idx) => {
                        const t = s.innerText;
                        const m1 = t.match(reJargon), m2 = t.match(reAbbr), m3 = t.match(reLogistics);
                        return (m1 || m2 || m3) ? { slide: idx + 1, j: m1?.[0], ab: m2?.[0], lg: m3?.[0] } : null;
                    }).filter(Boolean);
                }""")

                print(f"[{bn} @ {vp_name}] slides={total_slides}, notes={notes_len}, steps={steps}, errors={len(page_errors)}, broken={len(broken)}, overflows={len(overflows)}, hygiene={len(bad_strings)}, leaks={len(leaks)}")
                if page_errors or broken or overflows or bad_strings or leaks or notes_len != total_slides:
                    all_ok = False
                    if page_errors: print("  ERRORS:", page_errors)
                    if broken: print("  BROKEN:", broken)
                    if overflows: print("  OVERFLOWS:", overflows[:8])
                    if bad_strings: print("  HYGIENE:", bad_strings[:8])
                    if leaks: print("  LEAKS:", leaks[:8])
                    if notes_len != total_slides: print(f"  NOTES MISMATCH: {notes_len} != {total_slides}")
                page.close()
        browser.close()

    if not all_ok:
        sys.exit(1)
    print("ALL SLIDE DECKS VERIFIED CLEAN!")


if __name__ == "__main__":
    main()
