---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Updated: '2026-03-14'
Authority: nucleus/Z-Core/L2-Law/
Layer: L2
Summary: Current technical blueprint and evolution path for SharedBrain B-OS.
Tags:
- architecture
- blueprint
- evolution
- system-design
---

## 0. 形式化摘要 ≝

```logic
Document(TechnicalBlueprint) :
    Define(Goal)    : 提供当前技术蓝图与演进方向的整体验证视图
    Define(Scope)   : 当前架构分析、技术债、演化路线与设计约束
□ (Blueprint_Useful ↔ Readers_can_connect_current_state_with_next_architectural_steps)
Constraint: "[!!] Blueprint content must distinguish current state from forward-looking evolution"
```

## 🤖 AI Semantic Context

> **AI 指引**: 需要从系统现状过渡到演进策略时，使用本页做桥接。
>
> **使用时机**:
> 1. 做架构审视和演进分析时
> 2. 需要理解当前技术蓝图与后续方向时
>
> **禁止行为**:
> - 不要把所有演进提案误读为已实施状态

# SharedBrain B-OS — 技术蓝图 (Technical Blueprint)

> **版本**: v5.5.0 (Epoch Omega · Phase: Federated Sovereignty)  
> **更新**: 2026-03-07  
> **受众**: 核心工程师、架构委员会、技术顾问
## 2. 当前实现状态分析

### 2.1 已实现组件清单

| 组件 | 所在模块 | 成熟度 | 说明 |
|------|----------|--------|------|
| **Z-Core (L0/L1/L2)** | `nucleus/Z-Core/` | 85% | 宪法层完整，L2 Law 执行部分待完善 |
| **Z-Microkernel** | `nucleus/Z-Microkernel/` | 80% | URI 路由、Cognitive Bus 稳定；Task Orchestrator 部分完成 |
| **Z-Spore / BaseMembrane** | `nucleus/Z-Spore/` | 75% | RWLock 沙箱、审计缓存完整；能力配额执行尚在测试 |
| **EnvResolver (SSOT)** | `nucleus/Z-Spore/init/env_resolver.py` | 90% | 软编码原则完整实施 |
| **IntentClassifier** | `organs/D-Execution/organs/intent_classifier.py` | 70% | 77关键词启发式完整；LLM 增强接口已留但未接入 |
| **Hatcher** | `organs/D-Execution/organs/engine/hatcher.py` | 80% | 三类 Handler (cli_subprocess / internal_thread / agent_cli) 完整 |
| **SwarmLifecycleManager** | `organs/D-Execution/` | 65% | 内存态管理完整；重启后状态丢失（无持久化） |
| **ResultAggregator** | `organs/D-Execution/organs/result_aggregator.py` | 85% | AggregatedReport + markdown 合成完整 |
| **ResultBus** | `organs/D-Execution/` | 80% | Thread-safe singleton；无流式推送 |
| **MCPServerManager** | `organs/D-Gateway/organs/mcp_server.py` | 75% | 4工具 JSON-RPC 2.0 完整；单节点，无集群 |
| **MCPClient** | `organs/D-Gateway/` | 80% | HTTP 客户端；retry 逻辑完整 |
| **WorkerContext / WorkerIdentity** | `nucleus/interfaces/worker_context.py` | 85% | 文件序列化/反序列化完整 |
| **KnowledgeInjector** | `organs/D-Gateway/organs/knowledge_injector.py` | 70% | 静态知识完整；NKS 动态查询依赖 HoloMemory 可用性 |
| **HoloMemoryInjector** | `organs/D-Gateway/organs/holo_memory_injector.py` | 65% | token-overlap 评分完整；向量检索路径部分完成 |
| **NectarEngine** | `organs/D-Economy/organs/nectar_engine.py` | 75% | 5因子公式完整；守恒约束执行 |
| **EnergyLedger** | `organs/D-Economy/organs/energy_ledger.py` | 70% | SQLite 持久化完整；实时计费未接真实 LLM token 计量 |
| **EUMonitor** | `organs/D-Economy/` | 60% | 阈值告警完整；自动节流策略待实现 |
| **QualityJudge** | `organs/D-Economy/` | 55% | L1/L2 层完整；L3 LLM 评分层未接入 |
| **HoloMemory / NKS** | `organs/D-Memory/` | 65% | 文件索引完整；LanceDB 向量检索路径需依赖安装 |
| **D-Immunity / Sandbox** | `organs/D-Immunity/` | 70% | 沙箱守卫、规则矩阵完整；异常检测部分完成 |
| **D-Genesis** | `organs/D-Genesis/` | 50% | 原型萃取完整；CrystallizationGate 自动进化待完善 |
| **D-Excretion** | `organs/D-Excretion/` | 60% | 日志归档完整；主动 GC 策略待实现 |
| **Synapse Link (P2P)** | `nucleus/Z-Microkernel/` | 10% | **存根（Stub）**，未实现跨节点通信 |
| **认证/授权层** | 无 | 0% | **完全缺失**，当前无 Auth 层 |
| **流式结果协议** | 无 | 0% | **完全缺失**，结果为批量模式 |

### 2.1.1 架构质量指标评估

