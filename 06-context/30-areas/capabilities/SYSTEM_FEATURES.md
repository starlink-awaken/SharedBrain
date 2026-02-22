---
Type: Knowledge
Status: ACTIVE
Version: 1.0
Owner: '@Prime'
Created: 2026-02-21
Layer: L3
---

# 🧠 SharedBrain System Features & Usage Guide (功能清单)

**SSOT**: This file is the Single Source of Truth for all operational features, CLI commands, and subsystems available to AI Agents in the SharedBrain ecosystem. 
**Mandate**: Every AI Agent MUST consult this document when they need to understand what capabilities exist, how to invoke them, or where to find related resources. This list must be continuously maintained and updated whenever new features are added.

---

## 📑 索引 (Index)

1. [🛠️ 核心交互工具 (Core CLI: `./brain`)](#1-核心交互工具-core-cli-brain)
2. [🧩 核心子系统 (Core Subsystems)](#2-核心子系统-core-subsystems)
3. [🤖 Agent 角色与工作流 (Agent Roles & Workflows)](#3-agent-角色与工作流-agent-roles--workflows)
4. [📚 知识与记忆管理 (Knowledge & Memory)](#4-知识与记忆管理-knowledge--memory)
5. [🛡️ 安全与免疫机制 (Security & Immune)](#5-安全与免疫机制-security--immune)
6. [🔄 维护协议 (Maintenance Protocol)](#6-维护协议-maintenance-protocol)

---

## 1. 🛠️ 核心交互工具 (Core CLI: `./brain`)

`./brain` 是系统的主入口，所有 Agent 和用户都可以通过它触发系统级操作。底层实现位于 `10-support/03-bridge/sharedbrain-interface.py`。

| 命令 (Command) | 功能描述 (Description) | 使用示例 (Usage Example) | 关联资源 (Links) |
| :--- | :--- | :--- | :--- |
| `ask` | 提问并将查询注入上下文总线，触发系统脉冲。 | `./brain ask "What is the status?"` | `08-infrastructure/02-systems/matrix` |
| `status` | 显示系统当前状态（ALIVE、成熟度、合规性等）。 | `./brain status` | `08-infrastructure/02-systems/dashboard` |
| `whoami` | 识别当前 Agent 载体和系统上下文（冷启动必备）。 | `./brain whoami` | `SOUL.md`, `AGENTS.md` |
| `context` | 提供目标文件的高效 Token 摘要，用于上下文修剪。 | `./brain context --target file.md` | `06-context/` |
| `sync-mind` | 保存/加载任务的逻辑快照，用于认知交接。 | `./brain sync-mind --save task1` | `07-memory/02-state/` |
| `recall` | 从知识库中进行语义召回。 | `./brain recall "architecture"` | `07-memory/03-vector/` |
| `learn` | 将新的学习内容持久化到长期记忆中。 | `./brain learn "New pattern..."` | `07-memory/06-learnings/` |
| `recap` | 总结最近的 N 个事件，以建立情境感知。 | `./brain recap --n 5` | `08-infrastructure/02-systems/EventSourcing` |
| `think` | 将易失性想法追加到缓冲区，以便自动持久化。 | `./brain think "Idea..."` | `06-context/06-ideas/` |
| `sudo` | 尝试临时提升权限（肾上腺素机制）。 | `./brain sudo --reason "emergency"` | `08-infrastructure/02-systems/governance` |
| `heal` | 手动触发针对某个事件的 S3 级别回滚。 | `./brain heal --event-id 123` | `08-infrastructure/02-systems/immune` |
| `sync` / `check` / `audit` | 运行治理同步、合规性检查和一致性审计。 | `./brain audit` | `08-infrastructure/02-systems/governance` |
| `immune` | 运行抗体扫描，保护系统免受异常修改。 | `./brain immune` | `08-infrastructure/02-systems/immune` |
| `health` | 检查突触 (Synapse) 的健康状态。 | `./brain health` | `08-infrastructure/02-systems/argus` |
| `visualize` | 生成矩阵图并更新仪表盘。 | `./brain visualize` | `08-infrastructure/02-systems/dashboard` |
| `capability` | 显示 SharedBrain 的能力矩阵。 | `./brain capability` | `06-context/30-areas/capabilities/` |
| `dream` | 运行梦境模式（后台整理或发散性思考）。 | `./brain dream` | `08-infrastructure/02-systems/evolution` |
| `bus` | 手动向 Context Bus 注入消息。 | `./brain bus --msg "Hello"` | `08-infrastructure/02-systems/matrix` |
| `evolve` | 运行进化引擎或提升脚本。 | `./brain evolve` | `08-infrastructure/02-systems/evolution` |
| `flow` | 运行神经流 (Neuroflow) 标准操作程序 (SOP)。 | `./brain flow --sop start` | `08-infrastructure/02-systems/phase3` |
| `graph` | 操作 Matrix 图谱（添加节点、边或分析因果）。 | `./brain graph recall --seed ID` | `08-infrastructure/02-systems/matrix` |
| `code` | 以 Code Mode 执行精密 Python 脚本。 | `./brain code --script "..."` | `10-support/03-bridge` |

---

## 2. 🧩 核心子系统 (Core Subsystems)

系统由多个高度解耦的子系统构成，位于 `08-infrastructure/02-systems/`。

*   **Cortex (皮层引擎)**: 包含 `genesis-cortex` 和 `hybrid-cortex`，负责核心推理和决策。支持 **Cache-Aware Prompting** 以优化性能。
*   **Memory / Matrix-Graph (记忆图谱)**: 负责关系型记忆存储与扩散激活检索。
*   **SkillForge (演化熔炉)**: 实现执行轨迹的自动化蒸馏，生成可遗传的策略基因 (`Gene`)。
*   **PARA Gardener (认知卫生)**: 自动化管理 `06-context/` 的 PARA 状态流转与认知冗余清理。
*   **Immune / Antibody (免疫系统)**: 扫描系统状态，防止恶意或不合规的修改。支持 S3 级别实时回滚。
*   **EventSourcing (事件溯源)**: 记录所有系统变更，支持原子级的 3PC（三阶段提交）事件日志。
*   **Evolution (进化引擎)**: 自主优化和完善系统模式。
*   **Governance & Security (治理与安全)**: 负责安全策略、合规性审计和系统同步。
*   **Matrix (矩阵)**: 负责符号化 RAG (Symbolic RAG) 和系统连贯性 (Coherence) 维护。
*   **Perception (感知系统)**: 主动感知 (Active Perception v2)，监控系统状态变化。
*   **Cronos (时间系统)**: 负责调度和时间相关的任务。
*   **Phase3 (集成管道)**: 负责集成测试和门控管道 (Gate Pipeline)。
*   **Dashboard (仪表盘)**: 生成 UI 和可视化报告。包含两个独立应用：
    *   **Ops Dashboard (`ui-1`)**: 负责系统监控、状态可视化和内部运维管理。
    *   **End-User WebUI (`ui-user`)**: 面向最终用户的交互界面，提供基于 SSE 的实时对话 (Conversational Chat) 和基于 RAG 的知识库检索 (Knowledge Base Retrieval) 能力。支持本地会话持久化 (Local Session Persistence)。
*   **Skillforge (技能熔炉)**: 管理和锻造 Agent 的能力矩阵。

---

## 3. 🤖 Agent 角色与工作流 (Agent Roles & Workflows)

系统支持多模型、多角色的 Agent 协同工作。详细矩阵见 `AGENTS.md`。

*   **Architect (架构师)**: 负责高层设计和规划。
*   **Gardener (园丁)**: 负责系统维护、重构和知识整理。
*   **Worker (工人)**: 负责具体的任务执行和代码编写（如 Antigravity）。

**工作流原则**:
1. 遇到复杂任务时，优先使用 `task()` 委托给专门的子 Agent（如 `deep`, `explore`, `librarian`）。
2. 始终保持 `GLOBAL_TODO.md` 和当前任务计划的同步。

---

## 4. 📚 知识与记忆管理 (Knowledge & Memory)

*   **短期记忆 (Context)**: 存放在 `06-context/`，包括当前会话、TODO、草稿等。
*   **长期记忆 (Memory)**: 存放在 `07-memory/`，包括学习记录 (`04-learnings`)、审计日志 (`05-audit`)、知识库 (`05-knowledge`)。
*   **操作方式**: 使用 `./brain learn` 记录新知识，使用 `./brain recall` 检索历史经验。

---

## 5. 🛡️ 安全与免疫机制 (Security & Immune)

*   **S4 硬件级隔离**: 核心文件受保护，未经授权不可修改。
*   **S3 实时可逆性**: 任何破坏性操作都会被记录在 `event_log.db` 中，可通过 `./brain heal` 随时回滚。
*   **合规性检查**: 提交代码前，必须确保通过 `./brain audit` 和 `./brain immune` 检查。

---

## 6. 🔄 维护协议 (Maintenance Protocol)

**致所有 AI Agent**:
当你在项目中开发了新的功能、添加了新的 CLI 命令、或者引入了新的核心子系统时，**你必须 (MUST)** 同步更新本文件 (`SYSTEM_FEATURES.md`)。
1. 在对应的章节添加新功能的描述。
2. 提供清晰的使用示例。
3. 关联到相关的代码或文档路径。
4. 确保索引 (Index) 保持最新。