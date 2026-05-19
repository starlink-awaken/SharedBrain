---
task: Collect and organize AI knowledge articles
slug: 20260325-212641_knowledge-collection
effort: extended
phase: execute
progress: 0/18
mode: interactive
started: 2026-03-25T21:26:41+08:00
updated: 2026-03-25T21:31:00+08:00
Authority: docs/AGENTS.md
---

## Context

用户要求从 resource.md 中的资源链接收集和整理 AI 相关文章，按照标签分类存储到 knowledge 目录，提炼有用信息。

**明确需求：**
- 收集 resource.md 中所有资源链接的内容
- 按标签（zhihu/wechat/github 及子分类）组织
- 提炼和蒸馏核心信息
- 以 Markdown 格式存储

**约束条件：**
- 不考虑企业级实现
- 使用已有的 MCP 工具（web-reader, zread）
- 保持与现有 knowledge 目录结构一致

**风险和假设：**
- 部分链接可能失效或无法访问
- 内容格式不统一需要标准化
- 大量资源需要高效批量处理

## Criteria

### 数据获取层
- [ ] ISC-1: 所有知乎文章内容通过 web-reader 成功提取
- [ ] ISC-2: 所有微信文章内容通过 web-reader 成功提取
- [ ] ISC-3: 所有 GitHub 仓库 README 通过 zread 成功提取
- [ ] ISC-4: 失败的链接记录到错误日志供后续处理

### 内容处理层
- [ ] ISC-5: 每篇文章提炼核心观点和技术要点
- [ ] ISC-6: 每篇文章包含标题、来源、标签、日期元数据
- [ ] ISC-7: 技术类文章提取架构图、代码示例、配置信息
- [ ] ISC-8: Markdown 格式统一使用标准 frontmatter 结构

### 分类存储层
- [ ] ISC-9: 知乎文章按 harness/memory/context/agent/skills 等分类存储
- [ ] ISC-10: 微信文章按 token/deep/agent/model/skills/harness 等分类存储
- [ ] ISC-11: GitHub 仓库按 agent/skills/research 分类存储
- [ ] ISC-12: 每个分类目录包含索引文件列出所有已处理资源

### 进度追踪层
- [ ] ISC-13: 维护 processed_links.txt 记录已处理链接
- [ ] ISC-14: 维护 unprocessed.txt 记录待处理链接
- [ ] ISC-15: 生成统计报告包含处理数量、成功率、分类分布

### 质量控制层
- [ ] ISC-16: 每个知识文件包含来源 URL 可追溯
- [ ] ISC-17: 每个知识文件通过中文可读性检查
- [ ] ISC-18: 知识库目录结构与 resource.md 分类一致
