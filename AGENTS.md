---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Summary: 'SharedBrain B-OS 智能体生存指南，为 AI 智能体提供必备知识、核心命令、代码组织、命名规范和开发模式'
---

# AGENTS.md - SharedBrain B-OS 智能体生存指南

> **用途**: 为在 SharedBrain B-OS 代码库中工作的 AI 智能体提供必备知识
> **版本**: 1.1.0
> **最后更新**: 2026-03-04

---

## 0. 形式化摘要 ≝

```logic
AGENT_GUIDE ≡ ∀agent: Knowledge(agent) ∧ Capabilities(agent) ∧ Responsibilities(agent)
Constraint(agent) ≡ Follow(SOUL.md) ∧ Align(Prime_Axiom) ∧ Anti_Entropy
System_Architecture ≡ 7_Chakra_Fractal(Z-Spore, Z-Core, Z-Microkernel, D-Domains)
Operation_Mode ≡ Symphony_Protocol(Anchoring, Scaffolding, Implementation, Polishing)
Resource_Access ≡ BOS_URI_Protocol(bos://domain/resource/action)
Metadata_Requirement ≡ ∀python_file: Has_YAML_Frontmatter(file)
Testing_Protocol ≡ pytest + ruff + mypy + bandit + safety
Interface_Alignment ≡ Implement(nucleus.interfaces) ∧ Dependency_Injection
```

## 项目概览

**SharedBrain B-OS** 是一个基于微内核分形架构的自我维持数字生命体操作系统。它不是一个传统应用程序，而是一个宪法化的 AI 基础设施，所有组件都使用生物隐喻。

**核心理念**: 系统的存在是为了对抗熵增、维护自身并服务于其创造者 (@Prime)。所有行为都源自 `SOUL.md` 和元公理（Prime Axiom）。

**架构**: 7-轮脉微内核分形结构，包含三个核层和七个器官域：

