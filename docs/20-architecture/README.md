---
Type: DomainNavigator
Layer: L1
Domain: docs/architecture
Status: ACTIVE
Updated: 2026-03-31
Authority: docs/AGENTS.md
Keywords: [architecture, design, blueprint, system, structure]
Summary: Active architecture navigator for system views, blueprints, protocols, and RFCs.
---

# 🏗️ docs/20-architecture/ — Architecture Documentation

## 🗺️ 位置与职责

> `docs/20-architecture/` 存放当前有效的架构状态、蓝图、协议与 RFC 视图。
> 如果 plain-English 参考页、历史审计或旧提案与本目录冲突，以本目录和
> `../../ARCHITECTURE.md` 为准。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `README.md` | 架构总入口 | 首次进入 architecture 目录 |
| `20-system-architecture.md` | 历史总览 | 需要理解旧版微内核分形表达时 |
| `38-technical-blueprint.md` | 技术蓝图 | 需要实现蓝图、组件清单与集成约束时 |
| `39-phase10-architecture-spec.md` | Phase 10 规格 | 需要查看阶段性架构规格时 |
| `40-vnext-layer-model.md` | vNext 分层模型 | 查看 current-state layer / owner-domain map |
| `41-hive-continuum-contract-map.md` | HIVE-CONTINUUM contract map | 查看 truth objects、blast radius、approval journey |
| `42-semantic-physical-mapping-matrix.md` | 受控映射矩阵 | 查看 concern 级 owner / truth / surface / verification |
| `22-intent-metabolism-system.md` | 意图代谢系统 | 查看核心子系统 |
| `23-cognitive-injection-pipeline.md` | 认知注入管道 | 查看流程设计 |
| `24-autonomous-phagocytosis-loop.md` | 自主吞噬闭环 | 查看演化闭环设计 |
| `25-functional-architecture.md` | 功能架构 | 功能边界与组织 |
| `26-universal-synapse-analysis.md` | Universal Synapse 分析 | 查看跨域连接分析 |
| `27-microkernel-decoupling-design.md` | 微内核解耦 | 查看模块边界与解耦策略 |
| `28-rule-matrix-architecture.md` | 规则矩阵架构 | 查看规则层组织 |
| `29-universal-synapse-architecture.md` | Universal Synapse 架构 | 查看通用 Synapse 设计 |
| `30-bos-uri-contract-protocol.md` | BOS-URI 协议 | 实现协议对接 |
| `32-rule-layer-restructuring.md` | 规则层重构 | 查看规则层整理 |
| `33-role-worker-decoupling.md` | 角色 Worker 解耦 | 查看角色/执行体拆分 |
| `facade-pattern.md` | Facade 模式 | 了解层间隔离的 Facade 设计模式 |
| `gateway-pattern.md` | Gateway 模式 | 了解组件访问的 Gateway 设计模式 |
| `protocols/` | 协议规范 | 实现协议对接 |
| `rfcs/` | RFC 提案文档 | 审查架构决策 |

## ✍️ 操作规范

- 当前有效的架构状态放在本目录，过程材料移到 `docs/90-internal/`
- 协议、RFC、蓝图分开存放，不混写到同一篇文档
- 需要对外引用时优先链接本目录的 `README.md`
- current-state packet 以 `40-vnext-layer-model.md` 与 `41-hive-continuum-contract-map.md` 为主
- concern 级语义到物理落点，统一收敛到 `42-semantic-physical-mapping-matrix.md`

## 🔗 依赖关系

- 上级导航：`docs/README.md`
- 顶层总览：`../../ARCHITECTURE.md`
- Plain-English 参考：`../50-reference/53-architecture-simplified.md`
- 内部归档：`docs/90-internal/`

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/README.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/40-vnext-layer-model.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/41-hive-continuum-contract-map.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/42-semantic-physical-mapping-matrix.md
```

## 📚 文档位置

- [40-vnext-layer-model.md](40-vnext-layer-model.md) — current-state 分层、owner domains 与 surface-vs-truth 边界
- [41-hive-continuum-contract-map.md](41-hive-continuum-contract-map.md) — current control-plane / continuity / federation contract map
- [42-semantic-physical-mapping-matrix.md](42-semantic-physical-mapping-matrix.md) — concern 级受控映射 registry
- [38-technical-blueprint.md](38-technical-blueprint.md) — 技术蓝图导航
- [39-phase10-architecture-spec.md](39-phase10-architecture-spec.md) — Phase 10 规格
- [rfcs/README.md](rfcs/README.md) — RFC 导航
- [facade-pattern.md](facade-pattern.md) — Facade 架构模式详解
- [gateway-pattern.md](gateway-pattern.md) — Gateway 架构模式详解

## 🔄 如何更新本文件

- 新增活跃架构文档时更新路由表
- 过期过程材料移入 `docs/90-internal/archive/`
- 每次修改后更新 `Updated:` 字段
