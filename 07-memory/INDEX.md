---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 07-memory/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: REQUIRED
---

## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 🗄️ 07-memory — 记忆与状态 (L4 Memory Layer)


---

## 1. 形式化定义 (Formal Definition)

07-memory 是 SharedBrain 的**认知存储层 (Cognitive Storage Layer)**，负责将短期的 Session Context 转化为长期的知识与经验。

```
L4_Memory ≝ {
    Stores: {Feedback, Knowledge, State, Learning},
    Process: {Ingest, Index, Retrieve, Compact},
    State: {Volatile, Persistent}
}

Constraint: ∀s ∈ Stores, structured(s) ∧ accessible(s)
```

## 2. 核心组件 (Core Components)

### 2.1 📥 Feedback (`01-feedback/`)
*   **定义**: 任务层面的经验反馈与交付物。
*   **类型**: **Episodic Memory (情景记忆)**
*   **来源**: Worker Delivery, Retrospectives.
*   **用途**: 持续改进与质量控制。

### 2.2 📚 Knowledge (`02-knowledge/`)
*   **定义**: 下沉的通用知识与最佳实践。
*   **类型**: **Semantic Memory (语义记忆)**
*   **来源**: Research Reports, RFC Consolidation.
*   **用途**: 避免重复造轮子。

### 2.3 🧠 State (`04-state/`)
*   **定义**: 系统的全局状态快照。
*   **类型**: **Working Memory (工作记忆)**
*   **来源**: `pre_genesis_state.md`, `system_state.json`.
*   **用途**: 确定当前所处阶段与任务上下文。

## 3. 层级映射 (Layer Mapping)

| L2 协议 (规则) | L4 记忆 (Artifact) | 转化逻辑 |
|:---|:---|:---|
| Protocol-T | `01-feedback/delivery.md` | Session → Feedback |
| Layer Promotion | `02-knowledge/best-practice` | Feedback → Knowledge |
| Session Continuity | `04-state/active_roles` | Runtime → State |

## 4. 关键文件索引 (Key Files)

- **Feedback Index**: `07-memory/01-feedback/README.md` (需创建)
- **Knowledge Index**: `07-memory/02-knowledge/README.md` (需创建)
- **Global State**: `07-memory/04-state/pre_genesis_state.md`

## 5. 维护与治理 (Governance)

*   **@Keeper**: 负责记忆的清理与索引重建。
*   **@Sage**: 负责从 Feedback 中提炼 Knowledge。
*   **@Worker-Kiro**: 负责维护 State 的实时性。

---

*Verified by: @Worker-Antigravity*
