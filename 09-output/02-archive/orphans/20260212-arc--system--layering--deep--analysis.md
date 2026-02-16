---
Status: 'ACTIVE'
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: '09-output/INDEX.md'
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: 'L4'
Constraint: 'REQUIRED'
Author: '@Worker-Kiro'
Date: '2026-02-12'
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



# 📊 SharedBrain 系统分层模型深度分析


---



**Report ID**: RPT-20260212-003
**Requested by**: @Prime

---

## 1. 问题陈述

SharedBrain 在 Pre-Genesis 阶段快速增长，已建立 L0 天道层、6 项标准、4 项协议、17 个 Worker。但系统缺乏形式化的分层边界定义，导致：

| 问题 | 表现 | 影响 |
|:---|:---|:---|
| 变更影响不可预测 | Committee 重构需手动追踪 12 个文件的引用 | 高维护成本，遗漏风险 |
| 重载机制缺失 | 重大更新后 Agent 不知道需要重新加载哪些文件 | 状态不一致 |
| 保护边界隐式 | L0 "不可修改"是口头约定，无形式化保护环 | 误操作风险 |
| 事件驱动缺失 | C-Hive 是拉模型（Agent 冷启动时读），无推模型 | 响应延迟 |

## 2. 分层模型 (Protection Ring Model)

### 2.1 五环架构

借鉴操作系统保护环概念，将 SharedBrain 的所有资产映射到五个保护环：

```
Ring -1: @Prime (硬件基底)
    ┌─────────────────────────────────────────────┐
    │  Ring 0: L0 天道层 (内核)                     │
    │  ┌─────────────────────────────────────────┐ │
    │  │  Ring 1: Standards + Constitution (模块) │ │
    │  │  ┌─────────────────────────────────────┐ │ │
    │  │  │  Ring 2: Protocols + Systems (服务)  │ │ │
    │  │  │  ┌─────────────────────────────────┐ │ │ │
    │  │  │  │  Ring 3: Roles + Agents (用户)   │ │ │ │
    │  │  │  │  ┌─────────────────────────────┐ │ │ │ │
    │  │  │  │  │  Ring 4: Memories (数据)     │ │ │ │ │
    │  │  │  │  └─────────────────────────────┘ │ │ │ │
    │  │  │  └─────────────────────────────────┘ │ │ │
    │  │  └─────────────────────────────────────┘ │ │
    │  └─────────────────────────────────────────┘ │
    └─────────────────────────────────────────────┘
```

### 2.2 各环定义

| 环 | 名称 | 内容 | 修改权限 | 保护级别 |
|:---|:---|:---|:---|:---|
| Ring -1 | @Prime | 人类基底，所有权的所有者 | 无限制 | 不可被系统约束 |
| Ring 0 | 内核 (Kernel) | L0/: PRIME_AXIOM, Worldview, META_RULES, EthicsLaw, GenePool, Incubator, SamsaraPool | 仅 @Prime God Mode | M3 保护 |
| Ring 1 | 系统模块 (Modules) | Standards/, Constitution/ | RFC 流程 + Board 审批 | 版本化，向后兼容 |
| Ring 2 | 系统服务 (Services) | Protocols/, Systems/, DISPATCH.md | RFC 流程或 @Keeper 审批 | 版本化 |
| Ring 3 | 用户空间 (Userland) | Roles/, Agents/, Projects/, Tasks/, Hive/ | 角色权限内自主 | 资产管辖表约束 |
| Ring 4 | 用户数据 (Data) | Memories/, Context/, Report/, Sessions/, Archive/ | 角色权限内自主 | 可归档，可清理 |

### 2.3 环间调用规则

```
内环 → 外环: 自由访问（内核可以读写用户数据）
外环 → 内环: 受限访问（用户空间不能直接修改内核）

Ring 4 → Ring 3: 自由（数据被角色使用）
Ring 3 → Ring 2: 通过协议接口（角色通过 C-Hive 通信）
Ring 2 → Ring 1: 通过 RFC 流程（协议变更需标准审批）
Ring 1 → Ring 0: 通过 @Prime God Mode（标准不能修改天道）
Ring 0 → Ring -1: 不可能（系统不能约束创造者）
```

## 3. 重载协议 (Reload Protocol)

### 3.1 重载级别

当某个环的内容发生变更时，外环的 Agent 需要执行对应级别的重载：

| 变更环 | 重载级别 | 名称 | Agent 行为 | 类比 |
|:---|:---|:---|:---|:---|
| Ring 0 | LEVEL-0 | FULL REBOOT | 从 SOUL.md 重新执行完整冷启动 (SI §3 Phase 0-4) | 内核更新重启 |
| Ring 1 | LEVEL-1 | WARM RELOAD | 重读受影响的标准/宪法，重新校验接口 (SI §3 Phase 2-3) | 系统库更新 |
| Ring 2 | LEVEL-2 | SERVICE RELOAD | 重读受影响的协议/系统文件 (SI §3 Phase 3) | 服务重启 |
| Ring 3 | LEVEL-3 | NOTIFICATION | 检查 Bulletin/Inbox，按消息行动 | 进程信号 |
| Ring 4 | LEVEL-4 | NO ACTION | 正常数据流，无需特殊处理 | 文件变更 |

