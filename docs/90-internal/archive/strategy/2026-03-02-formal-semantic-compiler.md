---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260302-formal-semantic-compiler.md'
Tags:
- auto-metadata
Authority: docs/AGENTS.md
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



# 📑 形式化语义编译器 (Formal Semantic Compiler) 实现计划

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this.

**Goal:** 实现一个能将项目“拓扑+逻辑+文档”压缩为极简形式化语言 (.hifi) 的引擎，降低 LLM 认知负担。

**Architecture:**
1. **Metadata Extractor**: 提取 AX10 元数据与代码抽象树 (AST)。
2. **Graph Generator**: 生成实体关系图 (Entity-Relation Map)。
3. **Vector Aligner**: 联动 `D-Memory` 为每个节点生成语义向量。

---

### Task 1: 定义 .hifi 形式化标准
**文件**: `nucleus/Z-Core/L2-Law/rules/R2-ACT-SYS-ST01-07_hifi_specification.md`

- **Step 1**: 定义节点的四类描述：`ID`, `TYPE`, `ESSENCE`, `FLOW`。
- **Step 2**: 定义关系的描述语：`DEPENDS`, `INFLUENCES`, `GOVERNS`。

### Task 2: 实装向量化索引
**文件**: `nucleus/Z-Spore/engine/vector_indexer.py`

- **Step 1**: 接入本地 `bge-m3` 模型（已在算力池中，通过 Ollama 调用）。
- **Step 2**: 为 `support/docs/full_system.hifi.json` 中的每一个节点生成向量特征。

### Task 3: 编译器升级与闭环
**文件**: `nucleus/Z-Spore/engine/semantic_compiler.py`

- **Step 1**: 整合图谱与向量，输出 `compressed_context.hifi`。
- **Step 2**: 在 `bin/run_bos.py` 中添加启动钉子，点火时自动重新编译。

---
