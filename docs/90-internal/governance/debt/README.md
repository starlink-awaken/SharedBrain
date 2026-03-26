---
Type: DomainNavigator
Layer: L3
Domain: docs/internal/governance/debt
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/90-internal/AGENTS.md
Keywords: [debt, technical-debt, governance, internal]
Summary: Technical debt navigator for internal debt registers and follow-up notes.
---

# 📚 docs/90-internal/governance/debt/ — Debt Navigator

## 🗺️ 位置与职责

> `docs/90-internal/governance/debt/` 存放技术债登记、补充技术债说明与修复追踪材料。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 债务总入口 | 首次进入 debt 目录 |
| `01-test-fixes-needed.md` | 主债务登记册 | 查阅 / 登记核心技术债 |
| `tech-debt/` | 补充技术债 | 查阅更细粒度的技术债说明 |

## ✍️ 操作规范

- 债务条目优先追加，不直接删除历史记录
- 已解决条目应标记为 resolved，而不是静默移除
- 追加新债务前先确认是否已有同类条目

## 🔗 依赖关系

- 上级导航：`docs/90-internal/governance/README.md`
- ADR 目录：`docs/90-internal/governance/adr/README.md`
- 技术债补充：`docs/90-internal/governance/tech-debt/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/governance/debt/README.md
```

## 📚 文档位置

- [01-test-fixes-needed.md](01-test-fixes-needed.md) — 核心测试修复债务
- [tech-debt/architecture-debt.md](../tech-debt/architecture-debt.md) — 架构债补充说明

## 🔄 如何更新本文件

- 新增债务分类时更新路由表
- 债务状态变化时同步正文与索引
- 每次修改后更新 `Updated:` 字段
