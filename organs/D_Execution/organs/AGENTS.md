---
Type: LeafNavigator
Layer: L3
Domain: d-execution
Module: organs
Status: ACTIVE
Updated: 2026-03-07
Authority: 2
Compiled-From: []
Keywords: [execution-impl, worker-node, workflow-engine, synapse, ILS, harness, semantic, capability]
---

# D-Execution/organs — 执行引擎实现层

> **L3 叶节点**：D-Execution 模块的全部核心实现。69+ 个 Python 文件，含 8 个子目录。
> Agent 在此处完成 **任务执行、智能体编排、状态机、工作节点** 等核心功能的读写。

---

## ⚡ 快查

- 改 LLM 接入层 → `synapse_anthropic.py` / `synapse_ollama.py`
- 改工作节点逻辑 → `worker_node.py` + `worker_abstraction.py`
- 改工作流引擎 → `engine/workflow_engine_v4.py`
- 改任务调度 → `execution_scheduler.py`
- 改 Agent 编排 → `agent_orchestrator.py` / `agent_orchestrator_impl.py`
- 新增文件 → 先读 **操作规范** 节的命名规则
- 改 voice live handoff → `voice_session_particle_queue.py` + `worker_dispatcher.py`

## 🗺️ 位置与职责

```
SharedBrain/
└── organs/D-Execution/          ← L2 模块根（AGENTS.md 在此）
    └── organs/                  ← 你在这里（L3 实现层）
        ├── engine/              ← 执行引擎核心（工作流、调度）
        ├── core/                ← 骨干实现（意图、感知、语义）
        ├── communication/       ← 消息代理与角色消息
        ├── adapters/            ← 外部系统适配器
        ├── models/              ← 数据模型（Pydantic/dataclass）
        ├── services/            ← 服务层（对外接口）
        ├── utils/               ← 工具函数（无业务逻辑）
        ├── mapping/             ← 能力/技能映射
        └── symphony/            ← 多智能体交响协调
```

**职责边界**：此目录是执行域所有业务逻辑的唯一实现地。其他目录的代码不应直接修改此处文件，必须通过 D-Execution 提供的接口访问。

---

## 📁 路由表

### 按任务类型路由

| 任务类型 | 目标文件/目录 | 说明 |
|----------|--------------|------|
| 工作流执行逻辑 | `engine/` | `workflow_engine_v4.py` 是主引擎 |
| 智能体编排 | `agent_orchestrator.py` / `agent_orchestrator_impl.py` | 编排器入口 + 实现分离 |
| 任务调度 | `execution_scheduler.py`, `execution_coordinator.py` | 调度 vs 协调 |
| 意图处理 | `intent_digestor.py`, `intent_particle.py` | 意图解析链 |
| LLM 调用 | `synapse_anthropic.py`, `synapse_ollama.py`, `core/` | Synapse 是 LLM 适配层 |
| 工作节点 | `worker_node.py`, `universal_worker.py`, `worker_abstraction.py` | 节点层级：abstraction > worker_node > universal |
| Voice 粒子 handoff | `voice_session_particle_queue.py`, `worker_dispatcher.py` | 修改 voice → execution 会话级 handoff 队列与派发 |
| 工作节点注册 | `worker_registry.py`, `worker_profile.py` | 注册表 + 档案 |
| 能力匹配 | `capability_matcher.py`, `capability_registry.py` | 匹配 vs 注册 |
| 状态管理 | `atomic_state_manager.py`, `snapshot_manager.py` | 原子状态 + 快照 |
| 任务数据库 | `init_task_db.py`, `task_manager.py`, `task_context.py` | DB 初始化 → 管理 → 上下文 |
| 语义处理 | `semantic_index.py`, `semantic_matcher.py`, `semantic_orchestrator.py` | 索引 → 匹配 → 编排 |
| 感知层 | `perception_manager.py` | 环境感知入口 |
| 代谢监控 | `metabolic_monitor.py` | 系统健康指标与物理进程隔离 (Cgroups) |
| 输出整形 | `output_reshaper.py` | 统一输出格式 |
| 消息清理 | `message_janitor.py`, `distributed_message_janitor.py` | 本地 + 分布式 |
| 蜂群生命周期 | `swarm_lifecycle_manager.py` | 多节点集群管理 |
| Harness 测试 | `harness_*.py` (4个文件) | 测试线束：config/controller/logger/metrics |
| ILS 集成 | `ils_engine.py`, `ils_plugins.py`, `ils_types.py`, `ils_defaults.py` | ILS = Integrated Logging System |
| GitHub API | `github_api_client.py` | GitHub 集成 |
| NPM/PyPI API | `npm_api_client.py`, `pypi_api_client.py` | 包管理器 API |
| URI 路由 | `uri_router.py` | BOS-URI 内部路由 |
| 技能提取 | `skill_extractor.py` | 从文档提取技能声明 |
| 知识提取 | `knowledge_extractor.py` | 知识图谱提取 |
| 结晶引擎 | `crystallization_engine.py` | 经验固化 |
| 工作区管理 | `workspace_manager.py`, `workspace_sandbox.py` | 工作区 + 沙盒隔离 |
| 传输编排 | `transfer_orchestrator.py` | 跨域数据传输 |

