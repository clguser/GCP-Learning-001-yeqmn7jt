# GCP 交互式学习

基于 Cursor Agent Skill 的《药物临床试验质量管理规范（2026年修订）》交互式培训课程。

**快速开始**：在 Cursor Agent 中输入 `/gcp-interactive-learning` 或「我想学习新版 GCP」。

详细说明见 [.cursor/skills/gcp-interactive-learning/README.md](.cursor/skills/gcp-interactive-learning/README.md)。

## 仓库内容

| 路径 | 说明 |
|------|------|
| `GCP.doc` | 2026 年修订版官方原文 |
| `materials/gcp-2026-text.md` | 全文 Markdown（54 条） |
| `.cursor/skills/gcp-interactive-learning/` | Cursor Skill 完整实现 |

## 初始化资料

```bash
python3 .cursor/skills/gcp-interactive-learning/scripts/convert_gcp_doc.py
python3 .cursor/skills/gcp-interactive-learning/scripts/split_chapters.py
python3 .cursor/skills/gcp-interactive-learning/scripts/validate_coverage.py
```

## 许可证

MIT
