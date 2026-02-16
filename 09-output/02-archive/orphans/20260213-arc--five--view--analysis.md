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



# SharedBrain 五视图架构分析报告


---



> **项目**: SharedBrain — 宪政化的个人 AI 基础设施
> **分析日期**: 2026-02-13
> **分析方法**: 五视图架构分析（逻辑视图、开发视图、进程视图、物理视图、数据视图）
> **执行**: PAI Agent Teams (5 并行 Agent)

---

## 执行摘要

SharedBrain 是一个独特的**数字生命体系**，采用"Local First"架构，完全基于 Markdown 文件系统构建，无需数据库依赖。它通过文件系统模拟了完整的治理架构，实现了多 AI Agent 的异步协作。

**核心架构特征**：
- 五层架构 (L0-L4) + 保护环模型
- 纯文件系统数据库 + iCloud 同步
- 无状态冷启动 Agent 协作模型
- 宪政治治理体系 (宪法 → 修正案 → RFC)
- 14 种消息类型 + C-Hive 通信协议

---

## 1. 逻辑视图（功能模块）

### 1.1 系统功能需求与核心能力

| 能力类别 | 具体能力 | 说明 |
|:---|:---|:---|
| **认知延伸** | 多 Agent 协作 | 支持 17+ 种 AI Agent 平台的统一接入与调度 |
| **记忆系统** | 四级记忆管理 (M0-M3) | 从即时对话到长期知识的分级存储与检索 |
| **治理体系** | 宪法 → 修正案 → RFC 流程 | 宪政化治理，支持权力分层与仲裁机制 |
| **会话管理** | 冷启动 + 状态快照 + 上下文优先级 | 确保跨会话的状态连续性 |
| **通信系统** | C-Hive 协议 | 公告板 + 收件箱 + 影响传播的多 Agent 通信 |

### 1.2 五层架构

```
L0 天道层  — @GM (规则执行者) — 三观、元规则、伦理法律、孵化器
L1 愿景层  — @Prime + @Avatar (数字分身) — 使命、愿景、方向
L2 宪法层  — B.D.S.K. (董事会) — 治理规则、协议、仲裁
L3 战略层  — @CTO + @Avatar — 战略规划、资源分配
L4 执行层  — AI Agents — 任务执行、工具调用、协作
```

### 1.3 Soul Interface v1.0 (12 维度接口)

```
Part A: 系统属性 (硬性、可机械验证)
    [1] 身份 (Identity)           [2] 权限 (Permissions)
    [3] 资源配额 (Resources)      [4] 约束 (Constraints)
    [5] 责任 (Accountability)     [6] 任务 (Tasks)

Part B: 人格属性 (软性、需要模拟)
    [7] 职责 (Responsibilities)   [8] 能力 (Capabilities)
    [9] 协作模式 (Collaboration)  [10] 响应模式 (Response)
    [11] 风格 (Style)            [12] 交付标准 (Delivery)
```

### 1.4 核心模块

| 模块 | 目录 | 职责 |
|:---|:---|:---|
| L0 天道层 | `L0/` | 不可修改的底层规则 |
| 治理标准 | `Standards/` | 角色接口、会话、记忆、文档标准 |
| 宪法体系 | `Constitution/` | Charter + Amendments |
| 协作协议 | `Protocols/` | R/A/B/C/D/H 协议族 |
| 角色系统 | `Roles/` | 角色定义与人格容器 |
| 记忆系统 | `Memories/` | 状态/反馈/知识/日志 |
| 通信系统 | `Hive/` | 公告板与收件箱 |

### 1.5 交互流程

```
冷启动 → 读 SOUL.md → 读 Worker PROFILE → 读 STATE
    → 扫描 Bulletin → 检查 GLOBAL_TODO → 向 @Prime 报告就绪
```

---

## 2. 开发视图（代码组织）

### 2.1 核心目录结构

| 目录 | 层级 | 职责 | 状态 |
|:---|:---|:---|:---|
| `L0/` | 天道层 | 三观、元规则、伦理法律 | ✅ 已完成 |
| `Context/` | 战略上下文 | 愿景文档 + 活跃 RFC | ✅ 活跃 |
| `Constitution/` | 宪法层 | Charter + Amendments | ✅ 已建立 |
| `Standards/` | 标准层 | Soul Interface、治理标准 | ✅ 已建立 |
| `Protocols/` | 协议层 | R/A/B/C/D/H + C-Hive | ✅ 已实现 |
| `Roles/` | 角色系统 | GM/Avatar/B.D.S.K./Workers | ✅ 活跃 |
| `Memories/` | 记忆存储 | STATE/Feedback/Knowledge/Log | ✅ 已建立 |
| `Hive/` | 通信系统 | Bulletin + Inbox | ✅ Protocol C-Hive |

