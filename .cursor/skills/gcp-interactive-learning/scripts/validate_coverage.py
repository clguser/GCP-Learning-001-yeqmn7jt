#!/usr/bin/env python3
"""校验 GCP 学习资料完整性：54 条原文 + 模块覆盖。"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path


EXPECTED = {
    "chapter-01": 13,
    "chapter-02": 4,
    "chapter-03": 14,
    "chapter-04": 19,
    "chapter-05": 3,
    "chapter-06": 1,
}
MODULES = ("M0", "M1", "M2", "M3", "M4", "M5", "M6")
REQUIRED_FILES = (
    "SKILL.md",
    "teaching-protocol.md",
    "syllabus.md",
    "examples.md",
    "templates/progress.json",
    "templates/certificate.html",
    "templates/certificate.md",
    "references/design-considerations.md",
    "references/final-exam.md",
    "references/chapter-index.md",
    "scripts/generate_certificate.py",
    "scripts/convert_gcp_doc.py",
    "scripts/split_chapters.py",
)


def count_articles(path: Path) -> int:
    return len(re.findall(r"^### 第", path.read_text(encoding="utf-8"), flags=re.MULTILINE))


def main() -> int:
    root = Path(__file__).resolve().parents[4]
    skill = Path(__file__).resolve().parents[1]
    errors: list[str] = []

    for rel in REQUIRED_FILES:
        if not (skill / rel).exists():
            errors.append(f"缺少 skill 文件: {rel}")

    text_path = root / "materials" / "gcp-2026-text.md"
    if not text_path.exists():
        errors.append("缺少 materials/gcp-2026-text.md（运行 convert_gcp_doc.py）")
    else:
        total = count_articles(text_path)
        if total != 54:
            errors.append(f"全文条文数 {total} ≠ 54")

    ref_dir = skill / "references"
    chapter_total = 0
    for anchor, expected in EXPECTED.items():
        ch_path = ref_dir / f"{anchor}.md"
        if not ch_path.exists():
            errors.append(f"缺少 references/{anchor}.md")
            continue
        n = count_articles(ch_path)
        chapter_total += n
        if n != expected:
            errors.append(f"{anchor}.md 条文数 {n} ≠ {expected}")

    if chapter_total and chapter_total != 54:
        errors.append(f"分章合计 {chapter_total} ≠ 54")

    for mid in MODULES:
        mod_path = skill / "modules" / f"{mid}-*.md"
        matches = list((skill / "modules").glob(f"{mid}-*.md"))
        if not matches:
            errors.append(f"缺少模块指南: modules/{mid}-*.md")

    dc = skill / "references" / "design-considerations.md"
    if dc.exists():
        dc_count = len(re.findall(r"^### 第 \d+ 条", dc.read_text(encoding="utf-8"), flags=re.MULTILINE))
        grouped = len(re.findall(r"^### 第 \d+", dc.read_text(encoding="utf-8"), flags=re.MULTILINE))
        if grouped < 20:
            errors.append(f"design-considerations.md 条目偏少（{grouped}）")

    if errors:
        print("校验未通过:", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1

    print("校验通过 ✓")
    print(f"  全文: 54 条")
    print(f"  分章: 6 章")
    print(f"  模块: {len(MODULES)} 个")
    return 0


if __name__ == "__main__":
    sys.exit(main())
