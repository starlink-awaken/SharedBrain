---
Type: DomainNavigator
Layer: L1
Domain: docs/strategy
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [strategy, roadmap, planning, requirements, committee]
Summary: Strategy and planning navigator for active roadmaps, PRDs, operations strategy, and committee resolutions.
---

# 🎯 docs/10-strategy/ — Strategy & Planning

## 🗺️ 位置与职责

> `docs/10-strategy/` 承载面向决策层的策略、需求、路线图、运营策略与委员会决议。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 策略层总入口 | 首次进入 strategy 目录 |
| `10-evolution-roadmap-2026.md` | 2026 演进路线图 | 了解年度规划 |
| `11-product-requirements.md` | 产品需求 | 详细需求分析 |
| `12-product-roadmap.md` | 产品路线图 | 功能发布计划 |
| `13-operations-strategy.md` | 运营策略 | 运维规划 |
| `14-committee-resolution.md` | 委员会决议 | 重要决策记录 |
| `milestone-phase-mapping-analysis.md` | 里程碑映射分析 | 阶段关系梳理 |
| `2026-03-10-architecture-convergence.md` | 架构收敛计划 | 架构策略参考 |
| `2026-03-10-codex-agent-setup.md` | Codex Agent 配置 | 代理部署参考 |
| `2026-03-10-technical-debt-remediation.md` | 技术债清理计划 | 技术债治理参考 |

## ✍️ 操作规范

- 活跃策略文档保持为当前版本，不混入历史归档说明
- 过程性策略文档使用日期前缀，过期后移入 internal archive
- PRD、路线图与委员会决议之间保持术语一致

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 架构依据：`docs/20-architecture/README.md`
- 历史归档：`docs/90-internal/archive/strategy/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/10-strategy/README.md
```

## 📚 文档位置

- [11-product-requirements.md](11-product-requirements.md) — 产品需求
- [12-product-roadmap.md](12-product-roadmap.md) — 产品路线图
- [13-operations-strategy.md](13-operations-strategy.md) — 运营策略
- [14-committee-resolution.md](14-committee-resolution.md) — 委员会决议

## 🔄 如何更新本文件

- 新增策略或规划文档时更新路由表
- 历史策略材料移入归档后同步本页
- 每次修改后更新 `Updated:` 字段
