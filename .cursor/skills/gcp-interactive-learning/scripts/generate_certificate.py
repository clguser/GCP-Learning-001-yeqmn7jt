#!/usr/bin/env python3
"""从 progress.json 生成 GCP 学习结业证书（Markdown + HTML）。"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path


REQUIRED_MODULES = ("M1", "M2", "M3", "M4", "M5", "M6")


def pinyin_initials(name: str) -> str:
    """简易中文姓名首字母（无 pypinyin 时用 Unicode 哈希兜底）。"""
    try:
        from pypinyin import lazy_pinyin  # type: ignore

        parts = lazy_pinyin(name.strip())
        return "".join(p[0].upper() for p in parts if p)[:8] or "XX"
    except ImportError:
        seed = sum(ord(c) for c in name.strip()) % 676
        return chr(65 + seed // 26) + chr(65 + seed % 26)


def load_progress(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"进度文件不存在: {path}")
    with path.open(encoding="utf-8") as f:
        return json.load(f)


def validate_progress(data: dict) -> list[str]:
    errors: list[str] = []
    if not data.get("learner_name", "").strip():
        errors.append("缺少学习者姓名 learner_name")
    modules = data.get("modules", {})
    for mid in REQUIRED_MODULES:
        m = modules.get(mid, {})
        if m.get("status") != "completed":
            errors.append(f"模块 {mid} 未完成（当前: {m.get('status', 'missing')}）")
    if data.get("certificate_issued"):
        errors.append("证书已颁发，如需重新生成请先备份并手动重置 certificate_issued")
    return errors


def build_certificate_id(name: str, date_str: str) -> str:
    initials = pinyin_initials(name)
    compact = date_str.replace("-", "")
    return f"GCP-2026-{compact}-{initials}"


def render_markdown(data: dict, cert_id: str, completion_date: str) -> str:
    modules = data["modules"]
    module_lines = []
    for mid in ("M0",) + REQUIRED_MODULES:
        m = modules.get(mid, {})
        if m.get("status") == "completed":
            module_lines.append(
                f"- [x] **{mid}** {m.get('title', '')} — {m.get('completed_at', completion_date)}"
            )

    skipped = [
        mid
        for mid in REQUIRED_MODULES
        if modules.get(mid, {}).get("skipped_check")
    ]
    skip_note = ""
    if skipped:
        skip_note = f"\n\n> 注：模块 {', '.join(skipped)} 的掌握检查已跳过。\n"

    name = data["learner_name"]
    background = data.get("learner_background") or "未填写"
    mode = data.get("mode", "standard")
    elapsed = data.get("elapsed_minutes", 60)

    return f"""# 结业证书

---

<div align="center">

# 🎓 GCP 学习结业证书

## Certificate of Completion

**药物临床试验质量管理规范（2026年修订）交互式学习**

</div>

---

| 项目 | 内容 |
|------|------|
| **证书编号** | {cert_id} |
| **学习者** | {name} |
| **学习者背景** | {background} |
| **完成日期** | {completion_date} |
| **学习模式** | {mode} |
| **累计学时** | 约 {elapsed} 分钟 |

---

## 已完成模块

{chr(10).join(module_lines)}
{skip_note}
---

## 学习成果声明

兹证明 **{name}** 已完成《药物临床试验质量管理规范（2026年修订）》交互式课程，系统学习了以下核心内容：

1. **总则**：GCP 适用范围、伦理优先、质量源于设计、全程质量管理
2. **伦理审查**：伦理委员会职责、特殊人群保护、跟踪审查
3. **研究者与机构**：PI 责任、知情同意、源数据、药品管理
4. **申办者**：风险管理、监查稽查、安全性报告、补偿赔偿
5. **数据治理**：元数据、计算机化系统验证、盲态管理
6. **附则**：关键术语与 2026 版施行日期

学习者已逐条研读 2026 版 GCP 全文（第 1–54 条），并通过各模块掌握检查及结业综合测验。

---

## 声明

本证书由 Cursor Agent Skill `gcp-interactive-learning` 自动生成，用于**个人学习记录与内部培训证明**。不构成官方执业资格认证，不替代监管部门的考核或备案。

