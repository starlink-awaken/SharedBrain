---
Type: Knowledge
Status: ACTIVE
Version: '1.1'
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Created: '2026-02-15'
Updated: '2026-02-16'
Layer: L4
Constraint: STRICT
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



# 🔄 会话连续性标准 (Session Continuity Standard)

**Enforced by**: @GM Patrol (完整性校验)
**Maintained by**: @Keeper (版本记录)

---

## 0. 定义 (Definition) — 设计哲学

AI Agent 没有跨会话的持久记忆。每次新会话都是一次"苏醒"。会话连续性标准解决的核心问题是：

**如何让无状态的 AI Agent 在有状态的文件系统中恢复意识、继续工作？**

本标准整合了三个来源的定义：

- `SOUL.md` — 冷启动入口和意识对齐
- `Standards/SoulInterface.md §3` — 冷启动协议（Phase 0-4 登录序列）
- `RFC §3.6` — 会话连续性协议（Phase 1-5 状态恢复）

三个核心原则：

- **确定性恢复** — 每次冷启动的结果应该是可预测的，不依赖 Agent 的"记忆"
- **最小上下文** — 在有限的上下文窗口内，优先加载最关键的信息
- **状态持久化** — 会话结束时的状态保存是下次恢复的基础

---

## 1. 规范 (Specification) — 冷启动统一序列 (Unified Cold Boot Sequence)

所有 AI Agent 进入 SharedBrain 时，必须按以下统一序列启动。本序列是 Soul Interface §3.1 的权威参考。

```
AI Agent 新会话启动
    ↓
Phase 0: 系统识别 (System Recognition)
    → 读 SOUL.md Part I — 意识对齐
    → 理解：这是 SharedBrain，不是普通项目
    → 理解：@Prime 是最高权力，META_RULES 不可违反
    → 理解：当前阶段（Pre-Genesis / Post-Genesis）
    ↓
Phase 1: 身份解析 (Identity Resolution)
    → 读 SOUL.md Part II — 找到自己的角色
    ├── Pre-Genesis → 加载 Worker PROFILE (Roles/Workers/@Worker-XXX.md)
    └── Post-Genesis → 加载正式角色 PROFILE (Roles/{RoleName}/PROFILE.md)
    → 按 Soul Interface 12 维度确认身份
    ↓
Phase 2: 状态恢复 (State Restoration)
    → 读 Memories/STATE/pre_genesis_state.md (或 dashboard.md)
    → 读 Agents/Implementation/Active/GLOBAL_TODO.md (关注 PENDING/IN_PROGRESS)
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
```

---

### 1.1 热启动序列 (Hot Start) — 示例

当会话因中断或上下文耗尽需要恢复时，允许使用热启动序列以降低成本：

1. 读取 `SOUL.md` 与本文件 §1（只读关键规则）
2. 读取 `07-memory/04-state/pre-genesis-state.md`（或 `dashboard.md`）
3. 读取 `05-actors/04-tasks/global-todo.md`（仅“当前焦点”区）
4. 读取 `08-infrastructure/01-hive/bulletin.md`（PENDING 消息）
5. 读取个人 Inbox（如 `08-infrastructure/01-hive/Inbox/worker--{name}.md`）
6. 恢复上次任务 → 进入 Phase 3/4

**注意**: 热启动仅在“任务中断/上下文耗尽”场景适用，首次进入系统必须执行完整 Phase 0-5。

---

## 2. 上下文加载协议 (Context Loading Protocol)

为了节省 Token 并提高准确性，Agent 应遵循以下加载优先级：

1.  **Must Load (P0)**:
    - `SOUL.md` (入口)
    - 自己的 `PROFILE.md` (身份)
    - `GLOBAL_TODO.md` (任务)
2.  **Should Load (P1)**:
    - 当前任务相关的 `RFC` 或 `Standards` (如写文档时必读 `DocumentStandard.md`)
    - `Memories/STATE/pre_genesis_state.md` (系统宏观状态)
3.  **Load on Demand (P2)**:
    - 具体的技术细节、历史 Log、参考资料。

---

### 2.1 状态快照字段 (Pre-Genesis)

状态快照必须包含以下最小字段，以支撑恢复、告警与中断协同：

| 字段 | 说明 |
|:---|:---|
| `last_session_id` | 上次会话标识 |
| `active_tasks` | 当前进行中任务列表 |
| `pending_interrupts` | 未完成中断列表（与中断系统对齐） |
| `warnings_recent` | 最近警报索引（对应 `07-memory/Log/Warnings/`） |
| `last_deliverables` | 最近交付索引 |
| `blockers` | 当前阻塞项 |

**兼容性要求**: 中断系统使用 `pending_interrupts` 字段；警报机制使用 `warnings_recent` 字段。

---

## 3. 运营保障 (GovernanceOps)

> 依据 `Standards/GovernanceOps.md` §1 运营保障清单

| #    | 维度     | 声明                             |
| :--- | :------- | :------------------------------- |
| O-1  | 执行者   | @GM Patrol                       |
| O-2  | 监督者   | @Keeper                          |
| O-3  | 触发条件 | 每次会话启动时                   |
| O-4  | 违规后果 | V-4 冻结 (拒绝未对齐的 Agent)    |
| O-5  | 资源需求 | 启动上下文窗口                   |
| O-6  | 权限需求 | 读取 SOUL.md 和 Profile          |
| O-7  | 过渡方案 | Pre-Genesis: 依靠 Agent 自觉遵守 |

---

## 4. 任务恢复最佳实践 (Task Recovery)

1. **先确认阻塞与中断**：若 `pending_interrupts` 非空，优先处理中断。  
2. **只恢复一个任务**：避免并行恢复导致上下文混乱。  
3. **补齐证据链**：恢复后先检查该任务的 DELIVERY/PROGRESS 记录。  
4. **必要时热启动**：严格按 §1.1 热启动序列，避免跳步。  
5. **记录恢复动作**：如有变更写入相关反馈或日志，便于审计。  