### 按子目录路由

| 子目录 | 职责 | 何时进入 |
|--------|------|----------|
| `engine/` | 工作流引擎核心，调度器，A2A 协议，认知总线 | 修改执行流程本身 |
| `core/` | 增量索引、图存储、文档提取、影响分析 | 修改索引/分析逻辑 |
| `communication/` | `message_broker.py`, `role_message.py` | 修改消息传递机制 |
| `adapters/` | 外部系统适配（文件系统、GitHub 等） | 新增/修改外部集成 |
| `models/` | 数据结构定义（只能改模型，不含逻辑） | 改数据结构 |
| `services/` | 对外暴露的服务接口 | 改 API 层 |
| `utils/` | 纯工具函数，无副作用 | 工具函数新增/修改 |
| `mapping/` | `mapping_engine.py`，能力→技能映射 | 改映射规则 |
| `symphony/` | 多智能体交响协调（高级编排） | 改多 Agent 协调逻辑 |

---

## ✍️ 操作规范

### 文件命名规则

```
# 模式1：主题_动词（最常见）
agent_orchestrator.py      # 主题 + 动词名词
semantic_matcher.py        # 形容词 + 动词名词
worker_registry.py         # 主题 + 名词

# 模式2：功能_类型后缀
harness_config.py          # harness_ 前缀 = 测试线束文件
harness_controller.py
harness_logger.py
harness_metrics.py

# 模式3：ILS 前缀
ils_engine.py              # ils_ 前缀 = ILS 子系统文件
ils_plugins.py
ils_types.py
ils_defaults.py

# 模式4：外部集成
synapse_anthropic.py       # synapse_ 前缀 = LLM 接口适配层
synapse_github.py
synapse_ollama.py

*_api_client.py            # 外部 API 客户端
```

### 新增文件步骤

1. **确定子目录**：业务逻辑 → 根目录；数据模型 → `models/`；工具函数 → `utils/`
2. **命名**：参照同子目录已有文件命名风格
3. **注册**：若新增服务，在 `services/` 下创建对应接口文件
4. **实现分离**：接口（`xxx.py`）与实现（`xxx_impl.py`）必须分文件，参考 `agent_orchestrator.py` vs `agent_orchestrator_impl.py`
5. **更新本文件**的路由表

### 禁止事项

- ❌ 不可在 `utils/` 中放含业务逻辑的代码
- ❌ 不可直接跨过 `services/` 调用 `engine/` 内部实现
- ❌ `models/` 中禁止有副作用（I/O、网络）
- ❌ 不可在此目录直接 import `nucleus/` 内容（必须通过 BOS-URI）

---

## 🔗 依赖关系

### 此模块依赖

```python
# 上游（只读）
from nucleus.Z_Microkernel.organs import ...     # 微内核引擎
from nucleus.Z_Core.L1_Intent.rules import ...   # 意图规则
from organs.D_Memory.organs import ...            # 记忆服务
from organs.D_Gateway.organs import ...           # 网关 API

# 外部
anthropic, openai, ollama                         # LLM 提供商
aiohttp, httpx                                    # 异步 HTTP
```

### 被以下依赖

```python
# 下游（只写入，不依赖）
organs.D_Memory            # 执行结果持久化
organs.D_Excretion         # 清理执行残留
bos_daemon.server          # 暴露执行 API
```

---

## ✅ 验证与测试

```bash
# 运行 D-Execution 所有测试
python3 -m pytest tests/unit/organs/D-Execution/ --timeout=60 -q

# 检查单个模块
python3 -m pytest tests/unit/organs/D-Execution/test_<module_name>.py -v

# Lint 检查
ruff check organs/D-Execution/organs/

# 验证 AGENTS.md 本身
python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Execution/organs/AGENTS.md
```

### 测试文件位置

```
tests/unit/organs/D-Execution/
└── test_<filename>.py          # 一对一镜像，文件名加 test_ 前缀
```

---

## 📚 文档位置

| 类型 | 位置 |
|------|------|
| 架构设计文档 | `docs/90-internal/` (ADR 格式) |
| API 参考 | `docs/50-reference/` |
| 使用示例 | `docs/archive/legacy_20260428/demos/` (对应场景分类) |
| 代码注释 | 仅复杂算法处加注释，避免噪音 |

---

## 🔄 如何更新本文件

新增文件时在**路由表**补充对应行；新增子目录时更新目录树；更新 `Updated:` 字段。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/D-Execution/organs/AGENTS.md`
