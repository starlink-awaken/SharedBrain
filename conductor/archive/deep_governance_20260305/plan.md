---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): 深度项目治理与蜂群演进

## Phase 1: 灵魂注入与态势感知 (Possession & Holographic Dashboard)
*遵循原则：统一与收敛。复用现有的 TUI 和 Daemon 鉴权机制。*
- [ ] Task: 定义 `Soul` 配置文件 Schema，扩展 `nucleus/interfaces/role.py` 的现有结构，使其支持动态特征。
- [ ] Task: 在 `bos_cli` 现有的会话管理器中实装 `/possess <path_to_soul>` 命令，实现无缝的终端上下文切换。
- [ ] Task: 在 `bos_daemon` 中复用并扩展目前的 `SessionManager`，建立有状态的身份注册表（Identity Registry）。
- [ ] Task: 升级基于 Textual/Plotext 的现存 Dashboard，接入 `Soul` 状态视图与当前项目的 Symphony 进度。
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 灵魂注入与态势感知' (Protocol in workflow.md)

## Phase 2: 愿景代谢与分形拆解 (Vision Metabolism & Fractal Breakdown) [checkpoint: 9bc1a51]
*遵循原则：分形与自举。深度融合 D-Logos 与现有的 IMS。*
- [x] Task: 扩展 `Intent Metabolism System (IMS)`，复用其 IntentParticle 逻辑，实现顶层 `VisionParticle` 的解析。 [9bc1a51]
- [x] Task: 对接 `D-Logos` 的元演化能力（MetaEvolve），将 `VisionParticle` 自动展开为分形的 `Symphony` 任务流（立项->架构->实现）。 [9bc1a51]
- [x] Task: 升级 `SemanticOrchestrator`，使其能根据展开的任务 DAG，利用现有的 `CapabilityMatcher` 动态分化和招募虚拟角色（Role 分化）。 [9bc1a51]
- [x] Task: Conductor - User Manual Verification 'Phase 2: 愿景代谢与分形拆解' (Protocol in workflow.md) [9bc1a51]

## Phase 3: 蜂群协同与图谱耦合 (Swarm Symphony & FactGraph Coupling) [checkpoint: f7d9948]
*遵循原则：统一与易扩展。强制通过物理沙盒膜和结构化黑板通信。*
- [x] Task: 基于现有的 `Symphony Protocol` (Anchoring, Scaffolding, Implementation, Polishing) 引入 `Master` 角色机制用于流程推进。 [f7d9948]
- [x] Task: 强化 `D-Memory` 的 `FactGraph`，实现异步通信契约：强制所有 Worker 角色将中间产物、经验和错误写入图谱（取代点对点聊天）。 [f7d9948]
- [x] Task: 升级 `bos://` 路由协议（结合最近完成 of P2P Neural Net），允许通过突触接入的外部 Agent 携带 `Soul` 令牌直接调用 B-OS 的器官。 [f7d9948]
- [x] Task: Conductor - User Manual Verification 'Phase 3: 蜂群协同与图谱耦合' (Protocol in workflow.md) [f7d9948]

## Phase 4: 复盘、固化与回溯 (Retrospective, Evolution & Time-Travel) [checkpoint: 616af3e]
*遵循原则：突变、进化与回溯。复用 D-Genesis, D-Economy 和 Git Worktree。*
- [x] Task: 扩展 `B-OS Arena` 的复盘机制，在 Symphony 完成时，触发基于图谱事实的全局审议（Final Review）。 [616af3e]
- [x] Task: 复用 `D-Genesis` 的 `AutonomousEvolver`，将成功跑通的临时角色设定与架构规范抽取为 `Z-Spore` 下的静态 Archetype（知识固化）。 [616af3e]
- [x] Task: 联动 `D-Economy`，基于 `EnergyLedger` 自动调整表现优异角色的权重参数。 [616af3e]
- [x] Task: 结合 `Git Worktree`，确保在任何错误纠正阶段能够执行时间旅行（Time-Travel）回溯，保持系统完备性。 [616af3e]
- [x] Task: Conductor - User Manual Verification 'Phase 4: 复盘、固化与回溯' (Protocol in workflow.md) [616af3e]

## Phase: Review Fixes
- [x] Task: Apply review suggestions [2ed45f3]
