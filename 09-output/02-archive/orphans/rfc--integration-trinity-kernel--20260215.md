---
Status: 'DRAFT'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'RFC'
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



# RFC: Trinity OS Kernel & CLI Integration

> **RFC ID**: RFC-TRINITY-KERNEL-20260215
> **State**: DRAFT
> **Context**: Enhances `RFC_Pack_Integration_Trinity`
> **Goal**: Unify Governance, Cognitive, and Execution OS into a single executable kernel.

## 1. 摘要 (Abstract)

本提案旨在解决 "Trinity OS" 架构当前的 "空壳化" 问题。通过构建 **Trinity Kernel (`trinity.py`)**，将散落的 Governance (UCF), Cognitive (Synapse), Execution (PCCP) 工具链统一为一个原子化的 CLI 入口。这不仅是工具的整合，更是 **Protocol-T** 的代码化落地。

## 2. 核心问题 (Problem Statement)

当前架构存在 "灵肉分离"：
1.  **文档空壳**: `rfc--integration-*.md` 定义了概念，但缺乏实体内容。
2.  **工具碎片**: `synapse.py`, `post_change_trigger.py`, `governance_check.py` 各自为战，缺乏统一调度。
3.  **执行断裂**: 治理检查 (Governance) 发现了问题，但无法自动触发修复 (Execution) 或记录记忆 (Cognitive)。

## 3. 解决方案: Trinity Kernel (The "One Command")

设计并实现 `trinity` 命令行工具，作为 Trinity OS 的内核界面。

### 3.1 架构设计

```
┌─────────────────────────────────────────────────────────────┐
│                    Trinity CLI (trinity.py)                  │
│               "The Unified Operational Interface"           │
├──────────────┬──────────────┬──────────────┬────────────────┤
│   गवर्नance   │  Cognitive   │  Execution   │  Kernel      │
│  (Law)       │  (Mind)      │  (Action)    │  (System)    │
├──────────────┼──────────────┼──────────────┼────────────────┤
│  check       │  recall      │  dispatch    │  init          │
│  audit       │  memorize    │  loop        │  status        │
│  sync        │  reflect     │  close       │  upgrade       │
└──────┬───────┴──────┬───────┴──────┬───────┴───────┬────────┘
       │              │              │               │
       ▼              ▼              ▼               ▼
┌──────────────┐┌──────────────┐┌──────────────┐┌───────────────┐
│ UCF Engine   ││ Synapse v2   ││ PCCP Engine  ││ Config Mgr    │
└──────────────┘└──────────────┘└──────────────┘└───────────────┘
```

### 3.2 命令体系 (Command System)

| 域 | 命令 | 子命令 | 功能描述 | 对应原语 |
| :--- | :--- | :--- | :--- | :--- |
| **Gov** | `trinity gov` | `check` | 执行 UCF 规则检查 (十柱/元规则) | $S \vdash R$ |
| | | `audit` | 生成全量治理审计报告 | $Audit(S)$ |
| | | `sync` | 执行冷启动规则同步 | $Sync(Agent)$ |
| **Cog** | `trinity cog` | `recall` | 检索记忆与上下文 (Synapse) | $Retrieve(C)$ |
| | | `index` | 重建知识图谱索引 | $Index(K)$ |
| | | `reflect` | 触发 LTP 思考流程 | $Think(P)$ |
| **Exec** | `trinity exec` | `task` | 领取或查询任务 (Task Dispatch) | $Action(T)$ |
| | | `close` | 执行 PCCP 变更闭环检查 | $Validate(C)$ |
| | | `report` | 生成交付报告 | $Report(D)$ |
| **Sys** | `trinity sys` | `status` | 查看系统健康度 (Health Check) | $Health(S)$ |
| | | `boot` | 执行 Agent 冷启动全流程 | $Boot(A)$ |

## 4. 实施策略 (Implementation Strategy)

### 4.1 统一入口 (`10-support/01-scripts/trinity.py`)

创建一个 Python 脚本作为入口点，使用 `argparse` 分发子命令。它不应该包含大量业务逻辑，而是作为现有工具 (`synapse.py`, `post_change_trigger.py`) 的 **Wrapper (包装器)**。

### 4.2 消除空壳 (De-Ghosting)

将 `RFC_Pack_Integration_Trinity` 中的空壳 RFC 转化为 **Kernel Modules** 的文档：
*   `rfc--integration-governance--20260215.md` -> `Governance OS Module Spec`
*   `rfc--integration-cognition--20260215.md` -> `Cognitive OS Module Spec`
*   `rfc--integration-execution--20260215.md` -> `Execution OS Module Spec`

### 4.3 自动化 Ouroboros 循环

在 `trinity exec close` (PCCP) 中集成：
1.  **Gov Check**: 变更是否符合 UCF？(调用 `trinity gov check`)
2.  **Cog Index**: 变更是否已索引？(调用 `trinity cog index`)
3.  **Exec Report**: 生成交付报告。

## 5. 预期影响 (Impact Analysis)

*   **Agent 体验**: Worker 不再需要记忆 5+ 个脚本，只需记住 `trinity`。
*   **一致性**: 强制所有 Agent 通过统一入口交互，确保规则 (UCF) 始终被执行。
*   **可观测性**: Kernel 可以集中记录所有操作日志，生成完整的系统脉搏图。

## 6. 待办事项 (Action Items)

- [ ] 开发 `trinity.py` 核心框架。
- [ ] 迁移 `synapse.py` 功能至 `trinity cog` 模块。
- [ ] 迁移 `post_change_trigger.py` 功能至 `trinity exec` 模块。
- [ ] 集成 `governance_check.py` 至 `trinity gov` 模块。
- [ ] 更新 `SOUL.md` 冷启动协议，指向 `trinity sys boot`。

---
*Draft by @Worker-Antigravity*
