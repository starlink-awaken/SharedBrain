---
Type: DomainNavigator
Layer: L1
Domain: docs/architecture
Status: ACTIVE
Updated: 2026-03-27
Authority: docs/AGENTS.md
Keywords: [architecture, design, blueprint, system, structure]
Summary: Active architecture navigator for system views, blueprints, protocols, and RFCs.
---

# 🏗️ docs/20-architecture/ — Architecture Documentation

## 🗺️ 位置与职责

> `docs/20-architecture/` 存放当前有效的架构状态、蓝图、协议与 RFC 视图。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 架构总入口 | 首次进入 architecture 目录 |
| `20-system-architecture.md` | 系统架构总览 | 了解整体架构 |
| `21-b-os-architecture.md` | B-OS 核心架构 | 理解 B-OS 设计 |
| `22-intent-metabolism-system.md` | 意图代谢系统 | 查看核心子系统 |
| `23-cognitive-injection-pipeline.md` | 认知注入管道 | 查看流程设计 |
| `25-functional-architecture.md` | 功能架构 | 功能边界与组织 |
| `29-universal-synapse-architecture.md` | Universal Synapse | 通用 Synapse 设计 |
| `32-rule-layer-restructuring.md` | 规则层重构 | 规则层整理 |
| `33-role-worker-decoupling.md` | 角色 Worker 解耦 | 角色/执行体拆分 |
| `35-file-management-architecture.md` | 文件管理架构 | 路径与存储治理 |
| `36-possession-swarm-flow.mmd` | 附身蜂群流程图 | 查看交互流程 |
| `blueprint/` | 架构蓝图 | 查阅详细架构规划 |
| `protocols/` | 协议规范 | 实现协议对接 |
| `40-vnext-layer-model.md` | vNext 分层模型 | 查看 Coordination / Sovereign Lifeform 正式表达 |
| `41-hive-continuum-contract-map.md` | HIVE-CONTINUUM contract map | 查看 wave-2 seams 与 contract ownership |
| `rfcs/` | RFC 提案文档 | 审查架构决策 |

## ✍️ 操作规范

- 当前有效的架构状态放在本目录，过程材料移到 `docs/90-internal/`
- 协议、RFC、蓝图分开存放，不混写到同一篇文档
- 需要对外引用时优先链接本目录的 `README.md`

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 决策补充：`docs/40-architecture/README.md`
- 发布参考：`docs/50-reference/README.md`
- 内部归档：`docs/90-internal/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/README.md
```

## 📚 文档位置

- [blueprint/README.md](blueprint/README.md) — 架构蓝图导航
- [protocols/README.md](protocols/README.md) — 协议导航
- [rfcs/README.md](rfcs/README.md) — RFC 导航
- [21-b-os-architecture.md](21-b-os-architecture.md) — B-OS 核心架构
- [40-vnext-layer-model.md](40-vnext-layer-model.md) — vNext 正式分层模型
- [41-hive-continuum-contract-map.md](41-hive-continuum-contract-map.md) — HIVE-CONTINUUM contract map

## 🔄 如何更新本文件

- 新增活跃架构文档时更新路由表
- 过期过程材料移入 `docs/90-internal/archive/`
- 每次修改后更新 `Updated:` 字段
