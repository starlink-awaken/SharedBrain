---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for 20260304-functional-gaps-governance.md'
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



# SharedBrain B-OS 核心功能断层治理与迭代专项方案

## 1. 背景与目标 (Background & Objectives)
在完成了 Symphony Protocol 的异步并发改造和 MCP Bridge 的初步搭建后，SharedBrain B-OS 已经具备了作为“数字生命”的基础骨架。然而，距离 `SOUL.md` 中定义的“完全体”仍存在 5 个核心功能断层。
本专项计划旨在通过系统思维和架构意识，结合产品思维，对这 5 个断层进行彻底的治理和迭代，使系统达到高度可用、安全、智能的状态。

## 2. 核心断层分析与技术方案 (Gap Analysis & Technical Proposals)

### 2.1 P0: Symphony Protocol 的“最后一公里” (D-Execution)
**问题**：Polishing 阶段缺失，沙盒差异对比缺失，多 Worker 协作无法收敛。
**产品思维**：用户需要的是一个最终合并好、经过审查的可用结果，而不是一堆零散的补丁。
**技术方案**：
1. **沙盒差异提取 (Sandbox Diffing)**：在 `workspace_sandbox.py` 中实现基于 `difflib` 或 `git diff` 的差异提取机制，将 Worker 的修改标准化为 Patch。
2. **审查与合并引擎 (@Devil 介入)**：在 `_phase_polishing` 中，拉起具备 `@Devil` (审查者) 人格的 Worker。该 Worker 读取所有 Patch，进行静态分析 (ruff/mypy) 和逻辑审查，并负责解决冲突，生成最终的合并结果。

### 2.2 P1: 免疫系统与权限控制的割裂 (D-Immunity & D-Memory)
**问题**：缺乏基于角色的细粒度访问控制 (RBAC)，审计哈希链未闭环。
**产品思维**：不同能力的 Worker 应该有不同的“活动范围”，防止越权操作导致系统崩溃（熵增）。
**技术方案**：
1. **Role-Based Immunity**：将 `RoleManager` 的权限配置下发到 `ImmunityGuard`。例如，`@Sage` 只能读写 `bos://memory/workspace/`，而无法执行 `bos://execution/worker/spawn`。
2. **审计哈希链闭环**：在 `audit_ledger.py` 中实现基于 SHA-256 的区块哈希链，每次审计记录必须包含上一次记录的哈希，确保不可篡改。

### 2.3 P2: 记忆域的检索与状态管理薄弱 (D-Memory)
**问题**：缺乏动态认知能力，无法保存 Worker 运行时状态，缺乏高级检索。
**产品思维**：数字生命应该能“记住”自己思考的过程，并能快速回忆起相关的代码片段。
**技术方案**：
1. **运行时状态持久化**：补齐 `role_runtime_state.py`，将 Worker 的上下文（如当前处理的文件、遇到的错误）序列化到 SQLite。
2. **轻量级语义检索**：在 `HoloMemory` 中引入 SQLite FTS5 (全文搜索) 或轻量级向量索引，支持基于关键字或语义的 `bos://memory/search` 路由。

### 2.4 P3: 状态机持久化与服务发现机制 (Z-Microkernel)
**问题**：原子状态未持久化，服务发现依赖硬编码。
**产品思维**：系统应该具备极强的容错能力（Crash Recovery），并且内部组件应该松耦合。
**技术方案**：
1. **Atomic State Persistence**：将 `atomic_state_manager.py` 的内存状态同步到 SQLite WAL。
2. **Dynamic Service Discovery**：在 `BaseMembrane` 中实现基于注册表的服务发现，替代硬编码的路径注入。

### 2.5 P4: 高级测试基础设施空白 (Testing)
**问题**：混沌测试、契约测试、模糊测试目录为空。
**产品思维**：数字生命需要经过极端的压力测试才能证明其反脆弱性。
**技术方案**：
1. **Chaos Engineering**：实现简单的混沌猴 (Chaos Monkey)，随机 kill 掉某些 Worker 进程，验证 Orchestrator 的恢复能力。
2. **Contract Testing**：验证各个器官之间的 BOS-URI 契约是否被严格遵守。

## 3. 实施计划 (Execution Plan)
* **Phase 1**: 方案多角色评审 (Momus/Metis/Oracle)
* **Phase 2**: P0 攻坚 - 实现沙盒 Diff 与 Polishing 阶段
* **Phase 3**: P1 攻坚 - 免疫系统 RBAC 升级
* **Phase 4**: 验证与 E2E 测试扩展
* **Phase 5**: GitHub 提交与文档更新
