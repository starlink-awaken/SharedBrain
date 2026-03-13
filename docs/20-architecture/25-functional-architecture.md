---
Type: Architecture
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L2
Constraint: "Must align with 7-Chakra Microkernel Fractal Architecture"
Summary: "Detailed functional decomposition of SharedBrain B-OS by Domain, Organ, and Module."
Tags:
- architecture
- functional-map
- decomposition
Authority: docs/AGENTS.md
---

## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# 🗺️ SharedBrain B-OS Functional Architecture Breakdown

> **最后更新**: 2026-03-03
> **版本**: 1.0.0

本文档对 SharedBrain B-OS 进行正交分解，展示其从核心（Nucleus）到功能域（Organs）的完整功能架构。

---

## 1. Nucleus (核心层)

Nucleus 是系统的不可变核心，负责定义生命本质、治理规则和基础神经反射。

### 1.1 Z-Spore (生命种子)
> **职责**: 提供系统的真值源（DNA）、原型定义（Archetypes）和启动引擎。

| 模块 (Module)         | 功能描述 (Description)              | 关键组件 (Components)                                               |
| :-------------------- | :---------------------------------- | :------------------------------------------------------------------ |
| **DNA Repository**    | 存储系统公理、标准和本体论          | `Prime Axiom`, `Architecture Standard`, `Ontology`                  |
| **Archetype Library** | 定义 Worker, Cell, Organ 的标准模板 | `cli_agents.yaml`, `core_tools.yaml`, `worker_node.py`              |
| **Bootstrap Engine**  | 系统引导与初始化                    | `bootloader.py`, `base_membrane.py`                                 |
| **Core Engine**       | 基础通用能力实现                    | `universal_worker.py`, `context_compressor.py`, `vector_indexer.py` |

### 1.2 Z-Core (脑干治理)
> **职责**: 维护系统宪法、战略意图和法律体系。

| 模块 (Module) | 功能描述 (Description)         | 关键组件 (Components)                                         |
| :------------ | :----------------------------- | :------------------------------------------------------------ |
| **L0-Genome** | 基因组层，定义不可违背的元规则 | `R0-ACT-SYS-AX*` (Axioms), `R0-ACT-SYS-ST*` (Standards)       |
| **L1-Intent** | 意图层，定义长期愿景和路线图   | `Master Roadmap`, `Vision Statement`, `Strategic Evolution`   |
| **L2-Law**    | 法律层，定义操作级协议和约束   | `Symphony Protocol`, `Security Protocols`, `Operational Laws` |

### 1.3 Z-Microkernel (神经微内核)
> **职责**: 提供极简的路由、编排和认知中枢，连接各功能域。

| 模块 (Module)          | 功能描述 (Description)      | 关键组件 (Components)                      |
| :--------------------- | :-------------------------- | :----------------------------------------- |
| **Holographic Router** | 基于 BOS-URI 的全息资源路由 | `uri_router.py`                            |
| **Cognitive Bus**      | 语义理解与意图分发总线      | `semantic_index.py`, `semantic_matcher.py` |
| **Workflow Engine**    | 跨域工作流编排              | `workflow_engine_v4.py`                    |
| **Sovereign Shield**   | 规则拦截与主权保护          | `sovereign_shield/`, `rule_interceptor.py` |
| **Cortex**             | 混合智能处理中枢            | `cortex/hybrid/`                           |

---

## 2. D-Domains (功能域层)

D-Domains 是挂载在微内核上的独立器官，负责具体的生命活动。

### 2.1 D-Execution (执行域)
> **职责**: 任务执行、智能体编排与工具调度。

| 功能模块 (Functional Module) | 职责 (Responsibility)        | 实现 (Implementation)                               |
| :--------------------------- | :--------------------------- | :-------------------------------------------------- |
| **Agent Orchestrator**       | 管理 Worker 生命周期与协作   | `agent_orchestrator.py`, `execution_coordinator.py` |
| **Task Manager**             | 任务分解、追踪与状态管理     | `task_manager.py`, `init_task_db.py`                |
| **Workspace Sandbox**        | 提供隔离的任务执行环境       | `workspace_sandbox.py`, `workspace_manager.py`      |
| **Tool Dispatcher**          | 工具/技能的发现与调用        | `tool_dispatcher.py`, `synapse_*.py`                |
| **Role-Worker Mapper**       | 角色意图到具体 Worker 的映射 | `role_worker_mapper.py`                             |
| **Context Injector**         | 上下文注入与管理             | `context_injector.py`                               |

### 2.2 D-Economy (经济域)
> **职责**: 能量管理、成本核算与激励机制。

