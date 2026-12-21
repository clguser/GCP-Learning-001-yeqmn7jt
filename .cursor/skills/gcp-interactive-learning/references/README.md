# 参考资料索引

本目录为 Skill 的渐进式知识层，Agent 讲授时按需读取（不要一次性加载全部）。

| 文件 | 内容 | 何时读取 |
|------|------|----------|
| [chapter-index.md](chapter-index.md) | 章节-模块映射、批次建议 | 启动时、切换模块时 |
| [articles-index.md](articles-index.md) | 分章原文索引 | 需要定位条文时 |
| [chapter-01.md](chapter-01.md) ~ [chapter-06.md](chapter-06.md) | 按章拆分的条文原文 | 讲授对应章节时 |
| [design-considerations.md](design-considerations.md) | 54 条设计考量与实践要点 | 逐条讲解每条法规时 |
| [final-exam.md](final-exam.md) | 结业综合测验 5 题 | M6 完成后、发证前 |

**权威原文**：仓库 `materials/gcp-2026-text.md`（由 `GCP.doc` 转换，54 条完整正文）。

**更新资料**：

```bash
python3 .cursor/skills/gcp-interactive-learning/scripts/convert_gcp_doc.py
python3 .cursor/skills/gcp-interactive-learning/scripts/split_chapters.py
python3 .cursor/skills/gcp-interactive-learning/scripts/validate_coverage.py
```
