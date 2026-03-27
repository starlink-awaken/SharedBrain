---
Type: DomainNavigator
Layer: L1
Domain: organs
Status: ACTIVE
Updated: 2026-03-08
Authority: 2
Compiled-From: []
Keywords: [organs, D-domain, execution, memory, logos, gateway, immunity, genesis, economy, excretion, governance]
---

# 🫀 Organs — B-OS 功能器官层

## ⚡ 快查

- 任务执行/Agent 编排 → `D-Execution/`
- 记忆/知识图谱/语义索引 → `D-Memory/`
- 文档治理/CI 流水线 → `D-Logos/`
- 对外 API/P2P 网关 → `D-Gateway/`
- 安全审计/RBAC → `D-Immunity/`
- EU 账本/Nectar 奖励 → `D-Economy/`
- 系统自举/原型萃取 → `D-Genesis/`
- 历史归档/垃圾回收 → `D-Excretion/`
- **委员会/策略/工作流（元治理）→ `D-Governance/`** ← P9 新增
- ⚠️ import 时用 `D_Execution`、`D_Governance`（下划线）

## 🗺️ 位置与职责

> `organs/` 是 B-OS 的功能器官层（L1），包含所有业务能力领域模块。每个 `D-*` 子目录是一个独立的器官域，遵循统一的内部结构约定。

**重要**: `D_*` 目录是 Python 可导入的符号链接，指向对应的 `D-*` 目录。**永远不要删除它们**。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `D-Gateway/` | API 网关、认证、联邦路由、WebSocket | 修改 HTTP 端点、OAuth2/JWT 逻辑、限流、跨节点路由 |
| `D-Memory/` | 知识图谱、NKS、向量存储、会话状态 | 修改知识存储、嵌入引擎、角色记忆、事实图 |
| `D-Logos/` | 文档治理、规则编译、内容生成 | 修改文档验证规则、管道步骤、DocType 枚举、对齐检查 |
| `D-Execution/` | 任务执行、Agent 编排、原子状态管理 | 修改 Agent 生命周期、任务调度、意图处理、工作流引擎 |
| `D-Immunity/` | 安全审计、RBAC、权限管理 | 修改安全策略、角色权限、审计日志 |
| `D-Genesis/` | 系统启动、初始化流程 | 修改启动序列、初始化逻辑 |
| `D-Economy/` | 资源管理、代谢调度 | 修改资源预算、能量分配、代谢锁 |
| `D-Excretion/` | 日志、清理、输出管理 | 修改日志管道、输出清洗、清理任务 |
| `D-Governance/` | 元治理能力域：委员会、执行策略、思考路径、协作协议、工作流 | 修改开发周期治理、委员会决策、阶段计划、协作机制 |
| `D-Continuity/` | **🆕 连续性域**（从 D-Execution 拆分）| 会话存储、同步、迁移、冲突解决 |
| `D-Harness/` | **🆕 测试框架域**（从 D-Execution 拆分）| Arena、验证、快照、结晶化 |
| `D-Extension/` | **🆕 扩展域**（从 D-Execution 拆分）| 扩展管理、插件系统、适配器 |
| `D-Test/` | 测试专用域 | 查看测试工具、测试夹具 |
| `cognitive_bus.py` | 跨域认知消息总线 | 修改域间消息路由 |
| `cognitive_gateway.py` | 认知网关协调器 | 修改域间协调逻辑 |
| `capability_registry.py` | 能力注册表 | 修改能力发现与注册 |
| `synapse_hub.py` | 突触连接枢纽 | 修改 LLM 连接适配 |
| `execution_coordinator.py` | 执行协调器（根层） | 修改高层执行协调 |
| `health_check.py` | 系统健康检查 | 修改健康探测逻辑 |

### 符号链接映射

| Python 导入路径 | 实际目录 |
|-----------------|---------|
| `D_Gateway` | → `D-Gateway/` |
| `D_Memory` | → `D-Memory/` |
| `D_Logos` | → `D-Logos/` |
| `D_Execution` | → `D-Execution/` |
| `D_Immunity` | → `D-Immunity/` |
| `D_Genesis` | → `D-Genesis/` |
| `D_Economy` | → `D-Economy/` |
| `D_Excretion` | → `D-Excretion/` |
| `D_Governance` | → `D-Governance/` ← P9 新增 |

## ✍️ 操作规范

### 域结构约定

每个 `D-*` 器官域内部遵循统一结构：

```
D-XxxX/
├── organs/          ← 核心实现（Python 模块）
│   ├── adapters/    ← 外部适配器
│   ├── core/        ← 核心逻辑
│   └── services/    ← 服务层（部分域）
├── data/            ← 域数据文件
├── rules/           ← 域规则文件
└── README.md        ← 域说明文档
```

### 命名规范

- 域目录: `D-PascalCase/`（连字符格式，用于文件系统）
- Python 导入: `D_PascalCase`（下划线格式，通过符号链接）
- 根层 Python 文件: `snake_case.py`
- 新域须同时创建 `D-XxxX/` 目录和 `D_XxxX` 符号链接

### 约束

1. **不得删除** `D_*` 符号链接 —— 它们是 Python import 路径的一部分
2. 所有域实现放入 `organs/` 子目录，不要直接放在域根
3. 域间通信通过 `cognitive_bus.py` 或显式接口，不得直接跨域导入实现
4. 新增器官域需在本文件路由表中登记

## 🔗 依赖关系

- **依赖于**: `nucleus/` (核心协议), `config/` (配置), `bos_daemon/` (守护进程集成)
- **被依赖于**: `bin/` (CLI 入口), `conductor/` (编排层), `tests/unit/organs/`
- **对外接口**: 各域 `organs/` 下的公共 API；根层 `cognitive_bus.py`、`capability_registry.py`

## ✅ 验证与测试

```bash
# 运行所有器官域测试
python3 -m pytest tests/unit/organs/ -q --override-ini="addopts=" --timeout=60

# 运行单一器官域测试
python3 -m pytest tests/unit/organs/D-Gateway/ -q --override-ini="addopts=" --timeout=60
python3 -m pytest tests/unit/organs/D-Memory/ -q --override-ini="addopts=" --timeout=60
python3 -m pytest tests/unit/organs/D-Logos/ -q --override-ini="addopts=" --timeout=60
python3 -m pytest tests/unit/organs/D-Execution/ -q --override-ini="addopts=" --timeout=60

# 验证符号链接完整性
ls -la /Volumes/Model/Workspace/SharedBrain/organs/D_* | grep "^l"
```

## 📚 文档位置

- 各域详细文档: `D-*/README.md`
- B-OS 架构总览: `docs/`
- 重组计划: `organs/REORGANIZATION_PLAN.md`
- 各域导航: `D-*/AGENTS.md`（本系列文件）

## 🔄 如何更新本文件

新增 D-* 器官时同步**路由表**和符号链接规则；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate organs/AGENTS.md`
