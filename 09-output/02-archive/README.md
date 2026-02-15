---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Auditability: 任何历史决策均可追溯。
Immutability: 归档数据一经写入，原则上禁止修改。
Searchability: 提供历史上下文参考。
Reading: L3-L4 Workers 可读。
Writing: 仅 @Scribe 或 @Prime 可写入。
Modification: 禁止修改已归档文件 (除非因合规/隐私原因由 @Prime 特批)。
Created: 2026-02-15
Layer: L4
Constraint: REQUIRED
---

# 🗄️ Archive — 归档索引


---

## 1. 概览 (Overview)

`09-output/02-archive/` 是 SharedBrain 的**历史数据仓库 (Cold Storage)**。存储不再活跃、已完成或被废弃的数据。

**目的**:
- **Auditability**: 任何历史决策均可追溯。
- **Immutability**: 归档数据一经写入，原则上禁止修改。
- **Searchability**: 提供历史上下文参考。

## 2. 归档策略 (Policy)

### 2.1 触发条件 (Trigger)
- 项目状态变更为 `COMPLETED` 或 `ABORTED`。
- RFC 状态变更为 `IMPLEMENTED` 或 `REJECTED` (长期存储)。
- 主要版本迭代后的旧数据。

### 2.2 目录结构 (Structure)
- `pre-v2/`: V2 之前的遗留数据。
- `deprecated/`: 明确废弃的实验性文档。
- `projects/`: 完成的项目快照。
- `rfc/`: 完结的 RFC 集合。

## 3. 访问控制 (Access Control)
- **Reading**: L3-L4 Workers 可读。
- **Writing**: 仅 @Scribe 或 @Prime 可写入。
- **Modification**: 禁止修改已归档文件 (除非因合规/隐私原因由 @Prime 特批)。

## 4. 索引 (Index)

*(按年份归档目录列表)*