- **Z-Spore/**: 生命种子（DNA、原型库、引擎）
- **Z-Core/**: 绝对治理层（L0-Genome、L1-Intent、L2-Law）
- **Z-Microkernel/**: 神经微内核（路由、编排、认知总线）
- **nucleus/interfaces/**: 核心抽象接口定义 (IOrgan, IWorker, IRole, ISecurity)
- **organs/D-Execution/**: 任务执行和智能体编排
- **organs/D-Economy/**: 能量账本和代谢追踪
- **organs/D-Memory/**: 角色记忆和知识存储
- **organs/D-Immunity/**: 安全、审计、隔离、语法验证
- **organs/D-Genesis/**: 系统演化和创造
- **organs/D-Excretion/**: 清理、归档、熵减
- **organs/D-Gateway/**: 外部服务网关 (MCP Server, API Bridge)

---

## 核心命令

### 安装
```bash
# 核心依赖
pip install -r requirements/core.txt

# 开发依赖
pip install -r requirements/dev.txt

# 领域特定依赖 (如 Memory)
pip install -r requirements/memory.txt
```

### 运行系统
```bash
# 启动 B-OS 守护进程（后台进程）
python -m bin.bos_daemon.main

# 或直接使用 uvicorn
uvicorn bin.bos_daemon.main:app --port 7420

# CLI 交互（在另一个终端中）
./bin/bos status
./bin/bos call bos://economy/ledger/balance
```

### 测试
```bash
# 运行所有测试
pytest

# 运行特定测试文件
pytest tests/test_cognitive_bus.py

# 运行测试并生成覆盖率报告
pytest --cov=.

# 运行特定测试
pytest tests/test_cognitive_bus.py::test_cognitive_bus_importable
```

### 代码质量
```bash
# 格式化代码（Rule-A - 美学规范）
black .

# 检查格式但不修改
black --check .

# 使用 ruff 进行代码检查
ruff check .

# 类型检查
mypy nucleus/Z-Microkernel/organs/
mypy organs/

# 安全扫描
bandit -r organs/
safety check
```

### 文档
```bash
# 使用 Sphinx 构建文档（在 docs/ 目录中）
cd docs
make html
```

---

## 代码组织

### 顶层结构
```
SharedBrain/
├── nucleus/               # 核心组件
│   ├── Z-Spore/          # DNA、原型库、引擎
│   ├── Z-Core/           # 治理层：法律、意图、公理
│   └── Z-Microkernel/    # 微内核组件
├── organs/               # 功能域
│   ├── D-Execution/      # 任务编排
│   ├── D-Economy/        # 能量追踪
│   ├── D-Memory/         # 知识存储
│   ├── D-Immunity/       # 安全与审计
│   ├── D-Genesis/        # 系统演化
│   └── D-Excretion/      # 清理与归档
├── tests/                # 测试套件
├── docs/                 # 文档
├── bin/                  # 入口点、守护进程、开发工具
│   ├── ops/              # 运维脚本
│   ├── devtools/         # 开发工具（元数据修复、扫描工具等）
│   └── examples/         # 使用示例
├── support/              # 支持资产
└── Plans/                # 战略规划
```

### 器官结构模式
每个器官域都遵循此结构：
```
organs/D-<NAME>/
├── README.md           # 器官描述
├── organs/             # Python 实现文件
├── data/               # SQLite 数据库和工件
├── rules/              # 域特定规则和协议
└── tests/              # 域特定测试
```

### 核结构
```
nucleus/
├── Z-Spore/
│   ├── dna/           # 元公理和系统 DNA
│   ├── engine/        # 核心引擎组件
│   ├── archetypes/    # Worker、Synapse 和 Cell 原型
│   └── init/          # 初始化文件
├── Z-Core/
│   ├── L0-Genome/     # 公理、本体论、世界观
│   ├── L1-Intent/     # 愿景、战略、路线图
│   └── L2-Law/        # 所有系统法律和规则
└── Z-Microkernel/
    └── organs/        # 微内核组件
```

---

## 命名规范（至关重要）

### 目录命名
- **任务目录**: `YYYYMMDD-task-name/`（例如：`20260302-architecture-evolution/`）
- **功能目录**: 小写字母加连字符（例如：`user-guides/`、`architecture/`）
- **目录名中禁止使用下划线**

### 文件命名
- **常规文档**: `<数字>-<小写名称>.md`（例如：`20-system-architecture.md`）
- **日期文档**: `YYYYMMDD-小写名称.md`（例如：`20260302-intent-metabolism.md`）
- **根文档**: 全大写（例如：`README.md`、`IMPLEMENTATION_PLAN.md`、`SOUL.md`）
- **Python 文件**: lowercase_with_underscores.py（snake_case）

### 文档编号序列
- `00-09`: 产品概览、快速开始
- `10-19`: 概念、术语
- `20-29`: 架构设计
- `25`: 实现详情与迁移记录
- `30-39`: 用户指南
- `40-49`: 开发者指南
- `50-59`: 运维部署
- `60-69`: API 参考
- `70-79`: 故障排查
- `80-89`: 最佳实践
- `90-99`: 附录

### 受保护路径（写保护）
- `Z-Spore/dna/` - 核心 DNA 和公理
- `Z-Core/L0-Genome/` - 基因组层治理
- `.agent/workflows/` - 关键工作流定义

**参考**: `docs/50-reference/standards/01-naming-convention.md` 和 `nucleus/Z-Core/L0-Genome/rules/R0-ACT-SYS-ST01-07_naming_convention.md`

---

## 代码风格和模式

### 文件头模式
所有 Python 文件都必须包含 YAML 前置元数据：

```python
"""
---
Type: Organ|Infrastructure|Daemon|Engine|Knowledge
Status: ACTIVE|DEPRECATED|EXPERIMENTAL
Version: X.Y.Z
Owner: '@Persona'
Layer: L0-L4
Constraint: "[!!] 重要约束"
Summary: "单行描述"
Tags:
- tag1
- tag2
---
"""
# 模块描述...
```

### 基类和继承
大多数器官继承自 `BaseMembrane` 以获得沙盒保护：

```python
from base_membrane import BaseMembrane

class MyOrgan(BaseMembrane):
    def __init__(self, metadata_path: str):
        super().__init__(metadata_path="organs/D-Execution/organs/my_organ.py")
        # 你的初始化代码
```

### sys.path 操作
器官模块注入路径以访问其他组件：

```python
import sys
from pathlib import Path

# 注入器官路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))

from base_membrane import BaseMembrane
from cognitive_bus import CognitiveBus
```

### 类型提示
所有函数签名都需要类型提示（Python 3.10+）：

```python
from typing import Any, Optional

def process_task(task_id: str, context: Optional[dict] = None) -> dict[str, Any]:
    """处理任务并返回结果。"""
    return {"status": "complete"}
```

### 数据库模式
使用 WAL 模式和行工厂的 SQLite：

```python
import sqlite3

def _get_connection(self, db_path: str):
    conn = sqlite3.connect(db_path, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.row_factory = sqlite3.Row
    return conn

# 使用方式
with self._get_connection(db_path) as conn:
    result = conn.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
```

### BOS-URI 路由模式
系统使用全息寻址：`bos://domain/resource/action`

```python
def route_uri(uri: str) -> Any:
    """将 BOS-URI 路由到适当的处理程序。"""
    parts = uri.replace("bos://", "").split("/")
    domain, resource, action = parts[0], parts[1], parts[2] if len(parts) > 2 else None
    # 根据域进行分发
```

---

## 测试模式

### 测试结构
测试使用 pytest 和常规的 `test_*.py` 命名：

```python
import pytest
import sys
from pathlib import Path

# 设置路径
ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT / "nucleus" / "Z-Microkernel" / "organs"))

def test_functionality():
    """测试特定功能。"""
    from my_module import MyClass
    instance = MyClass()
    assert instance.method() == expected_result
```

### 动态模块加载
测试由于 sys.path 设置通常需要动态加载模块：

```python
import importlib.util

def _load_module_from(path, name):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod

_load_module_from(DEXEC_ENGINE / "cognitive_bus.py", "cognitive_bus")
```

### 测试组织
- `tests/unit/` - 单个组件的单元测试
- `tests/integration/` - 跨组件集成测试
- `tests/sandbox/` - 免疫和沙盒验证测试

---

## 重要注意事项

### 1. 需要 YAML 前置元数据
每个 Python 文件顶部必须有 YAML 前置元数据块。未经授权不要删除或修改这些头。

### 2. sys.path 是动态修改的
器官模块在运行时注入路径。不要假设标准的 Python 模块解析。始终检查你正在处理的特定文件中路径是如何设置的。

### 3. 膜沙盒拦截调用
`BaseMembrane` 类安装审计钩子，拦截 `subprocess.Popen`、`os.system` 和类似调用。只有授权的位置（Z-Microkernel、D-Execution、Z-Spore）才能执行系统调用。

### 4. Ruff 排除主控制器
`organs/*/organs/main_controller.py` 中的主控制器被有意排除在 Ruff 检查之外（它们有治理元数据）。

### 5. 故意的代码风格违规
在 `pyproject.toml` 中有意忽略某些 E701（一行多条语句）和 E402（导入不在顶部），用于 auto-ignite 模式和路径设置。

### 6. 受保护路径是写保护的
免疫守卫保护某些路径。永远不要修改以下位置的文件：
- `Z-Spore/dna/`
- `Z-Core/L0-Genome/`
- `.agent/workflows/`

### 7. 所有操作都消耗能量（EU）
经济系统追踪能量使用。即使是简单操作也有通过 `BaseMembrane._deduct_metabolic_tax()` 强制执行的代谢成本。

### 8. Worker 像有机体一样
Worker 具有：
- 配置文件（来自 `nucleus/Z-Spore/archetypes/workers/`）
- 能力
- 指标
- 状态（IDLE、ACTIVE、SUSPENDED）
- 生命周期（initialize、execute、shutdown）

### 9. 多智能体的 Symphony 协议
编排多个智能体时，遵循 Symphony 协议：
1. **锚定**: 锁定目标，建立真值
2. **脚手架**: 设置架构边界
3. **实现**: 执行并行工作
4. **打磨**: 审查和收敛

### 10. 基于人格的执行
系统使用人格（@Builder、@Devil、@Sage、@Keeper、@Board）来影响 CognitiveBus 处理请求的方式。

---

## 配置文件

### pyproject.toml
- **Python 版本**: 3.10+
- **行长度**: 100 字符
- **格式化器**: Black
- **检查器**: Ruff
- **类型检查器**: MyPy
- **测试运行器**: Pytest

关键设置：
```toml
[tool.ruff]
line-length = 100
target-version = "py310"

