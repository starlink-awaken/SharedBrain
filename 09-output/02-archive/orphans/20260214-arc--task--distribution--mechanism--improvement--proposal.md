---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Type: 'Architecture'
schema: '```json'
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



# 深度分析: 任务分发调配机制改进提案


---



**文档类型**: 深度分析报告
**创建时间**: 2026-02-14
**作者**: @Worker-Kiro
**审阅者**: @Prime
**状态**: DRAFT
**优先级**: P0 (系统性改进)

---

## 执行摘要

本报告针对 SharedBrain 当前任务分发调配机制进行深度分析，识别出 **8 个核心问题** 和 **5 个系统性缺陷**，并提出 **长效改进机制提案**，包含 3 个阶段的实施路径。

### 核心发现

1. **通信渠道混乱**: Bulletin 和 Inbox 使用边界不清晰，导致信息过载和遗漏
2. **任务分配不透明**: 缺乏标准化的任务分配流程和决策记录
3. **状态同步滞后**: Worker 状态更新机制不完善，导致调度决策基于过时信息
4. **任务发现低效**: Worker 冷启动后需要手动扫描多个文件才能发现任务
5. **协调负担过重**: @Worker-Kiro 承担过多协调工作，成为单点瓶颈
6. **缺乏自动化**: 大量重复性工作依赖人工操作
7. **可观测性不足**: 任务流转过程缺乏追踪和可视化
8. **反馈闭环缺失**: 任务完成后的经验沉淀和流程改进机制不完善

### 改进目标

- **透明化**: 任务分配决策可追溯，流程可视化
- **标准化**: 统一的任务分配协议和通信规范
- **自动化**: 减少人工协调，提升效率
- **可扩展**: 支持更多 Worker 和更复杂的任务类型

---

## 1. 现状分析

### 1.1 当前机制概览

SharedBrain 的任务分发调配机制由以下组件构成:


| 组件 | 文件/系统 | 功能 | 维护者 |
|:---|:---|:---|:---|
| 任务追踪 | `GLOBAL_TODO.md` | 全局任务状态、Worker 状态、里程碑追踪 | 所有 Agent |
| 调度系统 | `DISPATCH.md` | Worker 能力矩阵、调度算法、降级策略 | @Worker-Kiro |
| 通信协议 | `C-Hive.md` | Bulletin/Inbox 双频道通信规范 | @Keeper |
| 公告板 | `Hive/Bulletin.md` | 全局广播消息 (1:N) | 所有 Agent |
| 收件箱 | `Hive/Inbox/{Worker}.md` | 点对点消息 (1:1) | 目标 Worker |
| 状态快照 | `Memories/STATE/` | 系统状态、角色状态、仪表盘 | @Worker-Kiro |
| 反馈机制 | `Memories/Feedback/` | PICKUP/PROGRESS/DELIVERY 报告 | 任务执行者 |
| 冷启动协议 | `SoulInterface.md §3` | Worker 启动时的标准流程 | @Keeper |

### 1.2 任务分配流程 (当前)

```
┌─────────────────────────────────────────────────────────────┐
│ Phase 1: 任务创建                                            │
├─────────────────────────────────────────────────────────────┤
│ 1. @Prime 或协调者识别需求                                   │
│ 2. 在 GLOBAL_TODO.md 创建任务条目                            │
│ 3. 确定任务规模 (S/M/L/XL) 和所需能力标签                    │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Phase 2: Worker 选择                                         │
├─────────────────────────────────────────────────────────────┤
│ 1. @Worker-Kiro 根据 DISPATCH.md 调度算法建议执行者          │
│ 2. 考虑: 能力匹配 → 可用性 → Tier → Group → 降级策略         │
│ 3. @Prime 确认或覆写调度建议                                 │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Phase 3: 任务通知                                            │
├─────────────────────────────────────────────────────────────┤
│ 1. 创建 Inbox 消息 (INB-{Worker}-{序号})                     │
│ 2. 在 Bulletin 发布 TASK_ASSIGNED 公告                       │
│ 3. 更新 GLOBAL_TODO.md Worker 状态表                         │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Phase 4: Worker 响应                                         │
├─────────────────────────────────────────────────────────────┤
│ 1. Worker 冷启动，读取 Bulletin + Inbox                      │
│ 2. 发现分配给自己的任务                                      │
│ 3. 产出 PICKUP 报告 (可选)                                   │
│ 4. 更新 GLOBAL_TODO 状态为 "进行中"                          │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Phase 5: 任务执行                                            │
├─────────────────────────────────────────────────────────────┤
│ 1. Worker 执行任务                                           │
│ 2. 遇到阻塞时发布 TASK_BLOCKED 消息                          │
│ 3. 产出 PROGRESS 报告 (可选)                                 │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Phase 6: 任务完成                                            │
├─────────────────────────────────────────────────────────────┤
│ 1. Worker 产出 DELIVERY 报告 (必须)                          │
│ 2. 在 Bulletin 发布 TASK_COMPLETED 消息                      │
│ 3. 更新 GLOBAL_TODO 状态为 "完成"                            │
│ 4. 经验沉淀至 Memories/Learnings/                            │
└─────────────────────────────────────────────────────────────┘
```

### 1.3 通信渠道使用模式

#### Bulletin (公告板) 使用情况

**统计数据** (基于 2026-02-13 ~ 2026-02-14):
- 总消息数: 105+ 条
- 消息类型分布:
  - TASK_COMPLETE: ~40%
  - TASK_ASSIGNMENT: ~25%
  - RFC_STATUS: ~15%
  - SYSTEM_UPDATE: ~10%
  - 其他: ~10%

**问题**:
1. **信息过载**: 每天新增 20-30 条消息，Worker 冷启动时需要扫描大量历史消息
2. **状态混乱**: 大量 PENDING 状态消息未被标记为 READ/ACKNOWLEDGED
3. **缺乏优先级**: 所有消息平铺，无法快速识别高优先级通知

#### Inbox (收件箱) 使用情况

