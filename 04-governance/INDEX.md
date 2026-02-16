---
Type: Knowledge
Status: ACTIVE
Version: 2.0 (Cortex-Ready)
Owner: '@Prime'
Authority: L-1 Philosophy Constitution v3.0
Created: '2026-02-16'
Updated: '2026-02-16'
Layer: L2
Constraint: 🔴 MANDATORY
Author: '@Worker-Antigravity'
---

# ⚖️ L2 治理层索引 (Governance Layer Index)

## 0. 形式化摘要 ≝

```
Governance ≝ Constitution ⊕ Standards ⊕ Protocols
Constitution ≝ { Charter, Amendments, Index }
Standards ≝ { MetaMechanisms, Interfaces, Definitions }
Protocols ≝ { OperationalProcedures, EGMP_Suite }
```

## 1. 目录结构 (Directory Structure)

### 01-constitution (宪法)
系统的最高法律文件，定义核心价值观、权利与义务。
*   `charter.md`: 核心宪章
*   `amendments.md`: 修正案记录

### 02-standards (标准)
定义系统的静态规范与元机制 (Meta-Mechanisms)。
*   `concept-lexicon.md`: 概念词典标准 (EGMP-Meta)
*   `cognitive-alignment.md`: 认知对齐标准 (EGMP-Meta)
*   `document-standard.md`: 文档编写规范
*   `soul-interface.md`: 角色接口定义

### 03-protocols (协议)
定义系统的动态操作流程 (EGMP Protocol Suite)。
*   `access-control.md`: 访问控制协议
*   `audit-log-integrity.md`: 审计日志协议
*   `backup-restore.md`: 备份恢复协议
*   `conflict-arbitration.md`: 冲突仲裁协议
*   ... (以及其他 EGMP 子协议)

## 2. 治理原则 (Governance Principles)

1.  **Law-Code Isomorphism (LCI)**: 所有的规则必须在 `02-heaven` 中定义，并由 Matrix 引擎执行。
2.  **Protocol-Driven**: 所有的操作必须遵循 `03-protocols` 中的定义。
3.  **Meta-First**: 在执行具体操作前，必须先对齐元机制 (`02-standards`)。

## 3. 变更日志 (Changelog)

*   **2026-02-16**: 实施 EGMP 协议套件，重构目录结构，引入 Cortex 治理模型。


```
L2_Governance : Layer ⊂ Constraint
内涵  ≝ {Charter, Standard, Protocol, Arbitration}
外延  ≝ {l | l ∈ Layer ∧ l = L2 ∧ defines_order(l, System)}
公理  ≝
    (L2-1) ∀s ∈ Standard: measurable(s) ∧ ensures(s, Interoperability)
    (L2-2) ∀p ∈ Protocol: executable(p) ∧ governs(p, Dynamics)
    (L2-3) ∀c ∈ Charter: regulates(c, Roles) ∧ derivesFrom(L0_Law)
    (L2-4) □(Governance_Efficiency → System_Sustainability)
前置  ⊣ {L0: Heaven Axioms, L1: Vision Layer}
衍化  ⊢ {L3: Context, L4: Support}
映射  ⊢ MOF::M1 (Operational Domain)
```

## 1. 维度映射与法律框架 (L-1 Pillar Alignment)

L2 负责将 L1 的意图工程化，建立可量化的规则：

| L-1 支柱/维度         | L2 组件      | 物理路径                            | 核心职能                         |
| :-------------------- | :----------- | :---------------------------------- | :------------------------------- |
| **Constraint (约束)** | Constitution | `01-constitution/`                  | 根本性组织规程、宪章、修正案     |
| **Cognition (认知)**  | Standards    | `02-standards/`                     | 接口规范、分层模型、文档标准     |
| **Dynamics (演化)**   | Protocols    | `03-protocols/`                     | 协作流程、RFC 提案过程、推理协议 |
| **Mnemosyne (记忆)**  | Archive      | `02-standards/memory-management.md` | 知识归档与清理标准               |

## 2. 治理接口 (Governance Interface)

### 2.1 董事会架构 (The Board - B.D.S.K.)
*   **🧑‍💻 Builder**: 工程与 MVP 负责人，决定 "How"。
*   **⚡️ Devil**: 风险与代价负责人，决定 "Risk"。
*   **🧠 Sage**: 系统与架构负责人，决定 "Context"。
*   **👁️ Keeper**: 过程与记忆负责人，决定 "Process"。

### 2.2 核心合规门禁 (Compliance Gates)
| 门禁           | 依据                     | 关联工具                   |
| :------------- | :----------------------- | :------------------------- |
| **元数据校验** | `document-standard.md`   | `governance_check.py`      |
| **十柱覆盖**   | `protocol-t-standard.md` | `Protocol-T` Analyzer      |
| **角色准入**   | `soul-interface.md`      | `Soul-Interface` Validator |

## 3. 核心文件索引 (Key File Index)

### 3.1 宪章与标准 (Constitution & Standards)
| 文件                                | 状态 | 职能                     |
| :---------------------------------- | :--- | :----------------------- |
| `01-constitution/charter.md`        | ✅    | 系统宪章 — 核心权力分配  |
| `02-standards/system-layering.md`   | ✅    | 分层环标准 — 保护环定义  |
| `02-standards/document-standard.md` | ✅    | 内容标准 — 元数据与格式  |
| `02-standards/soul-interface.md`    | 🔄    | 角色接口 — v4.0 深度集成 |

### 3.2 协作协议 (Protocols)
| 文件                                 | 状态 | 职能                              |
| :----------------------------------- | :--- | :-------------------------------- |
| `03-protocols/rfc-protocol.md`       | ✅    | 变更协议 — 异步演化的唯一合法途径 |
| `03-protocols/reasoning-protocol.md` | ✅    | 推理协议 — 强制执行 Protocol-T    |
| `03-protocols/creation-protocol.md`  | ✅    | 资产协议 — 生命周期管理           |

---
*Verified by: @Worker-Antigravity*
*Deducted from: L1 Vision Index v4.0*
