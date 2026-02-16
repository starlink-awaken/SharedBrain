---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 10-support/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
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



# 10 SUPPORT LAYER (支持层)


---

## OVERVIEW

10-support 是 SharedBrain 的工具箱，提供脚本、工具、模板和能力模式，支持系统的日常运作。

---

## STRUCTURE (L-1 Derived)

```
10-support/
├── 01-scripts/      # 治理脚本：自动化运维 (Dynamics)
├── 02-tools/        # 工具脚本：辅助工具 (Fabrication)
├── 03-templates/    # 文档模板：RFC、PROFILE (Cognition)
├── 04-capabilities/ # 能力模式：Agent 能力定义 (Will)
└── 05-iteration/    # 迭代文档：版本记录 (Mnemosyne)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查脚本** | 01-scripts/ | 自动化脚本 |
| **查模板** | 03-templates/ | 文档模板 |
| **查能力** | 04-capabilities/ | 能力定义 |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **脚本规范**: 必须包含使用说明和错误处理。
- **模板管理**: 模板变更需经过 RFC 流程。

---

## NOTES

- 支持层是提高系统效率的关键。
- 工具和脚本应保持轻量级和可维护性。

---

_— @Worker-Claude, 2026-02-14_