| 质量维度 | 当前分数 | 目标分数 | 主要缺口 |
|---------|:-------:|:-------:|---------|
| **耦合度 (Coupling)** | 7/10 | 9/10 | Synapse Link Stub 导致跨节点耦合未解耦；`sys.path` 手动管理引入隐性耦合；D-Gateway 承载职责过多（MCP + KI + HMI + URI路由）|
| **内聚性 (Cohesion)** | 8/10 | 9/10 | 七大 Organ 边界整体清晰；D-Genesis 进化逻辑部分分散于 `archetypes/`，需收敛 |
| **测试覆盖率 (Test Coverage)** | 6/10 | 9/10 | `tests/property/` 依赖缺失（hypothesis 未安装）；`tests/e2e/` 需真实 daemon；benchmark 无 CI 自动基准对比；SwarmLifecycleManager 内存态缺乏崩溃恢复测试 |
| **文档覆盖率 (Doc Coverage)** | 7/10 | 9/10 | 核心 Organ 有架构文档；`D-Genesis`、`D-Excretion` API 文档稀薄；无面向 Worker 开发者的 SDK 参考文档 |
| **安全姿态 (Security Posture)** | 4/10 | 8/10 | MCP :7421 完全无认证（最高危缺口）；无进程级 Worker 沙箱隔离；WorkerContext 明文存储敏感上下文；SOUL.md 无密码学签名验证 |

> 分数说明：1-10 分，10 = 满分理想状态。综合架构质量当前评分 **6.4/10**（五维均值），目标 **8.8/10**（Epoch Gamma 升级条件）。

### 2.2 关键依赖关系图

```mermaid
graph TD
    CLI[bos_cli] --> PM[PossessionManager]
    CLI --> SLM[SwarmLifecycleManager]
    CLI --> RA[ResultAggregator]
    CLI --> MCP_C[MCPClient]

    PM --> IC[IntentClassifier]
    PM --> KI[KnowledgeInjector]
    PM --> HMI[HoloMemoryInjector]
    PM --> H[Hatcher]

    KI --> NKS[NKS Knowledge Graph]
    HMI --> HM[HoloMemory]
    NKS --> HM

    H --> SLM
    H --> WC[WorkerContext]
    H --> MCP_S[MCPServerManager :7421]

    MCP_S --> RB[ResultBus]
    RB --> RA
    RA --> NE[NectarEngine]
    NE --> EL[EnergyLedger SQLite]
    NE --> EUM[EUMonitor]

    WC --> BM[BaseMembrane RWLock]
    BM --> ER[EnvResolver]

    style MCP_S fill:#f9f,stroke:#333
    style EL fill:#bbf,stroke:#333
    style HM fill:#bfb,stroke:#333
```

### 2.3 已知技术债务

1. **SwarmLifecycleManager 内存态**：蜂群状态仅存于进程内存，daemon 重启后全部丢失。高优先级债务。
2. **IntentClassifier 无 LLM 集成**：当前纯启发式分类，对模糊指令的精确率约 72%，存在误判风险。
3. **MCP 单节点**：`MCPServerManager` 无集群模式，多节点部署时无状态同步机制。
4. **EnergyLedger 与真实 Token 计量脱节**：EU 预算基于固定系数，未接入 LLM provider 的实际 token 消耗 API。
5. **QualityJudge L3 层缺失**：LLM 评分层接口已定义，但未接入任何 LLM provider，质量评估停留于结构检查。
6. **无认证层**：任何进程均可访问 MCP port 7421，生产环境存在安全风险。
7. **HoloMemory 向量检索依赖**：LanceDB + sentence-transformers 未在所有环境安装；知识注入降级为 token-overlap 评分。
8. **D-Excretion GC 策略缺失**：历史数据归档后无主动清理，长期运行后 `data/` 目录将持续膨胀。
9. **测试覆盖不均**：`tests/property/`（hypothesis 未安装）和部分 `tests/tools/` 存在 `ModuleNotFoundError`，影响 CI 完整性。
10. **角色-Worker 解耦未完成**：`docs/20-architecture/33-role-worker-decoupling.md` 已规划但未全部落地，角色记忆目前仍部分绑定于 Worker 实例。
### ADR-002：启发式意图分类（vs LLM-based）

**背景**：决定 Task 的复杂度分级以驱动蜂群大小是关键决策路径。LLM-based 分类精度更高，但引入延迟（500ms+）和 EU 成本。

**决策**：使用 77 个关键词 + 规则引擎的启发式分类，在接口层保留 `_enhance_with_llm()` 钩子但默认关闭。

**实现位置**：`organs/D-Execution/organs/intent_classifier.py`

**后果**：
- ✅ 分类延迟 < 5ms，零 EU 消耗
- ✅ 确定性输出，易于测试
- ⚠️ 对复杂中文/混合语意指令精度约 72%
- ⚠️ 词汇驱动，无法理解语义层面的复杂度（如"帮我改个字"实则涉及大重构）
- 🔮 LLM 增强路径已预留，可按需激活

**替代方案未选择原因**：
- *全量 LLM 分类*：每次分类消耗 EU（500ms+ 延迟 + API 调用成本），高频任务提交场景下成本不可接受，且引入外部依赖使离线运行不可用
- *本地 ML 分类器（sklearn/ONNX）*：训练数据不足（缺少标注任务历史），部署引入模型文件（50MB+），且推理精度在小样本场景下未必优于精心调校的规则引擎
- *固定 Complexity → swarm_size 映射表*：过于僵化，无法适配用户自定义角色的独特任务语义，且配置表维护成本随角色增加而线性增长
### ADR-004：File-backed WorkerContext (.bos_worker_*.json)

