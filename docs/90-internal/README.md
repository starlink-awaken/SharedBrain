---
Type: DomainNavigator
Layer: L1
Domain: docs/internal
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [internal, governance, archive, adr, debt, reports, plans]
Summary: Internal governance navigator for ADRs, debt tracking, reports, plans, and archives.
---

# 🔒 docs/90-internal/ — Internal Governance Navigator

## 🗺️ 位置与职责

> `docs/90-internal/` 存放内部治理制品：ADR、技术债登记、内部计划、报告与历史归档。
> 本目录仅供核心团队和明确授权的工作流使用，不应作为外部读者的默认入口。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 内部治理总入口 | 首次进入 internal 文档域 |
| `91-organization-guide.md` | 组织结构与命名规范 | 需要理解本目录组织规则 |
| `governance/README.md` | 治理目录索引 | 进入 ADR / debt / governance 文档 |
| `governance/adr/README.md` | ADR 目录索引 | 查阅架构决策记录 |
| `governance/debt/README.md` | 技术债目录索引 | 查阅或登记技术债 |
| `governance/reports/` | 治理报告 | 查阅治理报告 |
| `plans/` | 内部计划文档 | 查阅内部规划 |
| `reports/` | 内部报告 | 查阅历史报告 |
| `archive/` | 历史归档 | 查阅已废弃或迁移的材料 |

## ✍️ 操作规范

- ADR、债务和治理报告属于内部治理域，不应外链到外部用户文档
- 已接受的 ADR 仅能通过新 ADR 废弃，不能直接改写历史结论
- 技术债登记采用保留式更新，不删除历史记录
- 归档材料只读，新增内容优先进入活跃目录而不是 archive

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 目录规范：`docs/90-internal/91-organization-guide.md`
- 治理子目录：`docs/90-internal/governance/`
- 归档引用：`docs/90-internal/archive/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/README.md
```

## 📚 文档位置

- [91-organization-guide.md](91-organization-guide.md) — 目录组织规范
- [governance/README.md](governance/README.md) — 治理索引
- [governance/adr/README.md](governance/adr/README.md) — ADR 索引
- [governance/debt/README.md](governance/debt/README.md) — 债务索引

## 🔄 如何更新本文件

- 新增内部治理入口时更新路由表
- 目录结构变化时同步 `docs/README.md`
- 每次修改后更新 `Updated:` 字段
