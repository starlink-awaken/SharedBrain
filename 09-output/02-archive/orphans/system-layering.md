---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Codex'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---
# 🏗️ 系统分层标准 (System Layering Standard) — L2 治理层

---
Status: ACTIVE
Version: 4.0 (Pillar-11 Aligned)
Created: 2026-02-12
Updated: 2026-02-15
Author: @Worker-Antigravity
Owner: @Board (Sage)
Authority: L0 Architecture Rules v4.0
Layer: L2 治理层 (Architecture Standard)
Constraint: 🔴 MANDATORY
---

## 0. 形式化摘要 ≝

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。


```
LayeringStandard : Standard ⊂ Fabrication
内涵  ≝ {RingArchitecture, PillarMapping, AccessBarrier, FlowConstraint}
外延  ≝ {L | L ∈ Layers ∧ L ∈ [Ring-1, Ring3]}
公理  ≝
    (L1) Ring(-1) ≝ {01-philosophy} [元元模型环]
    (L2) Ring(0)  ≝ {00, 02, 03} [元模型与意志环]
    (L3) Ring(1)  ≝ {04, 05} [治理与执行主体环]
    (L4) Ring(2)  ≝ {06, 07, 08} [动态上下文与基建环]
    (L5) Ring(3)  ≝ {09, 10} [产出与通用工具环]
    (L6) □(LowRing_dependency → HighRing_reference) ∧ ¬(HighRing_dependency → LowRing_mutation)
前置  ⊣ {L0: ArchitectureRule, L-1: Hierarchy}
衍化  ⊢ {L3: ProjectStructure, L4: AutomatedAudit}
映射  ⊢ MOF::M2 (Structural Model)
```

## 1. 保护环与十柱映射 (Protection Ring Topology)

系统采用内核级安全模型，定义 5 个保护环：

| 保护环 | 语义名 | 目录柱 (Pillars) | 修改权限 | 核心作用 |
|:---|:---|:---|:---|:---|
| **Ring -1** | **元哲学环** | 01 | @Prime 授权 + Board 全票 | 定义"什么是 SharedBrain" |
| **Ring 0** | **公理内核环** | 00, 02, 03 | @Prime 显式通过 RFC | 定义系统的物理法则与北极星 |
| **Ring 1** | **治理主体环** | 04, 05 | @Board (B.D.S.K.) 审议 | 定义"谁来做"与"按什么标准做" |
| **Ring 2** | **运行时环** | 06, 07, 08 | 授权 Worker 按 Protocol 执行 | 支撑系统的状态、记忆与硬件交互 |
| **Ring 3** | **产出外壳环** | 09, 10 | 自由写入 / 脚本生成 | 处理具体任务的产出与辅助工具 |

## 2. 交互与依赖规则 (Flow Constraints) 🔴

### 2.1 向内指向原则 (Reference Inward)
*   **规则**: 高环级 (Ring 3) 可以引用低环级 (Ring 0) 的定义。
*   **禁止**: 低环级文件严禁显式依赖高环级定义的变量或状态（保持核心的纯正性）。

### 2.2 影响系数矩阵 (Impact Matrix) ⚡
| 修改目标 | 影响系数 | 复位动作 (Reset Action) |
|:---|:---:|:---|
| **Ring -1 / 0** | ⚡ 5.0 | 全局逻辑重载，所有 active session 失效 |
| **Ring 1** | 🔶 3.0 | 角色 SoulInterface 重新加载，校验合规性 |
| **Ring 2** | ⚠️ 1.5 | 刷新上下文缓存 (Context Refresh) |
| **Ring 3** | ✓ 0.5 | 静默更新 |

### 2.3 层级归纳协议 (LPP Integration) 🔄

本标准与 **LPP (Layer Promotion Protocol)** 集成，支持层级间的资产归纳：

| 归纳类型 | 源层级 | 目标层级 | 协议文件 |
|:---|:---|:---|:---|
| M-Extract | L4 (Memory) | L3 (Actors) | `06-context/01-rfc/active/rfc--layer-promotion--20260215.md` |
| P-Promote | L3 (Actors) | L2 (Governance) | 同上 |
| S-Promote | L2 (Governance) | L1 (Vision) | 同上 |
| L-Promote | L1/L2 | L-1/L0 | 同上 |

> **注**: 层级归纳必须遵循 LPP 协议流程，不可越级直接移动资产。

## 3. 详细解释 (Layer 2 Explanation)

### 3.1 为什么需要分层？
分层是为了隔离**演化速度**。哲学（Ring -1）应当几年不动，公理（Ring 0）应当半年不动，而产出（Ring 3）应当每小时都在变。通过保护环模型，我们确保系统的"灵魂"不会因为一次错误的工具脚本运行而产生不可逆的损害。

### 3.2 治理的物理基础
治理脚本 `governance_check.py` 的执行逻辑应硬编码此环级映射。任何尝试从 Ring 3 修改 Ring 0 文件的写操作都应被底层接口 (File-Rule) 自动拦截。

---
*Verified by: @Worker-Antigravity*
*Deducted from: L-1 Philosophy Constitution v3.0*