**背景**：Hatcher spawn 外部 CLI Worker 时，需要将任务上下文传递给子进程。可选方案：环境变量（长度限制）、stdin pipe、共享文件、命令行参数。

**决策**：将完整 `WorkerContext` 序列化为 JSON 文件（`.bos_worker_context.json`），路径通过环境变量 `BOS_CONTEXT_FILE` 传递。

**实现位置**：`nucleus/interfaces/worker_context.py`

**后果**：
- ✅ 无长度限制，可携带任意大小的 memory_slices 和 knowledge_context
- ✅ Worker 可随时重新读取上下文（幂等）
- ✅ 便于调试——可直接 `cat` 查看 Worker 接收到的完整上下文
- ⚠️ 文件 I/O 安全依赖操作系统文件权限，非沙箱环境存在读取风险
- ⚠️ 临时文件清理依赖 D-Excretion GC，如 GC 失效则积累 `.bos_worker_*.json` 文件

**替代方案未选择原因**：
- *环境变量传参*：Linux 环境变量总长度上限约 131,072 字节，完整 `memory_slices` + `knowledge_context` 轻易超限；且不同 OS 限制不一致
- *stdin pipe*：CLI 子进程（尤其是 Claude Code）已使用 stdin 进行交互，无法同时用于上下文传输；内部线程 Worker 同样无 stdin 通道
- *命令行参数*：单参数长度上限约 4KB（ARG_MAX），不支持复杂嵌套 JSON 结构；日志中可见，存在安全泄露风险
- *gRPC / RPC 推送*：需要 Worker 先建立 RPC 连接再拉取上下文，增加 Worker 启动依赖和握手延迟
### ADR-006：BOS-URI 路由作为统一 Dispatch 机制

**背景**：Z-Microkernel 需要解耦 Caller 与 Organ 实现，支持未来跨节点路由扩展。

**决策**：设计 `bos://` URI scheme（如 `bos://organs/D-Execution/hatch`），通过 `URIRouter` 映射至 Organ handler 函数。

**实现位置**：`nucleus/Z-Microkernel/organs/`

**后果**：
- ✅ Caller 无需 import Organ 模块，通过 URI 松散耦合
- ✅ 路由表统一管理，可审计所有跨域调用
- ✅ URI scheme 天然支持未来扩展至 `bos://remote-node/...`
- ⚠️ 当前路由表是静态注册，动态注册能力有限
- ⚠️ 跨节点路由（远端 URI）仍为 Stub，未实现

**替代方案未选择原因**：
- *直接 import 调用（tight coupling）*：Caller 与 Organ 实现强绑定，Organ 重构或迁移时需同步修改所有 Caller，无法支持跨节点路由扩展
- *事件总线（EventBus + 回调注册）*：调试困难（调用链不可视化），不支持请求-响应模式（只有 fire-and-forget），难以审计跨域调用
- *内部 REST API（FastAPI 路由）*：将进程内调用变为 HTTP 往返（额外 2-5ms RTT），对高频内部调用过重；且与外部 Daemon API（7420 端口）产生职责混淆
### ADR-008：5 因子 Nectar 奖励公式

**背景**：需要激励 Worker 产出高质量、高效率的结果。奖励函数需要平衡质量、复杂度、时效性和资源效率。

**决策**：`Nectar = min(Base × Q × C × T × U, budget × 0.5)`，守恒约束：`session_nectar ≤ session_eu × 0.70`。

**实现位置**：`organs/D-Economy/organs/nectar_engine.py`

**后果**：
- ✅ 多因子平衡，避免单一维度的奖励劣化
- ✅ 守恒约束防止系统通货膨胀（Nectar 不能超过 EU 消耗的 70%）
- ✅ 质量低于 0.3 的结果获零奖励，过度消耗（> budget×2）同样零奖励
- ⚠️ 因子权重目前固定，无法根据任务类型自适应调整
- ⚠️ Q（质量分）目前仅来自 L1/L2 层评估，L3 LLM 评分未接入

**替代方案未选择原因**：
- *单一质量分（Q only）*：无法区分"高质量但极低效率消耗"与"高效但中等质量"的差异价值，Worker 可通过暴力消耗 EU 刷高 Base 奖励
- *纯线性奖励（Base × Q）*：缺少对时效性（T）和资源效率（U）的激励，导致 Worker 在非关键路径上无节制消耗预算
- *纯 LLM 判断奖励*：每次奖励计算需 LLM API 调用，引入循环依赖（Worker 产出→LLM 评估→EU 消耗→EU 余额影响奖励），且 LLM 宕机时奖励系统完全瘫痪
### ADR-010：SOUL.md 宪法文件作为系统最高权威

**背景**：系统需要一个不可修改的最高层级约束来源，防止自修改循环和越权操作。

**决策**：`SOUL.md` 定义 L0 宪法公理（Constitutional Axioms），所有 Agent 在 bootstrap 时读取并内化。代码层面通过 `BaseMembrane` Pre-audit 阻止任何修改 L0 内容的操作（除非 @Prime 显式授权）。

**实现位置**：`SOUL.md`（仓库根目录），`nucleus/Z-Spore/init/base_membrane.py`

**后果**：
- ✅ 宪法层不可被普通 Worker 修改，系统行为有最终边界保障
- ✅ SOUL.md 路径通过 `WorkerContext.soul_md_path` 注入，所有 Worker 可访问但不可改
- ⚠️ 宪法权威目前依赖约定（文件路径），无密码学签名验证
- ⚠️ @Prime 覆盖权限目前无多签机制，单点权威存在风险

