---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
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



# 09 OUTPUT LAYER (产出层)


---

## OVERVIEW

09-output 是 SharedBrain 的产出仓库，存放正式报告和历史归档。

---

## STRUCTURE (L-1 Derived)

```
09-output/
├── 01-reports/      # 正式报告：架构、运营、研究 (Fabrication)
└── 02-archive/      # 历史归档：旧版本、废弃文件 (Mnemosyne)
```

---

## WHERE TO LOOK

| 任务 | 位置 | 说明 |
|:---|:---|:---|
| **查报告** | 01-reports/ | 各类分析报告 |
| **查历史** | 02-archive/ | 归档文件 |

---

## CONVENTIONS

- **命名规范**: 目录采用 `XX-name`，文件采用 `kebab-case.md`。
- **归档原则**: 任何废弃文件不得直接删除，必须移入 `02-archive/`。
- **报告格式**: 必须遵循文档标准。

---

## NOTES

- 产出层是系统对外展示的窗口。
- 归档层是系统的历史博物馆。

---

_— @Worker-Claude, 2026-02-14_
