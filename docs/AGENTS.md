---
Type: DomainNavigator
Layer: L0
Domain: docs
Status: ACTIVE
Updated: 2026-04-28
Authority: 3
Compiled-From: []
Keywords: [docs, documentation, navigation, guide]
---

# 📚 docs/ — Documentation Domain Navigator

## ⚡ 快查

- 产品概览 → `00-overview/`
- 架构设计 → `20-architecture/`
- 用户指南 → `30-user-guides/`
- API 文档 → `60-api/`
- 内部文档 → `90-internal/`

## 🗺️ 位置与职责

> `docs/` 是 SharedBrain B-OS 的完整文档库，按主题分层组织，使用 kebab-case 命名规范。
> **版本**: v8.0.0-OMEGA | **命名规范**: kebab-case | **最后整理**: 2026-03-25

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `00-overview/` | 产品概览、入门、术语 | 新用户首次访问 |
| `01-users/` | 用户入门、教程、常见问题 | 用户学习与上手 |
| `02-developers/` | 开发者指南、API 与贡献说明 | 开发与扩展 |
| `03-operations/` | 运维架构、监控和操作流程 | 内部运维 |
| `04-deploy/` | 部署指南、环境配置 | 生产部署 |
| `04-releases/` | 发布说明、变更记录 | 了解版本变化 |
| `05-agents/` | Agent 框架与操作文档 | Agent 开发与协作 |
| `10-strategy/` | 策略、规划、路线图 | 了解发展方向 |
| `20-architecture/` | 架构设计、RFC、蓝图 | 理解系统设计 |
| `25-implementation/` | 实施、开发、里程碑 | 开发参考 |
| `30-user-guides/` | 用户手册、指南 | 日常使用 |
| `40-operations/` | 运维、部署、故障排查 | 生产运维 |
| `50-reference/` | 参考文档、标准 | 查阅规范 |
| `60-api/` | API 参考、OpenAPI | 接口对接 |
| `70-community/` | 社区资源、参与指南 | 社区协作 |
| `90-internal/` | 内部文档、审计、报告 | 内部参考 |
| `99-internal/` | 内部归档、报告和完成计划 | 历史上下文 |
| `adr/` | 架构决策记录 | 查找 ADR |
| `archive/` | 历史归档、迁移快照 | 追溯历史上下文 |
| `beta/` | Beta 阶段材料 | Beta 参考 |
| `CODEMAPS/` | 代码地图与导航 | 快速定位实现 |
| `docs/knowledge/` | 知识资产与长期参考 | 查找知识沉淀 |
| `plans/` | 计划、路线图 | 未来规划 |
| `reports/` | 报告集合 | 查找报告 |
| `research/` | 研究、分析、评估 | 深入了解市场和技术 |
| `superpowers/` | Superpowers 工作流资料 | Agent 工作流参考 |

## 📝 命名规范

- 文件命名使用 **kebab-case** (短横线连接的小写字母)
- 例如: `user-manual.md`, `api-reference.md`, `quick-start.md`
- 避免使用: 大写字母、下划线、空格

## ✍️ 操作规范

- 修改文档前先读目标子目录的 `AGENTS.md`（如果存在）。
- 文档移动或重命名时同步更新所有相对链接与路由表。
- 历史报告、审计快照和完成记录优先放入 `99-internal/` 或对应归档目录，避免堆在根目录。
- 面向用户的文档保持当前态；历史材料必须明确标注 snapshot/reference 边界。

## 🔗 依赖关系

- 各子目录通过 `AGENTS.md` 自描述
- 跨目录引用使用相对路径
- 文档更新时需同步更新对应 `AGENTS.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/AGENTS.md
python3 -m pytest tests/unit/test_project_structure_governance.py -q --override-ini="addopts="
```

## 📚 文档位置

- 总入口：`docs/README.md`
- 架构文档：`docs/20-architecture/`
- 开发者文档：`docs/02-developers/`
- 内部报告与归档：`docs/90-internal/`、`docs/99-internal/`

## 🔄 如何更新本文件

新增文档目录时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate docs/AGENTS.md`
