#!/usr/bin/env python3
"""将 materials/gcp-2026-text.md 按章拆分到 references/chapter-*.md。"""

from __future__ import annotations

import re
import sys
from pathlib import Path


CHAPTER_FILES = {
    "chapter-01": "第一章 总则（第 1–13 条）",
    "chapter-02": "第二章 伦理审查委员会（第 14–17 条）",
    "chapter-03": "第三章 主要研究者与药物临床试验机构（第 18–31 条）",
    "chapter-04": "第四章 申办者（第 32–50 条）",
    "chapter-05": "第五章 数据治理（第 51–53 条）",
    "chapter-06": "第六章 附则（第 54 条）",
}


def split(source: Path, out_dir: Path) -> int:
    text = source.read_text(encoding="utf-8")
    parts = re.split(r"^(## .+\{#(chapter-\d+)\})", text, flags=re.MULTILINE)

    header = parts[0].strip()
    chunks: dict[str, str] = {}

    for i in range(1, len(parts), 3):
        heading = parts[i]
        anchor = parts[i + 1]
        body = parts[i + 2] if i + 2 < len(parts) else ""
        chunks[anchor] = f"{heading}\n\n{body.strip()}\n"

    out_dir.mkdir(parents=True, exist_ok=True)
    count = 0
    for anchor, title in CHAPTER_FILES.items():
        if anchor not in chunks:
            print(f"警告: 未找到章节 {anchor}", file=sys.stderr)
            continue
        article_count = len(re.findall(r"^### 第", chunks[anchor], flags=re.MULTILINE))
        out_path = out_dir / f"{anchor}.md"
        content = (
            f"# {title}\n\n"
            f"> 权威原文摘录，来源：`materials/gcp-2026-text.md` · 共 {article_count} 条\n\n"
            f"{chunks[anchor]}"
        )
        out_path.write_text(content, encoding="utf-8")
        count += 1
        print(f"  {out_path.name}: {article_count} 条")

    index_lines = ["# 分章原文索引\n", header, "\n"]
    for anchor, title in CHAPTER_FILES.items():
        index_lines.append(f"- [{title}]({anchor}.md)\n")

    (out_dir / "articles-index.md").write_text("".join(index_lines), encoding="utf-8")
    return count


def main() -> int:
    root = Path(__file__).resolve().parents[4]
    source = root / "materials" / "gcp-2026-text.md"
    out_dir = Path(__file__).resolve().parents[1] / "references"

    if not source.exists():
        print(f"错误: 未找到 {source}，请先运行 convert_gcp_doc.py", file=sys.stderr)
        return 1

    print(f"拆分 {source} → {out_dir}/")
    n = split(source, out_dir)
    print(f"完成 {n} 个章节文件")
    return 0 if n == 6 else 1


if __name__ == "__main__":
    sys.exit(main())
