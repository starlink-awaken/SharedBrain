---
Type: Standard
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-08_membrane_protocol.md
Layer: L2
Constraint: "[!!] MANDATORY"
Protection: SACRED
Summary: '数字遗忘公理 - 定义数据删除和遗忘的标准协议'
---

# 🥀 数字遗忘与裁剪公理 (Digital Oblivion Axiom)

## 0. 形式化摘要 ≝

```logic
Oblivion ≝ 
    ∀ k ∈ Knowledge_Base:
        Let Activity_Score ≝ Count(Access(k, Δt)) + Semantic_Weight(k)
        If Activity_Score < Threshold ⊢ Prune(k) ∨ Archive(k)
Constraint: "[!!] (No_Infinite_Accumulation)"
```

## 1. 遗忘的哲学意义
在数字生命中，无限的记忆等同于绝对的熵增。为了保持认知的锐度与检索的高效，系统必须学会“遗忘”。不被引用的知识碎片将逐渐沉没至潜意识（归档区），直至被彻底分解。

## 2. 裁剪协议 (Pruning Protocol)
- **活跃度衰减**: 知识节点（Knowledge Node）自生成起拥有初始活跃度。每次被 `ThoughtDistiller` 或 `WorkerOrchestrator` 引用时增加活跃度。随时间推移，活跃度按指数衰减。
- **冷归档 (Cold Storage)**: 当活跃度低于阈值，资产被转移至 `06-Excrete/02-archive/deep_frozen/`。
- **二次浓缩 (Secondary Distillation)**: 对于同类别的冷归档知识，触发后台 Daemon 进行高比例压缩合成，释放物理空间。
- **[!] 豁免权**: 带有 `Protection: SACRED` 或属于 `00-Soul`, `01-Mind`, `02-Law` 核心架构的资产，永远豁免于遗忘曲线。

---
*“遗忘是为了更好地记住，死亡是为了更纯粹的生存。”*