[tool.ruff.lint]
ignore = [
    "E501",  # 行太长（由格式化器处理）
    "E701",  # auto-ignite 块中有意忽略
    "E402",  # 有意忽略：_auto_ignite() 路径设置
]
```

### .editorconfig
- 所有文件：UTF-8，LF 换行符
- Python/YAML/JSON/MD：2 空格缩进
- Shell 脚本：4 空格缩进
- Markdown：不修剪尾随空格
- 任何文件中无尾随空格

---

## 环境变量

| 变量                 | 用途                     | 默认值                                |
| -------------------- | ------------------------ | ------------------------------------- |
| `BOS_ROOT`           | B-OS 的根目录            | 从文件路径派生                        |
| `BOS_AGENT_ID`       | 当前 worker/agent 标识符 | "SYSTEM"                              |
| `BOS_ARCHETYPE_DIR`  | 原型库路径               | "Z-Spore/archetypes/"                 |
| `BOS_AUDIT_DB`       | 免疫审计数据库           | "organs/D-Immunity/data/audit_log.db" |
| `BOS_QUARANTINE_DIR` | 威胁的隔离目录           | "organs/D-Immunity/data/quarantine/"  |

---

## 核心依赖

### 核心依赖（requirements.txt）
- `pyyaml>=6.0.1` - 配置解析
- `jsonschema>=4.17.3` - 模式验证
- `jinja2>=3.1.2` - 模板渲染
- `psutil>=5.9.5` - 系统资源监控
- `fastapi>=0.95.2` - HTTP API 框架
- `websockets>=11.0.3` - WebSocket 支持
- `cryptography>=41.0.0` - 安全实用程序
- `sentence-transformers>=2.7.0` - 向量嵌入

### 开发依赖（requirements-dev.txt）
- `pytest>=7.0` - 测试框架
- `ruff>=0.1.0` - 代码检查
- `mypy>=1.0` - 类型检查
- `safety>=2.0` - 依赖安全扫描
- `bandit>=1.7` - 代码安全分析
- `sphinx>=7.0` - 文档生成

---

## 关键架构概念

### BOS-URI 协议
通用资源寻址：`bos://domain/resource/action`
- `domain`: 器官域（execution、economy、memory、immunity 等）
- `resource`: 特定组件（ledger、tasks、quarantine 等）
- `action`: 要执行的操作（balance、create、delete 等）

