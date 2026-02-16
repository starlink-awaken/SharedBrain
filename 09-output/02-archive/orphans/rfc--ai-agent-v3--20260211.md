---
Status: SUPERSEDED
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: 09-output/INDEX.md
Updated: '2026-02-15'
Created: '2026-02-15'
Layer: L4
Constraint: REQUIRED
Author: "@Keeper (\u6574\u5408 @Architect/@Engineer/@Algorithm/@Pentester \u5206\u6790\
  )"
Date: '2026-02-11'
Priority: P0 (Strategic Initiative)
Related: Deep Review P0 Items
Superseded By: RFC-INTEGRATION-EXECUTION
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



# RFC: SharedBrain AI Agent 运行引擎 v3.0

---

## 1. 背景

### 1.1 用户需求

```
目标: 任何 AI Agent → 打开 SharedBrain → 初始化 → 成为运行引擎

目标平台:
- Claude Code
- Google Gemini CLI
- Codex CLI
- Droid
- Opencode
- Antigravity
- Kiro
- VSCode (Cursor/Windsurf)
```

### 1.2 现有架构状态

| 层级 | 当前状态 | 问题 |
|:---|:---|:---|
| **L1: VISION** | ✅ Body/Soul/Key/Heart 定义 | Key 未标准化 |
| **L2: CONSTITUTION** | ✅ B.D.S.K. 角色完整 | 缺少 Agent 抽象 |
| **L3: CONTEXT** | ✅ MISSION/GOALS 完整 | 缺少 AI 配置 |
| **L4: PROTOCOLS** | ⚠️ 3/6 完整实现 | Protocol E 缺失 |
| **Runtime** | ❌ 无运行时层 | 核心 Gap |

---

## 2. 核心问题识别

### 2.1 架构 Gap (来自 @Architect 分析)

```
当前架构: "Protocol-First" 系统
期望架构: "Agent-First" 系统 + 运行时抽象层

核心 Gap:
1. ❌ 缺少运行时抽象层 (Runtime Abstraction)
2. ❌ 缺少标准化 Prompt Loader (The Key)
3. ❌ 缺少 Agent Registry
4. ⚠️ 工具层硬编码特定 AI 引用
```

### 2.2 技术 Gap (来自 @Engineer 分析)

```
技术方案: MCP + A2A 双协议层

MCP (Model Context Protocol):
- 工具/数据源连接
- Claude/Codex 原生支持

A2A (Agent-to-Agent):
- Agent 间通信
- 状态同步

挑战:
- Context 文件格式标准化
- 工具语义对齐
- 沙箱机制差异
```

### 2.3 Protocol Gap (来自 @Algorithm 分析)

```
实现状态: 50% (3/6 Protocol 完整)

已实现: R (Research), D (Etch), H (Heartbeat)
未实现: A (Deep-Dive), B (Sprint), C (Review)
缺失: E (Execution) ← 关键!

运行引擎: board_meeting.sh 仅是模板生成器
问题: 无 Agent 调度、无消息传递、无状态管理
```

### 2.4 安全 Gap (来自 @Pentester 分析)

```
最高风险:
1. 🔴 Prompt Injection (跨 Agent 注入)
2. 🔴 权限提升攻击
3. 🟠 上下文数据窃取
4. 🟠 状态污染/劫持

缓解策略:
- Agent 隔离 (内存/文件/网络)
- 最小权限原则
- 输入验证多层过滤
- 完整审计日志
```

---

## 3. 提案: SharedBrain v3.0 架构

### 3.1 整体架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    Multi-AI Runtime Layer                        │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐           │
│  │ Claude Adapter│  │ Gemini Adapter│  │ Codex Adapter │          │
│  └─────────────┘  └─────────────┘  └─────────────┘           │
│          │               │               │                    │
│          └───────────────┼───────────────┘                    │
│                          ▼                                    │
│                 ┌─────────────────┐                            │
│                 │  Runtime Bridge │                            │
│                 │  (统一运行时抽象)│                            │
│                 └─────────────────┘                            │
└──────────────────────────┼────────────────────────────────────┘
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                    The Key Loader                              │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐          │
│  │ L1: VISION  │ →  │ L2: CONST. │ →  │ L3: CONTEXT │          │
│  └─────────────┘    └─────────────┘    └─────────────┘          │
│                          │                                      │
│                          ▼                                      │
│                 ┌─────────────────┐                             │
│                 │  L4: PROTOCOLS  │                             │
│                 └─────────────────┘                             │
└─────────────────────────────────────────────────────────────────┘
```

### 3.2 核心组件

#### 3.2.1 AI Adapter Layer

| Adapter | 优先级 | 状态 |
|:---|:---:|:---:|
| Claude Adapter | P0 | 待实现 |
| Gemini Adapter | P0 | 待实现 |
| Codex Adapter | P0 | 待实现 |
| Generic Adapter | P1 | 待实现 |

#### 3.2.2 The Key Loader

```yaml
# The Key Schema (标准化格式)
schema_version: "1.0"
agent_id: "Builder"

