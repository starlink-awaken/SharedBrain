---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# D-Memory - 记忆域组件详解

## 组件概述

D-Memory 是 SharedBrain 的记忆器官，负责知识沉淀、语义索引和记忆一致性。

## 目录结构

```
organs/D-Memory/
├── rules/                         # 记忆规则
├── organs/                        # 记忆器官
├── data/                          # 记忆数据
├── migrations/                    # 数据迁移
├── tools/                         # 记忆工具
└── README.md
```

## 核心职责

### 三层持久化系统

| 层级 | 技术 | 用途 |
|------|------|------|
| **热存储** | SQLite | 实时事件快速查询 |
| **审计链** | Git | 完整历史，不可篡改 |
| **语义网** | Vector DB | 知识图谱关联检索 |

### 记忆一致性协议

```logic
Memory_Consistency ≝ SQLite ∧ Git ∧ Vector_DB
```

### Recall 机制

```logic
Semantic_Search(Query) ∪ Exact_Match(Query)
```

**查询优先级：**
1. 语义搜索优先
2. 精确匹配备用

### 记忆器官

负责三层存储的实现和协调：
1. 热存储管理
2. 审计链管理
3. 语义网管理
4. 迁移管理

### 工具集

提供记忆管理和查询的各种工具。

## 与其他组件的关系

- **到 Z-Core**: 遵守记忆相关的法律协议
- **到 Z-Spore**: 提供演化所需的知识基础
- **到 D-Execution**: 为任务执行提供上下文
- **到 D-Genesis**: 从记忆中提取有价值知识
- **对上层**: 为所有器官提供记忆服务

## 总结

D-Memory 提供了完整的记忆管理能力：
1. 三层持久化确保数据安全和可追溯性
2. 语义搜索支持高效的关联检索
3. 记忆一致性协议确保数据的可靠性
