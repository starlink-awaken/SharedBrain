---
Type: Index
Status: ACTIVE
Layer: L4
Summary: Operations section index — bootstrap, deployment prerequisites, deployment guide, health checks, and troubleshooting for SharedBrain B-OS
Updated: '2026-03-07'
Authority: docs/AGENTS.md
---

# 运维层文档 (Operations)

本层包含系统部署、运行维护和故障排查的全套运维文档。

**目标受众**: 运维工程师、SRE、系统管理员

## 本节文档

| 文件 | 描述 |
|------|------|
| [41-bootstrap-usage.md](41-bootstrap-usage.md) | Bootstrap 使用指南——系统初始化与自举流程 |
| [40-prerequisites.md](40-prerequisites.md) | 部署前置条件——环境要求、依赖安装、系统检查 |
| [45-detailed-deployment.md](45-detailed-deployment.md) | 详细部署流程——分步骤部署说明与配置 |
| [46-health-check-guide.md](46-health-check-guide.md) | 健康检查指南——服务健康验证、状态监控 |
| [50-deployment-guide.md](50-deployment-guide.md) | 部署指南——完整部署流程（推荐入口） |
| [60-troubleshooting-guide.md](60-troubleshooting-guide.md) | 故障排查指南——常见问题、诊断流程、应急响应 |
| [build-tools/makefile](build-tools/makefile) | Makefile——构建自动化工具配置 |

## 推荐使用顺序

**首次部署**:
1. [40-prerequisites.md](40-prerequisites.md) — 确认环境满足要求
2. [50-deployment-guide.md](50-deployment-guide.md) — 执行标准部署
3. [46-health-check-guide.md](46-health-check-guide.md) — 验证部署成功

**深度部署 / 定制**:
1. [45-detailed-deployment.md](45-detailed-deployment.md) — 分步骤详细配置

**系统自举**:
1. [41-bootstrap-usage.md](41-bootstrap-usage.md)

**故障排查**:
1. [60-troubleshooting-guide.md](60-troubleshooting-guide.md)

## 运维原则

1. **自动化优先**: 能自动化的绝不手动
2. **可观测性**: 系统状态可见、可追踪
3. **故障预防**: 主动监控，提前发现问题
4. **快速恢复**: 故障发生时快速定位和恢复
5. **持续改进**: 从故障中学习，优化系统

## 相关文档

- [架构文档](../20-architecture/) — 了解系统架构
- [用户指南](../30-user-guides/) — 操作手册
- [API 参考](../60-api/) — BOS capabilities 和 NKS API

---

**维护者**: 运维团队、SRE | **更新频率**: 持续更新
