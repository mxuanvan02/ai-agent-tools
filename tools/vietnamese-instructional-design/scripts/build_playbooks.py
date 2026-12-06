#!/usr/bin/env python3
"""Generate ``references/`` from ``assets/playbooks.json`` -- the single source of truth.

Every playbook file in ``references/`` is derived output. Hand-editing one is the
silent-divergence failure this script exists to prevent, so ``--check`` recomputes the
whole set and compares bytes against what is on disk; any difference or orphan exits 1.

Output is deterministic: entries are rendered in asset order, no timestamps, no locale
dependence, so a clean rebuild is byte-identical and a diff means a real change.

Hand-written files (``references/vi-context.md``) are never written or deleted by this
script, which is why the orphan scan has an explicit allowlist rather than "delete
whatever is not generated".
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

DEFAULT_TOOL_DIR = Path(__file__).resolve().parents[1]
ASSET_REL = Path("assets") / "playbooks.json"
INDEX_NAME = "index.md"
HANDWRITTEN = {"vi-context.md"}


def load_asset(tool_dir: Path) -> dict:
    with (tool_dir / ASSET_REL).open(encoding="utf-8") as handle:
        return json.load(handle)


def render_playbook(pb: dict) -> str:
    """Render one playbook as a compact reference file."""
    out: list[str] = []
    out.append(f"# {pb['title']}")
    out.append("")
    out.append("> Sinh tự động từ `assets/playbooks.json`. Không sửa tay file này —")
    out.append("> sửa asset rồi chạy `python3 scripts/build_playbooks.py`.")
    out.append("")
    out.append(f"- **Mã:** `{pb['id']}`")
    out.append(f"- **Nhóm:** {pb['domain_title']} (`{pb['domain']}`)")
    out.append(f"- **Mức bằng chứng:** `{pb['evidence_strength']}`")
    out.append(f"- **Dùng khi:** {pb['trigger']}")
    out.append("")
    out.append("## Quyết định playbook này đưa ra")
    for item in pb["decisions"]:
        out.append(f"- {item}")
    out.append("")
    out.append("## Đầu vào")
    for field in pb["inputs"]:
        out.append(f"- `{field['field']}` ({field['type']}) — {field['description']}")
    out.append("")
    out.append("## Đầu ra")
    for field in pb["outputs"]:
        out.append(f"- `{field['field']}` ({field['type']}) — {field['description']}")
    out.append("")
    out.append("## Ràng buộc bối cảnh Việt Nam")
    for item in pb["vi_fit"]:
        out.append(f"- {item}")
    out.append("")
    out.append("## Căn cứ")
    for source in pb["sources"]:
        if source["type"] == "doi":
            out.append(f"- {source['cite']} — {source['claim']} (DOI: `{source['id']}`)")
        else:
            out.append(f"- {source['cite']} — {source['claim']} ({source['id']})")
    out.append("")
    out.append("## Tham chiếu văn bản")
    for item in pb["vi_regulation_refs"]:
        out.append(f"- {item}")
    out.append("")
    out.append("## Cách dùng sai điển hình")
    for item in pb["fail_modes"]:
        out.append(f"- {item}")
    out.append("")
    out.append("## Đi kèm")
    for item in pb["chains_with"]:
        out.append(f"- `{item}`")
    out.append("")
    return "\n".join(out)


def render_index(playbooks: list[dict]) -> str:
    """Render the by-domain index the router points at."""
    out: list[str] = []
    out.append("# Danh mục playbook")
    out.append("")
    out.append("> Sinh tự động từ `assets/playbooks.json`. Không sửa tay.")
    out.append("")
    by_domain: dict[str, list[dict]] = {}
    for pb in playbooks:
        by_domain.setdefault(pb["domain"], []).append(pb)
    for domain, items in by_domain.items():
        out.append(f"## {items[0]['domain_title']}")
        out.append("")
        for pb in items:
            out.append(
                f"- [`{pb['id']}`]({domain}/{pb['id']}.md) — {pb['title']} "
                f"(`{pb['evidence_strength']}`)"
            )
        out.append("")
    out.append("Ràng buộc bối cảnh dùng chung: [`vi-context.md`](vi-context.md).")
    out.append("")
    return "\n".join(out)


def targets(asset: dict) -> dict[str, str]:
    """Reproducible mapping of relative path -> exact file content."""
    playbooks = asset["playbooks"]
    rendered: dict[str, str] = {}
    for pb in playbooks:
        rendered[f"{pb['domain']}/{pb['id']}.md"] = render_playbook(pb)
    rendered[INDEX_NAME] = render_index(playbooks)
    return rendered


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool-dir", type=Path, default=DEFAULT_TOOL_DIR)
    parser.add_argument(
        "--check",
        action="store_true",
        help="compare against disk instead of writing; exit 1 on any drift or orphan",
    )
    args = parser.parse_args(argv)

    tool_dir: Path = args.tool_dir
    refs = tool_dir / "references"
    rendered = targets(load_asset(tool_dir))

    if not args.check:
        for rel, body in rendered.items():
            path = refs / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(body, encoding="utf-8")
        print(f"wrote {len(rendered)} generated file(s) under {refs}")
        return 0

    problems: list[str] = []
    for rel, body in rendered.items():
        path = refs / rel
        if not path.is_file():
            problems.append(f"missing-generate-target\t{rel}")
            continue
        on_disk = path.read_text(encoding="utf-8")
        if on_disk != body:
            problems.append(
                f"drift\t{rel}\tdisk {len(on_disk.encode('utf-8'))}B "
                f"vs asset {len(body.encode('utf-8'))}B"
            )

    generated = set(rendered)
    for path in sorted(refs.rglob("*.md")):
        rel = path.relative_to(refs).as_posix()
        if rel in generated or path.name in HANDWRITTEN:
            continue
        problems.append(f"orphan-not-in-asset\t{rel}")

    if problems:
        print(f"FAIL: {len(problems)} problem(s)")
        for problem in problems:
            print(" ", problem)
        return 1
    print(f"PASS: {len(rendered)} generated file(s) match assets/playbooks.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
