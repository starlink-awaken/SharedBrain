---
Type: DomainNavigator
Layer: L2
Domain: docs/internal/organization
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/90-internal/AGENTS.md
Keywords: [organization, naming, governance, reports, archive, standards]
Summary: Organization guide navigator for the internal governance documentation surface.
---

# 📚 91-organization-guide — Internal Organization Guide

## 🗺️ 位置与职责

> `docs/90-internal/91-organization-guide.md` 定义 `docs/90-internal/` 的目录组织、命名约定与文档边界。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 内部治理总入口 | 首次进入 internal 文档域 |
| `governance/README.md` | 治理目录索引 | 进入 ADR / debt / RFC / report 文档 |
| `governance/adr/README.md` | ADR 目录索引 | 记录或查阅架构决策 |
| `governance/debt/README.md` | 债务目录索引 | 记录或查阅技术债 |
| `reports/` | 内部报告 | 查阅内部报告与复盘 |
| `plans/` | 内部计划 | 查阅内部规划 |
| `archive/` | 历史归档 | 查阅已完成或废弃材料 |

## ✍️ 操作规范

- 内部文档按“治理 → 计划 → 报告 → 归档”的顺序组织
- 已接受的 ADR 不直接改写，只能通过后续 ADR 覆盖
- 技术债以保留历史记录为原则，不删除已有条目
- 归档区只放历史快照，不放仍在变动的活跃文档

## 🔗 依赖关系

- 上级导航：`docs/90-internal/README.md`
- 治理索引：`docs/90-internal/governance/README.md`
- 组织相关归档：`docs/90-internal/archive/`
- 组织内部报告：`docs/90-internal/reports/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/91-organization-guide.md
```

## 📚 文档位置

- [README.md](README.md) — 内部治理总入口
- [governance/README.md](governance/README.md) — 治理索引
- [governance/adr/README.md](governance/adr/README.md) — ADR 索引
- [governance/debt/README.md](governance/debt/README.md) — 债务索引

## 🔄 如何更新本文件

- 新增内部组织规则时更新路由表
- 目录结构调整时同步 `docs/90-internal/README.md`
- 每次修改后更新 `Updated:` 字段