**替代方案未选择原因**：
- *代码内嵌常量（hardcoded axioms）*：违反 Soft Coding Axiom；公理分散在多处难以统一审查和修改；无法在不修改代码的前提下调整边界约束
- *数据库存储宪法*：SQLite/JSON 数据库可被代码直接修改，缺乏不可变的物理保障；文件系统 `chmod 444` 权限比 DB 行级权限更直观、更难绕过
- *分布式共识存储（etcd / Raft）*：当前单节点阶段引入分布式共识是严重过度设计；且增加网络依赖，破坏离线/断网运行能力
### ADR-012：LLM 提供商统一抽象层

**背景**：B-OS 目前在多处直接调用 Ollama HTTP 端点和 OpenAI API，LLM 调用散布于 `IntentClassifier`、`NectarEngine` 等模块。随着 M2（LLM深度集成）推进，provider-specific 代码碎片化导致提供商切换成本极高。pi-mono 项目的 pi-ai 模块验证了单一客户端接口统一支持 OpenAI、Anthropic、Google、Ollama 的可行性。

**决策**：在 `organs/D-Execution/organs/` 引入 `LLMProviderRegistry`，提供商无感知客户端支持：(1) Ollama 本地推理，(2) OpenAI / Anthropic / Google 云端 API，(3) 通过 `BOS_LLM_BACKEND` 环境变量配置的自定义端点。`IntentClassifier` 及所有未来 LLM 依赖组件只允许通过 Registry 调用，禁止直接实例化 provider SDK。

**实现位置**：`organs/D-Execution/organs/llm_provider_registry.py`

**状态**：PROPOSED

**后果**：
- ✅ 提供商可移植：切换 Ollama ↔ OpenAI ↔ Anthropic 只需修改 `BOS_LLM_BACKEND` 配置，无需改动业务逻辑
- ✅ A/B 测试：同一任务可对比不同 provider 的延迟与质量，数据驱动 provider 选型
- ✅ 降级链（Fallback Chain）：本地 Ollama 失败时自动回退至云端 API，提升系统可用性
- ⚠️ 新增抽象层，约 200 LOC；provider 接口契约需随各 provider SDK 变更持续维护
- ⚠️ 各 provider 能力不对称（流式输出、函数调用、context 长度差异），抽象层需最低公分母约定或运行时能力协商机制

**替代方案未选择原因**：
- *继续散点调用（各模块直接调 API）*：每次新增 provider 或切换后端需逐一修改所有调用点，M2 扩展后调用点将超过 10 处；A/B 测试和降级逻辑无法复用，代码重复且难以统一审计
- *LangChain LLM 抽象*：引入 `langchain` 重量级依赖（50MB+，400+ 子模块），与 B-OS 零外部进程依赖、最小化外部包的设计原则冲突；LangChain 版本升级频繁，维护摩擦不可接受
- *OpenAI 兼容层（强制所有 provider 对齐 OpenAI 格式）*：Anthropic / Google 的 system prompt 格式、tool calling schema 与 OpenAI 存在语义差异，强制兼容层会掩盖 provider 特性并导致调试困难
### ADR-014：TUI 优先仪表板策略（TUI-First Dashboard）

**背景**：M3 路线图要求构建 Web Dashboard（FastAPI + htmx，依据 CR-003）。然而，pi-mono 的 pi-tui 模块验证了终端 UI 配合差分渲染（只重绘变更单元格）可实现全交互式实时仪表板，且部署复杂度接近于零（无需 Web 服务器和浏览器，仅需 `bos dashboard`）。CR-003 已决议选用 FastAPI+htmx 作为 Web Dashboard 方案；本 ADR 在此基础上增加 TUI *伴侣方案*，作为本地开发阶段的低成本首选交付物。

**决策**：以 Python `rich` 库（已作为运维策略 §9.4 依赖项存在）实现 `bos dashboard` TUI 命令，作为 **M3 首要交付物**，用于本地开发可视性。TUI 渲染面板包含：实时任务队列状态、蜂群 Worker 健康度、内存注入计数、EU 余额、近期审计日志条目。FastAPI+htmx Web Dashboard 降级为 M3 扩展目标 / M4 交付物，不影响 CR-003 既有决议的最终执行。

**实现位置**：`bin/bos` CLI 新增 `dashboard` 子命令；`organs/D-Monitoring/organs/tui_dashboard.py`

**状态**：ACCEPTED（M3 首要交付，Web Dashboard 延至 M4）

**后果**：
- ✅ `rich` 已是现有依赖，零新增第三方包引入
- ✅ `bos dashboard` 本地开发调试无需启动 Web 服务器，冷启动时间 < 1s
- ✅ 差分渲染策略（仅刷新变更区域）将终端 CPU 占用控制在 1% 以内
- ✅ 不阻塞 Web Dashboard：CR-003 决议保留，FastAPI+htmx 实现在 M4 继续推进
- ⚠️ TUI 不可通过浏览器远程访问，无法满足 Web Dashboard 的多用户 / 远程观测需求
- ⚠️ 终端宽度限制（通常 80–200 列）制约可展示的信息密度

