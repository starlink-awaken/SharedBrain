---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 23-cognitive-injection-pipeline.md'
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



# 💉 认知注入与上下文压缩流程 (Cognitive Injection)

## 1. 核心矛盾
现代大型语言模型 (LLM) 在处理超长上下文时存在“注意力弥散”和“Token 浪费”的问题。SharedBrain B-OS 通过 **.hifi 语义编译器** 和 **上下文压缩器** 解决了这一瓶颈。

## 2. 压缩逻辑 (.hifi Standard)
系统不再向 Worker 发送冗长的 README 或原始代码，而是通过 `SemanticCompiler` 预编译生成 `full_system.hifi.json`：
- **物理拓扑**：目录与文件的层级关系。
- **逻辑指纹**：每个组件的核心功能摘要。
- **权限锚点**：组件的 Authority 归属。

## 3. 智力插管流程 (The Injection)
当任务发起时，`CognitiveGateway` 触发以下动作：
1. **种子探测**：识别任务涉及的核心节点（如 `nucleus/Z-Microkernel`）。
2. **拓扑漫游**：根据 `depth` 参数，自动提取关联节点。
3. **语义压缩**：将提取出的 JSON 节点转化为极简的文本行：
   - 格式：`(ID)[Type]: Name | Summary`
4. **即时注入**：将压缩后的文本前置注入到 Worker 的 System Prompt 中。

## 4. 性能优势
- **Token 节省**：将 28MB 的代码库元数据压缩为 <5KB 的即时上下文。
- **消除幻觉**：Worker 在执行前已经拥有了系统的“全息地图”，不再盲目推测。

---
*“插管完成后，Worker 便是系统本身。”*