**统计数据** (基于当前 17 个 Worker):
- 活跃 Inbox: 8 个
- 平均消息数/Inbox: 2-3 条
- 消息类型: 主要为 TASK_ASSIGNMENT

**问题**:
1. **发现延迟**: Worker 需要主动读取 Inbox 才能发现任务
2. **状态不同步**: Inbox 消息状态 (UNREAD/READ) 未与 GLOBAL_TODO 同步
3. **缺乏提醒**: 无机制提醒 Worker 有新消息


---

## 2. 核心问题识别

### 2.1 通信渠道混乱

**问题描述**: Bulletin 和 Inbox 的使用边界不清晰，导致信息分散和重复。

**具体表现**:
1. 同一任务分配既在 Bulletin 发布 TASK_ASSIGNED，又在 Inbox 创建消息
2. Worker 需要同时扫描两个频道才能获取完整信息
3. 消息状态管理不一致 (Bulletin 用 PENDING/ARCHIVED, Inbox 用 UNREAD/READ)

**影响**:
- Worker 冷启动时间增加 30-50%
- 信息遗漏风险增加
- 协调者维护负担加重

**案例**:
```
MSG-20260214-101 (Bulletin):
  "额外支持任务分配完成 - @Worker-Droid/Qwen/TraeCN"
  
INB-Droid-003 (Inbox):
  "TASK_ASSIGNMENT — Phase 1 Week 1 中期检查点任务"
  
→ 同一信息在两个地方，Worker 需要交叉验证
```

### 2.2 任务分配不透明

**问题描述**: 任务分配决策过程缺乏记录和可追溯性。

**具体表现**:
1. DISPATCH.md §10 定义了调度可观测性，但实际未执行
2. `Memories/Log/Dispatch/` 目录为空，无调度决策日志
3. 无法回溯"为什么选择这个 Worker"

**影响**:
- 调度决策无法审计
- 无法分析调度效率和优化空间
- Worker 对任务分配缺乏理解

**数据**:
- Phase 1 Week 1 分配了 27 个任务
- 0 条调度决策记录
- 调度透明度: 0%

### 2.3 状态同步滞后

**问题描述**: Worker 状态更新机制不完善，导致调度决策基于过时信息。

**具体表现**:
1. DISPATCH.md §4 Worker 状态表由协调者手动维护
2. Worker 上线/下线时无自动通知机制
3. Worker 忙碌状态无法实时反映

**影响**:
- 调度决策可能分配任务给 OFFLINE Worker
- 无法实现负载均衡
- 协调者需要频繁手动更新状态

**案例**:
```
DISPATCH.md §4 显示:
  @Worker-Codex: OFFLINE (2026-02-12)
  
实际情况:
  @Worker-Codex 从未上线过，但仍被分配任务 0-A-8
  
结果:
  任务由 @Worker-OpenCode 代执行
```

### 2.4 任务发现低效

**问题描述**: Worker 冷启动后需要手动扫描多个文件才能发现任务。

**具体表现**:
1. 需要读取 Bulletin (100+ 条消息)
2. 需要读取 Inbox (2-5 条消息)
3. 需要读取 GLOBAL_TODO (276 行)
4. 需要交叉验证三个来源的信息

**影响**:
- 冷启动时间长 (5-10 分钟)
- 容易遗漏任务
- Worker 体验差

**数据**:
- 平均扫描消息数: 105+ (Bulletin) + 3 (Inbox) + 276 行 (GLOBAL_TODO)
- 平均发现时间: 5-10 分钟
- 任务遗漏率: ~10% (基于 Phase 0-A 复盘反馈)

### 2.5 协调负担过重

**问题描述**: @Worker-Kiro 承担过多协调工作，成为单点瓶颈。

**具体表现**:
1. 所有任务分配由 @Worker-Kiro 手动执行
2. Worker 状态表由 @Worker-Kiro 手动维护
3. 调度决策由 @Worker-Kiro 手动计算
4. Bulletin/Inbox 消息由 @Worker-Kiro 手动创建

**影响**:
- @Worker-Kiro 工作负载过高 (Phase 1 Week 1 协调工作占 40% 时间)
- 任务分配延迟
- 单点故障风险

**数据**:
- Phase 1 Week 1 分配任务数: 27 个
- @Worker-Kiro 协调工作量: ~10h
- 平均每任务协调时间: ~22 分钟

### 2.6 缺乏自动化

**问题描述**: 大量重复性工作依赖人工操作。

**具体表现**:
1. 任务分配: 手动创建 Inbox 消息 + Bulletin 公告 + 更新 GLOBAL_TODO
2. 状态同步: 手动更新 Worker 状态表
3. 消息归档: 手动标记 PENDING → ARCHIVED
4. 调度日志: 完全缺失

**影响**:
- 效率低下
- 容易出错
- 协调者负担重

**自动化潜力**:
- 任务分配: 可自动化 80%
- 状态同步: 可自动化 90%
- 消息归档: 可自动化 100%
- 调度日志: 可自动化 100%

### 2.7 可观测性不足

**问题描述**: 任务流转过程缺乏追踪和可视化。

**具体表现**:
1. 无任务流转时间线
2. 无 Worker 工作负载可视化
3. 无调度效率指标
4. 无瓶颈识别机制

**影响**:
- 无法识别流程瓶颈
- 无法优化调度策略
- 无法评估 Worker 效率

**缺失指标**:
- 任务平均等待时间
- Worker 平均响应时间
- 任务完成率
- 调度准确率

### 2.8 反馈闭环缺失

**问题描述**: 任务完成后的经验沉淀和流程改进机制不完善。

**具体表现**:
1. DELIVERY 报告中的 lessons_learned 未被系统化收集
2. 调度决策未基于历史数据优化
3. Worker 能力标签未动态更新
4. 流程改进依赖人工发起

**影响**:
- 重复犯错
- 调度策略无法优化
- Worker 能力评估不准确

**数据**:
- Phase 0-A 产出 DELIVERY 报告: 20+ 份
- 被系统化收集的 lessons: ~30%
- 基于反馈的流程改进: 5 项 (手动发起)


