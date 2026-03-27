---
Type: DomainNavigator
Layer: L2
Domain: docs/internal/governance
Status: ACTIVE
Updated: 2026-03-27
Authority: docs/90-internal/AGENTS.md
Keywords: [governance, adr, debt, reports, rfc, internal]
Summary: Governance directory navigator for ADRs, debt tracking, RFCs, and internal reports.
---

# 🏛️ docs/90-internal/governance/ — Governance Navigator

## 🗺️ 位置与职责

> `docs/90-internal/governance/` 存放内部治理材料：ADR、RFC、技术债、治理报告与相关组织规范。
> 该目录只对核心团队和明确授权的流程开放。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 治理总入口 | 首次进入 governance 目录 |
| `adr/README.md` | ADR 目录索引 | 查阅架构决策记录 |
| `debt/README.md` | 债务目录索引 | 查阅技术债登记 |
| `tech-debt/` | 额外技术债材料 | 查阅专项技术债说明 |
| `reports/` | 治理报告 | 查阅治理/审查报告 |
| `rfc/` | RFC 文档 | 查阅治理提案与流程规范 |

## ✍️ 操作规范

- ADR 只追加不改写，历史决策通过新 ADR 废弃旧 ADR
- 债务登记以保留历史记录为原则，不删除已记录项
- 治理报告优先保留原始结论和时间线，避免二次改写历史
- RFC 用于承载需要审议的治理提案，不与 ADR 混写

## 🔗 依赖关系

- 上级导航：`docs/90-internal/README.md`
- ADR 索引：`docs/90-internal/governance/adr/README.md`
- 债务索引：`docs/90-internal/governance/debt/README.md`
- 治理报告：`docs/90-internal/governance/reports/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/governance/README.md
```

## 📚 文档位置

- [adr/README.md](adr/README.md) — ADR 索引
- [debt/README.md](debt/README.md) — 债务索引
- [tech-debt/architecture-debt.md](tech-debt/architecture-debt.md) — 技术债补充说明
- [rfc/](rfc/) — RFC 文档
- [reports/](reports/) — 治理报告
- [adr/ADR-021-hive-continuum-extension.md](adr/ADR-021-hive-continuum-extension.md) — HIVE-CONTINUUM 第二阶段扩展 ADR
- [reports/2026-03-27-vnext-architecture-program.md](reports/2026-03-27-vnext-architecture-program.md) — HIVE-CONTINUUM program / checklist / roadmap

## 🔄 如何更新本文件

- 新增治理材料类型时更新路由表
- 目录职责变化时同步上级 `docs/90-internal/README.md`
- 每次修改后更新 `Updated:` 字段
