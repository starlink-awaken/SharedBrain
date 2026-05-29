---
Type: DomainNavigator
Layer: L1
Domain: docs/architecture
Status: ACTIVE
Updated: 2026-05-28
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
| `43-ecosystem-control-plane-model.md` | 生态控制面 companion | 查看 SharedBrain 与 sibling projects 的产品层角色边界 |
| `49-workspace-product-line-blueprint.md` | workspace product-line companion | 查看 DigitalBrainOS / SharedBrain / capability substrate hierarchy truth |
| `50-family-aware-runtime-console-blueprint.md` | family-aware runtime console companion | 查看 family handoff、one-way-in handoff 与 runtime-stage first hop |
| `51-operator-home-blueprint.md` | operator-home companion | 查看 result-home object、completion point 与 continue/recall/review loop |
| `52-flagship-research-result-home-journey.md` | flagship journey companion | 查看 activation boundary、journey host 与 primary/supporting surfaces |
| `53-workspace-portfolio-registry.md` | workspace portfolio registry companion | 查看 family-level project cards、maturity ladder 与 capability references |
| `55-flagship-research-journey-contract.md` | flagship journey contract companion | 查看 machine-readable journey contract、result-home fields 与 validation boundary |
| `54-sharedbrain-architecture-journey-scenario-analysis.md` | mixed analysis companion | 查看 current-state / target-state / journey / scenario synthesis |
| `44-ecosystem-capability-map.md` | capability map companion | 查看 ecosystem capability entry、分类与接入形态 SSOT |
| `47-ecosystem-integration-model.md` | integration model companion | 查看 capability 接入方式、trust boundary 与 read/write path SSOT |
| `48-discovery-surface-model.md` | discovery surface companion | 查看 discover capability 阶段的 projection、首跳命令与 help/doc 收敛入口 |
| `45-control-plane-verbs-taxonomy.md` | verbs taxonomy companion | 查看 operator verbs 统一语义与 surface/gate 边界 |
| `46-operator-journey-model.md` | operator journey companion | 查看 control-plane mainline 阶段顺序与交接关系 |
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
- 产品层 ecosystem role map 与 flagship surface 约束收敛到 `43-ecosystem-control-plane-model.md`
- umbrella / workspace / substrate hierarchy truth 收敛到 `49-workspace-product-line-blueprint.md`
- family-aware runtime-stage handoff 收敛到 `50-family-aware-runtime-console-blueprint.md`
- operator-home truth 与 result-home object model 收敛到 `51-operator-home-blueprint.md`
- flagship family journey 与 activation boundary 收敛到 `52-flagship-research-result-home-journey.md`
- workspace portfolio project-card truth 收敛到 `53-workspace-portfolio-registry.md`
- flagship journey machine-readable contract 收敛到 `55-flagship-research-journey-contract.md`
- mixed-audience architecture / journey / scenario analysis 收敛到 `54-sharedbrain-architecture-journey-scenario-analysis.md`
- ecosystem capability entry 与 integration shape 收敛到 `44-ecosystem-capability-map.md`
- ecosystem integration truth 与 trust/read-write posture 收敛到 `47-ecosystem-integration-model.md`
- ecosystem discovery projection 与 first-hop surface 收敛到 `48-discovery-surface-model.md`
- operator verbs semantics 与 surface/gate posture 收敛到 `45-control-plane-verbs-taxonomy.md`
- control-plane mainline stage sequence 收敛到 `46-operator-journey-model.md`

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
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/43-ecosystem-control-plane-model.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/49-workspace-product-line-blueprint.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/50-family-aware-runtime-console-blueprint.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/51-operator-home-blueprint.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/52-flagship-research-result-home-journey.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/53-workspace-portfolio-registry.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/54-sharedbrain-architecture-journey-scenario-analysis.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/44-ecosystem-capability-map.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/47-ecosystem-integration-model.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/48-discovery-surface-model.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/45-control-plane-verbs-taxonomy.md
python3 organs/D-Logos/organs/context_compiler.py --validate docs/20-architecture/46-operator-journey-model.md
```

## 📚 文档位置

- [40-vnext-layer-model.md](40-vnext-layer-model.md) — current-state 分层、owner domains 与 surface-vs-truth 边界
- [41-hive-continuum-contract-map.md](41-hive-continuum-contract-map.md) — current control-plane / continuity / federation contract map
- [42-semantic-physical-mapping-matrix.md](42-semantic-physical-mapping-matrix.md) — concern 级受控映射 registry
- [43-ecosystem-control-plane-model.md](43-ecosystem-control-plane-model.md) — product/ecosystem control-plane companion
- [49-workspace-product-line-blueprint.md](49-workspace-product-line-blueprint.md) — DigitalBrainOS / SharedBrain / substrate hierarchy companion
- [50-family-aware-runtime-console-blueprint.md](50-family-aware-runtime-console-blueprint.md) — one-way-in handoff / family-aware journey / result-home companion
- [51-operator-home-blueprint.md](51-operator-home-blueprint.md) — operator home / result object / continue-recall-review companion
- [52-flagship-research-result-home-journey.md](52-flagship-research-result-home-journey.md) — flagship research/result-home journey companion
- [53-workspace-portfolio-registry.md](53-workspace-portfolio-registry.md) — workspace portfolio project-card registry companion
- [55-flagship-research-journey-contract.md](55-flagship-research-journey-contract.md) — flagship machine-readable journey contract companion
- [54-sharedbrain-architecture-journey-scenario-analysis.md](54-sharedbrain-architecture-journey-scenario-analysis.md) — mixed analysis companion
- [44-ecosystem-capability-map.md](44-ecosystem-capability-map.md) — ecosystem capability entry companion
- [47-ecosystem-integration-model.md](47-ecosystem-integration-model.md) — ecosystem integration truth companion
- [48-discovery-surface-model.md](48-discovery-surface-model.md) — discovery-stage projection companion
- [45-control-plane-verbs-taxonomy.md](45-control-plane-verbs-taxonomy.md) — control-plane verbs taxonomy companion
- [46-operator-journey-model.md](46-operator-journey-model.md) — control-plane operator journey companion
- [38-technical-blueprint.md](38-technical-blueprint.md) — 技术蓝图导航
- [39-phase10-architecture-spec.md](39-phase10-architecture-spec.md) — Phase 10 规格
- [rfcs/README.md](rfcs/README.md) — RFC 导航
- [facade-pattern.md](facade-pattern.md) — Facade 架构模式详解
- [gateway-pattern.md](gateway-pattern.md) — Gateway 架构模式详解

## 🔄 如何更新本文件

- 新增活跃架构文档时更新路由表
- 过期过程材料移入 `docs/90-internal/archive/`
- 每次修改后更新 `Updated:` 字段