**替代方案未选择原因**：
- *直接跳过 TUI，仅交付 Web Dashboard（原 CR-003 方案）*：FastAPI+htmx 实现周期约 3–4 周（含前端模板、路由、SSE 推送），M3 里程碑内工期紧张；本地开发者在 Web Dashboard 就绪前缺乏实时可视化诊断手段
- *`curses` 原生 TUI*：跨平台兼容性差（Windows 上 `curses` 支持不完整），API 晦涩难用；`rich` 提供更高抽象且已在 B-OS 技术栈中，无需额外学习成本
- *Textual 框架（`rich` 高级封装）*：Textual 提供更完整的组件系统，但引入额外依赖；B-OS 仪表板当前需求（只读展示、自动刷新）用 `rich.Live` 即可满足，Textual 的复杂度属于过度设计
## 4. 技术演进蓝图

### 4.1 近期（Next 3 months）— 稳定化与完善

**目标状态**：系统可在生产环境单节点可靠运行，核心功能无重大已知缺陷，测试覆盖率 ≥ 85%。

**桥接路径（从当前状态到目标状态）**：

```
当前状态                          桥接步骤                            目标状态
───────────────────────────       ──────────────────────────────       ──────────────────────────────
SwarmLifecycleManager             Step 1: 新增 SwarmPersistenceAdapter  重启后蜂群状态 100% 恢复
（纯内存 dict，重启即失）    →    接口层（无破坏性变更）          →   （SQLite WAL 持久化）
                                  Step 2: 迁移 swarm_states → SQLite

MCP :7421（无认证，完全暴露）→    Step 1: 新增 BearerTokenMiddleware    MCP 未授权访问 100% 阻断
                                  Step 2: 生成 BOS_MCP_AUTH_TOKEN       （过渡期支持无 token 降级）
                                  Step 3: Worker SDK 注入 token

LLM 接入（空钩子，未激活）   →    Step 1: QualityJudge L3 首先接入     LLM 增强分类 + 质量评分
                                  Step 2: IntentClassifier 增强模式     （fallback to heuristics 保留）
```

> **Phase 5 Pipeline 当前状态**：`possess → classify → memory_inject → swarm_spawn → MCP → execute → result_bus → aggregate` 全链路**已完成** ✅，近期目标是强化各节点的鲁棒性（持久化、认证、LLM 增强），而非改变管线拓扑结构。

#### 技术任务

| 任务 | 模块 | 优先级 |
|------|------|--------|
| SwarmLifecycleManager 持久化（SQLite/Redis） | `organs/D-Execution/` | P0 |
| MCP Server 加入 Bearer Token 认证 | `organs/D-Gateway/organs/mcp_server.py` | P0 |
| QualityJudge L3 层接入 LLM API | `organs/D-Economy/organs/quality_judge.py` | P1 |
| IntentClassifier LLM 增强模式激活 | `organs/D-Execution/organs/intent_classifier.py` | P1 |
| EnergyLedger 接入 LLM Token 实时计量 | `organs/D-Economy/organs/energy_ledger.py` | P1 |
| D-Excretion 主动 GC 策略（TTL-based） | `organs/D-Excretion/` | P2 |
| 修复 tests/property + tests/tools 中的 ModuleNotFoundError | `tests/` | P2 |
| HoloMemory LanceDB 向量检索稳定化 | `organs/D-Memory/` | P2 |
| 角色-Worker 解耦全量落地 | `nucleus/interfaces/`, `organs/D-Execution/` | P1 |

**风险**：SwarmLifecycleManager 持久化需要考虑并发写入时的一致性；LLM 集成引入外部依赖，需降级策略（fallback to heuristics）。

**成功指标**：
- daemon 重启后蜂群状态恢复率 100%
- CI 中零 ModuleNotFoundError
- MCP 未授权访问测试通过率 100%

### 4.2 中期（3-9 months）— 核心能力扩展

**目标状态**：系统支持流式结果协议、多模型 Worker、完整的经济系统，以及完善的角色持久化生命周期。

**桥接路径（从当前批量模式到流式 + 完整经济系统）**：

```
当前状态                          桥接步骤                              目标状态
───────────────────────────       ──────────────────────────────────    ──────────────────────────────
ResultBus（同步 dict 批量收集）→  Step 1: 新增 StreamingResultBus       首条结果到 CLI 延迟 < 1s
+ ResultAggregator（全等待）       Step 2: MCP /mcp/stream SSE 端点      （增量聚合，非全批等待）
                                  Step 3: CLI bos results --stream
                                  桥接关键：STREAMING_MODE feature flag，
                                  渐进迁移，批量模式继续可用

EnergyLedger（固定 EU 系数）  →   Step 1: EU 系数表移至                 多 Provider 实时定价
                                  config/economy/provider_rates.yaml   （OpenAI / Anthropic / Ollama）
                                  Step 2: 接入 OpenAI Token Usage API
                                  Step 3: 多 Provider 适配器接口

HoloMemory（token-overlap     →   Step 1: 条件导入 LanceDB（已有框架）  向量检索召回率 > 80%
 fallback，O(N×M) 性能）          Step 2: ANN 索引构建工具命令          （完全替代 token-overlap）
                                  Step 3: FactGraph 持久化图谱           跨角色知识共享
```

#### 技术任务

**流式结果协议（Streaming Result Protocol）**：
- 设计 `StreamingResultBus`，支持 Server-Sent Events (SSE) 或 WebSocket
- `MCPServerManager` 新增 `/mcp/stream` endpoint
- `ResultAggregator` 支持增量聚合模式
- CLI `bos results --stream` 实时输出

