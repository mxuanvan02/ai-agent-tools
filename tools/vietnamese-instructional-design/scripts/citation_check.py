#!/usr/bin/env python3
"""Resolve every DOI in ``assets/playbooks.json`` and check its title against Crossref.

A ``strong`` or ``moderate`` evidence claim is only worth the paper behind it. This gate
turns that statement into an executable one: for each DOI source, fetch the Crossref
record and require the registered title to match the ``expect_title`` the asset declares.

Two failure modes it is built to catch:

* the DOI does not resolve at all (invented, mistyped, or a preprint that moved);
* the DOI resolves to a *different* paper than the one the playbook cites -- which is
  the more dangerous case, because every human check short of reading the record passes.

Matching is normalised (casefold, strip markup and punctuation, collapse whitespace) and
accepts an exact match or a containment match in either direction, because Crossref
titles routinely append a subtitle that a citation line omits.

Network is required, so this gate is NOT wired into the default CI job; run it locally
and in a scheduled job instead. A green default CI must not depend on api.crossref.org
being up.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_TOOL_DIR = Path(__file__).resolve().parents[1]
CROSSREF = "https://api.crossref.org/works/"
USER_AGENT = "vn-instructional-design-citation-check/1.0 (playbook evidence gate)"


def normalise(text: str) -> str:
    """Casefold and reduce to letters/digits so markup and punctuation cannot differ."""
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.casefold()
    text = re.sub(r"[^\w\s]", " ", text, flags=re.UNICODE)
    return re.sub(r"\s+", " ", text).strip()


def titles_match(expected: str, got: str) -> bool:
    want = normalise(expected)
    have = normalise(got)
    if not want or not have:
        return False
    if want == have:
        return True
    return want in have or have in want


def fetch(doi: str, timeout: float) -> tuple[str | None, str | None]:
    """Return (title, error)."""
    url = CROSSREF + urllib.parse.quote(doi, safe="/:().")
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            payload = json.load(response)
    except urllib.error.HTTPError as exc:
        return None, f"HTTP {exc.code}"
    except (urllib.error.URLError, TimeoutError) as exc:
        return None, f"network: {exc}"
    except json.JSONDecodeError:
        return None, "phản hồi không phải JSON"

    message = payload.get("message") or {}
    titles = message.get("title") or []
    if not titles or not isinstance(titles[0], str) or not titles[0].strip():
        return None, "Crossref không trả về title"
    return titles[0], None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool-dir", type=Path, default=DEFAULT_TOOL_DIR)
    parser.add_argument("--timeout", type=float, default=25.0)
    args = parser.parse_args(argv)

    asset_path = args.tool_dir / "assets" / "playbooks.json"
    with asset_path.open(encoding="utf-8") as handle:
        asset = json.load(handle)

    checked = 0
    problems: list[str] = []
    for pb in asset.get("playbooks", []):
        for source in pb.get("sources", []):
            if source.get("type") != "doi":
                continue
            checked += 1
            doi = source.get("id", "")
            expected = source.get("expect_title", "")
            title, error = fetch(doi, args.timeout)
            if error:
                problems.append(f"{pb['id']}: {doi} — {error}")
                continue
            if title is None:
                problems.append(f"{pb['id']}: {doi} — không lấy được tiêu đề")
                continue
            if not titles_match(expected, title):
                problems.append(
                    f"{pb['id']}: {doi} — tiêu đề lệch\n"
                    f"      khai: {expected}\n"
                    f"      thật: {title}"
                )
                continue
            print(f"ok  {pb['id']}: {doi}")

    if not checked:
        print("FAIL: không có nguồn DOI nào để kiểm — gói này chưa có bằng chứng kiểm được")
        return 1
    if problems:
        print(f"FAIL: {len(problems)}/{checked} nguồn DOI không đạt")
        for problem in problems:
            print(" ", problem)
        return 1
    print(f"PASS: {checked}/{checked} nguồn DOI resolve và khớp tiêu đề")
    return 0


if __name__ == "__main__":
    sys.exit(main())
