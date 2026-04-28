---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 规格说明 (Specification): 深度项目治理与蜂群演进 (Deep Governance & Swarm Evolution)

## 1. 概述 (Overview)
本 Track 旨在实现 SharedBrain B-OS 的终极愿景场景：全覆盖、全深度的自动项目治理与执行。系统将具备从高层愿景解析、到角色动态生成与附身（Possession）、再到蜂群（Swarm）协作执行，最终完成复盘与经验固化（进化）的完整闭环能力。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 动态附身与角色注入 (Possession Mode)
- **Soul 注入**: 支持通过命令行（类似 `claude code`）或 API 读取 `soul` 文件，使 Agent 动态获得特定身份、约束和上下文。
- **CLI & Daemon 协同**: CLI 侧支持快速上下文切换，Daemon 侧维护持久化的角色注册表，确保任务执行期间身份的一致性。

### 2.2 愿景解析与治理 (D_Logos & IMS 协同)
- **愿景拆解**: 扩展 `Intent Metabolism System (IMS)` 并深度结合 `D_Logos`（文档与规范引擎）。系统能接收“愿景型指令”，自动输出：立项审批 -> 方案调研 -> 目标设定 -> 工作流机制。
- **组织架构生成**: 根据拆解的任务，动态定义需要的虚拟角色（如架构师、开发、测试），并映射到可用的底层执行结（Workers）。

### 2.3 蜂群协作与上下文传递 (Swarm via bos://)
- **突触链接**: 外部工具/Agent 通过 `bos://` 协议作为突触接入 B-OS，并被分配特定角色。
- **知识图谱共享**: 蜂群节点间的通信、进度同步和知识传递，完全基于现有的 `FactGraph` (D_Memory) 进行读写，实现无中心的态势感知。

### 2.4 复盘评价与长效演进 (Retrospective & Solidification)
- **多阶验收**: 引入 Master 角色机制，负责流程推进、任务监督与最终验收。
- **经验固化 (D_Genesis)**: 项目/周期结束后，执行复盘。将成功的工作流和代码模式提取为 `Z-Spore` Archetypes。
- **经济反馈 (D_Economy)**: 根据任务完成质量，动态调整参与 Agent/角色的权重与算力资源分配（Energy Ledger）。

## 3. 验收标准 (Acceptance Criteria)
- **场景跑通**: 用户仅输入一段宏大愿景指令并提供 `soul` 文件，系统能自动生成项目计划、启动多角色协作，并在全过程中通过 `bos_cli` 展示大盘进度。
- **跨角色通信**: 验证测试角色能够通过 `bos://` 协议正确读取开发角色写入 `FactGraph` 的实现细节并生成测试用例。
- **演化闭环**: 项目结束后，`Z-Spore` 目录下生成了新的组织架构或最佳实践原型（Archetype），且 `D_Economy` 的账本中反映了角色的权重变动。

## 4. 范围外 (Out of Scope)
- 暂不涉及实时流式语音交互的角色附身。
- 暂不涉及公网跨集群的拜占庭容错共识（假设所有接入的 Agent 均在受信的本地/局域网节点）。