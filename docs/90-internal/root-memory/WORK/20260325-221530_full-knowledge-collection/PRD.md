---
task: 全量处理剩余知识收集 - WeChat+Zhihu+GitHub
slug: 20260325-221530_full-knowledge-collection
effort: standard
phase: execute
progress: 0/12
mode: interactive
started: 2026-03-25T22:15:30+08:00
updated: 2026-03-25T22:15:35+08:00
Authority: docs/AGENTS.md
---

## Context

实际文件检查发现知识库完成度超出预期！

**已完成验证**：
- WeChat agent: 9个文件（7篇需求 + 2额外）
- GitHub agent: 7个文件（全部完成）✓
- Zhihu memory: 11个文件（8篇需求 + 3额外）

**待处理内容**（重新评估）：
- Zhihu harness: 0文件，需处理11篇
- Zhihu skills: 0文件，需处理7篇
- WeChat Ontology: 0文件，需处理1篇（之前fetch失败）
- GitHub skills: 4文件，需补充2个仓库

总计约21项需处理（远少于最初估计的43项）。

### Plan
- **阶段1：Zhihu harness** (11篇) - 最高优先级，空白类别
- **阶段2：Zhihu skills** (7篇) - 高优先级，空白类别
- **阶段3：GitHub skills补充** (2个) - 补充缺失仓库
- **阶段4：WeChat Ontology** (1篇) - 最后尝试或记录失败

### Risks
- Zhihu文章数量大，可能触发访问限制
- 某些文章可能已删除或无法访问
- GitHub仓库README结构不统一

## Criteria

### Zhihu Harness类 (11篇)
- [ ] ISC-1: Zhihu harness类文章（11篇）内容提取完成
- [ ] ISC-2: Zhihu harness知识文件创建于docs/docs/knowledge/zhihu/harness/

### Zhihu Skills类 (7篇)
- [ ] ISC-3: Zhihu skills类文章（7篇）内容提取完成
- [ ] ISC-4: Zhihu skills知识文件创建于docs/docs/knowledge/zhihu/skills/

### GitHub Skills补充 (2个)
- [ ] ISC-5: GitHub skills缺失仓库（2个）文档提取完成
- [ ] ISC-6: GitHub skills知识文件补充到docs/docs/knowledge/github/skills/

### WeChat Ontology (1篇)
- [ ] ISC-7: WeChat Ontology文章提取或记录失败原因
- [ ] ISC-8: Ontology知识文件创建或skip记录

### 质量标准
- [ ] ISC-9: 所有新知识文件包含标准frontmatter元数据
- [ ] ISC-10: 所有新知识文件包含核心观点引用块
- [ ] ISC-11: 所有新知识文件包含结构化详细内容
- [ ] ISC-12: 失败项目记录原因但不阻塞整体进度

## Decisions

## Verification