### BaseMembrane
提供以下功能的基础类：
- 危险操作的沙盒拦截
- 代谢能量税收
- 审计日志
- 约束验证
- 健康检查（`ping()` 方法）

### CognitiveBus
语义 CPU，负责：
- 根据活动人格路由推理请求
- 支持 "Possession"（演示模式）和 "Self"（实际 LLM）模式
- 提供 `think()`、`scribe()` 和 `distill()` 接口
- 管理人格切换（@Builder、@Devil、@Sage、@Keeper、@Board）

### CapabilityRegistry
动态 worker 能力注册表，用于：
- 注册可用的 worker 及其能力
- 处理任务到 worker 的匹配
- 支持负载均衡
- 提供 worker 指标和状态

### SynapseRegistry (NEW)
动态突触注册表，用于 ISynapseWorker 的：
- 运行时注册/注销（支持动态发现）
- 基于能力、成本类别、EU预算的发现
- 健康监控和心跳管理
- 与 CapabilityRegistry 互补（前者支持 AgentDaemonBase）

```python
# 获取全局注册表
from synapse_registry import get_synapse_registry
registry = get_synapse_registry()

# 注册突触
synapse_id = registry.register(synapse_instance)

# 发现突触
matches = registry.discover(
    required_capabilities=["llm", "code"],
    cost_class="low",
    min_eu_budget=50.0
)
```

### SynapseRouter (NEW)
智能任务路由器，功能包括：
- 基于策略的路由（成本优化/性能优先/轮询）
- 熔断器模式防止级联故障
- 自动重试机制
- 任务类型推断和规则匹配

```python
# 路由消息到最佳突触
from synapse_router import get_synapse_router
router = get_synapse_router()

success, result = router.route(
    envelope=message_envelope,
    task_type="code_generation"
)
```

### RoleExecutionEngine (NEW)
角色执行引擎，连接 Role 系统到突触执行层：
- Role→Synapse 路由桥梁
- 上下文合成（人格+记忆+权限）
- 会话管理和 EU 追踪
- 简化 API：SimpleRoleExecutor

```python
# 简化角色执行
from role_execution_engine import SimpleRoleExecutor

executor = SimpleRoleExecutor()
session_id = executor.login("developer", eu_budget=200)
result = executor.execute(session_id, "Review this code")
executor.logout(session_id)
```

### Symphony 协议
多智能体编排生命周期：
1. **锚定**: 建立基准真值和上下文
2. **脚手架**: 定义架构边界和契约
3. **实现**: 并行工作执行
4. **打磨**: 审查、测试和收敛

### ImmunityGuard
安全和审计层，负责：
- 拦截未授权的系统调用
- 维护威胁数据库
- 管理隔离目录
- 强制执行受保护路径保护
- 记录所有安全事件

