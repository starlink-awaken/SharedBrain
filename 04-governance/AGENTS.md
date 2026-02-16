---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Antigravity'
Authority: 04-governance/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L2
Constraint: STRICT
---

---


## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 04 GOVERNANCE LAYER (治理层)


---

## OVERVIEW

04-governance 是 SharedBrain 的治理层，定义了系统的“如何运行”。它将 L1 的战略愿景转化为可执行的宪法、标准和协议，确保系统在 L0 的约束下有序运转。

---

## STRUCTURE (L-1 Derived)

```
04-governance/
├── 01-constitution/ # 宪法维度：根本大法、修正案 (Constraint + Ethics)
├── 02-standards/    # 标准维度：接口定义、文档规范 (Cognition + Fabrication)
└── 03-protocols/    # 协议维度：协作流程、通信机制 (Dynamics + Will)
```

---

## WHERE TO LOOK

| 任务           | 位置                              | 说明             |
| :------------- | :-------------------------------- | :--------------- |
| **查宪法**     | 01-constitution/charter.md        | 组织根本大法     |
| **查修正案**   | 01-constitution/amendments.md     | 宪法动态修正     |
| **查角色标准** | 02-standards/soul-interface.md    | 12维角色接口定义 |
| **查文档标准** | 02-standards/document-standard.md | 文档格式规范     |
| **查RFC协议**  | 03-protocols/rfc.md               | 提案审批流程     |
| **查通信协议** | 03-protocols/c-hive.md            | Agent 通信协议   |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **推导规则**: L2 必须从 L1 派生，并严格遵守 L0 约束。
- **治理原则**: 权力分立 (GL-1)、正当程序 (GL-4)、可溯可审 (GL-6)。

---

## NOTES

- L2 是连接战略 (L1) 与执行 (L3) 的桥梁。
- 治理规则的修改需遵循 RFC 流程。

---

_— @Worker-Claude, 2026-02-14_