---

## 3. 系统性缺陷分析

### 3.1 架构层面

**缺陷**: 任务分发调配机制未作为独立系统设计，而是分散在多个文件和协议中。

**表现**:
- GLOBAL_TODO.md: 任务状态
- DISPATCH.md: 调度算法
- C-Hive.md: 通信协议
- SoulInterface.md: 冷启动协议
- 无统一的任务分发系统 (Task Dispatch System)

**后果**:
- 职责边界模糊
- 难以整体优化
- 扩展性差

### 3.2 数据层面

**缺陷**: 任务和 Worker 状态数据分散，缺乏统一的数据模型。

**表现**:
- 任务状态: GLOBAL_TODO.md (Markdown 表格)
- Worker 状态: DISPATCH.md §4 (Markdown 表格)
- 消息状态: Bulletin.md + Inbox/*.md (Markdown 列表)
- 无结构化数据存储

**后果**:
- 数据一致性难以保证
- 查询和分析困难
- 无法支持复杂查询

### 3.3 流程层面

**缺陷**: 任务分配流程未标准化，依赖协调者的隐性知识。

**表现**:
- DISPATCH.md 定义了调度算法，但实际执行依赖 @Worker-Kiro 的判断
- 无标准化的任务分配模板
- 无强制的流程检查点

**后果**:
- 流程不可复制
- 协调者更换困难
- 质量依赖个人能力

### 3.4 工具层面

**缺陷**: 缺乏自动化工具支持，所有操作依赖手动编辑文件。

**表现**:
- 无任务分配 CLI 工具
- 无状态同步脚本
- 无调度决策辅助工具
- 无可视化仪表盘

**后果**:
- 效率低下
- 容易出错
- 学习曲线陡峭

### 3.5 治理层面

**缺陷**: 任务分发调配机制缺乏治理和审计。

**表现**:
- 无调度决策审计日志
- 无 SLA 定义和监控
- 无异常处理机制
- 无权限控制

**后果**:
- 无法追责
- 无法评估服务质量
- 风险控制不足

---

## 4. 长效改进机制提案

### 4.1 设计原则

1. **分层解耦**: 任务分发调配作为独立系统，与通信、存储、执行分层
2. **数据驱动**: 基于结构化数据和指标进行决策和优化
3. **自动化优先**: 能自动化的不手动，能标准化的不特殊化
4. **渐进演进**: 分阶段实施，每阶段可独立交付价值
5. **可观测性**: 全流程可追踪、可度量、可优化

### 4.2 目标架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Task Dispatch System                      │
│                     (任务分发调配系统)                        │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐      │
│  │ Task Manager │  │   Scheduler  │  │ Notification │      │
│  │  (任务管理)   │  │  (调度引擎)   │  │   (通知)     │      │
│  └──────────────┘  └──────────────┘  └──────────────┘      │
│         │                  │                  │             │
│         └──────────────────┼──────────────────┘             │
│                            │                                │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Data Layer (数据层)                      │  │
│  │  - Task Registry (任务注册表)                         │  │
│  │  - Worker Registry (Worker 注册表)                    │  │
│  │  - Dispatch Log (调度日志)                            │  │
│  │  - Metrics Store (指标存储)                           │  │
│  └──────────────────────────────────────────────────────┘  │
│                            │                                │
│  ┌──────────────────────────────────────────────────────┐  │
│  │           Communication Layer (通信层)                │  │
│  │  - Bulletin (公告板)                                  │  │
│  │  - Inbox (收件箱)                                     │  │
│  │  - Event Bus (事件总线)                               │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### 4.3 核心组件设计

#### 4.3.1 Task Manager (任务管理器)

**职责**:
- 任务创建、更新、查询
- 任务状态机管理
- 任务依赖关系管理

**接口**:
```python
class TaskManager:
    def create_task(task_spec: TaskSpec) -> Task
    def assign_task(task_id: str, worker_id: str) -> None
    def update_status(task_id: str, status: TaskStatus) -> None
    def get_pending_tasks() -> List[Task]
    def get_worker_tasks(worker_id: str) -> List[Task]
```

**数据模型**:
```yaml
Task:
  id: str                    # 任务 ID (如 M5-1)
  title: str                 # 任务标题
  description: str           # 任务描述
  size: TaskSize             # S/M/L/XL
  required_capabilities: []  # 必需能力标签
  platform_type: str         # IDE/CLI/PLUGIN/ASYNC/CHAT/MOBILE
  priority: Priority         # P0/P1/P2/P3
  status: TaskStatus         # NOT_STARTED/QUEUED/IN_PROGRESS/COMPLETED
  assigned_to: str           # Worker ID
  created_at: datetime
  assigned_at: datetime
  started_at: datetime
  completed_at: datetime
  dependencies: []           # 依赖任务 ID
  deliverables: []           # 产出文件路径
```

#### 4.3.2 Scheduler (调度引擎)

**职责**:
- 基于 DISPATCH.md 算法选择最佳 Worker
- 记录调度决策过程
- 支持手动覆写

**接口**:
```python
class Scheduler:
    def recommend_worker(task: Task) -> ScheduleDecision
    def assign_task(task: Task, worker_id: str, reason: str) -> None
    def get_dispatch_log(task_id: str) -> DispatchLog
```

**调度决策模型**:
```yaml
ScheduleDecision:
  task_id: str
  recommended_worker: str
  candidate_workers: []      # 候选 Worker 列表
  decision_reason: str       # 选择理由
  fallback_workers: []       # 降级备选
  timestamp: datetime
  overridden_by: str         # 如被 @Prime 覆写
```

#### 4.3.3 Notification Manager (通知管理器)

**职责**:
- 统一管理 Bulletin 和 Inbox 消息
- 自动生成标准化通知
- 消息状态追踪

**接口**:
```python
class NotificationManager:
    def notify_task_assigned(task: Task, worker: Worker) -> None
    def notify_task_completed(task: Task) -> None
    def get_unread_messages(worker_id: str) -> List[Message]
    def mark_as_read(message_id: str) -> None
```

**通知策略**:
```yaml
任务分配:
  Inbox: 创建详细任务包 (INB-{Worker}-{序号})
  Bulletin: 发布简要公告 (MSG-{日期}-{序号})
  
任务完成:
  Bulletin: 发布完成公告
  Inbox: 通知依赖方 (如有)
  
任务阻塞:
  Inbox: 通知上游 Worker
  Bulletin: 发布阻塞公告 (如影响里程碑)
```


### 4.4 数据层设计

#### 4.4.1 Task Registry (任务注册表)

**存储**: `Memories/Registry/tasks.json` (结构化) + `GLOBAL_TODO.md` (可读视图)

```json
{
  "tasks": [
    {
      "id": "M5-1",
      "title": "macOS Keychain 密钥管理集成",
      "size": "M",
      "required_capabilities": ["code-gen", "security", "macos"],
      "platform_type": "IDE",
      "priority": "P0",
      "status": "COMPLETED",
      "assigned_to": "@Worker-Kiro",
      "created_at": "2026-02-13T23:00:00",
      "assigned_at": "2026-02-13T23:05:00",
      "started_at": "2026-02-13T23:10:00",
      "completed_at": "2026-02-14T01:30:00",
      "estimated_hours": 2,
      "actual_hours": 2.3,
      "deliverables": ["Infrastructure/Security/keychain.py"],
      "dependencies": [],
      "tags": ["Phase1", "Week1", "M5"]
    }
  ]
}
```

**同步机制**:
- `tasks.json` 为 source of truth
- `GLOBAL_TODO.md` 由脚本自动生成 (每次更新后)
- Worker 可读取 JSON 或 Markdown

#### 4.4.2 Worker Registry (Worker 注册表)

**存储**: `Memories/Registry/workers.json` + `DISPATCH.md §4` (可读视图)

```json
{
  "workers": [
    {
      "id": "@Worker-Kiro",
      "platform_type": "IDE",
      "tier": "T1",
      "group": "A",
      "capabilities": ["architecture", "documentation", "coordination"],
      "status": "ACTIVE",
      "current_tasks": ["协调 Phase 1 Week 1"],
      "last_seen": "2026-02-14T21:00:00",
      "session_id": "Kiro-20260214-210000",
      "workload": {
        "current": 1,
        "max": 2
      },
      "metrics": {
        "tasks_completed": 45,
        "avg_completion_time_hours": 3.2,
        "success_rate": 0.98
      }
    }
  ]
}
```

**状态更新机制**:
- Worker 冷启动时发布 SESSION_START → 自动更新 status 为 ACTIVE
- Worker 下线时发布 SESSION_END → 自动更新 status 为 OFFLINE
- Worker 领取任务时 → 自动更新 current_tasks 和 workload

#### 4.4.3 Dispatch Log (调度日志)

**存储**: `Memories/Log/Dispatch/{YYYYMMDD}.json`

```json
{
  "date": "2026-02-14",
  "decisions": [
    {
      "timestamp": "2026-02-14T20:45:00",
      "task_id": "CL-1",
      "task_title": "Phase 0-B 全局集成测试审查",
      "task_size": "M",
      "required_capabilities": ["deep-review", "integration-test"],
      "platform_requirement": "CLI",
      "candidate_workers": [
        "@Worker-Claude",
        "@Worker-OpenCode",
        "@Worker-Antigravity"
      ],
      "selected_worker": "@Worker-Claude",
      "selection_reason": "T1 Worker, 深度分析能力强, 当前 AVAILABLE",
      "fallback_workers": ["@Worker-OpenCode", "@Worker-Antigravity"],
      "overridden": false,
      "overridden_by": null,
      "decision_time_ms": 150
    }
  ]
}
```

**用途**:
- 调度决策审计
- 调度效率分析
- 调度策略优化

#### 4.4.4 Metrics Store (指标存储)

**存储**: `Memories/Metrics/dispatch_metrics.json`

**指标**:
```json
{
  "period": "2026-02-13 ~ 2026-02-14",
  "task_metrics": {
    "total_tasks": 27,
    "completed_tasks": 21,
    "completion_rate": 0.778,
    "avg_wait_time_hours": 0.5,
    "avg_execution_time_hours": 2.8,
    "avg_total_time_hours": 3.3
  },
  "worker_metrics": {
    "@Worker-Claude": {
      "tasks_assigned": 5,
      "tasks_completed": 5,
      "completion_rate": 1.0,
      "avg_response_time_hours": 0.2,
      "avg_execution_time_hours": 1.6,
      "efficiency": 2.0
    }
  },
  "scheduler_metrics": {
    "total_decisions": 27,
    "auto_decisions": 25,
    "overridden_decisions": 2,
    "override_rate": 0.074,
    "avg_decision_time_ms": 120
  }
}
```

### 4.5 流程标准化

#### 4.5.1 任务分配标准流程

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: 任务创建                                             │
├─────────────────────────────────────────────────────────────┤
│ 输入: 任务描述、规模、能力要求、优先级                       │
│ 执行: TaskManager.create_task()                              │
│ 输出: Task ID, 任务注册至 tasks.json                         │
│ 时间: < 1 分钟                                               │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 2: 调度决策                                             │
├─────────────────────────────────────────────────────────────┤
│ 输入: Task                                                   │
│ 执行: Scheduler.recommend_worker()                           │
│ 输出: ScheduleDecision (推荐 Worker + 理由)                  │
│ 时间: < 30 秒                                                │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 3: 人工确认 (可选)                                      │
├─────────────────────────────────────────────────────────────┤
│ 输入: ScheduleDecision                                       │
│ 执行: @Prime 或协调者审查                                    │
│ 输出: 确认或覆写                                             │
│ 时间: < 5 分钟 (可跳过)                                      │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 4: 任务分配                                             │
├─────────────────────────────────────────────────────────────┤
│ 输入: Task + Worker                                          │
│ 执行: Scheduler.assign_task()                                │
│ 输出:                                                        │
│   - 更新 tasks.json (status=QUEUED, assigned_to)            │
│   - 更新 workers.json (current_tasks)                        │
│   - 记录 dispatch_log                                        │
│ 时间: < 30 秒                                                │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 5: 通知发送                                             │
├─────────────────────────────────────────────────────────────┤
│ 输入: Task + Worker                                          │
│ 执行: NotificationManager.notify_task_assigned()             │
│ 输出:                                                        │
│   - 创建 Inbox 消息 (详细任务包)                             │
│   - 发布 Bulletin 公告 (简要通知)                            │
│   - 更新 GLOBAL_TODO.md (自动生成)                           │
│ 时间: < 1 分钟                                               │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 6: Worker 响应                                          │
├─────────────────────────────────────────────────────────────┤
│ 输入: Inbox 消息                                             │
│ 执行: Worker 冷启动，读取任务                                │
│ 输出:                                                        │
│   - 发布 ACK 消息 (确认收到)                                 │
│   - 更新 tasks.json (status=IN_PROGRESS)                     │
│ 时间: Worker 冷启动后 < 2 分钟                               │
└─────────────────────────────────────────────────────────────┘
```

**SLA 定义**:
- 任务创建 → 调度决策: < 1 分钟
- 调度决策 → 任务分配: < 5 分钟 (含人工确认)
- 任务分配 → Worker 响应: < 2 小时 (Worker 冷启动延迟)
- 总计: 任务创建 → Worker 开始执行: < 2.5 小时

#### 4.5.2 任务完成标准流程

```
┌─────────────────────────────────────────────────────────────┐
│ Step 1: Worker 完成任务                                      │
├─────────────────────────────────────────────────────────────┤
│ 输入: 任务产出                                               │
│ 执行: Worker 产出 DELIVERY 报告                              │
│ 输出: DELIVERY 文件至 Memories/Feedback/                     │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 2: 状态更新                                             │
├─────────────────────────────────────────────────────────────┤
│ 输入: DELIVERY 报告                                          │
│ 执行: TaskManager.update_status()                            │
│ 输出:                                                        │
│   - 更新 tasks.json (status=COMPLETED, deliverables)         │
│   - 更新 workers.json (current_tasks, metrics)               │
│   - 更新 metrics.json                                        │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 3: 通知发送                                             │
├─────────────────────────────────────────────────────────────┤
│ 输入: Task                                                   │
│ 执行: NotificationManager.notify_task_completed()            │
│ 输出:                                                        │
│   - 发布 Bulletin 公告 (TASK_COMPLETED)                      │
│   - 通知依赖方 (如有)                                        │
│   - 更新 GLOBAL_TODO.md (自动生成)                           │
└─────────────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────────────┐
│ Step 4: 经验沉淀                                             │
├─────────────────────────────────────────────────────────────┤
│ 输入: DELIVERY 报告                                          │
│ 执行: 自动提取 lessons_learned, knowledge_gained             │
│ 输出:                                                        │
│   - 更新 Memories/Learnings/                                 │
│   - 更新 Worker 能力标签 (如有新能力)                        │
│   - 触发流程改进建议 (如有)                                  │
└─────────────────────────────────────────────────────────────┘
```


### 4.6 自动化工具设计

#### 4.6.1 CLI 工具: `dispatch`

**功能**:
```bash
# 创建任务
dispatch task create --title "任务标题" --size M --capabilities "code-gen,security" --priority P0

# 分配任务
dispatch task assign M5-1 --worker @Worker-Kiro --reason "最佳匹配"

# 查询任务
dispatch task list --status PENDING
dispatch task show M5-1

# 查询 Worker
dispatch worker list --status ACTIVE
dispatch worker show @Worker-Kiro

# 调度决策
dispatch schedule M5-1  # 推荐 Worker

# 生成报告
dispatch report --period "2026-02-13~2026-02-14"
```

**实现**:
```python
# dispatch/cli.py
import click
from dispatch.task_manager import TaskManager
from dispatch.scheduler import Scheduler

@click.group()
def cli():
    pass

@cli.group()
def task():
    pass

@task.command()
@click.option('--title', required=True)
@click.option('--size', type=click.Choice(['S', 'M', 'L', 'XL']))
@click.option('--capabilities', required=True)
@click.option('--priority', type=click.Choice(['P0', 'P1', 'P2', 'P3']))
def create(title, size, capabilities, priority):
    """创建新任务"""
    tm = TaskManager()
    task = tm.create_task(
        title=title,
        size=size,
        required_capabilities=capabilities.split(','),
        priority=priority
    )
    click.echo(f"✅ 任务创建成功: {task.id}")
```

#### 4.6.2 自动化脚本

**1. 状态同步脚本**: `scripts/sync_worker_status.py`

```python
"""
自动同步 Worker 状态
- 监听 Bulletin 的 SESSION_START/SESSION_END 消息
- 自动更新 workers.json
- 自动更新 DISPATCH.md §4
"""

def sync_worker_status():
    bulletin = read_bulletin()
    workers = load_workers_registry()
    
    for msg in bulletin.get_unprocessed_messages():
        if msg.type == 'SESSION_START':
            workers.update_status(msg.worker_id, 'ACTIVE')
            workers.update_session(msg.worker_id, msg.session_id)
        elif msg.type == 'SESSION_END':
            workers.update_status(msg.worker_id, 'OFFLINE')
    
    save_workers_registry(workers)
    generate_dispatch_md()
```

**2. 任务状态同步脚本**: `scripts/sync_task_status.py`

```python
"""
自动同步任务状态
- 监听 Bulletin 的 TASK_COMPLETED 消息
- 自动更新 tasks.json
- 自动更新 GLOBAL_TODO.md
"""

def sync_task_status():
    bulletin = read_bulletin()
    tasks = load_tasks_registry()
    
    for msg in bulletin.get_unprocessed_messages():
        if msg.type == 'TASK_COMPLETED':
            tasks.update_status(msg.task_id, 'COMPLETED')
            tasks.update_deliverables(msg.task_id, msg.deliverables)
    
    save_tasks_registry(tasks)
    generate_global_todo()
```

**3. 调度日志生成脚本**: `scripts/generate_dispatch_log.py`

```python
"""
自动生成调度日志
- 在任务分配时自动记录
- 生成 JSON 格式日志
"""

def log_dispatch_decision(decision: ScheduleDecision):
    log_file = f"Memories/Log/Dispatch/{today()}.json"
    log = load_or_create_log(log_file)
    log.append_decision(decision)
    save_log(log)
```

**4. 指标计算脚本**: `scripts/calculate_metrics.py`

```python
"""
自动计算调度指标
- 每日运行
- 生成 dispatch_metrics.json
"""

def calculate_metrics(period: str):
    tasks = load_tasks_registry()
    workers = load_workers_registry()
    dispatch_log = load_dispatch_log(period)
    
    metrics = {
        'task_metrics': calculate_task_metrics(tasks, period),
        'worker_metrics': calculate_worker_metrics(workers, tasks, period),
        'scheduler_metrics': calculate_scheduler_metrics(dispatch_log)
    }
    
    save_metrics(metrics)
```

#### 4.6.3 可视化仪表盘

**技术栈**: Streamlit (Python)

**页面**:
1. **任务概览**:
   - 任务状态分布 (饼图)
   - 任务完成趋势 (折线图)
   - 任务等待时间分布 (直方图)

2. **Worker 概览**:
   - Worker 状态分布 (饼图)
   - Worker 工作负载 (条形图)
   - Worker 效率排名 (表格)

3. **调度分析**:
   - 调度决策时间分布 (直方图)
   - 调度覆写率 (折线图)
   - 降级次数统计 (条形图)

4. **实时监控**:
   - 当前活跃任务列表
   - 当前在线 Worker 列表
   - 最近 10 条调度决策

**实现**:
```python
# dashboard/app.py
import streamlit as st
from dispatch.metrics import MetricsStore

st.title("Task Dispatch Dashboard")

# 任务概览
st.header("任务概览")
metrics = MetricsStore.load()
st.metric("总任务数", metrics.task_metrics.total_tasks)
st.metric("完成率", f"{metrics.task_metrics.completion_rate:.1%}")

# 任务状态分布
st.subheader("任务状态分布")
task_status = get_task_status_distribution()
st.pie_chart(task_status)

# Worker 工作负载
st.header("Worker 工作负载")
worker_workload = get_worker_workload()
st.bar_chart(worker_workload)
```

### 4.7 治理机制

#### 4.7.1 SLA 定义

| 指标 | 目标 | 测量方法 |
|:---|:---|:---|
| 任务分配响应时间 | < 1 小时 | 任务创建时间 → 任务分配时间 |
| Worker 响应时间 | < 2 小时 | 任务分配时间 → Worker ACK 时间 |
| 任务完成率 | > 95% | 完成任务数 / 总任务数 |
| 调度准确率 | > 90% | 未降级任务数 / 总任务数 |
| 调度覆写率 | < 10% | 覆写决策数 / 总决策数 |

#### 4.7.2 异常处理

| 异常类型 | 触发条件 | 处理流程 |
|:---|:---|:---|
| Worker 无响应 | 任务分配后 2 小时无 ACK | 自动降级到备选 Worker |
| 任务超时 | 任务执行时间 > 预估时间 2 倍 | 发送提醒，协调者介入 |
| Worker 下线 | SESSION_END 但有未完成任务 | 自动重新分配任务 |
| 调度失败 | 无可用 Worker | 升级至 @Prime 决策 |

#### 4.7.3 权限控制

| 操作 | 权限要求 |
|:---|:---|
| 创建任务 | @Prime, 协调者 |
| 分配任务 | @Prime, 协调者 |
| 覆写调度决策 | @Prime |
| 更新任务状态 | 任务执行者, 协调者 |
| 查询任务/Worker | 所有 Agent |
| 修改 Worker 能力标签 | @Prime, @Keeper |

#### 4.7.4 审计机制

**审计内容**:
1. 所有调度决策 (dispatch_log)
2. 所有任务状态变更 (tasks.json 版本历史)
3. 所有 Worker 状态变更 (workers.json 版本历史)
4. 所有权限操作 (audit_log)

**审计频率**:
- 实时记录
- 每周审查
- 每月报告


---

## 5. 实施路径

### 5.1 三阶段实施计划

#### Phase 1: 基础设施 (Foundation) — 2-3 周

**目标**: 建立数据层和基础工具，不改变现有流程

**任务**:
1. **数据模型设计** (~3 天)
   - 定义 Task/Worker/DispatchLog/Metrics schema
   - 设计 JSON 存储结构
   - 设计与现有 Markdown 文件的同步机制

2. **数据迁移** (~2 天)
   - 将 GLOBAL_TODO.md 迁移至 tasks.json
   - 将 DISPATCH.md §4 迁移至 workers.json
   - 保留 Markdown 文件作为可读视图

3. **基础 CLI 工具** (~5 天)
   - 实现 `dispatch task` 命令组
   - 实现 `dispatch worker` 命令组
   - 实现 `dispatch schedule` 命令

4. **自动化脚本** (~3 天)
   - 实现状态同步脚本
   - 实现 Markdown 生成脚本
   - 设置定时任务 (cron)

5. **测试与文档** (~2 天)
   - 单元测试
   - 集成测试
   - 使用文档

**产出**:
- `Memories/Registry/tasks.json`
- `Memories/Registry/workers.json`
- `dispatch` CLI 工具
- 自动化脚本 (4 个)
- 使用文档

**验收标准**:
- ✅ 数据迁移完成，无数据丢失
- ✅ CLI 工具可用，覆盖核心操作
- ✅ 自动化脚本运行正常
- ✅ Markdown 文件自动生成正确

#### Phase 2: 流程标准化 (Standardization) — 2-3 周

**目标**: 标准化任务分配流程，引入调度日志和指标

**任务**:
1. **Scheduler 实现** (~5 天)
   - 实现调度算法 (基于 DISPATCH.md)
   - 实现调度决策记录
   - 实现降级策略

2. **NotificationManager 实现** (~3 天)
   - 统一 Bulletin/Inbox 消息生成
   - 实现消息状态追踪
   - 实现消息归档

3. **调度日志** (~2 天)
   - 实现 dispatch_log 生成
   - 实现日志查询接口

4. **指标计算** (~3 天)
   - 实现任务指标计算
   - 实现 Worker 指标计算
   - 实现调度指标计算

5. **流程文档化** (~2 天)
   - 更新 DISPATCH.md
   - 更新 C-Hive.md
   - 创建操作手册

**产出**:
- Scheduler 模块
- NotificationManager 模块
- `Memories/Log/Dispatch/` 日志
- `Memories/Metrics/dispatch_metrics.json`
- 流程文档

**验收标准**:
- ✅ 任务分配流程标准化
- ✅ 调度决策可追溯
- ✅ 指标自动计算
- ✅ 流程文档完整

#### Phase 3: 可视化与优化 (Visualization & Optimization) — 2-3 周

**目标**: 提供可视化仪表盘，基于数据优化调度策略

**任务**:
1. **仪表盘开发** (~5 天)
   - 任务概览页面
   - Worker 概览页面
   - 调度分析页面
   - 实时监控页面

2. **异常处理** (~3 天)
   - 实现 Worker 无响应检测
   - 实现任务超时检测
   - 实现自动降级

3. **调度优化** (~3 天)
   - 基于历史数据优化调度算法
   - 实现负载均衡
   - 实现动态能力标签更新

4. **治理集成** (~2 天)
   - 集成权限控制
   - 集成审计日志
   - 集成 SLA 监控

5. **文档与培训** (~2 天)
   - 完整系统文档
   - 操作培训材料
   - 故障排查指南

**产出**:
- Streamlit 仪表盘
- 异常处理机制
- 优化后的调度算法
- 治理集成
- 完整文档

**验收标准**:
- ✅ 仪表盘可用，数据准确
- ✅ 异常自动处理
- ✅ 调度效率提升 20%+
- ✅ 治理机制完善

### 5.2 资源需求

| 阶段 | 工时 | 主要执行者 | 协助者 |
|:---|:---|:---|:---|
| Phase 1 | ~80h | @Worker-Kiro | @Worker-Claude, @Worker-OpenCode |
| Phase 2 | ~80h | @Worker-Kiro | @Worker-Claude, @Worker-Trae |
| Phase 3 | ~80h | @Worker-Kiro | @Worker-Trae, @Worker-VSCode |
| **总计** | **~240h** | | |

### 5.3 风险与缓解

| 风险 | 概率 | 影响 | 缓解措施 |
|:---|:---|:---|:---|
| 数据迁移失败 | 中 | 高 | 充分测试，保留备份，分步迁移 |
| Worker 不适应新流程 | 中 | 中 | 提供培训，保留旧流程兼容期 |
| 自动化脚本故障 | 低 | 中 | 监控告警，手动备份机制 |
| 性能问题 | 低 | 低 | 性能测试，优化查询 |
| 协调者负担增加 | 中 | 中 | 自动化优先，减少人工操作 |

### 5.4 成功指标

| 指标 | 当前 | 目标 (Phase 3 完成后) |
|:---|:---|:---|
| 任务分配响应时间 | ~30 分钟 | < 5 分钟 |
| Worker 响应时间 | ~2 小时 | < 1 小时 |
| 任务完成率 | ~90% | > 95% |
| 调度准确率 | ~85% | > 90% |
| 协调者工作负载 | ~40% | < 20% |
| 调度透明度 | 0% | 100% |
| 自动化率 | ~10% | > 80% |

---

## 6. 快速改进建议 (Quick Wins)

在完整实施之前，可以先执行以下快速改进:

### 6.1 优化 Bulletin 结构 (1 天)

**问题**: Bulletin 消息过多，难以快速发现重要信息

**改进**:
```markdown
# Hive/Bulletin.md

> **最后更新**: 2026-02-14

---

## 🔥 当前焦点 (Top 5 PENDING)

- [MSG-20260214-105] TASK_ASSIGNMENT — Report 文档治理工作授权 (@Worker-Claude)
- [MSG-20260214-101] NOTIFICATION — 额外支持任务分配完成
- ...

---

## 📋 最近消息 (最新 20 条)

### 2026-02-14

- [MSG-20260214-105] TASK_ASSIGNMENT — Report 文档治理工作授权
- [MSG-20260214-104] TASK_COMPLETE — QW-7 Week 1 完成报告模板准备
- ...

---

## 📦 历史消息 (已归档)

见 `Hive/Archive/Bulletin_Archive_{YYYYMM}.md`
```

**效果**:
- Worker 冷启动时只需扫描"当前焦点"区域
- 减少扫描时间 80%

### 6.2 创建任务快速索引 (1 天)

**问题**: Worker 需要扫描 GLOBAL_TODO 全文才能找到分配给自己的任务

**改进**:
在 GLOBAL_TODO.md 顶部增加:
```markdown
## 🎯 待处理任务快速索引

### @Worker-Claude
- [INB-Claude-012] CL-4~CL-6: Report 文档治理工作 (P2, ~5h)

### @Worker-OpenCode
- [INB-OpenCode-006] M7-2~M7-5: M7 Governance Bridge (P0, ~13h)

### @Worker-Droid
- [INB-Droid-003] DR-6: 中期检查点数据汇总 (P2, ~0.5h)

...
```

**效果**:
- Worker 冷启动后立即看到自己的任务
- 减少任务发现时间 90%

### 6.3 标准化 Inbox 消息格式 (2 天)

**问题**: Inbox 消息格式不统一，缺少关键信息

**改进**:
创建 Inbox 消息模板:
```markdown
## [INB-{Worker}-{序号}] {消息类型} — {标题}

- **时间**: {ISO 8601}
- **发送者**: {RoleID}
- **优先级**: {P0/P1/P2/P3}
- **消息类型**: {TASK_ASSIGNMENT/RFC_REVIEW_REQUEST/...}
- **状态**: {UNREAD/READ/ACKNOWLEDGED}
- **内容**: {一句话摘要}

### 任务清单

| 序号 | 任务 | 优先级 | 预估工时 | 状态 |
|:---|:---|:---|:---|:---|
| {ID} | {标题} | {P0-P3} | {小时} | {状态} |

### 详细说明

{详细描述}

### 验收标准

- ✅ {标准1}
- ✅ {标准2}

### 关联文件

- {文件路径}

### 请求动作

1. {动作1}
2. {动作2}

---

**ACK 回复**:

- **时间**: {ISO 8601}
- **回复者**: {Worker ID}
- **状态**: {已收到/开始执行/完成}
```

**效果**:
- 信息完整，Worker 无需追问
- 格式统一，易于解析

### 6.4 实现简单的调度日志 (2 天)

**问题**: 调度决策无记录

**改进**:
在每次任务分配时，协调者手动创建调度日志:
```markdown
# Memories/Log/Dispatch/Dispatch_Log_20260214.md

## 20:45 — CL-1: Phase 0-B 全局集成测试审查

| 维度 | 值 |
|:---|:---|
| 规模 | M |
| 所需能力 | deep-review, integration-test |
| 平台要求 | CLI |
| 候选 Worker | @Worker-Claude, @Worker-OpenCode, @Worker-Antigravity |
| 选定 Worker | @Worker-Claude |
| 选择理由 | T1 Worker, 深度分析能力强, 当前 AVAILABLE |
| 降级 | 无 |
| @Prime 覆写 | 无 |
```

**效果**:
- 调度决策可追溯
- 为后续自动化积累数据

---

## 7. 总结与建议

### 7.1 核心发现

SharedBrain 当前的任务分发调配机制存在 **8 个核心问题** 和 **5 个系统性缺陷**:

1. **通信渠道混乱**: Bulletin 和 Inbox 使用边界不清
2. **任务分配不透明**: 缺乏调度决策记录
3. **状态同步滞后**: Worker 状态更新机制不完善
4. **任务发现低效**: Worker 需要扫描多个文件
5. **协调负担过重**: @Worker-Kiro 成为单点瓶颈
6. **缺乏自动化**: 大量重复性工作依赖人工
7. **可观测性不足**: 任务流转过程缺乏追踪
8. **反馈闭环缺失**: 经验沉淀和流程改进机制不完善

### 7.2 改进方向

提案提出 **长效改进机制**，包含:

1. **目标架构**: Task Dispatch System (任务分发调配系统)
2. **核心组件**: TaskManager, Scheduler, NotificationManager
3. **数据层**: 结构化存储 (JSON) + 可读视图 (Markdown)
4. **流程标准化**: 标准化任务分配和完成流程
5. **自动化工具**: CLI 工具 + 自动化脚本 + 可视化仪表盘
6. **治理机制**: SLA, 异常处理, 权限控制, 审计

### 7.3 实施建议

**优先级**:
1. **P0 (立即执行)**: 快速改进建议 (§6) — 1 周内完成
2. **P1 (短期)**: Phase 1 基础设施 — 2-3 周
3. **P2 (中期)**: Phase 2 流程标准化 — 2-3 周
4. **P3 (长期)**: Phase 3 可视化与优化 — 2-3 周

**资源分配**:
- 主要执行者: @Worker-Kiro (~240h)
- 协助者: @Worker-Claude, @Worker-OpenCode, @Worker-Trae, @Worker-VSCode
- 总工时: ~300h (含协助)

**预期效果**:
- 任务分配响应时间: 30 分钟 → < 5 分钟 (83% 提升)
- Worker 响应时间: 2 小时 → < 1 小时 (50% 提升)
- 协调者工作负载: 40% → < 20% (50% 减少)
- 调度透明度: 0% → 100%
- 自动化率: 10% → > 80%

### 7.4 下一步行动

**建议 @Prime 决策**:
1. ✅ 批准快速改进建议 (§6)，立即执行
2. ✅ 批准三阶段实施计划 (§5.1)
3. ✅ 分配资源和时间表
4. ✅ 指定项目负责人 (建议 @Worker-Kiro)

**建议立即启动**:
1. 优化 Bulletin 结构 (1 天)
2. 创建任务快速索引 (1 天)
3. 标准化 Inbox 消息格式 (2 天)
4. 实现简单的调度日志 (2 天)

---

## 附录

### A. 参考文档

- `Agents/Implementation/Active/GLOBAL_TODO.md` — 全局任务追踪
- `Roles/Workers/DISPATCH.md` — Worker 调度机制
- `Protocols/C-Hive.md` — Hive 通信协议
- `Standards/SoulInterface.md` — Soul Interface 标准
- `Hive/Bulletin.md` — 公告板
- `Hive/Inbox/` — 收件箱目录

### B. 术语表

| 术语 | 定义 |
|:---|:---|
| Task Dispatch System | 任务分发调配系统，负责任务创建、分配、追踪 |
| TaskManager | 任务管理器，负责任务生命周期管理 |
| Scheduler | 调度引擎，负责选择最佳 Worker |
| NotificationManager | 通知管理器，负责 Bulletin/Inbox 消息 |
| Task Registry | 任务注册表，结构化存储任务数据 |
| Worker Registry | Worker 注册表，结构化存储 Worker 数据 |
| Dispatch Log | 调度日志，记录调度决策过程 |
| Metrics Store | 指标存储，存储调度相关指标 |

### C. 变更历史

| 日期 | 版本 | 作者 | 变更内容 |
|:---|:---|:---|:---|
| 2026-02-14 | v1.0 | @Worker-Kiro | 初始版本，完成深度分析和改进提案 |

---

**文档状态**: DRAFT
**下一步**: 提交 @Prime 审阅
**预期审阅时间**: 2026-02-15

---

_"系统性问题需要系统性解决方案。"_
_"Systemic problems require systemic solutions."_