**完整经济系统**：
- `EnergyLedger` 接入多 LLM Provider 实时定价（OpenAI、Anthropic、本地 Ollama）
- `NectarEngine` 因子权重自适应（基于历史任务数据学习）
- `QualityJudge` 三层完整激活：L1（语法）→ L2（测试结果）→ L3（LLM 语义评分）
- 实现 EU 跨会话累积与余额转移

**D-Memory 强化**：
- HoloMemory 全量切换至 LanceDB 向量检索（替代 token-overlap）
- FactGraph 语义关系图谱持久化
- NKS（Nucleus Knowledge Store）跨角色知识共享机制
- `KnowledgeInjector` 支持动态上下文窗口管理（避免超出 LLM context limit）

**CrystallizationGate 自动进化**：
- `organs/D-Genesis/` 实现 Archetype 基于使用频率的自动演化
- 低效 Worker 模板自动标记为 deprecated

**风险**：流式协议变更需同步更新 CLI、MCPClient、Worker SDK，改动面较大；LanceDB 依赖安装在不同 OS 存在兼容性问题。

**成功指标**：
- 首个 TaskResult 到 CLI 显示延迟 < 1s（流式模式）
- QualityJudge L3 层 Kappa 系数 > 0.7（与人工评分对比）
- HoloMemory 向量检索召回率 > 80%（测试集）

### 4.3 远期（9-18 months）— 分布式联邦化

**目标状态**：B-OS 支持多节点 P2P 联邦，蜂群可跨机器分布式调度，实现真正的"数字生命体网络"。

**桥接路径（从单节点 Stub 到真实 P2P 联邦）**：

```
当前状态                          桥接步骤（分阶段，不可跳跃）           目标状态
───────────────────────────       ──────────────────────────────────    ──────────────────────────────
Synapse Link（完全 Stub）     →   阶段 A: 主从拓扑（1 Primary +         全 P2P Mesh 联邦
                                    N Secondary，静态注册表）           （Gossip 节点发现 + 动态路由）
                                  阶段 B: mDNS 本地网络自动发现
                                  阶段 C: Gossip Protocol 状态同步
                                  阶段 D: 全 Mesh P2P 路由
                                  桥接关键：BOS_CLUSTER_KEY 已预置，
                                  URI scheme bos://remote-node/ 已预留

单节点 MCPServerManager       →   阶段 A: MCPClusterProxy（轮询代理）   集群化 MCP
（无集群能力）                     阶段 B: Leader/Follower 选举          跨节点 ResultBus 汇聚
                                  阶段 C: 分布式消息队列 ResultBus
                                  桥接关键：现有 JSON-RPC 2.0 协议
                                  在客户端层透明，无需 Worker 改动

约定式身份认证                →   阶段 A: SOUL.md Ed25519 签名验证      零信任密码学身份体系
（SOVEREIGN_KEY 明文约定）         阶段 B: @Prime M-of-N 多签机制        Worker X.509/DID 证书
                                  阶段 C: Worker 身份证书颁发
```

> ⚠️ **关键约束**：P2P 联邦必须严格按阶段推进，禁止跳跃。网络分区、拜占庭容错、时钟同步均需专项设计。建议每完成一个阶段后，进行至少 30 天的稳定性验证再推进下一阶段。

#### 技术任务

**Synapse Link 实现（当前初始版本 → 真实 P2P）**：
- 完善 `nucleus/Z-Microkernel/` 中的 Synapse Link 实现
- 设计 Gossip Protocol 节点发现（`organs/D-Gateway/` 扩展）
- `BOS_CLUSTER_KEY` 用于节点间认证（已预置环境变量）
- 实现 `bos://remote-node/...` URI 路由至远端节点

**MCP 集群模式**：
- `MCPServerManager` 支持 Leader/Follower 选举（Raft 简化版或 etcd 集成）
- 跨节点 ResultBus 汇聚（分布式消息队列）
- 多节点 EnergyLedger 同步（最终一致性）

**分布式蜂群调度**：
- `SwarmLifecycleManager` 感知集群节点负载
- Worker 可调度到远端节点执行（`Hatcher` 新增 remote_subprocess handler）
- `TaskResult` 跨节点路由回发起节点

**密码学身份与零信任架构**：
- SOUL.md 宪法文件的 Ed25519 签名验证
- @Prime 授权的多签机制（M-of-N）
- Worker 身份证书（X.509 或 DID）

**风险**：P2P 联邦是系统最复杂的演进，网络分区、拜占庭容错、时钟同步均需专项设计。建议先实现主从拓扑（1 主 + N 从），再迭代至全 P2P mesh。

**成功指标**：
- 3 节点集群中单节点故障后蜂群任务自动迁移 < 30s
- 跨节点 Worker 通信延迟 P99 < 50ms（局域网）
- SOUL.md 签名验证通过率 100%
## 6. 性能与可扩展性设计

### 6.1 当前性能基准

基于代码中 `tests/benchmark/` 和 `tests/performance/` 的框架，当前可测量基准：

