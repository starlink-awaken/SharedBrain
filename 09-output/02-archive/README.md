---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Auditability: "\u4EFB\u4F55\u5386\u53F2\u51B3\u7B56\u5747\u53EF\u8FFD\u6EAF\u3002"
Immutability: "\u5F52\u6863\u6570\u636E\u4E00\u7ECF\u5199\u5165\uFF0C\u539F\u5219\u4E0A\
  \u7981\u6B62\u4FEE\u6539\u3002"
Modification: "\u7981\u6B62\u4FEE\u6539\u5DF2\u5F52\u6863\u6587\u4EF6 (\u9664\u975E\
  \u56E0\u5408\u89C4/\u9690\u79C1\u539F\u56E0\u7531 @Prime \u7279\u6279)\u3002"
Reading: "L3-L4 Workers \u53EF\u8BFB\u3002"
Searchability: "\u63D0\u4F9B\u5386\u53F2\u4E0A\u4E0B\u6587\u53C2\u8003\u3002"
Writing: "\u4EC5 @Scribe \u6216 @Prime \u53EF\u5199\u5165\u3002"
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