规范生效日期：2026年9月1日  
知识源：《药物临床试验质量管理规范（2026年修订）》

---

<div align="center">

*颁发机构：GCP 交互式学习系统*  
*颁发日期：{completion_date}*

</div>
"""


def render_html(data: dict, cert_id: str, completion_date: str) -> str:
    name = data["learner_name"]
    background = data.get("learner_background") or "未填写"
    mode = data.get("mode", "standard")
    elapsed = data.get("elapsed_minutes", 60)
    modules = data["modules"]

    module_rows = ""
    for mid in ("M0",) + REQUIRED_MODULES:
        m = modules.get(mid, {})
        if m.get("status") == "completed":
            module_rows += f"""
            <tr>
              <td>{mid}</td>
              <td>{m.get('title', '')}</td>
              <td>{m.get('completed_at', completion_date)}</td>
            </tr>"""

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>GCP 2026 结业证书 — {name}</title>
  <style>
    :root {{
      --primary: #1a4d8f;
      --gold: #c9a227;
      --bg: #f7f9fc;
      --text: #1f2937;
      --muted: #6b7280;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: "PingFang SC", "Microsoft YaHei", "Noto Sans SC", sans-serif;
      background: var(--bg);
      color: var(--text);
      padding: 2rem;
      line-height: 1.6;
    }}
    .certificate {{
      max-width: 820px;
      margin: 0 auto;
      background: #fff;
      border: 3px solid var(--primary);
      border-radius: 12px;
      box-shadow: 0 8px 32px rgba(26, 77, 143, 0.12);
      overflow: hidden;
    }}
    .header {{
      background: linear-gradient(135deg, var(--primary) 0%, #2563eb 100%);
      color: #fff;
      text-align: center;
      padding: 2.5rem 2rem;
      position: relative;
    }}
    .header::after {{
      content: "";
      position: absolute;
      bottom: 0; left: 0; right: 0;
      height: 4px;
      background: var(--gold);
    }}
    .header h1 {{ font-size: 1.75rem; font-weight: 700; letter-spacing: 0.05em; }}
    .header h2 {{ font-size: 1rem; font-weight: 400; opacity: 0.9; margin-top: 0.5rem; }}
    .header .subtitle {{ font-size: 0.95rem; margin-top: 1rem; opacity: 0.85; }}
    .badge {{
      display: inline-block;
      margin-top: 1rem;
      padding: 0.35rem 1rem;
      border: 1px solid rgba(255,255,255,0.5);
      border-radius: 999px;
      font-size: 0.8rem;
    }}
    .body {{ padding: 2rem; }}
    .learner-name {{
      text-align: center;
      font-size: 1.5rem;
      font-weight: 600;
      color: var(--primary);
      margin: 1.5rem 0;
      padding-bottom: 1rem;
      border-bottom: 2px solid var(--gold);
    }}
    .meta {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 0.75rem 2rem;
      margin: 1.5rem 0;
      font-size: 0.9rem;
    }}
    .meta dt {{ color: var(--muted); font-weight: 500; }}
    .meta dd {{ font-weight: 600; }}
    .statement {{
      background: #f0f5fb;
      border-left: 4px solid var(--primary);
      padding: 1rem 1.25rem;
      margin: 1.5rem 0;
      font-size: 0.9rem;
    }}
    .statement ol {{ margin-left: 1.25rem; margin-top: 0.5rem; }}
    .statement li {{ margin: 0.25rem 0; }}
    table {{
      width: 100%;
      border-collapse: collapse;
      margin: 1rem 0;
      font-size: 0.85rem;
    }}
    th, td {{
      border: 1px solid #e5e7eb;
      padding: 0.5rem 0.75rem;
      text-align: left;
    }}
    th {{ background: #f3f4f6; color: var(--primary); }}
    .disclaimer {{
      font-size: 0.78rem;
      color: var(--muted);
      margin-top: 1.5rem;
      padding-top: 1rem;
      border-top: 1px dashed #d1d5db;
    }}
    .footer {{
      text-align: center;
      padding: 1.5rem;
      background: #fafbfc;
      border-top: 1px solid #e5e7eb;
      font-size: 0.85rem;
      color: var(--muted);
    }}
    .cert-id {{ font-family: monospace; letter-spacing: 0.05em; }}
    @media print {{
      body {{ padding: 0; background: #fff; }}
      .certificate {{ box-shadow: none; }}
    }}
  </style>
</head>
<body>
  <div class="certificate">
    <div class="header">
      <h1>🎓 GCP 学习结业证书</h1>
      <h2>Certificate of Completion</h2>
      <p class="subtitle">药物临床试验质量管理规范（2026年修订）交互式学习</p>
      <span class="badge cert-id">{cert_id}</span>
    </div>
    <div class="body">
      <p style="text-align:center;color:var(--muted);font-size:0.9rem;">兹证明以下学习者已完成全部课程模块与结业测验</p>
      <div class="learner-name">{name}</div>
      <dl class="meta">
        <dt>学习者背景</dt><dd>{background}</dd>
        <dt>完成日期</dt><dd>{completion_date}</dd>
        <dt>学习模式</dt><dd>{mode}</dd>
        <dt>累计学时</dt><dd>约 {elapsed} 分钟</dd>
      </dl>
      <h3 style="font-size:0.95rem;color:var(--primary);margin-bottom:0.5rem;">已完成模块</h3>
      <table>
        <thead><tr><th>模块</th><th>名称</th><th>完成日期</th></tr></thead>
        <tbody>{module_rows}</tbody>
      </table>
      <div class="statement">
        <strong>学习成果声明</strong>
        <ol>
          <li><strong>总则</strong>：适用范围、伦理优先、质量源于设计</li>
          <li><strong>伦理审查</strong>：委员会职责、特殊人群、跟踪审查</li>
          <li><strong>研究者与机构</strong>：PI 责任、知情同意、源数据</li>
          <li><strong>申办者</strong>：风险管理、监查稽查、安全性报告</li>
          <li><strong>数据治理</strong>：元数据、系统验证、盲态管理</li>
          <li><strong>附则</strong>：关键术语与施行日期</li>
        </ol>
      </div>
      <p class="disclaimer">
        本证书由 Cursor Agent Skill <code>gcp-interactive-learning</code> 自动生成，用于个人学习记录与内部培训证明。
        不构成官方执业资格认证，不替代监管部门考核或备案。规范生效日期：2026年9月1日。
      </p>
    </div>
    <div class="footer">
      <div>GCP 交互式学习系统</div>
      <div>颁发日期：{completion_date}</div>
    </div>
  </div>
</body>
</html>"""