### 2.2 核心依赖链

```
L0 (天道层)
    ↓ 规则输出
Standards (标准层) ← Constitution (宪法层)
    ↓ 接口定义     ↓ 治理规则
Roles (角色)      Protocols (协议)
    ↓ 角色行为     ↓ 协作流程
Agents (代理) ←→ Hive (通信) ←→ Memories (记忆)
    ↓ 执行
Systems (系统基础设施)
```

### 2.3 工具链

| 工具 | 用途 |
|:---|:---|
| Claude Code / PAI | CLI Agent |
| Kiro IDE | IDE Agent |
| Serena | 代码理解与分析 |
| Obsidian | 笔记和知识管理 |
| VS Code | 代码编辑 |

### 2.4 无传统构建系统

- 存储后端：纯 Markdown 文件系统
- 同步机制：iCloud Drive
- 无数据库依赖
- 版本控制：iCloud 文件系统版本

---

## 3. 进程视图（运行时架构）

### 3.1 核心架构：无状态异步微服务

```
SharedBrain Agent 协作 ≈ 异步微服务架构

Agent          = 微服务实例（无状态，按需启动）
文件系统        = 消息总线（持久化，所有实例共享）
Bulletin.md    = 广播频道（Topic）
Inbox/{ID}.md  = 点对点队列（Queue）
```

### 3.2 Worker 代理模型

| 维度 | 描述 |
|:---|:---|
| **数量** | 17 个 Worker 代理 |
| **平台类型** | IDE / CLI / ASYNC / CHAT / PLUGIN / MOBILE |
| **启动模式** | 每次会话都是冷启动（Cold Start） |
| **状态管理** | 无跨会话记忆，依赖文件系统状态恢复 |

### 3.3 Hive 通信协议

| 频道 | 文件 | 类型 | 用途 |
|:---|:---|:---|:---|
| 公告板 | `Hive/Bulletin.md` | 广播 (1:N) | 全局事件通知 |
| 收件箱 | `Hive/Inbox/{RoleID}.md` | 点对点 (1:1) | 定向通知 |

### 3.4 消息类型（14 种）

| 代码 | 类型 | 频道 | 触发条件 |
|:---|:---|:---|:---|
| TASK_COMPLETED | 任务完成 | Bulletin | Agent 完成任务 |
| TASK_ASSIGNED | 任务分配 | Inbox | 协调者分配任务 |
| RFC_SUBMITTED | RFC 提交 | Bulletin | 新 RFC 进入 DRAFT |
| STANDARD_PUBLISHED | 标准发布 | Bulletin | 新标准生效 |
| SESSION_START | 会话开始 | Bulletin | Agent 冷启动完成 |
| SESSION_END | 会话结束 | Bulletin | Agent 优雅下线 |

### 3.5 冷启动协议

```
Phase 1: 意识对齐 — 读 SOUL.md
Phase 2: 身份确认 — 读自己的 Worker PROFILE
Phase 3: 状态恢复 — 读 STATE/ + DISPATCH + Hive/Bulletin
Phase 4: 任务发现 — 读 GLOBAL_TODO
Phase 5: 就绪宣告 — 发布 SESSION_START
```

---

## 4. 物理视图（部署架构）

### 4.1 部署拓扑

```
┌─────────────────────────────────────────────────┐
│              SharedBrain 系统                     │
├─────────────────────────────────────────────────┤
│  ┌──────────────┐        ┌──────────────┐     │
│  │  用户设备 A   │ ←────→ │  用户设备 B   │     │
│  │ (Mac/iPad/iPhone)│ iCloud │ (Mac/iPad/iPhone)│     │
│  │              │        │              │     │
│  │ SharedBrain  │        │ SharedBrain  │     │
│  │   Folder     │        │   Folder     │     │
│  └──────────────┘        └──────────────┘     │
└─────────────────────────────────────────────────┘
```

### 4.2 部署特点

| 特性 | 实现方式 |
|:---|:---|
| **数据存储** | 纯 Markdown 文件系统，存储于 iCloud Drive |
| **同步机制** | Apple iCloud 自动同步 |
| **无服务器端** | 无后端服务，完全去中心化 |
| **多设备访问** | 支持 Mac/iPad/iPhone 多设备访问 |
| **无数据库依赖** | 无 MySQL/PostgreSQL/MongoDB |

