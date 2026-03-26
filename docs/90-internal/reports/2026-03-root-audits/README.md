---
Type: DomainNavigator
Layer: L3
Domain: docs/internal/reports/2026-03-root-audits
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/90-internal/reports/README.md
Keywords: [reports, audits, root, truth-freeze, health]
Summary: Root audit report navigator for March 2026 audit materials.
---

# 🔎 docs/90-internal/reports/2026-03-root-audits/ — Root Audit Reports

## 🗺️ 位置与职责

> 该目录存放根审计、健康检查、真值冻结与代码质量审阅材料。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 审计总入口 | 首次进入该报告目录 |
| `architectural-audit-report-2026.md` | 架构审计报告 | 查看架构审计 |
| `architectural-audit-2026-03-13.md` | 架构审计补充 | 查看审计细节 |
| `health-audit-summary.md` | 健康审计摘要 | 查看健康检查 |
| `health-status-metrics-audit-2026-03-14.md` | 健康状态指标审计 | 查看指标审计 |
| `truth-freeze-audit-2026-03-14.md` | 真值冻结审计 | 查看真值冻结 |
| `code-quality-analysis.md` | 代码质量分析 | 查看质量分析 |
| `code-quality-improvements.md` | 代码质量改进 | 查看改进措施 |
| `debt-audit-report.md` | 债务审计报告 | 查看债务审计 |
| `phase1-stability-report.md` | Phase 1 稳定性报告 | 查看稳定性结论 |

## ✍️ 操作规范

- 审计类文档以事实和结论为主，不写活跃任务
- 新增审计材料时保持报告与证据文件一一对应

## 🔗 依赖关系

- 上级导航：`docs/90-internal/reports/README.md`
- 内部治理：`docs/90-internal/governance/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/90-internal/reports/2026-03-root-audits/README.md
```

## 📚 文档位置

- [architectural-audit-report-2026.md](architectural-audit-report-2026.md)
- [health-audit-summary.md](health-audit-summary.md)
- [truth-freeze-audit-2026-03-14.md](truth-freeze-audit-2026-03-14.md)

## 🔄 如何更新本文件

- 新增审计文件时更新路由表
- 审计结论变化时同步摘要
- 每次修改后更新 `Updated:` 字段