compatibility:
  ai_models:
    - claude-code
    - gemini-cli
    - codex
    - opencode
    - droid
    - antigravity
    - kiro
    - vscode
    - cursor
    - windsurf

layers:
  - level: 1
    source: "Context/VISION_DigitalSpecies.md"

  - level: 2
    source: "Constitution/Charter.md"
    selective: true

  - level: 2
    source: "Roles/{agent_id}/PROFILE.md"

  - level: 3
    source: "Context/MISSION.md"

  - level: 4
    source: "Protocols/README.md"
```

#### 3.2.3 Protocol E (Execution Engine)

```
Protocol E: 连接决策与执行的桥梁

输入: Protocol B (Sprint) 产出的 CheckList
输出: Agent 任务 + 执行状态

职责:
1. 任务分解 → Agent 任务列表
2. 任务分配 → 基于 Agent Registry
3. 执行调度 → 协调 Agent 工作
4. 状态追踪 → 执行进度监控
5. 产出验证 → 验证任务完成
```

#### 3.2.4 Agent Registry

```yaml
# Agents/Registry.yaml
agents:
  Builder:
    type: CORE
    capabilities: [CODE_GENERATION, ARCHITECTURE, MVP_BUILDING]
    constraints: [NO_DB_DESIGN, MVP_ONLY]
    compatible_ai: [claude-code, gemini-cli, codex]

  Sage:
    type: CORE
    capabilities: [STRATEGIC_PLANNING, VISION_ALIGNMENT]
    constraints: []
    compatible_ai: [claude-code, gemini-cli, codex]

  Devil:
    type: CORE
    capabilities: [RISK_ANALYSIS, ADVERSARY_TESTING]
    constraints: []
    compatible_ai: [claude-code, gemini-cli, codex]

  Keeper:
    type: CORE
    capabilities: [RECORDING, PROCESS_ENFORCEMENT, ARBITRATION]
    constraints: []
    compatible_ai: [claude-code, gemini-cli, codex]
```

### 3.3 安全架构

```
┌─────────────────────────────────────────────────────────────────┐
│                    安全边界模型                                    │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  信任等级划分:                                                   │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │ TL1-核心: 系统配置、权限管理、密钥访问 (@Keeper)          │   │
│  │ TL2-高: 敏感数据访问、跨域操作 (@Builder, @Sage)         │   │
│  │ TL3-中: 一般数据处理、内部服务调用 (@Devil)              │   │
│  │ TL4-低: 只读操作、公开数据访问                           │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                 │
│  防护机制:                                                      │
│  ✅ Agent 隔离 (内存/文件/网络)                                 │
│  ✅ 最小权限原则                                                │
│  ✅ Prompt Injection 多层过滤                                   │
│  ✅ mTLS 双向认证通信                                          │
│  ✅ 完整审计日志                                                │
│  ✅ 能力令牌动态生成                                            │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

---

## 4. 实施计划

### 4.1 Phase 1: 运行时抽象层 (Sprint-2)

| 任务 | 产出 | 文件位置 |
|:---|:---|:---|
| 1.1 | AI Adapter 接口定义 | `Runtime/AI_Adapter_Interface.md` |
| 1.2 | Claude Adapter 实现 | `Runtime/Adapters/claude.sh` |
| 1.3 | Gemini Adapter 实现 | `Runtime/Adapters/gemini.sh` |
| 1.4 | Codex Adapter 实现 | `Runtime/Adapters/codex.sh` |
| 1.5 | Runtime Bridge | `Runtime/bridge.sh` |

### 4.2 Phase 2: The Key Loader (Sprint-3)

| 任务 | 产出 | 文件位置 |
|:---|:---|:---|
| 2.1 | The Key Schema 定义 | `Agents/The_Key_Schema.yaml` |
| 2.2 | Loader 引擎实现 | `Agents/loader.sh` |
| 2.3 | Agent Registry | `Agents/Registry.yaml` |
| 2.4 | Profile 迁移 | `Agents/*/The_Key.yaml` |

### 4.3 Phase 3: Protocol E (Execution) (Sprint-4)

| 任务 | 产出 | 文件位置 |
|:---|:---|:---|
| 3.1 | Protocol E 定义 | `Protocols/E-Execution.md` |
| 3.2 | Execution Engine | `Scripts/execution_engine.sh` |
| 3.3 | Task Dispatcher | `Scripts/task_dispatcher.sh` |
| 3.4 | 状态追踪器 | `Scripts/state_tracker.sh` |