| 指标 | 预估值 | 测量条件 |
|------|--------|----------|
| IntentClassifier 分类延迟 | < 5ms | 单进程，启发式模式 |
| MCP post_result RTT | < 10ms | localhost HTTP |
| Hatcher CLI spawn 延迟 | 100-500ms | 含 Python 解释器启动 |
| Hatcher internal_thread spawn | < 10ms | 无额外进程开销 |
| ResultAggregator 合成（N=5 workers） | < 50ms | 批量模式 |
| EnergyLedger 写入 | < 5ms | SQLite WAL 模式 |
| HoloMemory token-overlap 检索 | < 100ms | 1000条记录 |
| HoloMemory LanceDB 向量检索 | < 20ms | 向量索引已构建 |

### 6.2 瓶颈分析

**当前瓶颈（按优先级）**：

1. **CLI Worker 冷启动**（100-500ms）：每个 `agent_cli` Handler 启动新 Python 解释器进程，进程池或 Persistent Worker 可将延迟降至 < 50ms。
2. **批量结果聚合**（阻塞）：`ResultAggregator.aggregate()` 需等待所有 Worker 完成，无增量输出。流式协议可解决。
3. **MCP Server 单线程序列化**：`ThreadingMixIn` 虽支持并发连接，但 `ResultBus` 写入仍串行。高并发 Worker（> 20）时可能出现锁争用。
4. **HoloMemory fallback 模式**：token-overlap 评分时间复杂度 O(N×M)，记录超过 10,000 条后性能下降显著。

### 6.3 扩展性设计原则

**水平扩展限制**：当前架构基本是单节点垂直扩展。以下设计已为水平扩展预留接口：

- `BOS_CLUSTER_KEY` 环境变量预置
- `bos://` URI scheme 支持 remote 路由（待实现）
- `EnergyLedger` 采用 SQLite（可替换为 PostgreSQL 或分布式 KV）
- `MCPServerManager` 端口可配置（`BOS_MCP_PORT`）

**扩展路径**：
```
阶段1 (当前): 单节点，单 daemon，N 个本地 Worker
阶段2 (中期): 单节点，多 MCP Server 实例（不同端口），负载均衡
阶段3 (远期): 多节点集群，P2P Synapse Link，分布式 ResultBus
```
## 8. 测试架构

### 8.1 当前测试覆盖

| 测试类型 | 目录 | 状态 | 备注 |
|----------|------|------|------|
| Unit Tests | `tests/unit/` | ✅ 稳定 | 覆盖各 Organ 核心逻辑 |
| Integration Tests | `tests/integration/` | ✅ 稳定 | 多组件协作流程 |
| E2E Tests | `tests/e2e/` | ⚠️ 需 daemon | `requires_daemon` marker |
| Architecture Tests | `tests/architecture/` | ✅ 稳定 | 架构不变量检查 |
| Chaos Tests | `tests/chaos/` | ⚠️ 实验性 | 数字遗忘和恢复场景 |
| Contract Tests | `tests/contracts/` | ✅ 稳定 | 接口契约验证 |
| Benchmark Tests | `tests/benchmark/` | ⚠️ 手动触发 | `benchmark` marker |
| Performance Tests | `tests/performance/` | ⚠️ 手动触发 | 负载压测 |
| Property Tests | `tests/property/` | ❌ 依赖缺失 | hypothesis 未安装 |
| Fuzz Tests | `tests/fuzz/` | ⚠️ 实验性 | 模糊测试框架 |
| Nucleus Tests | `nucleus/` 内嵌 | ✅ 稳定 | 协议单元测试 |
| Organ Tests | `tests/organs/` | ✅ 稳定 | Organ 组件测试 |

**覆盖率目标**：85%（`pyproject.toml: fail_under = 85`，`branch = true`）

### 8.2 测试分层策略

```
┌─────────────────────────────────────┐
│          E2E Tests (少量)            │  ← 真实 daemon + 真实 Worker
│    tests/e2e/, requires_daemon      │
├─────────────────────────────────────┤
│        Integration Tests            │  ← 多组件协作，Mock 外部依赖
│        tests/integration/           │
├─────────────────────────────────────┤
│          Unit Tests (大量)           │  ← 单组件，全 Mock
│     tests/unit/, tests/organs/      │
└─────────────────────────────────────┘
```

**Pytest Markers 驱动 CI 分层**：
- 快速 CI（< 2min）：默认，排除 `slow`, `benchmark`, `e2e`, `ollama`, `requires_daemon`
- 集成 CI（< 10min）：加入 `integration`
- 完整 CI（< 30min）：加入 `e2e`（需 daemon）
- 本地 Benchmark：`pytest -m benchmark`

### 8.3 缺失的测试类型

1. **混沌工程测试（Chaos Engineering）**：`tests/chaos/` 存在但覆盖有限，缺少 MCP Server 崩溃恢复、Worker 进程被 kill 等场景
2. **属性测试（Property-based Testing）**：`tests/property/` 中 hypothesis 未安装，NectarEngine 公式和 IntentClassifier 等适合属性测试的组件无覆盖
3. **安全测试**：无针对 MCP 未认证访问、BaseMembrane 绕过的专项安全测试
4. **性能回归测试**：benchmark 测试存在但无 CI 自动对比基准的机制
5. **Mutation Testing**：未配置 mutmut 或类似工具检测测试有效性
6. **跨平台测试**：LanceDB 在 ARM/x86 的兼容性测试缺失
## 10. 与竞品的技术对比