def main() -> int:
    parser = argparse.ArgumentParser(description="生成 GCP 学习结业证书")
    parser.add_argument(
        "--progress",
        default=".gcp-learning/progress.json",
        help="进度文件路径（默认 .gcp-learning/progress.json）",
    )
    parser.add_argument(
        "--output-dir",
        default=".gcp-learning",
        help="证书输出目录",
    )
    parser.add_argument("--dry-run", action="store_true", help="仅校验，不写文件")
    args = parser.parse_args()

    progress_path = Path(args.progress)
    output_dir = Path(args.output_dir)

    try:
        data = load_progress(progress_path)
    except FileNotFoundError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 1

    errors = validate_progress(data)
    if errors:
        print("无法生成证书:", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    today = datetime.now().strftime("%Y-%m-%d")
    today_cn = datetime.now().strftime("%Y年%m月%d日")
    cert_id = build_certificate_id(data["learner_name"], today)

    md_content = render_markdown(data, cert_id, today_cn)
    html_content = render_html(data, cert_id, today_cn)

    if args.dry_run:
        print("校验通过，可生成证书。")
        print(f"证书编号: {cert_id}")
        return 0

    output_dir.mkdir(parents=True, exist_ok=True)
    date_compact = today.replace("-", "")
    md_path = output_dir / f"certificate-{date_compact}.md"
    html_path = output_dir / f"certificate-{date_compact}.html"

    md_path.write_text(md_content, encoding="utf-8")
    html_path.write_text(html_content, encoding="utf-8")

    data["certificate_issued"] = True
    data["certificate_id"] = cert_id
    data["completed_at"] = today
    with progress_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"证书已生成:")
    print(f"  Markdown: {md_path}")
    print(f"  HTML:     {html_path}")
    print(f"  证书编号: {cert_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
