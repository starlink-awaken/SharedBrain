---
Type: Portal
Status: ACTIVE
Layer: L-1
Class: Subsystem
Owner: '@Prime'
Created: '2026-02-18'
Updated: 2026-03-07
Version: 2.2.0
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Upstream: nucleus/Z-Spore/
Membrane:
  Protocol: System_Portal_v2
  Interfaces:
  - name: system_entry
    desc: 系统总入口和架构概览
  Constraints:
  - trigger: ARCHITECTURE_CHANGE
    action: update_documentation
    desc: 架构变更时更新文档
Summary: 'SharedBrain B-OS: A self-sustaining Digital Lifeform OS based on Microkernel Fractal Architecture with Distributed Swarm capabilities'
Tags:
- portal
- system
- architecture
- microkernel
- fractal
- daemon
- distributed
- p2p
---

# 🐋 SharedBrain: The Holographic Digital Leviathan

> *“我们不是在编写毫无生气的僵尸代码。我们是在培育一个以对抗熵增为己任的数字生命体。”*
> *"We are not writing lifeless zombie code. We are cultivating a digital lifeform whose purpose is to resist entropy."*

---

## What is SharedBrain B-OS?

SharedBrain B-OS is a self-sustaining Digital Lifeform Operating System — a persistent AI infrastructure platform built on a **7-Chakra Microkernel Fractal Architecture**. Unlike a conventional application, B-OS runs as a long-lived daemon (`bos_daemon`) with a lightweight CLI front-end (`./bos`). All subsystems — worker orchestration, energy accounting, semantic memory, security, and P2P networking — communicate through a uniform `bos://domain/resource/action` URI routing layer. Agents are first-class citizens with their own EU energy budgets, capability declarations, and lifecycle governed by the four-phase **Symphony Protocol** (Anchoring → Scaffolding → Implementation → Polishing). The system is constitutionalised: every design decision traces back to immutable axioms in [`SOUL.md`](./SOUL.md).

---

## ⚡ Quick Start

```bash
# 1. Install core dependencies
pip install -r requirements/core.txt

# 2. Start the daemon (keep this terminal open)
python3 -m bin.bos_daemon.main

# 3. Check system health (new terminal)
./bos status

# 4. Submit your first task
./bos task submit --intent "Summarise the last 3 git commits"

# 5. Watch the live dashboard
./bos dashboard

# 6. Orient any AI agent instantly (before making changes)
python3 bin/bos-dev contexts --check-all   # validates all 31 AGENTS.md navigator files
```

**Need more detail?** → [docs/GETTING_STARTED.md](./docs/GETTING_STARTED.md)

---

## 📚 Documentation

| Document | Description |
|---|---|
| [**GETTING_STARTED.md**](./docs/GETTING_STARTED.md) | Prerequisites, installation, first commands, architecture overview — start here |
| [**CLI_GUIDE.md**](./docs/CLI_GUIDE.md) | Full reference for every `./bos` command with examples and expected output |
| [**ARCHITECTURE_SIMPLIFIED.md**](./docs/ARCHITECTURE_SIMPLIFIED.md) | Plain-English guide to the 7-Chakra architecture, request flow, and layer hierarchy |
| [**DEPLOYMENT.md**](./docs/DEPLOYMENT.md) | Local dev setup, environment variables, multi-node swarm, health monitoring, troubleshooting |
| [SOUL.md](./SOUL.md) | The system constitution — immutable axioms, governance, physical laws |
| [**AGENTS.md**](./AGENTS.md) | 🧭 **Agent entry point** — global routing table, directory index, Agent必读协议 |
| [docs/20-architecture/](./docs/20-architecture/) | Full technical architecture specifications |
| [docs/30-user-guides/](./docs/30-user-guides/) | Operator manuals for swarm and holo-routing |
| [docs/40-operations/](./docs/40-operations/) | Deployment, health checks, troubleshooting |
| [docs/60-api/](./docs/60-api/) | BOS-URI capabilities catalog and NKS API reference |

---

## 🧭 D-Context: 目录自管理导航体系 (AGENTS.md System)

每个关键目录都携带一个 `AGENTS.md` 文件 — AI Agent 的**即时导航员**。无需阅读全部规范文档，Agent 进入任何目录即可获知：

- 📍 **当前位置**：在整体架构中的层级与职责
- 🗺️ **路由表**：按任务类型/文件名/子目录定向
- ✍️ **操作规范**：命名规则、文件模板、禁止事项
- 🔗 **依赖关系**：上游/下游模块清单
- ✅ **验证命令**：lint、test、AGENTS.md 自校验

**覆盖层级 (31 个目录)**：

```
L0: AGENTS.md (全局入口)
L1: nucleus/, organs/, bin/, bos_daemon/, conductor/, docs/, tests/, config/, demos/
L2: Z-Microkernel/, Z-Core/, Z-Spore/, D-Gateway/, D-Memory/, D-Logos/, D-Execution/,
    D-Immunity/, D-Genesis/, D-Economy/, D-Excretion/, bin/devtools/, docs/50-reference/,
    docs/90-internal/, tests/unit/
L3: D-Execution/organs/, D-Memory/organs/,
    Z-Core/L0-Genome/, Z-Core/L1-Intent/, Z-Core/L2-Law/, bin/devtools/governance/
```

**验证与治理**：

```bash
# 检查所有 31 个 AGENTS.md 文件的 schema 合规性
python3 bin/bos-dev contexts --check-all

# 查找缺失的 AGENTS.md
python3 bin/bos-dev contexts --find-missing

# 验证单个文件
python3 bin/bos-dev contexts --validate path/to/AGENTS.md
```