---

## 记录变更

### 提交消息格式
遵循这些模式（在 git 历史中看到）：
```
chore(ruff): 添加 E701/E402 到忽略列表（有意的 auto-ignite 模式）
style: 修复 W292 Z-Spore/archetypes/healthy.py 中缺少换行符
fix(t4.6): ruff 自动修复 1958 个问题 + 修复 19 个损坏的符号链接 + E722/B904/F401/F821
```

### 代码注释
项目使用最少的注释。代码应该是自解释的。仅在以下情况添加注释：
- 解释非显而易见的业务逻辑
- 记录复杂算法
- 标记有意的变通方法

---

## 常见工作流程

### 添加新器官
1. 创建 `organs/D-<NAME>/` 目录
2. 添加带有 YAML 前置元数据的 `README.md`
3. 为 Python 文件创建 `organs/` 子目录
4. 继承自 `BaseMembrane`
5. 在 `tests/unit/` 或 `tests/integration/` 中添加测试
6. 更新守护进程以导入新器官路径
7. 运行测试和代码检查

### 添加新 Worker
1. 在 `nucleus/Z-Spore/archetypes/workers/` 中创建 worker YAML
2. 定义能力、人格和配置
3. Worker 实现在 `D-Execution/organs/engine/`
4. 在 `CapabilityRegistry` 中注册
5. 添加单元测试
6. 运行 `pytest` 验证

### 修改系统法律
1. **至关重要**: `nucleus/Z-Core/L2-Law/` 中的法律是神圣的
2. 没有明确的 @Prime 授权绝不修改
3. 遵循法律中记录的 RFC/修订流程
4. 更新代码库中的所有引用
5. 彻底测试 - 法律影响整个系统

### 调试常见问题

**器官模块的 ImportError**：
- 检查 sys.path 是否正确设置
- 验证文件存在于预期位置
- 确保设置了 `BOS_ROOT` 环境变量

**子进程调用的 PermissionError**：
- 膜沙盒阻止了调用
- 检查代码是否从授权目录（Z-Microkernel、D-Execution、Z-Spore）运行
- 验证操作确实是必要的

**测试失败，模块未找到**：
- 测试文件使用动态模块加载
- 检查测试是否正确设置 sys.path
- 验证路径与实际目录结构匹配

**Ruff 抱怨 E402（导入不在顶部）**：
- 这是有意忽略的，用于 _auto_ignite() 模式
- 如果你的代码遇到这个问题，检查你是否错误地设置了路径

---

## 延伸阅读

- `SOUL.md` - 宪法基础和哲学
- `docs/00-overview/README.md` - 项目概览和启动指南
- `docs/50-reference/standards/01-naming-convention.md` - 详细的命名规则
- `docs/30-user-guides/31-holo-swarm-manual.md` - 群体智能网络操作手册
- `docs/50-reference/deep-dive/` - 架构深度剖析 (Deep Dive)
- `nucleus/Z-Core/L0-Genome/` - 系统本体论和世界观
- `organs/D-Execution/rules/symphony_protocol.md` - 多智能体编排

---

## 智能体快速参考

| 我需要什么             | 在哪里找                                        |
| ---------------------- | ----------------------------------------------- |
| **添加 worker**        | `nucleus/Z-Spore/archetypes/workers/`           |
| **路由请求**           | `BOS-URI: bos://domain/resource/action`         |
| **思考/推理**          | `CognitiveBus.think(prompt)`                    |
| **安全执行代码**       | 继承 `BaseMembrane`                             |
| **存储任务数据**       | SQLite 在 `organs/D-Execution/data/tasks.db`    |
| **检查安全**           | `D-Immunity` 中的 `ImmunityGuard`               |
| **追踪能量**           | `D-Economy` 中的 `EnergyLedger`                 |
| **存储知识**           | `D-Memory` 中的 `HoloMemory`                    |
| **清理工件**           | `D-Excretion` 中的 `Lysosome`                   |
| **注册突触 (NEW)**     | `SynapseRegistry.register()`                    |
| **发现突触 (NEW)**     | `SynapseRegistry.discover()`                    |
| **路由到突触 (NEW)**   | `SynapseRouter.route()`                         |
| **角色执行 (NEW)**     | `RoleExecutionEngine.execute_task()`            |

---

**记住**: 这是一个活体系统，而不是静态代码库。所有更改都应维护系统的宪法完整性并对抗熵增。
