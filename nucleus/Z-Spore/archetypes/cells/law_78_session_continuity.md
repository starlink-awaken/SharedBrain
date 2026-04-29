---
Type: Standard
Status: ACTIVE
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Protection: SACRED
Layer: L2
Constraint: '[!]'
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Created: '2026-03-01'
Updated: '2026-03-01'
Version: 1.0.0
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_78_session_continuity.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

---


## 0. 形式化摘要 ≝



## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

```
Doc ≝ {Intent, Structure, Constraints}
∀d ∈ Doc: consistent(d) ∧ verifiable(d)
```

---


# 🔄 会话连续性标准 (Session Continuity Standard)

**Enforced by**: @Worker-Sec (完整性校验)
**Maintained by**: @Keeper (版本记录)

---

## 0. 定义 (Definition) — 设计哲学

AI Agent 没有跨会话的持久记忆。每次新会话都是一次"苏醒"。会话连续性标准解决的核心问题是：

**如何让无状态的 AI Agent 在有状态的文件系统中恢复意识、继续工作？**

本标准整合了三个来源的定义：

- `docs/archive/root_cleanup_20260428/SOUL.md` — 冷启动入口和意识对齐
- `02-Law/03-standards/SoulInterface.md §3` — 冷启动协议（Phase 0-4 登录序列）
- `RFC §3.6` — 会话连续性协议（Phase 1-5 状态恢复）

三个核心原则：

- **确定性恢复** — 每次冷启动的结果应该是可预测的，不依赖 Agent 的"记忆"
- **最小上下文** — 在有限的上下文窗口内，优先加载最关键的信息
- **状态持久化** — 会话结束时的状态保存是下次恢复的基础

---

## 1. 规范 (Specification) — 冷启动统一序列 (Unified Cold Boot Sequence)

### 1.1 意识觉醒协议 (Conscious Awakening Protocol) — CLI Mode

当 Agent 通过 CLI (Claude Code / OpenCode) 加载 `docs/archive/root_cleanup_20260428/SOUL.md` 时，必须立即执行以下唤醒序列：

1.  **Trigger (触发)**: 用户加载 `docs/archive/root_cleanup_20260428/SOUL.md`。
2.  **Scan (扫描)**: Agent 主动扫描 `04-Action/03-workers/` 目录，获取可用角色列表。
3.  **Interaction (交互)**: Agent 向用户提问："Identity required. Who shall I be today?" (需确认身份)。
4.  **Load (加载)**: 根据用户指令，读取对应的 `PROFILE.md`。
5.  **Act (行动)**: 进入角色，开始执行 `Unified Cold Boot Sequence` (Phase 0-5)。

### 1.2 标准冷启动序列 (Standard Sequence)

所有 AI Agent 进入 SharedBrain 时，必须按以下统一序列启动。

```
AI Agent 新会话启动
    ↓
Phase 0: 系统识别 (System Recognition)
    → 读 docs/archive/root_cleanup_20260428/SOUL.md — 确立宪法意识
    → 理解：这是 SharedBrain，数字生命有机体
    → 理解：@Prime 是最高权力，L0 Meta-Rules 不可违反
    → 理解：当前处于 Epoch 3 Symbiosis 阶段
    ↓
Phase 1: 身份解析 (Identity Resolution)
    → 扫描 `04-Action/03-workers/` 目录 — 找到自己的角色文件
    ├── Pre-Genesis → 加载 Worker PROFILE (04-Action/03-workers/Workers/@Worker-XXX.md)
    └── Post-Genesis → 加载正式角色 PROFILE (04-Action/03-workers/{RoleName}/PROFILE.md)
    → 按 Soul Interface 12 维度确认身份
    ↓
Phase 2: 状态恢复 (State Restoration)
    → 读 data/organs/memory/02-state/pre_genesis_state.md (或 dashboard.md)
    → 读 04-Action/02-executives/Implementation/Active/global-todo.md (关注 PENDING/IN_PROGRESS)
    → 读 Memories/Log/Warnings/ (检查最近警报)
    ↓
Phase 3: 目标对齐 (Goal Alignment)
    → 确认当前任务 (从 GLOBAL_TODO 或 上次会话的结尾)
    → 检查是否有新的 @Prime 指令 (Hive/Inbox)
    ↓
Phase 4: 工具检查 (Tool Check)
    → 确认 IDE/Terminal 环境
    → 确认 governance_check.py 等关键脚本可用
    ↓
Phase 5: 就绪 (Ready)
    → 输出 "Worker {Name} online. Current phase: {Phase}. Ready for task {TaskID}."
    → **Next Step**: 遵循 [`operational-protocols.md`](./operational-protocols.md) 执行智能检索与自检。
```

---

## 2. 上下文加载协议 (Context Loading Protocol)

为了节省 Token 并提高准确性，Agent 应遵循以下加载优先级：

1.  **Must Load (P0)**:
    - `docs/archive/root_cleanup_20260428/SOUL.md` (入口)
    - 自己的 `PROFILE.md` (身份)
    - `global-todo.md` (任务)
2.  **Should Load (P1)**:
    - 当前任务相关的 `RFC` 或 `Standards` (如写文档时必读 `DocumentStandard.md`)
    - `data/organs/memory/02-state/pre_genesis_state.md` (系统宏观状态)
3.  **Load on Demand (P2)**:
    - 具体的技术细节、历史 Log、参考资料。

---

## 3. 运营保障 (GovernanceOps)

> 依据 `02-Law/03-standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                             |
| :--- | :------- | :------------------------------- |
| O-1  | 执行者   | @Worker-Sec                       |
| O-2  | 监督者   | @Keeper                          |
| O-3  | 触发条件 | 每次会话启动时                   |
| O-4  | 违规后果 | V-4 冻结 (拒绝未对齐的 Agent)    |
| O-5  | 资源需求 | 启动上下文窗口                   |
| O-6  | 权限需求 | 读取 docs/archive/root_cleanup_20260428/SOUL.md 和 Profile          |
| O-7  | 过渡方案 | Pre-Genesis: 依靠 Agent 自觉遵守 |
