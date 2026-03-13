---
RFC-ID: RFC-2026-003
Title: Cognitive Consistency: Memory Conflict Resolution v1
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



# RFC-003: 认知一致性：记忆冲突调解

## 1. 背景与问题
目前 B-OS 的 `D-Memory` 在处理相同 Key 的写入时采用简单的“高分覆盖”策略。在分布式 Agent 环境下，这会导致以下问题：
- **事实污染**：Agent A 认为 X 是真，Agent B 认为 X 是假，系统仅根据它们的初始分数（通常是默认值）来决定。
- **证据丢失**：被覆盖的矛盾事实会彻底消失，导致无法进行事后溯源。

## 2. 目标
- 建立记忆写入的“共识校验”机制。
- 自动检测并记录 `MEMORY_CONFLICT`。
- 提供标准的冲突调解接口。

## 3. 详细设计

### 3.1 冲突检测算法
当调用 `store(key, value)` 时：
1. **读取现值**：`old_value = read(key)`。
2. **内容比对**：若 `value != old_value`：
   - **权重判定**：若 `new.importance > old.importance + THRESHOLD`，执行静默覆盖。
   - **冲突触发**：否则，在 `D-Memory` 的特定空间 (`bos://memory/conflicts/{key}`) 记录冲突对。

### 3.2 调解接口 (Resolve)
新增 `bos://memory/resolve` 接口：
- **参数**：`key`, `winner_value`, `reason`。
- **行为**：将 `winner_value` 设为最终真值，并将冲突标记为 `RESOLVED`。

## 4. 验证指标
- 注入两个矛盾的事实，验证系统是否产生 `CONFLICT` 记录。
- 通过 `resolve` 接口裁决后，验证 `query` 返回的是裁决后的结果。

## 5. 架构合规
保持 `UnifiedMemoryAPI` 的抽象层，不直接修改底层 SQLite 表结构，而是通过元数据或专门的冲突 Domain 记录。