| 维度 | SharedBrain B-OS | LangChain | CrewAI | AutoGPT | Temporal.io |
|------|-----------------|-----------|--------|---------|-------------|
| **核心定位** | 数字生命体 OS | LLM 调用编排框架 | 多角色 Agent 团队 | 自主 Goal-seeking Agent | 工作流编排引擎 |
| **架构模式** | 微内核 + 七大器官 | 链式 Pipeline | 角色-任务图 | 规划-执行循环 | 有状态工作流 DAG |
| **Worker 隔离** | 进程级 + 线程级 | 无（同进程） | 无（同进程） | 无 | Workflow Worker 进程 |
| **资源计量** | EU + Nectar 经济系统 | 无 | 无 | 无 | 无（需自定义） |
| **状态持久化** | 部分（SQLite，内存有缺口）| 无（需 LangGraph） | 无 | 文件系统 | 完整（事件溯源）|
| **跨进程通信** | HTTP JSON-RPC 2.0 :7421 | 无 | 无 | 无 | gRPC + event sourcing |
| **安全模型** | BaseMembrane（线程级）| 无 | 无 | 无 | 工作流级隔离 |
| **分布式支持** | Stub（待实现）| 无 | 无 | 无 | **原生分布式** |
| **流式结果** | ❌ 未实现 | 部分（streaming callbacks）| ❌ 无 | ❌ 无 | ✅ 内置 |
| **生态成熟度** | 实验性（v5.5.0 Omega）| 成熟（生产就绪）| 成熟 | 成熟 | **企业级成熟**|
| **宪法/价值观层** | ✅ SOUL.md + L0 Axioms | ❌ 无 | ❌ 无 | ❌ 无 | ❌ 无 |
| **角色持久化身份** | ✅ 设计中（解耦进行中）| ❌ 无 | ⚠️ 部分 | ❌ 无 | ❌ 无 |
| **自适应经济激励** | ✅ Nectar 5-factor | ❌ 无 | ❌ 无 | ❌ 无 | ❌ 无 |

**竞争差异化优势**：
1. **宪法层（SOUL.md + L0 Axioms）**：业界唯一具备不可变价值观约束层的 Agent OS，其他框架均无
2. **EU/Nectar 经济系统**：将资源消耗类比生物代谢，激励机制内置于 OS 层，而非应用层
3. **角色持久化身份**：跨 Worker 实例的角色记忆连续性是独特设计，CrewAI 角色在任务结束后不保留记忆
4. **微内核架构**：七大 Organ 边界清晰，各自可独立演进，比 LangChain 的单体 pipeline 更易维护

**竞争劣势（需正视）**：
1. **分布式能力**：Temporal.io 的分布式状态机远优于当前 Stub 状态的 Synapse Link
2. **生态成熟度**：LangChain 拥有数千 Integration，B-OS 目前仅 Claude Code + 内部线程
3. **文档与 DX**：成熟框架有完整的 Getting Started 教程，B-OS 的学习曲线显著更陡
## 附录 A：目录结构完整索引

```
SharedBrain/
├── nucleus/
│   ├── Z-Core/
│   │   ├── L0-Genome/          # 不可变宪法公理
│   │   ├── L1-Intent/          # 意图层规则
│   │   └── L2-Law/             # 执法层规则
│   ├── Z-Microkernel/
│   │   ├── organs/             # URIRouter, CognitiveBus, TaskOrchestrator
│   │   └── meta_protocol/      # Synapse Link (planned)
│   └── Z-Spore/
│       ├── init/               # BaseMembrane, EnvResolver
│       ├── archetypes/workers/ # swarm_spores.yaml
│       └── dna/                # Meta-protocol config
├── organs/
│   ├── D-Execution/organs/     # Hatcher, SwarmLifecycleManager, IntentClassifier, ResultAggregator
│   ├── D-Economy/organs/       # NectarEngine, EnergyLedger, EUMonitor, QualityJudge
│   ├── D-Memory/               # HoloMemory, FactGraph, NKS
│   ├── D-Immunity/             # Sandbox guards, AnomalyDetector, RuleMatrix
│   ├── D-Genesis/              # CrystallizationGate
│   ├── D-Excretion/            # LogArchive, GC
│   └── D-Gateway/organs/       # MCPServerManager, MCPClient, KnowledgeInjector, HoloMemoryInjector
├── bin/
│   ├── bos_cli/                # CLI commands: possess, task, swarm, results, mcp
│   └── bos_daemon/             # Long-running daemon (port 7420)
├── tests/
│   ├── unit/, integration/, e2e/, architecture/
│   ├── chaos/, contracts/, benchmark/, performance/
│   ├── property/, fuzz/
│   └── organs/, nucleus/, tools/
├── docs/
│   ├── 20-architecture/        # 本文档所在目录
│   ├── 50-reference/           # 简化架构指南
│   └── 90-internal/governance/ # ADRs, RFCs
├── config/                     # 配置文件 + 角色定义 + 插件示例
│   ├── roles/                  # 角色定义 YAML 文件（原 roles/ 根目录，P9 迁入）
│   └── plugins/                # 插件示例（原 plugins/ 根目录，P9 迁入）
├── data/                       # 运行时数据 (bos_mcp/, holo_memory/, ...)
├── SOUL.md                     # 宪法文件（不可修改）
├── version.json                # v5.5.0 Omega
└── pyproject.toml              # 项目配置
```
*本文档由架构委员会（CTO: @Prime）于 2026-03-07 编写，基于 v5.5.0 代码库现状分析。  
所有"待实现"项均已在演进蓝图（Section 4）中规划时间线。*

*技术蓝图是活文档，应随每个重大架构决策同步更新。*