| 功能模块 (Functional Module) | 职责 (Responsibility)            | 实现 (Implementation)                          |
| :--------------------------- | :------------------------------- | :--------------------------------------------- |
| **Energy Ledger**            | 记录每一笔 EU (Energy Unit) 交易 | `energy_ledger.py`                             |
| **Metabolism Engine**        | 计算操作成本与代谢税             | `metabolism.py`, `metabolic_models.py`         |
| **Energy Distributor**       | 资源配额分发与流控               | `energy_distributor.py`, `energy_optimizer.py` |
| **Reward Engine**            | Nectar 奖励计算与分发            | `reward_engine.py`                             |

### 2.3 D-Memory (记忆域)
> **职责**: 知识存储、检索与状态管理。

| 功能模块 (Functional Module) | 职责 (Responsibility)      | 实现 (Implementation)                       |
| :--------------------------- | :------------------------- | :------------------------------------------ |
| **Holo Memory**              | 全息记忆主控，统一接口     | `holo_memory.py`, `memory_gateway.py`       |
| **Knowledge Graph**          | 结构化知识存储 (实体-关系) | `knowledge_graph_engine.py`                 |
| **Vector Memory**            | 语义向量存储与检索         | `vector_memory_gateway.py`                  |
| **Role Memory**              | 角色专属记忆管理           | `role_memory_manager.py`, `role_profile.py` |
| **Sync Engine**              | 记忆同步与一致性保障       | `sync_engine.py`                            |

### 2.4 D-Immunity (免疫域)
> **职责**: 安全审计、权限控制与自愈。

| 功能模块 (Functional Module) | 职责 (Responsibility)     | 实现 (Implementation)                          |
| :--------------------------- | :------------------------ | :--------------------------------------------- |
| **Immunity Guard**           | 核心守卫，拦截非法操作    | `immunity_guard.py`                            |
| **Permission Checker**       | RBAC 权限校验             | `permission_checker.py`, `role_permissions.py` |
| **Syntax Auditor**           | 代码与指令的语法/语义审计 | `syntax_auditor.py`                            |
| **Audit Logger**             | 安全事件日志记录          | `audit_ledger.py`, `role_audit_logger.py`      |
| **Self Healer**              | 系统异常自动修复          | `self_healer.py`                               |

### 2.5 D-Genesis (起源域)
> **职责**: 系统演化、自我改进与代码生成。

| 功能模块 (Functional Module) | 职责 (Responsibility)       | 实现 (Implementation)      |
| :--------------------------- | :-------------------------- | :------------------------- |
| **Evolution Forge**          | 演化锻造厂，生成新代码/组件 | `evolution_forge.py`       |
| **Learning Orchestrator**    | 学习过程编排                | `learning_orchestrator.py` |
| **Meta Learning**            | 元学习引擎，优化学习策略    | `meta_learning_engine.py`  |
| **Gene Stitcher**            | 基因（配置/规则）拼接与合成 | `gene_stitcher.py`         |
| **Assembler**                | 组件装配与构建              | `assembler.py`             |

### 2.6 D-Excretion (排泄域)
> **职责**: 系统清理、归档与熵减。

| 功能模块 (Functional Module) | 职责 (Responsibility) | 实现 (Implementation) |
| :--------------------------- | :-------------------- | :-------------------- |
| **Lysosome**                 | 溶酶体，分解废弃资源  | `lysosome.py`         |
| **Distiller Daemon**         | 提取有价值信息后归档  | `distiller_daemon.py` |
| **Archiver**                 | 长期归档与备份        | (Scripts in `data/`)  |

### 2.7 D-Gateway (网关域)
> **职责**: 外部通信与接口适配。

| 功能模块 (Functional Module) | 职责 (Responsibility)         | 实现 (Implementation)  |
| :--------------------------- | :---------------------------- | :--------------------- |
| **MCP Server**               | Model Context Protocol 服务端 | `mcp_server/server.py` |
| **API Bridge**               | 通用 API 适配 (Planned)       | (Future)               |

---

## 3. 跨域交互 (Inter-Domain Interaction)

### 3.1 Symphony Protocol (交响乐协议)
*   **参与者**: D-Execution (Conductor), D-Memory (Score), D-Immunity (Auditor).
*   **流程**: Anchoring -> Scaffolding -> Implementation -> Polishing.

### 3.2 Metabolic Cycle (代谢循环)
*   **参与者**: D-Execution (Consumer), D-Economy (Accountant).
*   **流程**: Task Request -> Cost Estimation -> Budget Check -> Execution -> Tax Deduction -> Reward.

### 3.3 Immune Response (免疫响应)
*   **参与者**: Z-Microkernel (Interceptor), D-Immunity (Analyzer).
*   **流程**: Syscall/Action -> Interception -> Permission Check -> (Allow/Block) -> Audit Log.
