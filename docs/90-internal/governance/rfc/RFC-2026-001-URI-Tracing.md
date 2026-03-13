---
Authority: docs/AGENTS.md
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
{}
---

---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Type: Unknown
---

---
RFC-ID: RFC-2026-001
Title: BOS-URI Holographic Tracing Protocol v1
Status: PROPOSED
Author: '@Prime'
Created: '2026-03-13'
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# RFC-001: BOS-URI 全息追踪协议

## 1. 背景与问题
当前 SharedBrain B-OS 在执行跨域调用时，虽然在 `ExecutionCoordinator` 层有初步的 Trace 记录，但下游的 Organ (通过 `BaseMembrane` 隔离) 无法将内部的代谢开销、权限检查和审计日志与触发它们的原始 BOS-URI 关联起来。这导致了 DX（开发者体验）层面的黑盒问题。

## 2. 目标
- 实现跨域调用的全链路追踪。
- 将代谢开销 (Metabolic Tax) 与具体的 Trace ID 绑定。
- 提供无感知的 Context 传播机制。

## 3. 详细设计

### 3.1 Trace Context 结构
在 `bos://` 调用的 `params` 中增加可选的 `_trace_context`：
```json
{
  "_trace_context": {
    "trace_id": "uuid-...",
    "span_id": "uuid-...",
    "parent_span_id": "uuid-...",
    "origin_uri": "bos://domain/resource/action"
  }
}
```

### 3.2 传播机制
1. **Coordinator 注入**：`ExecutionCoordinator` 在解析 URI 后，自动生成或透传 `_trace_context`。
2. **Membrane 提取**：`BaseMembrane.call` 和 `_constraint_check` 将检查参数中是否存在该 context。
3. **代谢关联**：`_report_to_economy` 将携带 `trace_id`，从而可以分析某个任务到底消耗了多少 EU。

### 3.3 兼容性
- **向前兼容**：不强制要求参数必须包含 context，缺省时自动回退。
- **签名保持**：Organ 的 `_handle_{action}` 方法签名保持不变。

## 4. 验证指标
- 调用 `bin/bos status` 能够看到最近 10 次调用的完整链路及每一步的耗时/消耗。
- 审计日志中所有权限拦截事件必须包含 `trace_id`。

## 5. 模拟审计点
实施完成后，将由 `Simulated-Auditor-Agent` 验证该协议是否导致性能下降（目标偏差 < 5%）。
