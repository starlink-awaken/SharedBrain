---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: Architecture description of cognitive injection and context compression in SharedBrain B-OS.
Tags:
- architecture
- cognition
- context
- compression
---

## 0. 形式化摘要 ≝

```logic
Document(CognitiveInjectionPipeline) :
    Define(Goal)    : 说明高价值上下文如何被压缩、编排并注入执行回路
    Define(Scope)   : .hifi 语义编译、上下文压缩与认知注入链路
□ (Injection_Pipeline_Clear ↔ Readers_can_trace_how_context_is_prepared_for_agents)
Constraint: "[!!] Conceptual injection flow must stay distinct from provider-specific implementation details"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及上下文压缩、语义编译或认知注入时，优先参考本页。
>
> **使用时机**:
> 1. 分析长上下文压缩与注入链路时
> 2. 讨论 agent 如何获得高价值上下文时
>
> **禁止行为**:
> - 不要把概念流程直接当成某一实现模块的逐函数契约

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
