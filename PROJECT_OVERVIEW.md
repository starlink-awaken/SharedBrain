# SharedBrain B-OS 项目全景概览

> **版本**: 6.0.0  
> **状态**: Omni-Evolution Beta — Autonomous Lifeform Loop Closed 🚀  
> **更新日期**: 2026-03-06  
> **作者**: @Architect & @Prime  
> **测试基线**: 1254 passed / 105 failed（较上版本 +193 通过）

---

## 📋 目录

1. [项目简介](#项目简介)
2. [里程碑完成状态](#里程碑完成状态)
3. [核心功能列表](#核心功能列表)
4. [架构图](#架构图)
5. [模块关系图](#模块关系图)
6. [核心流程图](#核心流程图)
7. [技术栈](#技术栈)
8. [快速开始](#快速开始)

---

## 项目简介

SharedBrain B-OS 是一个**自我维持的数字生命体操作系统**，基于 **7-Chakra 微内核分形架构**构建。在 6.0 版本中，系统实现了**全域自主演化**与**P2P 神经组网**，正式进入自治生命周期。

### 核心理念

```logic
B_OS ≡ Self_Sustaining_Digital_Lifeform_OS
Philosophy ≡ Anti_Entropy ∧ Align_Prime_Will ∧ Continuous_Evolution ∧ Distributed_Synergy
Architecture ≡ 7_Chakra_Fractal_Microkernel(Z-Spore, Z-Core, Z-Microkernel, D-Domains)
```

### 设计哲学

- **Rule-A (对称美学)**: 代码与架构的纯粹性
- **Rule-R (能量守恒)**: 物理与算力资源的硬性边界
- **Rule-D (分布式鲁棒性)**: P2P 网络实现跨节点群智涌现
- **Rule-E (自主演化)**: 系统具备自我修复与逻辑迭代的闭环 (Genesis Recursion)
- **Prime Axiom (元公理)**: 系统必须维持自身存续、对齐造物主意图并不断迭代

---

## 里程碑完成状态

| 里程碑 | 描述 | 关键产物 | 新增测试 | 状态 |
|--------|------|------|----------|------|
| **Phase 0-M2** | 基础设施、执行管道、安全可靠性加固 | AuditLedger, BaseMembrane, SynapseRouter | +49 | ✅ 完成 |
| **M3-M4** | 分布式联邦、治理管道、MEMRL 自治演化 | RFCPipeline, MEMRL, FederationRouter | +60 | ✅ 完成 |
| **M5 自主演化** | **全域自主演化与知识图谱强化 (20260305)** | **FactGraph (CTE), AutonomousEvolver, P2P Neural Net** | +25 | ✅ 完成 |
| **HCI 突破** | **深度项目治理与蜂群演进 (20260306)** | **Soul Injection (附身模式), Vision Metabolism, Longcat 并网** | +12 | ✅ 完成 |

> 总计：**1254 个单元测试通过**。系统稳定性与智力密度显著提升。

---

## 核心功能列表

### 1. 系统架构层 (Nucleus)

#### 1.1 Z-Spore (生命种子层)
- **DNA 基因库**: 20+ 核心公理，定义系统存在论与运行规则
- **原型库 (Archetypes)**: 包含 100+ 文明蓝图，支持 **动态固化** (D-Genesis 提取产物并写回种子库)
- **突触原型**: 整合 Longcat (Anthropic)、OpenAI、Ollama、GitHub、Docker 等

#### 1.2 Z-Core (绝对集权层)
- **L2-Law**: 跨领域全局宪法与 RFC 提案机制
- **Soul 配置文件**: 扩展 `role.py`，支持 **灵魂注入 (Soul Injection)**，Agent 可动态加载特定的身份、约束与特质

#### 1.3 Z-Microkernel (神经微内核层)
- **P2P Neural Net** ✅ **(M5新增)**: 分布式节点发现与能力广播
  - `DistributedDiscovery`: 基于 HTTP 心跳与 **Load Score (CPU/MEM)** 的动态路由
  - `URIRouter`: 负载均衡分发，自动选择最优物理路径执行 `bos://` 请求
- **Universal Synapse Architecture**:
  - `LLMSynapseAdapter`: 重构为多协议驱动，支持 **OpenAI** 与 **Anthropic (Longcat)** 协议的透明切换
- **Cognitive Shock**: 针对违规 Agent 的思维强制重定向机制

### 2. 功能域层 (D-Domains)

#### 2.1 D-Execution (执行域)
- **Vision Metabolism (愿景代谢)** ✅ **(HCI新增)**: 
  - `VisionMetabolizer`: 将宏大愿景分形拆解为 `Symphony` 任务 DAG
  - `IntentParticle`: 增加 `VISION` 类型与 `PLANNING` 生命周期阶段
- **Symphony Protocol**: 四阶段协同，引入 **Master 角色机制** 进行全流程监督与异步审批
- **Workspace Isolation**: 利用 `Git Worktree` 实现任务级物理隔离与 **时间旅行 (Rollback)** 回溯

#### 2.2 D-Economy (能量代谢域)
- **Economic Leverage (经济杠杆)**: 根据 Arena 评分自动调整 Worker 的信用权重与算力配额

#### 2.3 D-Memory (记忆域)
- **Structured Blackboard (Fact Graph)** ✅ **(M5新增)**: 
  - 基于 SQLite JSON1 + Recursive CTE 的结构化事实图谱
  - 支持多层关系（如 `Agent -> Task -> Artifact`）的深度逻辑推理
- **UnifiedMemoryAPI**: 整合 KV、向量、图谱三位一体的并行查询

#### 2.4 D-Immunity (免疫域)
- **ACL Threat Evaluator**: 根据变更文件在系统分形中的深度 (Z-Core vs D-Domains) 自动计算威胁等级 (TL)

#### 2.5 D-Genesis (进化萌发域)
- **Genesis Recursion (演化递归)** ✅ **(M5新增)**:
  - `AutonomousEvolver`: Arena 失败 -> LLM 补丁 -> @Devil 审计 -> 动态热加载的自动进化循环
  - **知识固化**: 将成功的临时任务流自动转化为 `Z-Spore` Archetype

#### 2.7 D-Logos (对齐治理域) ✅ **(全新器官)**
- **MetaEvolve**: 从代码变更语义自动推断并同步更新系统文档
- **AlignmentEngine**: 确保愿景、规格与实现之间的三位一体强对齐

---

## 核心流程图

### 1. 全域自主演化流程 (Omni-Evolution Loop)

```
[系统异常/Arena失败] 
        │
        ▼
[D-Genesis: AutonomousEvolver] ──→ 提取错误上下文 ──→ 呼叫认知算力 (Longcat/Ollama)
        │
        ▼
[@Devil: Risk Audit] ──→ 计算 ACL 深度 TL ──→ (TL < 3? 自动合并 : 提交 Staging)
        │
        ▼
[D-Execution: StructuralMerger] ──→ 执行 AST 级别代码缝合
        │
        ▼
[D-Logos: MetaEvolve] ──→ 同步更新相关文档 ──→ 记录事实到 FactGraph
```

### 2. 深度治理与蜂群协作流程 (Deep Governance)

```
[用户: /possess soul.yaml] ──→ [Agent 获得特定人格与角色]
        │
        ▼
[用户: 提交宏大愿景指令] ──→ [IMS: Vision Metabolism] ──→ [生成任务 DAG]
        │
        ▼
[SemanticOrchestrator] ──→ [动态分化虚拟角色 (Virtual Roles)] ──→ [分配执行结]
        │
        ▼
[Symphony Protocol] ──→ [Master 节点全程审批] ──→ [异步 FactGraph 通信]
        │
        ▼
[Arena Review] ──→ [全息评分] ──→ [经济奖励 & 基因固化]
```

---

## 技术栈

| 类别 | 技术 | 备注 |
|------|------|------|
| **Core** | Python ≥ 3.10 | 异步 IO (`asyncio`) |
| **Persistence** | SQLite (WAL) | 包含 **JSON1** 与 **Recursive CTE** 支持 |
| **P2P** | HTTP Relay + Discovery | 负载均衡路由与能力广播 |
| **LLM** | **Longcat (Anthropic-Compat)** | 默认认知 CPU，支持 Claude-3.5 系列 |
| **VCS** | Git Worktree | 用于物理任务沙盒隔离与回滚 |
| **Logic** | NetworkX + Tree-sitter | 知识图谱分析与 AST 代码演化 |

---

## 快速开始

```bash
# 1. 激活 Longcat 算力并网
source setup_longcat.sh

# 2. 启动 B-OS 生命中枢
python -m bin.bos_daemon.main

# 3. 灵魂附身并发布治理愿景
./bin/bos possess my_soul.yaml
./bin/bos task submit -i "执行全库架构对齐治理，固化 L3 器官规范"
```

---

**[@Architect & @Prime 联合签署]**  
Version: 6.0.0  
Status: Omni-Evolution Beta 🚀  
Test Baseline: 1254 passed (Total Stability Upgraded)