### 4.4 Phase 4: 安全加固 (Sprint-5)

| 任务 | 产出 | 文件位置 |
|:---|:---|:---|
| 4.1 | Agent 隔离框架 | `Security/agent_isolation.md` |
| 4.2 | 输入验证层 | `Security/input_validation.sh` |
| 4.3 | 审计系统 | `Security/audit_system.sh` |
| 4.4 | 能力令牌生成器 | `Security/capability_token.sh` |

---

## 5. 兼容性矩阵

| AI 平台 | MCP 支持 | A2A 支持 | 优先级 | Sprint |
|:---|:---:|:---:|:---:|:---:|
| Claude Code | ✅ 原生 | ⚠️ 需适配 | P0 | Sprint-2 |
| Codex CLI | ✅ 原生 | ⚠️ 需适配 | P0 | Sprint-2 |
| Gemini CLI | ⚠️ 需适配 | ⚠️ 需适配 | P1 | Sprint-3 |
| VSCode/Cursor | ⚠️ 需适配 | ⚠️ 需适配 | P1 | Sprint-3 |
| Opencode | ⚠️ 需适配 | ⚠️ 需适配 | P2 | Sprint-4 |
| Droid | ⚠️ 需适配 | ⚠️ 需适配 | P2 | Sprint-4 |
| Antigravity | ⚠️ 需适配 | ⚠️ 需适配 | P3 | Sprint-5 |
| Kiro | ⚠️ 需适配 | ⚠️ 需适配 | P3 | Sprint-5 |

---

## 6. 风险与缓解

### 6.1 技术风险

| 风险 | 概率 | 影响 | 缓解 |
|:---|:---:|:---:|:---|
| Prompt 长度溢出 | 中 | 高 | Token 计数与裁剪 |
| 层级循环依赖 | 低 | 高 | 依赖图验证 |
| AI 行为差异 | 中 | 中 | 行为差异文档 |

### 6.2 安全风险

| 风险 | 等级 | 缓解 |
|:---|:---:|:---|
| Prompt Injection | 🔴 | 多层输入过滤 |
| 权限提升 | 🔴 | RBAC + 最小权限 |
| 数据泄露 | 🟠 | 加密 + 隔离 |

### 6.3 进度风险

| 风险 | 影响 | 缓解 |
|:---|:---|:---|
| 依赖 MCP/A2A 演进 | 高 | 跟踪官方进展 |
| 8 平台适配工作量 | 高 | 分阶段优先适配 |

---

## 7. 成功标准

### 7.1 功能标准

```
✅ 任何 AI Agent (Claude/Codex/Gemini) 能运行 SharedBrain
✅ 初始化时间 < 30 秒
✅ 6 个 Protocol 能被正确调度
✅ Agent 状态可追踪
✅ 产出物可验证
```

### 7.2 安全标准

```
✅ 无 Prompt Injection 漏洞
✅ Agent 隔离验证通过
✅ 审计日志 100% 覆盖
✅ 权限检查 0 绕过
```

### 7.3 性能标准

```
✅ Key 加载时间 < 5 秒
✅ Agent 调度延迟 < 1 秒
✅ 内存占用 < 500MB
✅ 并发 Agent 数 >= 4
```

---

## 8. 下一步

| 阶段 | 行动 | 负责人 |
|:---|:---|:---|
| RFC | 开放讨论 | All Agents |
| Committee Review | 审议 | @Committee |
| Board Review | 决策 | @Board |
| APPROVED | 执行 | @Keeper |

---

## 9. 相关分析文档

| 分析 | 作者 | 位置 |
|:---|:---|:---|
| 架构 Gap 分析 | @Architect | ARCHITECTURE/Gap_Analysis.md |
| 技术可行性分析 | @Engineer | ARCHITECTURE/MultiAgent_Compatibility_Report.md |
| Protocol 完整性分析 | @Algorithm | 分析报告 |
| 安全风险分析 | @Pentester | Security/Risk_Analysis.md |

---

## 10. 术语表

| 术语 | 定义 |
|:---|:---|
| **Runtime Layer** | 多 AI Agent 运行时抽象层 |
| **The Key** | 标准化 Prompt Loader |
| **AI Adapter** | AI 平台特定适配器 |
| **MCP** | Model Context Protocol |
| **A2A** | Agent-to-Agent Protocol |
| **Protocol E** | Execution Engine Protocol |

---

*Drafted by @Keeper*
*Status: DRAFT (Ready for RFC)*
