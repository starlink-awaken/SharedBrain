---
Type: Knowledge
Status: ACTIVE
Version: 1.3
Owner: '@Prime'
Created: 2026-02-21
Updated: 2026-02-24
Layer: L3
---

# 🧠 SharedBrain System Features & Usage Guide (功能清单)

**SSOT**: This file is the Single Source of Truth for all operational features, CLI commands, and subsystems. 
**Strategic Context**: Epoch Beta Phase 3.1 - Infrastructure Evolution.

---

## 📑 索引 (Index)

1. [🛠️ 核心交互工具 (Core CLI: `./brain`)](#1-核心交互工具-core-cli-brain)
2. [🧩 核心子系统 (Core Subsystems)](#2-核心子系统-core-subsystems)
3. [🤖 Agent 角色与工作流 (Agent Roles & Workflows)](#3-agent-角色与工作流-agent-roles--workflows)
4. [📚 知识与记忆管理 (Knowledge & Memory)](#4-知识与记忆管理-knowledge--memory)
5. [🛡️ 安全与免疫机制 (Security & Immune)](#5-安全与免疫机制-security--immune)
6. [🔄 维护协议 (Maintenance Protocol)](#6-维护协议-maintenance-protocol)
7. [🚀 LLM 路由与提供商 (LLM Router)](#7-llm-路由与提供商-llm-router)

---

## 1. 🛠️ 核心交互工具 (Core CLI: `./brain`)

`./brain` 是系统的主入口。在 Epoch Beta 中，它已升级为 **Bun-Powered Sovereign Bridge**，支持中英双语指令。

| 命令 (Command / 中文) | 功能描述 (Description) | 使用示例 (Usage Example) |
| :--- | :--- | :--- |
| `status` / `状态` | 显示系统状态、主权模式、成熟度及 Compliance 激活情况。 | `./brain status` |
| `v5_status` | **[NEW]** 显示 V5 遥测状态、Event Bus 负载及 L0 审计回路。 | `./brain v5_status` |
| `ask` / `提问` | 提问并将查询注入上下文总线，触发神经脉冲循环。 | `./brain ask "分析日志"` |
| `whoami` / `身份` | 识别当前 Agent 载体、Circle 等级及系统规则上下文。 | `./brain whoami` |
| `context` / `语境` | 提供目标文件的高效摘要（Frontmatter+结构），用于剪枝。 | `./brain context file.md` |
| `sync-mind` / `思维同步` | **认知交接**：保存/加载特定任务的逻辑快照，确保意识连续性。 | `./brain sync-mind task1` |
| `recap` / `复盘` | 总结最近的 N 个事件，快速建立情境感知。 | `./brain recap 5` |
| `think` / `思考` | 将易失性想法追加到缓冲区，由 Pulsar 自动持久化。 | `./brain think "需要优化.."` |
| `learn` / `学习` | **[NEW]** 将新知识持久化到长期记忆 (`07-memory/06-learnings`)。 | `./brain learn "主题" "内容"` |
| `qmd` | qmd 本地图存储，实现 90.1% token 节省的语义检索。 | `./brain qmd search <tag>` |
| `memrl` | MEMRL 奖励引擎，支持 Gene 蒸馏与 GEP 表达激活。 | `./brain memrl stats` |
| `offline` | Offline Mode 引擎，管理离线队列、本地缓存与连接监控。 | `./brain offline sync` |
| `guardian` | 运行 **Cognitive Guardian**。扫描支柱，执行语义级隔离。 | `./brain guardian --force` |
| `symbol` / `符号` | 符号级精度搜索，支持多语言 (Py/TS/Go/Rust)。 | `./brain symbol MyClass` |
| `graph` / `图谱` | 直接操作 Matrix Graph，执行扩散激活检索（Energy-based）。 | `./brain graph recall ID` |
| `code` / `代码` | 以 Code Mode 执行精密 Python 脚本，支持 GBNF 验证。 | `./brain code --script ".."` |
| `flow` / `流程` | 运行神经流 (Neuroflow) 标准操作程序 (SOP)。 | `./brain flow start_task` |
| `capability` / `能力`| **[NEW]** 查看系统能力矩阵 (`Capability Matrix`) 与 RFC 状态。 | `./brain capability` |
| `bus` / `总线` | **[NEW]** 向上下文总线手动注入消息。 | `./brain bus "TYPE" "{}"` |
| `dream` / `梦境` | **[NEW]** 触发进化引擎的“梦境模式”进行离线优化。 | `./brain dream` |
| `metabolize` / `代谢`| **[NEW]** 蒸馏思维残差并固化行为特质，清理缓冲区。 | `./brain metabolize` |
| `visualize` / `展示` | 生成系统相干图 (Coherence Graph) 并更新仪表盘。 | `./brain visualize` |
| `sudo` / `提权` | 尝试临时提升权限（肾上腺素机制），需 CCI > 0.95。 | `./brain sudo L2` |
| `heal` / `自愈` | 手动触发针对特定 event_id 的 S3 级别回滚。 | `./brain heal ev-123` |
| `audit` / `审计` | 运行物理层、治理层与记忆层的一致性审计。 | `./brain audit` |
| `relay` | 管理 Sovereign Relay 服务器（WebSocket 中继）。 | `./brain relay start` |

---

## 2. 🧩 核心子系统 (Core Subsystems)

*   **V5 Infrastructure (主权演化)**: 
    *   **TraceID Event Bus**: 跨域异步消息追踪，实现全链路审计。
    *   **HiveMemory**: 统一持久化接口，桥接 SQLite、Git 与本地 Vector。
    *   **L0 Auditor**: 独立运行的底层审计回路，实时监控公理一致性。
*   **SkillForge (演化熔炉)**: 实现 **MEMRL -> qmd** 的递归闭环。自动将高 Q 经验固化为永久基因。
*   **Cognitive Guardian (认知卫兵)**: 物理免疫层。集成 `qmd` 语义验证，自动清理认知支柱异物。
*   **Sovereign Bridge (主权桥接)**: 基于 Bun 的二进制调度层，实现环境隔离与网络感知。
*   **Aesthetic Economy (审美经济)**: 审美驱动的能量反馈系统。高品味产出可获 EU 回扣。
*   **Synapse (突触检索)**: 受认知科学启发的扩散激活检索架构，超越纯向量搜索。

---

## 3. 🤖 Agent 角色与工作流 (Agent Roles & Workflows)

系统采用分层权限模型，确保外部 Agent 在安全范围内协作。

### 3.1 角色等级 (Circles)
- **Circle 0 (@Prime)**: 系统创造者，拥有 God Mode (INT0)。
- **Circle 1-2 (Board/Executive)**: 治理层，可修改规则与架构。
- **Circle 3 (@Worker)**: 执行层，负责代码编写与任务闭环。
- **Circle 4 (@Guest)**: 访客层，只读访问或受限交互。

### 3.2 标准工作流 (Standard Workflows)
1. **灵魂握手 (Neural Handshake)**: 启动时的身份识别与环境对齐。
2. **RFC 审议**: 重大变更必须通过提案、审计与批准流程。
3. **PCCP 闭环**: 变更后自动生成的跟进与评估任务。
4. **优雅下线 (Shutdown)**: 状态持久化与审计日志结算。

---

## 4. 📚 知识与记忆管理 (Knowledge & Memory)

SharedBrain 区分“瞬时意识”与“永久记忆”。

- **qmd (Quantum Markdown)**: 结构化节点存储，支持分段检索。
- **Synapse (突触)**: 负责全域语义索引，支持 BGE-M3/Qwen 本地模型。
- **MemRL (Memory Reinforcement Learning)**: 通过反馈循环，将高价值路径蒸馏为“基因”。
- **Event Log**: 基于 SQLite 的不可篡改操作流水线。

---

## 5. 🛡️ 安全与免疫机制 (Security & Immune)

- **ILS (Immune Law System)**: 就地治理核心，执行 5 阶段动作校验。
- **S4 (Physical Intercept)**: 文件系统级的物理拦截，防止越权修改。
- **Cognitive Guardian**: 定期巡检，识别并隔离“认知病毒”或无效链接。
- **Adrenaline Mechanism (sudo)**: 紧急状态下的临时权限提升。

---

## 6. 🔄 维护协议 (Maintenance Protocol)

- **governance_sync.py**: 确保 Agent 始终持有最新的标准与规则。
- **consistency_audit.py**: 定期扫描层级违规、断链与命名冲突。
- **heal (自愈)**: 针对 event_id 执行原子回滚。
- **Pulsar Heartbeat**: 每 5 分钟触发一次的系统自维护脉冲。

---

### 7. 🚀 LLM 路由与提供商 (LLM Router)

系统内置智能 LLM 路由，支持多模型自动切换。

| 提供商 (Provider) | 状态 | 特点 | 主要模型 |
| :--- | :--- | :--- | :--- |
| **Local (LM Studio)** | 🟢 ACTIVE | **本地主权**，完全私有化。 | `zai-org/glm-4.6v-flash` |
| **LongCat (龙猫)** | 🟢 ACTIVE | 美团开发，高性能通用。 | `LongCat-Flash-Chat` |
| **OpenCode Zen** | 🟢 ACTIVE | **高阶编码网关**，支持大量顶级模型。 | `minimax-m2.5-free` |
| **NVIDIA NIM** | 🟢 ACTIVE | **企业级推理加速**，支持 Llama 3.1 405B。 | `meta/llama-3.1-405b-instruct` |
| **SiliconFlow** | 🟢 ACTIVE | **国产算力加速**，极致性价比。 | `deepseek-ai/DeepSeek-V3` |
| **Groq** | 🟡 PENDING | 极速响应。 | `llama-3.3-70b-versatile` |
| **Cerebras** | 🟡 PENDING | 支持超大型模型。 | `llama-3.1-405b` |
| **Cloudflare** | 🟡 PENDING | 分布式边缘推理。 | `@cf/meta/llama-3-8b` |
