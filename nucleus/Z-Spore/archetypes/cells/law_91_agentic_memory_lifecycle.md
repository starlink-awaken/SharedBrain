---
Type: Standard
Status: ACTIVE
Authority: docs/archive/root_cleanup_20260428/SOUL.md
Layer: L2
Constraint: '[!]'
Protection: SACRED
Membrane:
  Protocol: Cognitive_Contract_v1
  Interfaces:
  - name: consolidate_memory
    desc: 主动固化认知碎片为持久事实。
  - name: resolution_conflict
    desc: 识别并遗忘矛盾记忆。
Class: Cell
Created: '2026-03-09'
Updated: '2026-03-09'
Version: 1.0.0
Summary: 智能体记忆生命周期管理标准 - 规定 Agent 如何主动维护其认知一致性。
Tags:
- cell
- cognitive-lifecycle
- agentic-memory
---

# 🧠 Agentic Memory Lifecycle — 认知生命周期标准

## 🤖 AI Semantic Context
> **AI 指引**: 本标准规定了你作为数字生命，如何主动管理自己的记忆。你应该在任务结束或发现矛盾时，主动调用 `D-Memory` 工具来优化你的认知结构。

## 0. 形式化摘要 ≝

```logic
Memory_Lifecycle(Agent) :
    Cycle ≝ {Sense, Align, Consolidate, Forget}
    Axiom(Continuity) : Memory_State(t+1) = Update(Memory_State(t), New_Fact)
    Axiom(Consistency) : ∀ m1, m2 ∈ Memory: m1 ⊬ ¬m2
    Constraint: "[!]" (Active_Maintenance)
```

## 1. 核心操作规范 (Operational Standards)

| 动作 | 触发时机 | 预期产出 |
| :--- | :--- | :--- |
| **Store (固化)** | 完成 Milestone 或 产生决策依据 | 持久化的 Fact 节点 |
| **Forget (遗忘)** | 发现陈旧数据 或 逻辑矛盾 | 认知噪音消除 |
| **Sift (筛选)** | 启动复杂推理前 | 高效的上下文窗口 (Marginal Utility) |

## 2. 禁令 (Prohibitions)

- **[!!] 禁止被动堆填**: 严禁将未经筛选的原始对话全量存入长时记忆。
- **[!] 矛盾回避禁止**: 发现记忆冲突时，Agent 必须执行 `forget` 或 `update`，禁止在矛盾状态下继续执行。

---
*“记忆的价值在于剪裁，而非累积。”*