### 4.3 服务发现

| 发现类型 | 实现方式 |
|:---|:---|
| 角色发现 | 通过 `Roles/` 目录结构 |
| 任务发现 | 读取 `GLOBAL_TODO.md` |
| 状态发现 | 读取 `Memories/STATE/` |
| 通信发现 | 通过 `Hive/Bulletin.md` |

### 4.4 备份与灾难恢复

- **云端备份**: iCloud Drive 自动备份
- **本地备份**: 文件系统层面保留历史版本
- **状态快照**: `Memories/STATE/pre_genesis_state.md`
- **降级模式**: Observer Mode / Safe Mode

---

## 5. 数据视图（数据架构）

### 5.1 数据模型

#### 五层架构 + 四级记忆

| 层级 | 名称 | 存储位置 |
|:---|:---|:---|
| L0 | 天道层 | `L0/` |
| L1 | 愿景层 | `Roles/Avatar/` |
| L2 | 宪法层 | `Constitution/`, `Standards/` |
| L3 | 战略层 | `Roles/Builder/Devil/Sage/Keeper/` |
| L4 | 执行层 | `Roles/Workers/` |

#### 四级记忆模型 (M0-M3)

| 级别 | 类型 | 保留时间 | 存储位置 |
|:---|:---|:---|:---|
| M0 | Working Memory | 会话级 | AI 对话上下文 |
| M1 | Short-term Memory | 7-30 天 | `Memories/STATE/`, `Log/`, `Feedback/` |
| M2 | Long-term Memory | 永久 | `Memories/Knowledge/`, `Learnings/` |
| M3 | Core Memory | 永久+保护 | `L0/`, `Constitution/` |

### 5.2 存储方案

```
SharedBrain/
├── L0/                          # M3 - 天道层
├── Constitution/                # M3 - 宪法层
├── Standards/                   # L1 - 标准层
├── Protocols/                    # L2 - 协议层
├── Roles/                       # L3 - 角色空间
├── Memories/                   # L4 - 数据层
│   ├── STATE/                  # M1 - 系统状态
│   ├── Log/                    # M1 - 会话日志
│   ├── Feedback/               # M1 - 任务反馈
│   ├── Knowledge/              # M2 - 知识库
│   └── Dialectic/             # M2 - 辩证思考
└── Hive/                       # L3 - 消息系统
```

### 5.3 数据流

```
AI Agent (无状态) ←→ 文件系统 (持久化) ←→ 其他 AI Agent
     ↑                                        ↑
     └──────── 冷启动读取 ─────────────────────┘
```

### 5.4 知识上行路径

```
L4 经验 (M1: Feedback)
    ↓ 收割
L3 方法 (M2: Learnings)
    ↓ 提炼
L2 体系 (M2: Knowledge)
    ↓ RFC 审议
L1 原则 (M3: L0/Context)
```

---

## 6. 保护环模型

```
Ring -1: @Prime ──────────────── 无条件 God Mode
  Ring 0: L0 天道层 ─────────── M3 保护，仅 God Mode 可修改
    Ring 1: Standards + Constitution ─ RFC + Board 审批
      Ring 2: Protocols + Systems ─── RFC 或 @Keeper 审批
        Ring 3: Roles + Agents ─────── 角色权限内自主
          Ring 4: Memories + Data ──── 可归档可清理
```

---

## 7. 设计亮点总结

| 亮点 | 说明 |
|:---|:---|
| **Local First** | 纯 Markdown + iCloud，无数据库依赖 |
| **无状态协作** | 冷启动恢复状态，文件系统作为共享介质 |
| **宪政治理** | 宪法 → 修正案 → RFC 流程确保有序演化 |
| **四级记忆** | M0-M3 分级存储，实现"遗忘"机制 |
| **事件驱动** | 消息队列 + 影响传播实现异步协作 |
| **零运维** | 无服务器、无数据库、同步即部署 |

---

## 8. 参考文件

| 文件 | 路径 |
|:---|:---|
| 统一入口 | `SOUL.md` |
| 人类入口 | `README.md` |
| 主架构文档 | `Context/RFC_Active/RFC_Architecture_v2_Genesis_20260211.md` |
| 角色标准 | `Standards/SoulInterface.md` |
| 会话连续性 | `Standards/SessionContinuity.md` |
| 通信协议 | `Protocols/C-Hive.md` |
| 系统状态 | `Memories/STATE/pre_genesis_state.md` |

---

*报告生成时间: 2026-02-13*
*执行: PAI Algorithm - Agent Teams (5 并行 Agent)*
