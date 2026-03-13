---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L1
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 28-rule-matrix-architecture.md'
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



# 📜 动态规则矩阵与全息拦截器架构战略 (Rule Matrix & Interceptor Architecture)

## 1. 核心意图 (Intent)
随着 `SharedBrain` 系统中的 DNA 公理 (Z-Spore)、治理法律 (Z-Core) 越来越多，纯执行层 Worker（如 Developer, Writer）面临极高的**认知负担 (Cognitive Load)**。他们需要在每次执行任务前，都去理解和加载庞大的 `SOUL.md` 和各级协议，这不仅耗费大量的上下文 (Tokens)，而且极易因为大模型的幻觉或理解偏差导致越权行为。

**战略目标：**
将静态的 Markdown 文档协议，通过编译器 (Compiler) 物理降维，萃取成结构化的**动态规则矩阵 (Rule Matrix)**。并在此基础上，构建**全息拦截器 (Holographic Interceptors)**。Worker 在执行动作 (Action) 之前与之后，不再需要通读所有规则，而是由拦截器自动挂载审计。

## 2. 架构拓扑 (Architecture Topology)

### 2.1 编译期: 规则萃取 (Rule Extraction)
利用现有的编译器体系，新建 `RuleMatrixCompiler`。
- **输入**: `nucleus/Z-Core/L0-Genome`, `L1-Intent`, `L2-Law`, `Z-Spore/dna` 中的所有 `.md` 文件。
- **萃取逻辑**:
  - **Frontmatter**: 提取 `Layer`, `Authority`, `Constraint`。
  - **形式化逻辑**: 提取 `≝` 符号后的核心逻辑。
  - **约束矩阵**: 提取 `Constraint Matrix` 或 `约束矩阵` 表格，转化为 JSON 对象 (Identifier, Description, Level)。
- **输出**: `nucleus/Z-Microkernel/data/rule_matrix.json` (轻量级的全域法则索引)。

### 2.2 运行时: 拦截器与处理器 (Interceptors & Processors)
在微内核的最高防御域 `Z-Microkernel/organs/sovereign_shield/` 建立统一的拦截器 `rule_interceptor.py`。
- **`@pre_audit(action_type)`**: 事前审查。拦截器加载 `rule_matrix.json`，根据当前 action 匹配相关规则。如果规则是强约束（STRICTLY_PROHIBITED），则直接由 `Sovereign Shield`（或调用低耗智力模型/本地正则引擎）进行物理阻断。
- **`@post_audit(action_type)`**: 事后反思。任务执行完毕后，拦截器比对预期结果与物理事实，如果不符合 `TruthSeeking` 或发生幻觉，则强制回滚或报警。

## 3. Worker 减负机制 (Cognitive Offloading)
1. **纯净执行**: Worker Prompt 不再需要包含几千字的法则。只需要包含："你被 Sovereign Shield 保护。提交你的 Action，通过即可执行。"
2. **职责分离**:
   - **Worker (如 Claude-Worker)**: 专注于任务求解 (How to do)。
   - **Interceptor / Keeper**: 专注于规则校验 (Is it legal to do)。
3. **动态演化**: 当新的 RFC (L2-Law) 合入后，`RuleMatrixCompiler` 自动重新编译，拦截器即刻生效，Worker 零感知更新。

## 4. 实施路径 (Implementation Plan)
- **Phase 1 (编译层)**: 编写 `rule_matrix_compiler.py`，实现 Markdown AST 和正则解析，提取现有公理。
- **Phase 2 (引擎层)**: 建立 `rule_matrix.json` 规范。
- **Phase 3 (拦截层)**: 在 `sovereign_shield` 建立 `audit_action()` 函数和装饰器。
- **Phase 4 (实验)**: 将某个核心执行流 (如 `total_phagocytosis.py` 内部的提交逻辑) 接入 `pre_audit`，验证认知减负效果。
