---
Type: Index
Status: ACTIVE
Layer: L4
Summary: User guides section index — operational manuals for Masters, Architects, and Operators working with SharedBrain B-OS
Updated: '2026-03-26'
Authority: docs/AGENTS.md
---

# 用户指南 (User Guides)

本层包含面向最终用户的操作手册，涵盖 Holo-Swarm 蜂群操控、系统操作员日常任务和 CLI 工具使用。

**目标受众**: Masters、Architects、Avatars、Operators

## 本节文档

| 文件 | 描述 |
|------|------|
| [31-holo-swarm-manual.md](31-holo-swarm-manual.md) | Holo-Swarm 蜂群手册——多 Agent 编排、蜂群拓扑和协同任务执行指南 |
| [32-operator-manual.md](32-operator-manual.md) | 操作员手册——日常运维操作、系统管理和维护任务 |
| [34-meta-swarm-guide.md](34-meta-swarm-guide.md) | Meta-Swarm 协议指南——通过 MCP 编排外部 CLI 代理 (Claude Code) |
| [33-cli-guide.md](33-cli-guide.md) | CLI 命令参考——`bos` 命令行工具完整使用指南 |
| [36-governance-cockpit-demo.md](36-governance-cockpit-demo.md) | Governance Cockpit Demo 指南——生成 snapshot、HTML mock 与 demo bundle 的操作手册 |
| [37-governance-cockpit-demo-showcase.html](37-governance-cockpit-demo-showcase.html) | Governance Cockpit Demo 静态样板页——仓库内置的 showcase 页面，可直接打开查看 cockpit demo 效果 |

## Governance Cockpit 正式入口

如果你想把 Governance Cockpit 当成一条正式 demo 链来跑，而不是临时拼命令，优先用这三个入口：

1. 指南入口：
   [36-governance-cockpit-demo.md](36-governance-cockpit-demo.md)
2. 统一 demo runner：
   `python demos/tools/run_all_demos.py --only governance-cockpit`
3. 静态展示入口：
   [37-governance-cockpit-demo-showcase.html](37-governance-cockpit-demo-showcase.html)

## 使用说明

### Masters / Architects
1. 阅读 [Holo-Swarm 手册](31-holo-swarm-manual.md) 了解蜂群编排
2. 参考 [操作员手册](32-operator-manual.md) 执行系统管理任务
3. 使用 [CLI 指南](33-cli-guide.md) 操作 `bos` 命令行工具

### Operators / SRE
1. 从 [操作员手册](32-operator-manual.md) 开始
2. 结合 [运维层文档](../40-operations/) 处理部署和故障排查

## 相关文档

- [运维层](../40-operations/) — 部署、健康检查、故障排查
- [API 参考](../60-api/) — BOS capabilities catalog 和 NKS API

---

**维护者**: 产品团队 | **更新频率**: 功能发布时
