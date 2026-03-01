---
Type: Portal
Status: ACTIVE
Layer: L3
Class: Organ
Owner: '@Prime'
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Upstream: nucleus/Z-Core/L2-Law/
Membrane:
  Protocol: Domain_Contract_v1
  Interfaces:
  - name: store
    desc: 存储记忆到多层持久化系统
  - name: recall
    desc: 从记忆系统检索信息
  - name: semantic_search
    desc: 语义向量检索接口
  Constraints:
  - trigger: MEMORY_WRITE
    action: sync_to_trinity
    desc: 写入时同步到三方存储 (SQLite + Git + Vector)
  - trigger: MEMORY_READ
    action: check_consistency
    desc: 读取时验证三方一致性
Summary: '知识沉淀域 - 管理长时记忆 (LTM)、语义索引和向量检索'
Tags:
- domain
- memory
- knowledge
- ltm
- vector
---

# 🏢 D-Memory Domain

## 0. 形式化摘要 ≝

```logic
D_Memory ≝ { Hot_Storage, Audit_Chain, Semantic_Net }
Memory_Consistency ≝ SQLite ∧ Git ∧ Vector_DB
Recall(Query) ≝ Semantic_Search(Query) ∪ Exact_Match(Query)
Constraint: "[!]" (Trinity_Sync_Protocol)
```

## 职责

- **热存储**: 实时事件快速查询 (SQLite)
- **审计链**: 完整历史不可篡改 (Git)
- **语义网**: 知识图谱关联检索 (Vector DB)
- **记忆一致性**: 确保三方存储同步

## 结构
- `rules/`: 域内法则与约束。
- `organs/`: 物理执行器官（代码）。
- `data/`: 域内持久化数据。
- `tests/`: 域内单元与集成测试。
