---
Type: DomainNavigator
Layer: L1
Domain: docs/research
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [research, analysis, report, evaluation, audit]
Summary: Research and analysis navigator for market context, evaluations, and technical audits.
---

# 🔬 docs/15-research/ — Research & Analysis

## 🗺️ 位置与职责

> `docs/15-research/` 存放产品、市场与技术研究材料，用于支持策略判断与架构决策。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 研究层总入口 | 首次进入 research 目录 |
| `competitive-analysis.md` | 竞争分析 | 了解市场定位 |
| `ecosystem-analysis-report.md` | 生态系统分析 | 理解生态布局 |
| `product-evaluation-report.md` | 产品评估 | 查阅产品评价 |
| `reliability-analysis-report.md` | 可靠性分析 | 了解质量评估 |
| `comprehensive-evaluation-summary.md` | 综合评估摘要 | 快速查看结论 |
| `analysis/` | 技术分析与审计 | 查阅详细分析报告 |
| `analysis/2026-comprehensive-analysis/` | 2026 综合分析集 | 查阅年度综合分析与风险评估 |

## ✍️ 操作规范

- 研究文档应明确事实来源与分析边界
- 过时分析可保留，但不要混淆为当前实现承诺
- 需要对外引用时优先链接到 stable summary 或当前权威文档

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 策略入口：`docs/10-strategy/README.md`
- 架构入口：`docs/20-architecture/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/15-research/README.md
```

## 📚 文档位置

- [competitive-analysis.md](competitive-analysis.md) — 竞争分析
- [ecosystem-analysis-report.md](ecosystem-analysis-report.md) — 生态系统分析
- [product-evaluation-report.md](product-evaluation-report.md) — 产品评估
- [reliability-analysis-report.md](reliability-analysis-report.md) — 可靠性分析
- [analysis/](analysis/) — 技术分析报告
- [analysis/2026-comprehensive-analysis/](analysis/2026-comprehensive-analysis/) — 2026 综合分析集

## 🔄 如何更新本文件

- 新增分析报告时更新路由表
- 保持对外引用的结论与当前主线一致
- 每次修改后更新 `Updated:` 字段
