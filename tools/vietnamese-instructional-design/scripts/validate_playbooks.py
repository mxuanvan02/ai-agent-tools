#!/usr/bin/env python3
"""Schema, evidence and size gates for every playbook in ``assets/playbooks.json``.

Three gates live here, and each one exists because a specific way of shipping a weak
playbook has to fail loudly rather than read as fine:

1. **Schema** -- required keys, types, unique ids, slug shape.
2. **Evidence** -- a playbook that claims ``strong`` or ``moderate`` evidence must carry
   at least one resolvable DOI. Declaring strength without a source is the failure mode
   that turns an evidence claim into a slogan.
3. **Size** -- a generated reference above ``MAX_REFERENCE_BYTES`` or a router above
   ``MAX_SKILL_BYTES`` fails. Context budget is a gate here, not advice: the sibling
   library this one learns from ships a 21.6 KB median skill body, which costs about
   5,400 tokens before any work happens.

Exit 0 = every gate passed, exit 1 = findings printed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

DEFAULT_TOOL_DIR = Path(__file__).resolve().parents[1]

STRENGTHS = {"strong", "moderate", "emerging", "practitioner"}
# Strength claims that REQUIRE resolvable literature.
DOI_BACKED_STRENGTHS = {"strong", "moderate"}
INPUT_TYPES = {"string", "array", "integer", "number", "boolean"}
SOURCE_TYPES = {"doi", "doc", "book"}
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DOI_RE = re.compile(r"^10\.\d{4,9}/\S+$")

MAX_REFERENCE_BYTES = 3500
MAX_SKILL_BYTES = 4096

REQUIRED_KEYS = (
    "id",
    "domain",
    "domain_title",
    "title",
    "trigger",
    "evidence_strength",
    "sources",
    "decisions",
    "inputs",
    "outputs",
    "vi_fit",
    "vi_regulation_refs",
    "fail_modes",
    "chains_with",
)

# Names that may appear in ``chains_with`` without being a playbook in this package.
EXTERNAL_CHAINS = {
    "vietnamese-teaching-plan-production",
    "moet-teaching-plan-compliance",
    "cv5512-compliance-audit",
    "assessment-instrument-validity",
    "vietnamese-assessment-dossier",
    "vietnamese-exam-paper-production",
    "khbd-generation",
    "vietnamese-classroom-activity-design",
    "vietnamese-classroom-slide-production",
    "evidence-verified-auditing",
    "academic-prose",
}


def _check_field_list(items, kind: str, errors: list[str], where: str) -> None:
    if not isinstance(items, list) or not items:
        errors.append(f"{where}: '{kind}' phải là danh sách không rỗng")
        return
    for index, item in enumerate(items):
        spot = f"{where}.{kind}[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{spot}: phải là mapping")
            continue
        for key in ("field", "type", "description"):
            value = item.get(key)
            if not isinstance(value, str) or not value.strip():
                errors.append(f"{spot}.{key}: phải là chuỗi không rỗng")
        if item.get("type") not in INPUT_TYPES:
            errors.append(
                f"{spot}.type: phải thuộc {sorted(INPUT_TYPES)}, nhận {item.get('type')!r}"
            )


def _check_sources(pb: dict, errors: list[str], where: str) -> None:
    sources = pb.get("sources")
    if not isinstance(sources, list):
        errors.append(f"{where}: 'sources' phải là danh sách")
        return
    strength = pb.get("evidence_strength")
    if not sources:
        if strength in DOI_BACKED_STRENGTHS:
            errors.append(
                f"{where}: evidence_strength='{strength}' nhưng 'sources' rỗng — "
                f"mức bằng chứng mạnh phải kèm ít nhất một DOI"
            )
        return
    has_doi = False
    for index, source in enumerate(sources):
        spot = f"{where}.sources[{index}]"
        if not isinstance(source, dict):
            errors.append(f"{spot}: phải là mapping")
            continue
        kind = source.get("type")
        if kind not in SOURCE_TYPES:
            errors.append(f"{spot}.type: phải thuộc {sorted(SOURCE_TYPES)}, nhận {kind!r}")
            continue
        for key in ("id", "cite", "claim"):
            if not isinstance(source.get(key), str) or not source.get(key, "").strip():
                errors.append(f"{spot}.{key}: phải là chuỗi không rỗng")
        if kind == "doi":
            has_doi = True
            doi = source.get("id", "")
            if not isinstance(doi, str) or not DOI_RE.match(doi):
                errors.append(f"{spot}.id: không đúng dạng DOI, nhận {doi!r}")
            expect = source.get("expect_title")
            if not isinstance(expect, str) or not expect.strip():
                errors.append(
                    f"{spot}.expect_title: nguồn DOI phải khai tiêu đề mong đợi để "
                    f"citation_check.py đối chiếu với Crossref"
                )
    if strength in DOI_BACKED_STRENGTHS and not has_doi:
        errors.append(
            f"{where}: evidence_strength='{strength}' nhưng không có nguồn kiểu 'doi'"
        )


def _check_string_list(pb: dict, key: str, errors: list[str], where: str, minimum: int = 1) -> None:
    value = pb.get(key)
    if not isinstance(value, list) or len(value) < minimum:
        errors.append(f"{where}: '{key}' phải là danh sách có ít nhất {minimum} mục")
        return
    for index, item in enumerate(value):
        if not isinstance(item, str) or not item.strip():
            errors.append(f"{where}.{key}[{index}]: phải là chuỗi không rỗng")


def validate(tool_dir: Path) -> list[str]:
    errors: list[str] = []
    asset_path = tool_dir / "assets" / "playbooks.json"
    if not asset_path.is_file():
        return [f"thiếu asset: {asset_path.name}"]

    with asset_path.open(encoding="utf-8") as handle:
        try:
            asset = json.load(handle)
        except json.JSONDecodeError as exc:
            return [f"assets/playbooks.json: JSON lỗi — {exc}"]

    playbooks = asset.get("playbooks")
    if not isinstance(playbooks, list) or not playbooks:
        return ["assets/playbooks.json: 'playbooks' phải là danh sách không rỗng"]

    seen: dict[str, int] = {}
    # Chains are declared in one entry but point at any other, so the full id set has
    # to exist before any chain is checked. Checking against the running ``seen`` map
    # would reject a forward reference (playbook 1 chaining to playbook 2) purely
    # because of asset order -- a false failure that teaches people to reorder the
    # asset instead of trusting the gate.
    all_ids = {
        pb["id"]
        for pb in playbooks
        if isinstance(pb, dict) and isinstance(pb.get("id"), str)
    }
    for index, pb in enumerate(playbooks):
        where = f"playbooks[{index}]"
        if not isinstance(pb, dict):
            errors.append(f"{where}: phải là mapping")
            continue
        missing = [key for key in REQUIRED_KEYS if key not in pb]
        if missing:
            errors.append(f"{where}: thiếu khoá {missing}")
            continue

        pid = pb["id"]
        if not isinstance(pid, str) or not ID_RE.match(pid):
            errors.append(f"{where}.id: phải là slug thường, nhận {pid!r}")
        elif pid in seen:
            errors.append(f"{where}.id: trùng lặp '{pid}' (đã có ở playbooks[{seen[pid]}])")
        else:
            seen[pid] = index
        where = f"{where}('{pid}')" if isinstance(pid, str) else where

        for key in ("domain", "domain_title", "title", "trigger"):
            if not isinstance(pb[key], str) or not pb[key].strip():
                errors.append(f"{where}.{key}: phải là chuỗi không rỗng")
        domain = pb.get("domain")
        if isinstance(domain, str) and not ID_RE.match(domain):
            errors.append(f"{where}.domain: phải là slug thường, nhận {domain!r}")

        if pb["evidence_strength"] not in STRENGTHS:
            errors.append(
                f"{where}.evidence_strength: phải thuộc {sorted(STRENGTHS)}, "
                f"nhận {pb['evidence_strength']!r}"
            )

        _check_sources(pb, errors, where)
        _check_string_list(pb, "decisions", errors, where)
        _check_field_list(pb["inputs"], "inputs", errors, where)
        _check_field_list(pb["outputs"], "outputs", errors, where)
        # vi_fit is the anti-copy gate: a playbook lifted from a foreign system
        # cannot state what changes for a 45-student / 45-minute lesson.
        _check_string_list(pb, "vi_fit", errors, where, minimum=2)
        _check_string_list(pb, "vi_regulation_refs", errors, where)
        _check_string_list(pb, "fail_modes", errors, where)
        _check_string_list(pb, "chains_with", errors, where)

        for name in pb.get("chains_with") or []:
            if not isinstance(name, str):
                continue
            if name not in all_ids and name not in EXTERNAL_CHAINS:
                errors.append(
                    f"{where}.chains_with: '{name}' không phải playbook trong gói "
                    f"và không nằm trong danh sách skill ngoài đã biết"
                )

    refs = tool_dir / "references"
    for path in sorted(refs.rglob("*.md")) if refs.is_dir() else []:
        size = len(path.read_text(encoding="utf-8").encode("utf-8"))
        if size > MAX_REFERENCE_BYTES:
            rel = path.relative_to(tool_dir).as_posix()
            errors.append(
                f"quá cỡ: {rel} = {size}B > {MAX_REFERENCE_BYTES}B "
                f"(ngân sách context; cắt nội dung, đừng nâng ngưỡng)"
            )

    skill = tool_dir / "SKILL.md"
    if not skill.is_file():
        errors.append("thiếu SKILL.md")
    else:
        size = len(skill.read_text(encoding="utf-8").encode("utf-8"))
        if size > MAX_SKILL_BYTES:
            errors.append(
                f"quá cỡ: SKILL.md = {size}B > {MAX_SKILL_BYTES}B (router phải gọn)"
            )

    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tool-dir", type=Path, default=DEFAULT_TOOL_DIR)
    args = parser.parse_args(argv)

    errors = validate(args.tool_dir)
    if errors:
        print(f"FAIL: {len(errors)} lỗi")
        for error in errors:
            print(" ", error)
        return 1
    print("PASS: schema, evidence và ngân sách context đều đạt")
    return 0


if __name__ == "__main__":
    sys.exit(main())
