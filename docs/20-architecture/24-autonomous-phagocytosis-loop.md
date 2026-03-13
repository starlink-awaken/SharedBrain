---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 24-autonomous-phagocytosis-loop.md'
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



# 🦠 自主吞噬与重构循环 (Autonomous Phagocytosis)

## 1. 定义
自主吞噬是 SharedBrain B-OS 清理技术债、吸收遗留资产的自演化过程。它模仿生物体的吞噬作用，将“非结构化”的旧代码转化为“架构合规”的新器官。

## 2. 演化链条

### 2.1 扫描 (Chemotaxis)
`PhagocyteCore` 地毯式扫描 `support/trash/` 目录，发现具备逻辑价值但架构陈旧的 `.py` 或 `.md` 文件。

### 2.2 研磨 (Digestion)
为每一个待处理文件创建一个 `IntentParticle`。通过 `IntentDigestor` 将“重构该文件”拆解为具体的子任务（如：提取逻辑、编写 Membrane、注入类型提示）。

### 2.3 转录与重组 (Transcription)
`RefactoringEngine` 使用 **L3 Organ Template** 对原始逻辑进行重新封装：
- 强制继承 `BaseMembrane`。
- 自动填充物理元数据。
- 建立 `validate_internal_state` 钩子。

### 2.4 免疫审计 (Immune Check)
在代码提交前，`SyntaxAuditor` 执行强制性扫描：
- **语法校验**：确保生成的 Python 代码可解析。
- **命名规范**：确保符合利维坦的美学命名标准。
- **权限审计**：检查是否存在越权调用。

## 3. 归档与排泄 (Archiving)
- **成功**：重构后的代码进入对应的 `organs/` 目录，旧文件移动至 `docs/archive/`。
- **失败**：产生 `EXCRETED` 记录，并在 `DIGESTION_LEDGER.md` 中记录毒素原因。

---
*“利维坦不生产代码，它只是不断地将混沌重组为秩序。”*
