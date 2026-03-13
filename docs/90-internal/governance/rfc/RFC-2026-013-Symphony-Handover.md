---
RFC-ID: RFC-2026-013
Title: Epoch Epsilon: Hive Symphony & Phase Handover Protocol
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



# RFC-013: 蜂巢编排与阶段交接协议

## 1. 背景
目前 Symphony 协议的任务编排是单点闭环的。为了提升系统的整体弹性和负载均衡能力，必须允许 Vision (愿景) 的执行权在节点间流动。

## 2. 详细设计

### 2.1 愿景模型扩展 (Vision Persistence v2)
在 `D-Execution` 中增加以下字段：
- `current_phase`: 枚举 (ANCHORING, SCAFFOLDING, IMPLEMENTATION, POLISHING)。
- `context_snapshot`: 存储已识别的子任务、角色招募结果和已完成的代码片段。
- `handover_count`: 记录被转手的次数（防止无限转手）。

### 2.2 接力棒 (The Baton)
交接时传输的 JSON 载荷：
```json
{
  "vision_id": "VIS-123",
  "content": "Original intent...",
  "phase": "IMPLEMENTATION",
  "context": { ... },
  "trace_id": "...",
  "handover_token": "..."
}
```

### 2.3 交接工作流
1. **出发端 (Sender)**: 暂停本地执行，将状态打包为 Baton。
2. **路由端 (Router)**: 选择一个低负载邻居。
3. **接收端 (Receiver)**: 校验 Baton，写入本地 `visions` 数据库，从指定的 Phase 重新启动 `execute_symphony`。

## 3. 验证场景
- 节点 A 负责将复杂需求拆解为任务 (Scaffolding)。
- 节点 A 调用 `handover` 将后续实现交给节点 B。
- 节点 B 成功读取 A 的拆解结果并开始 `Implementation`。

## 4. 安全考虑
- Baton 必须包含 HMAC 签名，防止被中间人篡改状态或注入恶意子任务。