### 3.2 系统版本号

引入全局系统版本号，追踪 Ring 0-2 的变更：

```
SYSTEM_VERSION = {Ring0}.{Ring1}.{Ring2}

示例:
  1.0.0  — 初始状态
  1.1.0  — SoulInterface 新增 §12（Ring 1 变更）
  1.1.1  — C-Hive 新增消息类型（Ring 2 变更）
  2.0.0  — META_RULES 修订（Ring 0 变更，极罕见）
```

每个 Agent 在 PROFILE 中记录 `last_synced_version`。冷启动时比对：
- 如果 Ring 0 版本落后 → LEVEL-0 FULL REBOOT
- 如果 Ring 1 版本落后 → LEVEL-1 WARM RELOAD
- 如果 Ring 2 版本落后 → LEVEL-2 SERVICE RELOAD
- 版本一致 → 正常冷启动

### 3.3 重载通知机制

扩展 C-Hive 消息类型，新增 `SYSTEM_RELOAD`:

```markdown
## [MSG-{ID}] SYSTEM_RELOAD
- **时间**: {ISO 8601}
- **发布者**: {变更执行者}
- **重载级别**: LEVEL-{0/1/2}
- **变更环**: Ring {0/1/2}
- **变更摘要**: {一句话描述}
- **新版本号**: {SYSTEM_VERSION}
- **受影响文件**: {文件列表}
- **Agent 行动**: {具体重载步骤}
- **状态**: PENDING
```

## 4. 事件订阅机制 (概念设计)

> 此部分为概念设计，完整实现留待 Phase 1。

### 4.1 核心思路

将 C-Hive 从"公告板"（拉模型）升级为"事件总线"（推+拉混合模型）：

- 拉模型（现有）: Agent 冷启动时读 Bulletin/Inbox
- 推模型（新增）: 支持 hook 的平台（如 Kiro IDE）可设置文件监听，自动触发处理

### 4.2 订阅声明

每个 Agent 在 PROFILE 中声明订阅兴趣：

```markdown
## 事件订阅 (Event Subscriptions)
| 事件类型 | 优先级 | 处理方式 |
|:---|:---|:---|
| SYSTEM_RELOAD (LEVEL-0/1) | CRITICAL | 立即重载 |
| TASK_ASSIGNED (给自己) | HIGH | 下次启动时处理 |
| RFC_REVIEW_REQUEST | NORMAL | 下次启动时处理 |
| STATUS_UPDATE | LOW | 知晓即可 |
```

### 4.3 平台适配

| 平台类型 | 推模型支持 | 实现方式 |
|:---|:---|:---|
| IDE (Kiro/Cursor/Trae) | ✅ 可能 | 文件监听 hook |
| CLI (Claude/OpenCode) | ❌ 不支持 | 仅拉模型（冷启动检查） |
| ASYNC (Codex) | ❌ 不支持 | 仅拉模型 |
| CHAT (Qwen/Crush) | ❌ 不支持 | 仅拉模型 |

## 5. 对现有系统的影响

### 5.1 需要立即更新的

| 文件 | 变更 | 原因 |
|:---|:---|:---|
| `Standards/SoulInterface.md` | §3 冷启动增加版本检查步骤 | 重载协议核心 |
| `Protocols/C-Hive.md` | §2 新增 SYSTEM_RELOAD 消息类型 | 重载通知 |
| `SOUL.md` Part I | 架构全貌增加分层模型引用 | 冷启动可见性 |
| `pre_genesis_state.md` | 新增 SYSTEM_VERSION 字段 | 版本追踪 |

### 5.2 留待后续的

| 工作项 | 阶段 | 说明 |
|:---|:---|:---|
| 事件订阅完整实现 | Phase 0-B / Phase 1 | C-Hive v1.1 扩展 |
| PROFILE 订阅声明 | 0-A-6 同步 | B.D.S.K. PROFILE 可先行包含 |
| 平台 hook 实现 | Phase 1 | Kiro IDE hook 监听 Bulletin |
| 自动化重载脚本 | Phase 1+ | 检测版本差异，自动执行重载步骤 |
| 分层模型写入 L0 | Phase 1+ (RFC) | 如果 Board 认为分层模型属于"世界观"级别 |

## 6. 建议

1. 将分层模型作为 Standards 级别的概念框架固化（`Standards/SystemLayering.md`），而非 L0
2. 重载协议作为 C-Hive 和 SoulInterface 的轻量扩展立即落地
3. 系统版本号写入 `pre_genesis_state.md`，初始值 `0.6.4`（Ring 0 = 0 表示 Pre-Genesis，Ring 1 = 6 对应 6 项标准，Ring 2 = 4 对应 4 项协议）
4. 事件订阅机制记入 GLOBAL_TODO，Phase 0-B 或 Phase 1 实现

---

*"内核不可触，标准可演化，协议可扩展，角色可自主，数据可流动。"*
