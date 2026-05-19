---
Type: Report
Status: ACTIVE
Authority: docs/AGENTS.md
---
# 项目级产品与架构拆解分析（2026-05-14）

## 0. 分析目标与边界

本报告用于给出 SharedBrain 的项目级拆解结论，覆盖：

1. 产品拆解（用户、场景、价值链、能力成熟度）
2. 架构拆解（分层、边界、关键链路、约束）
3. 产品-架构对齐关系（承诺、承载、缺口、优先级）

分析口径：**当前态 + 历史演进对比**，并采用**矩阵优先 + 叙述补充**。

---

## 1. 证据基线（SSOT 优先）

| 维度 | 主要证据 |
|---|---|
| 产品入口与定位 | `README.md`, `QUICKSTART.md`, `docs/README.md` |
| 功能与成熟度 | `FEATURES_OVERVIEW.md`（含 capability maturity map） |
| 架构真值 | `ARCHITECTURE.md`, `docs/20-architecture/40-vnext-layer-model.md`, `docs/20-architecture/42-semantic-physical-mapping-matrix.md` |
| 运行与质量状态 | `docs/25-implementation/milestones/tech-debt-tracker.md`（阻断债务=0） |
| 演进方向 | `docs/04-releases/roadmap.md`（方向性，不作为可用性证明） |

关键基线：

- 物理依赖箭头：`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`
- 运行阻断债务：0（`14286 passed ...`）
- 能力成熟度：已形成 core/mature/emerging/experimental 分层。

---

## 2. 产品拆解（Project Product Decomposition）

### 2.1 用户与角色分层

| 层级 | 角色 | 主要目标 | 当前入口 |
|---|---|---|---|
| P0 | 新用户/操作者 | 5 分钟内跑通首条链路 | `QUICKSTART.md`, `docs/01-users/` |
| P1 | 开发者 | 接口集成与域扩展 | `docs/02-developers/`, `docs/02-developers/03-api/` |
| P2 | 运维/SRE | 部署、可观测、故障处理 | `docs/03-operations/` |
| P3 | 治理/架构维护者 | 策略、边界、演进治理 | `ARCHITECTURE.md`, `docs/20-architecture/`, `docs/90-internal/` |

### 2.2 核心产品价值链

| 价值链阶段 | 当前实现主链 | 结论 |
|---|---|---|
| 意图进入 | `bin/bos` + daemon | 已形成稳定 CLI-first 主入口 |
| 任务调度与执行 | routing + execution/swarm/workers | 主链成熟，具备持续可用性 |
| 知识沉淀与检索 | memory/knowledge/harvest | 能力成熟，具备复用价值 |
| 风险与治理闭环 | immunity + governance approvals | 可用但覆盖深度仍偏窄 |
| 体验表层 | dashboard/demo/frontend | 仍属探索带，非主链真值 |

### 2.3 能力成熟度拆解

| 档位 | 能力簇 | 业务含义 |
|---|---|---|
| core | CLI, daemon/control plane, BOS-URI routing, execution/swarm/workers | 产品可交付主链 |
| mature | federation/gateway, memory/knowledge/harvest, economy, immunity | 形成差异化竞争力 |
| usable-but-narrow / emerging | governance approvals, continuity/session, extension/MCP | 具备方向性但需收口 |
| experimental | frontend/demo surfaces | 展示价值大于生产价值 |

### 2.4 历史演进对比（摘要）

| 维度 | 历史叙事（v8/v10 packet） | 当前可执行现实 |
|---|---|---|
| 产品表达 | “全景能力叙事”偏重愿景覆盖 | “主链能力”已可证据化验证 |
| 文档组织 | 历史包与现行文档混用 | 已建立 human/machine + result/process 边界 |
| 可运营性 | 依赖阶段性报告判断 | 已回归到质量门与债务 SSOT 驱动 |

---

## 3. 架构拆解（Project Architecture Decomposition）

### 3.1 分层模型（物理 + 语义）

| 维度 | 当前状态 | 约束 |
|---|---|---|
| 物理分层 | `D-* -> Z-Microkernel -> Z-Core -> Z-Spore` | 不允许逆向依赖 |
| 语义分层 | Coordination / Sovereign Lifeform / HIVE-CONTINUUM seams | 语义扩展不等于新增物理 root domain |
| 映射机制 | semantic-physical mapping matrix | owner unique / truth unique / surface != truth |

