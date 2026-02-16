---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: REQUIRED
---

---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# PROTOCOLS COLLABORATION PROTOCOLS

协作协议。定义系统协作流程和规则。

---

## OVERVIEW

10个协议文件,包含RFC流程、C-Hive通信、P2P协作等。

---

## WHERE TO LOOK

| 任务          | 位置      | 说明            |
| :------------ | :-------- | :-------------- |
| **提交RFC**   | RFC.md    | RFC流程完整定义 |
| **Agent通信** | C-Hive.md | Hive通信协议    |
| **P2P协作**   | P2P.md    | Agent间协作     |

---

## CONVENTIONS

- Protocols/定义"如何执行", Standards/定义"应该怎样"
- 所有重大变更必须走RFC流程
- Agent通信遵循C-Hive协议

---

## NOTES

- RFC.md是系统演化的核心协议
