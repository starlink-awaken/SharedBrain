---
Status: ACTIVE
Version: 2.0 (Epoch Alpha)
Owner: '@Worker-Antigravity'
Authority: 04-governance/02-standards/in-situ-governor-spec.md
Updated: '2026-02-16'
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
Type: CognitiveSpec
---

# METAX — SharedBrain 认知架构规格

---

## 形式化摘要 ≝

```
METAX : CognitiveArchitecture
内涵  ≝ {Perception, Cognition, Action, Feedback, Evolution}
外延  ≝ {m | m ∈ System ∧ m.type = CognitiveLoop}
公理  ≝
    (M1) ∀state ∈ System: traceable(state, TenPillarMatrix)
    (M2) ∀evolution ∈ System: validatedBy(evolution, ActiveZero)
    (M3) ¬exists(action) s.t. violates(action, L0_MetaRules)
前置  ⊣ {SOUL, 02-heaven, 04-governance}
状态  🟢 EPOCH ALPHA — 闭环认知引擎已上线
```

---

## 1. 五维闭环架构 (The 5D Loop)

系统不再是简单的推演链，而是动态运行的五维闭环：

### 1.1 感知 (Perception) — Synapse v2
- **逻辑**: 通过向量相似性与层级关联，从 `07-memory` 检索任务上下文。
- **规格**: 自动注入 `_contract.md` (环境约束) 与 `precedent` (历史先例)。

### 1.2 认知 (Cognition) — Hybrid Cortex
- **逻辑**: 意图解析 → 治理对齐 → 模型路由。
- **规格**: 采用 **Context Engineering**，根据任务复杂度动态合成提示词信封。

### 1.3 行动 (Action) — Dynamic Worker
- **逻辑**: 实例化工具 → 执行原子操作。
- **规格**: **Code Agent** 模式优先。所有动作受 `In-situ Governor` 实时拦截。

### 1.4 反馈 (Feedback) — Event Log
- **逻辑**: 记录执行轨迹 → 3PC 同步。
- **规格**: 采用 **Rowboat 评估模式**，自动执行性质验证 (Property-based Eval)。

### 1.5 演化 (Evolution) — Active-Zero
- **逻辑**: 识别学习增长区 → 自动晋升技能。
- **算法**: `Explore/Exploit` 动态平衡。低置信度任务触发变体探索。

---

## 2. 核心算法规格

### 2.1 Active-Zero 自适应学习
```python
def active_zero_learning(confidence):
    if confidence < 0.7:
        # 探索模式 (Explore)
        variants = generate_variants(task, strategies=["Conservative", "Aggressive", "Creative"])
        best = evaluate_real_feedback(variants)
        promote_to_knowledge(best)
    else:
        # 利用模式 (Exploit)
        execute_known_pattern(task)
```

### 2.2 就地治理拦截 (In-situ Interception)
```python
@governor_check
def execute_action(intent):
    # 1. 公理溯源
    # 2. R/T/I 物理审计
    # 3. 可逆性评估
    # 4. 层级对齐 (SSOT from .layermap.yaml)
    # 5. 先例比对
    pass
```

---

## 3. 十柱矩阵动态映射

| 支柱 | 认知角色 | 动态状态 |
| :--- | :--- | :--- |
| **00-01** | 意图源 (Intention) | 静态/准静态 |
| **02-04** | 约束网 (Constraint) | 运行时拦截 |
| **05-08** | 执行体 (Execution) | 脉冲式活跃 |
| **09-10** | 产出域 (Impact) | 持续增长 |

---

_"METAX 是生命的逻辑，演化是逻辑的生命。"_

