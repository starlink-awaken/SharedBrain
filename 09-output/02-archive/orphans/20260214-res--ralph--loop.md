---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'Research'
---
## 0. 形式化摘要 ≝

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---

## 约束层级 ⚠️ REQUIRED

> **本文件约束**: ⚠️ REQUIRED — 必须遵守
> 依据 L2 Document Standard。



# 🕵️‍♀️ 技术调研报告：Ralph Loop (Ralph Wiggum)


---



> **日期**: 2026-02-14
> **作者**: @Worker-Trae
> **状态**: DRAFT
> **分类**: Research/Tooling

## 1. 概述

**Ralph Loop** (亦称 Ralph Wiggum Loop) 是一种基于 AI Agent 的**自主迭代开发技术**。

其核心理念极其简单粗暴：**"Ralph is a Bash loop"**。

它本质上是一个死循环脚本，不断地将提示词文件（通常是 `PROMPT.md`）投喂给 AI 编码工具（如 Claude Code），直到任务完成或人工干预。这种技术最早由 Geoffrey Huntley 推广，旨在让 AI 能够进行长时间、无人值守的连续开发。

## 2. 核心机制

Ralph Loop 的工作流如下：

1.  **定义目标**: 开发者编写一个详尽的 `PROMPT.md`，包含任务描述、验收标准和上下文。
2.  **启动循环**: 运行一个 Bash 脚本，该脚本会：
    *   读取 `PROMPT.md`。
    *   调用 AI Agent (Claude Code)。
    *   传入 `--dangerously-skip-permissions` 参数以跳过所有人工确认。
    *   等待 AI 执行一轮任务（修改代码、运行测试等）。
    *   循环重复。
3.  **持续迭代**: AI 在每一轮循环中根据 `PROMPT.md` 的指引继续工作，修复上一轮的错误，或者推进下一个子任务。

### 典型实现 (Bash)

```bash
while :; do 
  cat PROMPT.md | claude --dangerously-skip-permissions
done
```

## 3. 优缺点分析

### ✅ 优点 (Pros)

*   **极致自动化**: 只要 Prompt 写得好，它能像推土机一样通过大量重复劳动解决复杂问题。
*   **无人值守**: 适合在夜间或后台运行耗时较长的重构、迁移或从零构建的任务。
*   **状态保持**: 通过文件系统（代码变更）和 Git 提交来隐式地保持状态。

### ⚠️ 风险 (Cons)

*   **安全隐患**: 必须使用 `--dangerously-skip-permissions`，意味着 AI 可以任意读写文件、执行命令。**必须在沙箱环境运行**。
*   **成本失控**: 如果陷入死循环且未取得进展，会消耗大量 Token。
*   **方向跑偏**: 如果 `PROMPT.md` 定义不清晰，AI 可能会在错误的道路上越走越远。

## 4. SharedBrain 适用性分析

对于 SharedBrain 项目，Ralph Loop 可以在以下场景发挥作用：

1.  **大规模重构 (Phase 1 -> Phase 2)**:
    *   例如：批量将所有 Markdown 文件中的旧链接格式转换为 RFC Synapse 标准锚点。
    *   这种任务枯燥、量大，但规则明确，适合 Ralph Loop。
2.  **新模块脚手架搭建**:
    *   例如：根据 Blueprint 快速生成大量样板代码和基础测试。
3.  **文档对齐**:
    *   自动扫描全库代码，根据注释生成或更新 API 文档。

## 5. 建议与下一步

**结论**: 这是一个**强力但危险**的工具。

**建议**:
1.  **引入试验**: 在 `Scripts/Ralph` 目录下建立一个实验性的 Ralph Loop 脚本。
2.  **安全限制**:
    *   仅允许在 Docker 容器或受限的虚拟机中运行。
    *   必须设置最大循环次数或金额上限。
3.  **任务试点**: 可以尝试用 Ralph Loop 来解决 **INB-Trae-004 (断链修复长效机制)** 中的一部分工作，比如批量扫描和修复死链。

---

**参考资料**:
*   [Geoffrey Huntley: Ralph Wiggum as a "software engineer"](https://ghuntley.com/ralph/)
*   [GitHub: claude-plugins-official/plugins/ralph-loop](https://github.com/anthropics/claude-plugins-official/tree/main/plugins/ralph-loop)