### 3.2 域职责聚类

| 聚类 | 代表域 | 职责 |
|---|---|---|
| 控制与编排 | `D_Execution`, `D_Governance`, `Z-Microkernel` | 任务编排、审批、控制面治理 |
| 数据与认知 | `D_Memory`, `D_KnowledgeIntegration`, `D_Harvest` | 记忆、检索、采集、知识融合 |
| 通信与联邦 | `D_Gateway`, federation mesh surfaces | 跨节点通信与联邦路由 |
| 安全与韧性 | `D_Immunity`, observability surfaces | 审计、隔离、风险控制 |
| 演化与扩展 | `D_Genesis`, `D_Extension` | 能力演化、工具扩展、生态接入 |

### 3.3 关键链路拆解

| 链路 | 路径 | 风险点 |
|---|---|---|
| 用户主链 | CLI → daemon/control plane → BOS-URI → execution/swarm/workers | 文档命令漂移会直接伤害首成功率 |
| 记忆主链 | execution output → memory/knowledge → query/reuse | truth/surface 混淆会导致检索误解 |
| 治理主链 | request → approval routing/queue → execution decision | 审批覆盖面和策略一致性仍需扩展 |

### 3.4 非功能面拆解

| 非功能项 | 当前状态 |
|---|---|
| 可靠性 | 运行阻断债务清零，门禁稳定 |
| 可观测性 | 已有能力，但体验层成熟度低于运行核心 |
| 可扩展性 | extension/MCP 已成方向，但一致性需继续治理 |
| 可治理性 | SSOT 边界已建立，仍需持续执行防回退 |

---

## 4. 产品-架构对齐矩阵（Alignment Matrix）

| 产品承诺 | 架构承载 | 对齐判断 | 主要缺口 |
|---|---|---|---|
| CLI-first 快速上手 | `bin/bos` + daemon + routing | 高对齐 | 文档示例需持续与命令真值同步 |
| 多 Agent / swarm 执行 | `D_Execution` + `D_Governance` + routing | 高对齐 | 审批/治理可观测的产品化表达仍偏窄 |
| 记忆驱动知识系统 | `D_Memory` + `D_KnowledgeIntegration` + `D_Harvest` | 高对齐 | 外层文档叙事仍有历史包混入风险 |
| 联邦与生态扩展 | `D_Gateway` + extension/MCP surfaces | 中对齐 | 生态深度与一致性不均衡 |
| 可视化与多模态体验 | dashboard/frontend/voice surfaces | 中低对齐 | 体验层成熟度不足，不宜过度承诺 |

---

## 5. 主要问题与优先级建议（P0/P1/P2）

### P0（立即收口）

1. **产品叙事与可用能力边界**：对外材料应默认以“core + mature”能力为主，不把 experimental 作为可交付承诺。
2. **架构真值唯一入口强化**：继续将层级/映射问题回收到 `40/42` 与 root `AGENTS.md`，避免多文档并行定义。

### P1（近期推进）

1. **governance/continuity 的产品化覆盖扩展**：补齐从控制面能力到用户可理解流程的文档与示例。
2. **extension/MCP 一致性治理**：统一能力声明、错误语义和集成边界描述。

### P2（中期演进）

1. **体验层收敛策略**：将 dashboard/frontend/demo 从“展示资产”演进为“可运营资产”前，先建立明确验收门。
2. **历史文档降噪自动化**：持续降低历史包对当前决策的干扰（标注、归档、索引策略）。

---

## 6. 治理动作建议（执行清单）

| 动作 | 目标 | 归属 |
|---|---|---|
| 建立“产品承诺白名单” | 仅对外承诺已达到 core/mature 的链路 | 产品 + 架构 |
| 建立“对齐矩阵季度复核” | 持续更新承诺-承载-缺口状态 | 治理 + 架构 |
| 建立“历史文档引用门禁” | 减少 historical 文档误引用到当前态 | 文档治理 |
| 建立“治理链路可视化最小包” | 把 approval/continuity 路径转为可理解产品流程 | 平台 + 体验 |

---

## 7. 结论

SharedBrain 当前已完成从“广覆盖愿景叙事”向“主链可证据化运行系统”的阶段转换。  
下一阶段的关键不是继续扩展概念，而是持续压实 **承诺-承载一致性**：让产品表达、架构真值与运行证据保持同频，降低叙事漂移与治理回退风险。
