---
Type: Knowledge
Status: ACTIVE
Version: '1.0'
Owner: '@Worker-Codex'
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



# FEEDBACK DELIVERY ARCHIVE

任务交付记录归档。所有完成任务的DELIVERY输出存这里。

---

## OVERVIEW

62个交付文件,记录从Phase 0开始的所有任务成果、决策、经验。

---

## WHERE TO LOOK

| 需求 | 方法 | 示例 |
|:---|:---|:---|
| **查最近交付** | 按日期排序 | ls -lt \| head |
| **查特定任务** | grep 任务名 | grep -l "RFC_ARCH" * |
| **查session结束** | 文件名含session_end | *session_end.md |

---

## CONVENTIONS

- **命名**: `YYYYMMDD_descriptor.md` (日期前缀必须)
- **不可变性**: 已交付文件禁止修改(除非Review任务明确授权)
- **追加性**: 新交付创建新文件,不覆盖旧文件

---

## ANTI-PATTERNS

| 禁止 | 原因 |
|:---|:---|
| 删除交付文件 | 档案永久性 |
| 修改他人DELIVERY | 协作冲突 |
| 用 Report/ 替代 | Feedback/是标准位置 |
