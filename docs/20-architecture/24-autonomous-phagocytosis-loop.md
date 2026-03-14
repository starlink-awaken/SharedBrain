---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: docs/AGENTS.md
Layer: L2
Summary: Architecture loop for autonomous debt absorption and refactoring in SharedBrain B-OS.
Tags:
- architecture
- refactoring
- debt
- evolution
---

## 0. 形式化摘要 ≝

```logic
Document(AutonomousPhagocytosisLoop) :
    Define(Goal)    : 描述系统如何吸收遗留资产并把其重构为架构合规能力
    Define(Scope)   : 技术债吞噬、结构重组、演化式重构闭环
□ (Phagocytosis_Loop_Clear ↔ Readers_can_explain_how_legacy_assets_are_transformed)
Constraint: "[!!] Refactoring loop docs must distinguish vision-state metabolism from current implementation guarantees"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及技术债吸收、遗留迁移或自治重构机制时，使用本页。
>
> **使用时机**:
> 1. 分析 legacy code 吸收路径时
> 2. 讨论自演化式重构机制时
>
> **禁止行为**:
> - 不要把这里的演化叙事误读为所有重构步骤都已自动化落地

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
