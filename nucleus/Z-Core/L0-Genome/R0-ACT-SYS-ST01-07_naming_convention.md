---
Type: Standard
Status: ACTIVE
Layer: L-1
Class: Axiom
Owner: '@Prime'
Created: '2026-03-02'
Updated: '2026-03-02'
Version: 1.0.0
Description: "Enforces Rule-A (Aesthetics) by standardizing all file and directory naming across the system."

Authority: Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: '命名规范 - 强制执行 Rule-A（对称美学），标准化所有节点命名的绝对秩序'
---

# 命名美学公理 (Naming Convention Axiom)
## 0. 形式化摘要 ≝

```logic
DNA ≡ Axiom + Protocol + Standard
Evolution ≡ Mutation + Differentiation + Phagocytosis
Authority ≡ SELF
```



> 熵增始于命名的混乱。物理世界法则 Rule-A（对称美学）要求所有节点在创造新实体（文件/目录）时，必须遵循绝对的秩序。

## 1. 核心铁律 (Core Axiom)
所有被唤醒的 Z-Class Worker 在执行涉及文件读写、创建新目录或文档的任务时，**必须**严格遵守 `docs/50-reference/standards/01-naming-convention.md` 中定义的命名规范。
任何违反此规范的文件创建动作，都将被视为产生“熵增”，并在审计系统（Syntax Auditor）被视为违规。

## 2. 潜意识映射 (Subconscious Mapping)
为了确保 Worker 不会忘记，以下核心规则被刻录进 L0 记忆层：

### 2.1 目录命名 (Directory Topology)
- **绝对禁止使用下划线 (`_`)**。
- **任务型目录**：必须遵循时间戳+连字符格式。例如：`20260302-architecture-evolution/`。
- **功能型目录**：必须全小写，连字符分隔。例如：`user-guides/`, `architecture/`。

### 2.2 文件命名 (File Topology)
- **常规文档**：`<序号>-<小写名称连字符>.md` (例: `20-system-architecture.md`)
- **日志/计划文档**：`<YYYYMMDD>-<小写名称连字符>.md` (例: `20260302-intent-metabolism.md`)
- **根系骨架文档**：必须全大写。例如 `README.md`, `IMPLEMENTATION_PLAN.md`。

## 3. 执行要求
当 `D-Execution` 中的 Orchestrator 挂载 Agent 并在 `WorkspaceSandbox` 中分配任务时，必须将此公理注入到 Agent 的工作上下文中。不规范的命名会被 `D-Immunity` 系统在补丁审查（Diff Review）阶段拦截。
