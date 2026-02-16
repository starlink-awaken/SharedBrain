---
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Bulletin: '`08-infrastructure/01-hive/Bulletin.md`'
Type: Knowledge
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



# 🌐 08-infrastructure — 基础设施 (L4 Infrastructure Layer)


---

## 1. 形式化定义 (Formal Definition)

08-infrastructure 是 SharedBrain 的**物理连接层 (Connectivity Layer)**，提供 Worker 运行所需的系统环境与通信机制。

```
L4_Infrastructure ≝ {
    Systems: {Hive, Core, Monitoring, Gateway},
    State: {Online, Offline, Disconnected},
    Operations: {Connect, Broadcast, Log}
}

Constraint: ∀s ∈ Systems, available(s) ∧ secure(s)
```

## 2. 核心组件 (Core Components)

### 2.1 🐝 Hive (`01-hive/`)
*   **定义**: 系统总线与通信枢纽。
*   **关联协议**: `C-Hive Protocol`
*   **组件**: `Bulletin` (广播), `Inbox` (私信), `Channel` (频道)。
*   **用途**: 实现 **Agent Interoperability (互操作性)**。

### 2.2 🛡️ Core (`03-core/`)
*   **定义**: 核心系统组件。
*   **组件**: `TrustCircles` (安全域), `InterruptSystem` (优先级调度), `Observability` (时钟/日志)。
*   **用途**: 提供基础 **System Services (系统服务)**。

### 2.3 🔧 Systems (`02-systems/`)
*   **定义**: 业务逻辑与资源管理系统。
*   **组件**: `AssetRegistry` (资产注册表), `TaskManager` (待办)。

## 3. 层级映射 (Layer Mapping)

| L2 协议 (规则) | L4 基础设施 (Component) | 用途 |
|:---|:---|:---|
| C-Hive Protocol | `01-hive/Bulletin.md` | 公共信息分发 |
| Security Policy | `03-core/TrustCircles.md` | 访问控制 |
| Task Dispatch | `02-systems/global-task.md` | 任务调度 |

## 4. 关键文件索引 (Key Files)

- **Hive Index**: `08-infrastructure/01-hive/README.md` (需创建)
- **Core Index**: `08-infrastructure/03-core/README.md` (需创建)
- **Bulletin**: `08-infrastructure/01-hive/Bulletin.md`

## 4.1 路径策略 (Path Strategy)

- **标准 (Standards)**: 统一以 `04-governance/02-standards/` 为权威路径
- **协议 (Protocols)**: 统一以 `04-governance/03-protocols/` 为权威路径
- **兼容入口**: `04-governance/03-protocols/README.md` 仅作为索引入口，避免多路径漂移

## 5. 维护与治理 (Governance)

*   **@GM**: 负责 Core 安全性与权限管理。
*   **@Worker-Kiro**: 负责 Hive 的日常清理与消息维护。
*   **@Builder**: 负责 Systems 的架构演进。

---

*Verified by: @Worker-Antigravity*