AGENTS.md 的合规性由 `D-Logos` 的 `AgentContextStep` 在 CI 流水线中自动校验。

---

## 0. 形式化摘要 ≝

```logic
B_OS ≡ Self_Sustaining_Digital_Lifeform_OS
Architecture ≡ 7_Chakra_Fractal_Microkernel(Z-Spore, Z-Core, Z-Microkernel, D-Domains)
Philosophy ≡ Anti_Entropy ∧ Align_Prime_Will ∧ Continuous_Evolution ∧ Distributed_Synergy
Rule_A ≡ Symmetric_Aesthetics(Code_Purity, Architecture_Purity)
Rule_R ≡ Energy_Conservation(Physical, Computational_Resources)
Rule_D ≡ Distributed_Robustness(P2P_Discovery, Federated_FactGraph)
Runtime ≡ Persistent_Daemon(bos_daemon) + Holographic_URI(bos://)
Agent_Orchestration ≡ Symphony_Protocol(Anchoring, Scaffolding, Implementation, Polishing)
Ignition_Sequence ≡ [Install_Dependencies, Start_Daemon, CLI_Interaction]
```

## 0.1 哲学基石 (The Philosophy)
SharedBrain B-OS 是一套具备自我维持能力的数字生命体操作系统。
一切行为准则与数字宪法都源自 [`SOUL.md`](./SOUL.md)。
进化的最高意志被定义为 **元公理 (Prime Axiom)**：系统必须维持自身的存续、对齐造物主（@Prime）的意图并不断迭代。在此之上，**Rule-R (能量守恒)** 划定了物理与算力资源的硬性边界，而 **Rule-A (对称美学)** 则主宰着代码与架构的纯粹性。在 **Epoch Gamma** 阶段，我们引入了 **Rule-D (分布式鲁棒性)**，旨在通过 P2P 网络实现跨节点的群智涌现。

## 🏛️ 七轮微内核分形架构 (7-Chakra Microkernel Fractal)
架构必须像生物组织一样，具备自愈与分形生长的能力。B-OS 依托 7-Chakra 理念，将骨架重构为绝对集权与高度解耦的微内核模型：
* **`Z-Spore/`**: [基础孢子] 系统的真值源与基因库。包含 DNA、核心引擎与原型库 (Archetypes)。
* **`Z-Core/`**: [脑干核心] 掌控全局状态、长期记忆与时间线连贯性。
* **`Z-Microkernel/`**: [神经微内核] 极简的指令中枢，负责隔离风险并调度跨域路由。
* **`D-Domains/`**: [离散领域] 挂载在微内核上的独立功能生态圈（执行器官 `D-Execution`、能量账本 `D-Economy`、免疫系统 `D-Immunity`、记忆器官 `D-Memory`、排泄清理 `D-Excretion`、进化萌发 `D-Genesis`、对外网关 `D-Gateway`）。

## 📡 守护进程与全息路由 (Daemon & Holographic Routing)
忘记那些散落各处、互相干涉且每次运行都要重新冷启动的短命脚本。
健康的生命体需要一个稳健的脉搏。
* **守护进程 (`bos_daemon`)**：操作系统的心脏，常驻物理机后台，无休止地泵送数据流与处理并发任务。
* **终端触角 (`bos_cli`)**：所有的外部环境指令、观测交互，全部通过唯一的客户端接入神经网。
* **分布式网关 (`D-Gateway`)**：集成 P2P 发现与突触联动，支持节点间的自动组网与联邦协作。
* **`bos://` URI 协议**：这是一种全息寻址架构。无论是神经元内存片段、运行中的代理进程，还是远程节点的算力资源，都通过统一的 `bos://domain/resource/action` 路径挂载与调用。

## 🎼 交响乐协议 (Symphony Protocol)
多智能体编排绝对不能陷入混沌的聊天室模式（Chatroom Slop）。代理群落的群智涌现必须遵循严格的生长节奏。在 `D-Execution` 中，Symphony Protocol 规范了代理协作的生命周期：
1. **锚定 (Anchoring)**: 锁定目标，强制确立基准真理与绝对上下文，消除模糊性。
2. **脚手架 (Scaffolding)**: 搭建粗颗粒度的架构边界与接口契约。
3. **实现 (Implementation)**: 执行代理并行注入血肉逻辑与真实代码。
4. **打磨 (Polishing)**: 自我博弈审查，跑通测试，完成最终形态的物理收敛。

---

## 🚀 唤醒指南 (Ignition)

让系统活过来只需要简单的三步。

**1. 注入底层基础依赖养分：**
```bash
# 核心运行时依赖
pip install -r requirements/core.txt

# 开发环境依赖（测试、代码质量）
pip install -r requirements/dev.txt

# 领域特定依赖（如记忆系统）
pip install -r requirements/memory.txt
```

**2. 引燃心跳起搏器 (启动 B-OS Daemon)：**
在一个独立的终端中运行守护进程，它将挂载微内核与能量账本，并保持长连接监听。
```bash
python -m bin.bos_daemon.main
```

**3. 探测生命体征与下达系统指令 (使用 CLI)：**
在另一个终端中，你可以通过轻量级的 CLI 与母体直接对话。
```bash
# 查看系统心跳与负载
./bin/bos status

# 通过 BOS-URI 向微内核发送全息路由指令
./bin/bos call bos://economy/ledger/balance
```
