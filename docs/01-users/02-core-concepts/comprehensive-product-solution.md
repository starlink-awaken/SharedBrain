---
Type: Guide
Status: ACTIVE
Decision: architecture-semantic-layer-contract-v1
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-05-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: 面向用户的 SharedBrain 产品解决方案总览，覆盖定位、能力架构、成熟度矩阵与落地路径。
Tags:
  - product
  - solution
  - core-concepts
  - maturity
  - adoption
---

## 0. 形式化摘要 ≝

```logic
Document(ComprehensiveProductSolution) :
    Define(Goal)    : 用事实一致的方式说明 SharedBrain 当前可落地的产品能力与采用路径
    Define(Scope)   : 产品定位、目标用户、能力架构、成熟度矩阵、QuickStart→POC→Production
□ (Solution_Useful ↔ User_can_choose_the_right_entry_and_set_realistic_expectations)
Constraint: "[!!] Do not treat experimental surfaces as runtime core"
```

# SharedBrain 综合产品解决方案（中文版）

## 1) 产品定位与价值主张

SharedBrain 是一个以 **CLI + daemon + BOS-URI 路由 + 多域执行** 为主链的开源 AI 操作系统工程。  
它的价值不在“单次对话”，而在 **可持续运行的任务编排、知识沉淀、资源治理与可观测控制面**。

- **产品定位**：**trusted runtime control plane / workspace ecosystem control plane / operator home**
- **目标用户**：
  - 需要把 AI 能力从“脚本/单点工具”提升到“系统化运行”的开发团队
  - 需要跨任务积累知识与状态的产品/研究团队
  - 需要可审计、可治理、可扩展控制面的运维与平台团队
- **核心价值主张**：
  1. **统一入口**：通过 `bos` CLI 与 daemon 驱动核心 operator journey
  2. **统一协议**：通过 BOS-URI 做跨域调用与能力编排
  3. **统一治理**：将资源（EU）、安全审计、审批等纳入同一系统语义
  4. **统一回收**：把结果、evidence、memory 与 review 收束回 operator home，而不是散落在外部能力系统

## 2) 核心使用场景

1. **runtime core first-success**：提交意图、跟踪状态、回收结果（`task submit/status/results/pulse`）  
2. **知识与记忆沉淀**：查询/复用历史知识（`memory query` 及相关知识链路）  
3. **运行时治理与观测**：daemon 生命周期、pulse/monitoring、基础健康检查  
4. **builder 增长面**：在保持主链稳定前提下，显式引入 MCP / plugin / federation 等生态能力

## 3) 能力架构图（按分层规则与现实成熟度）

> 依据：`ARCHITECTURE.md`、`docs/20-architecture/40-vnext-layer-model.md`、`FEATURES_OVERVIEW.md`

| 层级 | 主要内容 | 产品视角定位 |
|---|---|---|
| Runtime core surfaces | `bin/`、CLI、daemon、API、results、pulse | 用户默认入口层；其中 CLI/daemon 是主入口 |
| Growth surfaces | MCP、plugin、federation、dashboard/voice surface | 按需进入的生态扩展面，不定义 runtime core |
| Control plane / coordination | workflow、orchestration、control plane、治理流程 | 连接用户意图与能力域的控制平面 |
| Capability Domains | `organs/D-*`（Execution/Memory/Economy/Immunity 等） | 功能实现主载体 |
| Kernel Substrate | `nucleus/Z-Microkernel` | 路由、系统调用、运行时粘合层 |
| Constitution & Law | `nucleus/Z-Core`（约束与规则） | 架构边界与治理规则 |
| Primal Substrate | `nucleus/Z-Spore` | 基础常量与引导层 |

**关键原则**：HIVE-CONTINUUM seams 是语义扩展，不等于新增物理根层；`surface != truth`。

## 4) 功能成熟度矩阵（可做什么 / 正在形成 / 实验探索）

> 五级模型参考：`core → mature → usable-but-narrow → emerging → experimental`  
> 详见：`../../../FEATURES_OVERVIEW.md`

| 能力组 | 当前状态 | 用户可预期结果 |
|---|---|---|
| CLI、daemon/control plane、BOS-URI、execution/swarm/workers、results/pulse | **可直接生产验证（core）** | 作为主链路开展真实任务运行与自动化 |
| memory/knowledge/harvest、economy、immunity、federation/gateway（部分） | **已可用且较成熟（mature）** | 可用于知识沉淀、资源治理、安全审计与联邦协作增强 |
| governance/approvals、observability/dashboard | **可用但边界较窄（usable-but-narrow）** | 适合在明确边界场景中落地，需避免泛化承诺 |
| continuity/session、extensions/plugins/MCP | **演进中（emerging）** | 适合 builder-first POC 与受控试点，逐步纳入主流程 |
| frontend/demos/实验性 surface | **实验阶段（experimental）** | 用于体验与探索，不应作为核心稳定能力承诺 |

## 5) 采用路径：Quick Start → POC → Production

### A. Quick Start（跑通主链）

1. 按 `../../../QUICKSTART.md` 完成环境与依赖  
2. 执行最短链路：`init → doctor → daemon start → task submit → results show → pulse`  
3. 参考用户入门：`../01-getting-started/02-quick-start.md`、`../01-getting-started/03-first-task.md`

### B. POC（验证业务价值）

1. 选定 1–2 个高价值场景（如任务编排 + 知识回查）  
2. 建立最小可观测闭环：任务提交、状态追踪、结果回写、基础监控  
3. 在此阶段可引入 emerging 能力（如 `bos mcp start` 的 builder-first MCP 路径），但保持核心链路不变

### C. Production（规模化与治理）

1. 以 `../../../ARCHITECTURE.md` 与 `../../20-architecture/` 约束为基线  
2. 明确 owner-domain 与 truth object，避免把 growth surface 当作 runtime core 状态真相  
3. 将安全、审批、观测、连续性能力纳入运维手册（`../../03-operations/README.md`）

## 6) SSOT 与延伸阅读

- 项目总览：[`../../../README.md`](../../../README.md)
- 快速启动：[`../../../QUICKSTART.md`](../../../QUICKSTART.md)
- 顶层架构：[`../../../ARCHITECTURE.md`](../../../ARCHITECTURE.md)
- 文档总入口：[`../../README.md`](../../README.md)
- 用户文档入口：[`../README.md`](../README.md)
- 核心概念入口：[`README.md`](README.md)
- 分层模型（current-state）：[`../../20-architecture/40-vnext-layer-model.md`](../../20-architecture/40-vnext-layer-model.md)
- 合同映射（surface/truth）：[`../../20-architecture/41-hive-continuum-contract-map.md`](../../20-architecture/41-hive-continuum-contract-map.md)

---

*Last Updated: 2026-05-14*
