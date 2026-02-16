---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L0
Constraint: MANDATORY
Protected: "Ring 0 \u2014 \u7EDD\u5BF9\u6838\u5FC3"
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



# L0 Directory Contract

## 1. 定义 (Definition)
L0 (The Dao) 是 SharedBrain 的元定义层，包含世界观、核心公理和术语定义。

## 2. 约束 (Constraints)

### 2.1 命名规范
- 文件名建议使用 `PascalCase` 或 `UPPER_CASE`。

### 2.2 核心文件
本目录 **必须包含 (Must include)** 以下核心文件：
- `Terminology.md`: 统一术语字典。
- `_contract.md`: 本契约文件。

### 2.3 变更控制
- L0 层文件的变更需要最高级别的共识 (Unanimous Consensus)。
