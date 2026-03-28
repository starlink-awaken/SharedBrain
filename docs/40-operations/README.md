---
Type: DomainNavigator
Layer: L1
Domain: docs/operations
Status: ACTIVE
Updated: 2026-03-26
Authority: docs/AGENTS.md
Keywords: [operations, deployment, troubleshooting, runbook]
Summary: Operations and deployment navigator for bootstrap, runbooks, deployment, and troubleshooting.
---

# ⚙️ docs/40-operations/ — Operations & Deployment

## 🗺️ 位置与职责

> `docs/40-operations/` 记录部署、运维、健康检查、灾备与故障排查流程。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 运维层总入口 | 首次进入 operations 目录 |
| `40-prerequisites.md` | 前置条件 | 部署前准备 |
| `41-bootstrap-usage.md` | 启动使用 | 系统启动 |
| `42-deployment-guide.md` | 部署指南 | 生产部署 |
| `43-slo-baseline.md` | SLO 基线 | 服务级别目标 |
| `46-health-check-guide.md` | 健康检查 | 系统健康 |
| `46-runbook.md` | 运维手册 | 日常运维 |
| `60-troubleshooting-guide.md` | 故障排查 | 问题解决 |
| `hive-sovereignty-runbook.md` | Hive 主权运行手册 | 主权运行和审计 |
| `disaster-recovery-runbook.md` | 灾难恢复 | 灾备处置 |
| `multi-instance-deployment.md` | 多实例部署 | 集群部署 |
| `monitoring-dashboard.md` | 监控仪表板 | 监控配置 |
| `cleanup-plan.md` | 清理计划 | 运维清理 |
| `database-migration.md` | 数据库迁移 | 数据迁移 |
| `archive/` | 归档文档 | 旧版文档 |
| `build-tools/` | 构建辅助工具 | 构建自动化 |

## ✍️ 操作规范

- 部署、监控、故障排查、恢复流程分开写，避免混合到一篇文档中
- `archive/` 仅放历史材料，当前运行手册保持在活跃目录
- `build-tools/` 不承担用户文档职责，只承载辅助脚本

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 架构入口：`docs/20-architecture/README.md`
- 用户指南：`docs/30-user-guides/README.md`
- API 参考：`docs/60-api/README.md`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/40-operations/README.md
```

## 📚 文档位置

- [41-bootstrap-usage.md](41-bootstrap-usage.md) — 启动使用
- [42-deployment-guide.md](42-deployment-guide.md) — 部署指南
- [43-slo-baseline.md](43-slo-baseline.md) — SLO 基线
- [46-runbook.md](46-runbook.md) — 运维手册
- [60-troubleshooting-guide.md](60-troubleshooting-guide.md) — 故障排查

## 🔄 如何更新本文件

- 新增运维手册或部署说明时更新路由表
- 运行边界变化时同步相关用户指南
- 每次修改后更新 `Updated:` 字段
