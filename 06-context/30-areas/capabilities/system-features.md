---
Type: Knowledge
Status: ACTIVE
Version: 1.6
Owner: '@Prime'
Created: 2026-02-21
Updated: 2026-02-25
Layer: L3
---

# 🧠 SharedBrain System Features & Usage Guide (功能清单)

**SSOT**: This file is the Single Source of Truth for all operational features, CLI commands, and subsystems. 
**Strategic Context**: Epoch Beta Phase 3.1 - The Hive Sovereignty & RSI.

---

## 📑 索引 (Index)

1. [🛠️ 核心交互工具 (Core CLI: `./brain`)](#1-核心交互工具-core-cli-brain)
2. [🧩 核心子系统 (Core Subsystems)](#2-核心子系统-core-subsystems)
3. [🛡️ 安全与免疫机制 (Security & Immune)](#3-安全与免疫机制-security--immune)
4. [🧬 自愈与演化 (Self-Healing & Evolution)](#4-自愈与演化-self-healing--evolution)
5. [🐝 算力经济与代谢 (Economy & Metabolism)](#5-算力经济与代谢-economy--metabolism)
6. [🤖 Agent 角色与工作流 (Agent Roles & Workflows)](#6-agent-角色与工作流-agent-roles--workflows)
7. [📚 知识与记忆管理 (Knowledge & Memory)](#7-知识与记忆管理-knowledge--memory)
8. [🚀 LLM 路由与提供商 (LLM Router)](#8-llm-路由与提供商-llm-router)

---

## 1. 🛠️ 核心交互工具 (Core CLI: `./brain`)

`./brain` 是系统的主入口。在 Epoch Beta 中，它已升级为 **Bun-Powered Sovereign Bridge**，支持中英双语指令。

| 命令 (Command / 中文) | 功能描述 (Description) | 使用示例 (Usage Example) |
| :--- | :--- | :--- |
| `status` / `状态` | 显示系统健康、主权对齐度及 Cortex 实时负载。 | `./brain status` |
| `v5_status` | 实时遥测：显示主权指纹、共振模式、EU 余额、**逻辑模组**及审计状态。 | `./brain v5_status` |
| `ask` / `提问` | 核心交互：**意图穿透** -> 主权签名 -> EU 质押 -> **Pro-GENE 组装**。 | `./brain ask "..."` |
| `complete` / `完成` | **[NEW]** 任务结算：计算 Utility 分数，退还质押并 mint 奖励。 | `./brain 完成 <ID> accept` |
| `metabolize` / `代谢`| 基因蒸馏：将思维残差固化为 DNA 特质，清理缓冲区。 | `./brain metabolize` |
| `dashboard` / `面板` | **[NEW]** 系统全景 Dashboard：整合状态、身份、主权、健康、免疫、审计等 10 大模块。 | `./brain dashboard` |
| `visualize` / `展示` | 视觉相干：更新 Dashboard V5 面板与 3D 知识图谱。 | `./brain visualize` |
| `symbol` / `符号` | 精准搜索：全域代码符号索引，支持多语言。 | `./brain symbol MyClass` |
| `qmd` | 语义召回：基于本地 BGE-M3 的 100% 离线检索。 | `./brain qmd search <tag>` |
| `whoami` / `身份` | 身份识别：展示当前角色、Circle 等级及主权密钥指纹。 | `./brain whoami` |
| `context` / `语境` | 提供目标文件的高效摘要（Frontmatter+结构），用于剪枝。 | `./brain context file.md` |
| `sync-mind` / `思维同步` | **认知交接**：保存/加载特定任务的逻辑快照，确保意识连续性。 | `./brain sync-mind task1` |
| `recap` / `复盘` | 总结最近的 N 个事件，快速建立情境感知。 | `./brain recap 5` |
| `think` / `思考` | 将易失性想法追加到缓冲区，由 Pulsar 自动持久化。 | `./brain think "需要优化.."` |
| `learn` / `学习` | **[NEW]** 将新知识持久化到长期记忆 (`07-memory/06-learnings`)。 | `./brain learn "主题" "内容"` |
| `offline` | Offline Mode 引擎，管理离线队列、本地缓存与连接监控。 | `./brain offline sync` |
| `guardian` | 运行 **Cognitive Guardian**。扫描支柱，执行语义级隔离。 | `./brain guardian --force` |
| `graph` / `图谱` | 直接操作 Matrix Graph，执行扩散激活检索（Energy-based）。 | `./brain graph recall ID` |
| `code` / `代码` | 以 Code Mode 执行精密 Python 脚本，支持 GBNF 验证。 | `./brain code --script ".."` |
| `flow` / `流程` | 运行神经流 (Neuroflow) 标准操作程序 (SOP)。 | `./brain flow start_task` |
| `capability` / `能力`| 查看系统能力矩阵 (`Capability Matrix`) 与 RFC 状态。 | `./brain capability` |
| `bus` / `总线` | 向上下文总线手动注入消息。 | `./brain bus "TYPE" "{}"` |
| `dream` / `梦境` | 触发进化引擎的“梦境模式”进行离线优化。 | `./brain dream` |
| `sudo` / `提权` | 尝试临时提升权限（肾上腺素机制），需 CCI > 0.95。 | `./brain sudo L2` |
| `heal` / `自愈` | 手动触发针对特定 event_id 的 S3 级别回滚。 | `./brain heal ev-123` |
| `audit` / `审计` | 运行物理层、治理层与记忆层的一致性审计。 | `./brain audit` |
| `relay` | 管理 Sovereign Relay 服务器（WebSocket 中继）。 | `./brain relay start` |

---

## 2. 🧩 核心子系统 (Core Subsystems)

*   **V5 Infrastructure (主权总线)**: 
    *   **TraceID Event Bus**: 跨域通信即审计，支持主权签名验证。
    *   **L0 Independent Auditor**: 独立运行的物理执法者，实时监控违规。
    *   **HiveMemory**: 统一持久化，支持并发控制与事务一致性。
*   **Cognitive OS (认知核心)**:
    *   **Pro-GENE Logic Scaffolding**: 高密度逻辑资产系统。支持意图穿透、多阶段自省验证、以及基于 ZK-PoA 的片段级主权签名。
    *   **Cortex & GENE**: 动态提示词组装引擎，支持 70/30 混合组装模型与突触可塑性（参数自动微调）。
    *   **Metabolic Engine**: 提取 Emotional Residuals，实现性格传承。
*   **Execution OS (执行沙箱)**:
    *   **Drone Sandbox (Tier B)**: 基于 Docker 的物理隔离，实现任务级轮回。

---

## 3. 🛡️ 安全与免疫机制 (Security & Immune)

- **ZK-PoA (零知识对齐证明)**: 物理硬件 + 代码完整性双重锁定。
- **Sovereign Key System**: 基于主密钥派生的分级授权体系。
- **Economic Freeze**: 审计员发现违规后自动锁定账户余额。
- **S4 Physical Intercept**: 禁止越权修改 L0-L2 核心文件。

---

## 4. 🧬 自愈与演化 (Self-Healing & Evolution)

- **Evo-Loop (RSI 闭环)**: 递归自我改进引擎。
    - **Violation Analysis**: 自动聚类分析 `l0_audit.db` 中的威胁模式。
    - **Auto-Rule Minting**: 自主生成防御 GENE 片段并注入基因库。
- **Dynamic Interceptor**: 基于“最高愿景”自动裁定规则是否生效。
- **Rule Reversibility**: 所有自生规则均可原子级回滚。

---

## 5. 🐝 算力经济与代谢 (Economy & Metabolism)

- **EU (Energy Unit)**: 系统的统一价值单位。
- **Staking & Slashing**: 任务前质押 1.0~2.0 EU，失败或违规将扣除。
- **Task-to-Nectar**: 任务完成后根据 Utility 评分自动 mint 奖励。
- **Welfare Baseline**: 自动补足（10 EU）与每日津贴，确保系统新陈代谢。

---

## 5. 🐝 算力经济与代谢 (Economy & Metabolism)

- **EU (Energy Unit)**: 系统的统一价值单位。
- **Staking & Slashing**: 任务前质押 1.0~2.0 EU，失败或违规将扣除。
- **Task-to-Nectar**: 任务完成后根据 Utility 评分自动 mint 奖励。
- **Welfare Baseline**: 自动补足（10 EU）与每日津贴，确保系统新陈代谢。

---

## 6. 🤖 Agent 角色与工作流 (Agent Roles & Workflows)

系统采用分层权限模型，确保外部 Agent 在安全范围内协作。

### 6.1 角色等级 (Circles)
- **Circle 0 (@Prime)**: 系统创造者，拥有 God Mode (INT0)。
- **Circle 1-2 (Board/Executive)**: 治理层，可修改规则与架构。
- **Circle 3 (@Worker)**: 执行层，负责代码编写与任务闭环。
- **Circle 4 (@Guest)**: 访客层，只读访问或受限交互。

---

## 7. 📚 知识与记忆管理 (Knowledge & Memory)

SharedBrain 区分“瞬时意识”与“永久记忆”。

- **qmd (Quantum Markdown)**: 结构化节点存储，支持分段检索。
- **Synapse (突触)**: 负责全域语义索引，支持 BGE-M3/Qwen 本地模型。
- **MemRL (Memory Reinforcement Learning)**: 通过反馈循环，将高价值路径蒸馏为“基因”。
- **Event Log**: 基于 SQLite 的不可篡改操作流水线。

---

## 8. 🔄 维护与同步协议 (Maintenance & Sync)

- **governance_sync.py**: 确保 Agent 始终持有最新的标准与规则。
- **consistency_audit.py**: 定期扫描层级违规、断链与命名冲突。
- **Visual Data Aggregator**: 跨界数据聚合，驱动 Dashboard V5。
- **Pulsar Heartbeat**: 每 5 分钟触发一次的系统自维护脉冲。

---

### 9. 🚀 LLM 路由与提供商 (LLM Router)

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
