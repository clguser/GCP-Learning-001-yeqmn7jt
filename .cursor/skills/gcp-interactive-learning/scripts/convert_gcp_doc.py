#!/usr/bin/env python3
"""将仓库根目录 GCP.doc 转换为 materials/gcp-2026-text.md。"""

from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path


CHAPTERS = {
    "第一章": "chapter-01",
    "第二章": "chapter-02",
    "第三章": "chapter-03",
    "第四章": "chapter-04",
    "第五章": "chapter-05",
    "第六章": "chapter-06",
}


def convert(doc_path: Path, out_path: Path) -> None:
    text = subprocess.check_output(
        ["textutil", "-convert", "txt", "-stdout", str(doc_path)], text=True
    )
    lines = [
        l.strip()
        for l in text.splitlines()
        if l.strip() and not l.strip().startswith("——") and l.strip() != "附件1"
    ]

    md: list[str] = [
        "# 药物临床试验质量管理规范（2026年修订）",
        "",
        "> 知识源：仓库根目录 `GCP.doc`（国家药监局等四部门，2026年5月21日发布，2026年9月1日起施行）",
        "> 结构：6 章 54 条",
        "",
    ]

    article_buf: list[str] = []

    def flush() -> None:
        nonlocal article_buf
        if not article_buf:
            return
        md.append(f"### {article_buf[0]}")
        md.append("")
        for line in article_buf[1:]:
            md.append(f"- {line}" if re.match(r"^（[一二三四五六七八九十]+）", line) else line)
        md.append("")
        article_buf = []

    for line in lines:
        if line.startswith("药物临床试验质量管理规范"):
            continue
        if "章" in line and line.startswith("第"):
            flush()
            anchor = next((v for k, v in CHAPTERS.items() if k in line), "chapter")
            md.append(f"## {line} {{#{anchor}}}")
            md.append("")
            continue
        if re.match(r"^第[一二三四五六七八九十百零]+条", line):
            flush()
            article_buf = [line]
        elif article_buf:
            article_buf.append(line)
    flush()

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(md), encoding="utf-8")


def main() -> int:
    root = Path(__file__).resolve().parents[4]
    doc = root / "GCP.doc"
    out = root / "materials" / "gcp-2026-text.md"
    if not doc.exists():
        print(f"错误: 未找到 {doc}", file=sys.stderr)
        return 1
    convert(doc, out)
    print(f"已生成 {out}")

    split_script = Path(__file__).resolve().parent / "split_chapters.py"
    if split_script.exists():
        import subprocess as sp
        r = sp.run([sys.executable, str(split_script)], capture_output=True, text=True)
        if r.returncode == 0:
            print(r.stdout.strip())
        else:
            print(r.stderr.strip(), file=sys.stderr)

    return 0


if __name__ == "__main__":
    sys.exit(main())
