---
Type: DomainNavigator
Layer: L1
Domain: demos
Status: ACTIVE
Updated: 2026-03-25
Authority: 3
Compiled-From: [docs/archive/legacy_20260428/demos/README.md]
Keywords: [demos, examples, scenarios, showcase, prototype, tutorial]
---

# 🚀 docs/archive/legacy_20260428/demos/ — Demonstrations Domain Navigator

## ⚡ 快查

- 添加新 demo 场景 → 对应分类子目录（见路由表）
- demo 文件命名 → `{序号}-{场景描述}.py` 或 `.md`
- 完整可运行示例 → 每个 demo 必须独立可执行
- 文档示例 → `docs/` 更合适（非可运行代码）
- 想看 unified runner 可用 step → `python3 docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list`
- 只回归 Governance Cockpit demo 链 → `python3 docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit` 或 `bash docs/archive/legacy_20260428/demos/RUN_ALL.sh --only governance-cockpit`

## 🗺️ 位置与职责

> `docs/archive/legacy_20260428/demos/` 包含 SharedBrain B-OS 能力的可运行演示程序，按场景类别编号组织（01–14）。
> 每个演示是独立的可执行脚本，覆盖从快速入门到企业级解决方案的完整场景谱系。
> **版本**: 1.2.0 | **状态**: Production Ready | **整理时间**: 2026-03-25

## 📁 路由表

### 场景演示目录 (01-14)

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `01-quickstart/` | 系统启动、基础 CLI、第一个任务 | 新用户入门 / 验证环境 |
| `02-core-scenarios/` | Agent 生命周期、核心场景集 | 核心功能演示 |
| `03-advanced/` | 高级功能集 | 复杂功能演示 |
| `04-integration/` | 集成场景集 | 跨系统集成演示 |
| `05-benchmark/` | 性能基准演示 | 性能特性展示 |
| `06-business-scenarios/` | 业务场景（真实实现）| 商业化场景演示 |
| `07-industry-solutions/` | 行业解决方案集 | 垂直行业演示 |
| `08-troubleshooting/` | 故障排查场景集 | 调试 / 问题诊断演示 |
| `09-integrations/` | 外部集成方案集 | 第三方集成演示 |
| `10-enterprise-solutions/` | 企业解决方案集 | 大型企业场景 |
| `11-startup-solutions/` | 初创企业解决方案集 | 轻量级场景 |
| `12-research-solutions/` | 研究解决方案集 | 学术 / 研究场景 |
| `13-government-solutions/` | 政府解决方案集 | 政务场景 |
| `14-education-solutions/` | 教育解决方案集 | 教育场景 |

### 工具与资源目录

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `tools/` | 🔧 工具脚本（bootstrap, run_all_demos 等）| 运行 demo |
| `docs/archive/legacy_20260428/examples/` | 📦 示例代码和配置 | 查看示例 |
| `docs/archive/legacy_20260428/examples/demos/` | 演示示例代码 | 简单演示 |
| `docs/archive/legacy_20260428/examples/harness_v2/` | 测试框架示例 | 使用测试框架 |
| `docs/archive/legacy_20260428/examples/root/` | 根目录示例代码 | 系统级示例 |
| `experiments/` | 🔬 实验性脚本 | 查看实验代码 |
| `experiments/tests/` | 测试脚本集合 | 运行测试 |
| `uri_router/` | URI 路由演示 | URI 路由系统演示 |
| `tests/` | Demo 专项测试 | 验证 demo 脚本可运行 |

### 入口文件

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `RUN_ALL.sh` | 一键运行所有 Demo | CI 验证 / 全量演示 |
| `tools/run_all_demos.py` | 统一 Python demo runner | 需要 `--list` / `--only governance-cockpit` 等精细控制时进入 |
| `README.md` | Demo 体系说明 | Demo 总览与导航 |

## ✍️ 操作规范

### 命名规范

```
docs/archive/legacy_20260428/demos/{NN}-{category}/demo_{NN}_{description}.py
```

| 要素 | 规则 | 示例 |
|------|------|------|
| 目录 | `{NN}-{kebab-category}/`（两位数字前缀）| `01-quickstart/` |
| 单文件 demo | `demo_{NN}_{kebab_description}.py` | `demo_01_system_boot.py` |
| 场景集 demo | `demo_{NN}_{MM}_{category}.py` | `demo_11_14_core_scenarios.py` |

### Demo 设计原则

**独立性原则**（Article VII - Simplicity Gate）：
- ✅ 每个 demo 必须是**独立可运行**的脚本（无外部状态依赖）
- ✅ Demo 使用 `#!/usr/bin/env python3` shebang，直接 `python3 demo_XX.py` 运行
- ✅ 复杂 demo 从 `docs/archive/legacy_20260428/examples/` 读取资源，不硬编码大型数据
- ❌ Demo 之间**不得有隐式依赖**（运行顺序不影响结果）
- ❌ Demo 不修改生产配置或数据库

### 新增 Demo 流程

1. **选择正确分类目录**（参考路由表）
2. **遵循命名规范**
3. **添加文件头注释**：
   ```python
   #!/usr/bin/env python3
   """
   Demo {NN}: {Title}
   
   展示: {一句话说明展示什么能力}
   运行: python3 docs/archive/legacy_20260428/demos/{NN}-{category}/demo_{NN}_{desc}.py
   前置条件: {B-OS 已启动 / 无前置条件}
   """
   ```
4. **在目录 README.md 中登记**
5. **验证独立运行**：`python3 docs/archive/legacy_20260428/demos/{path}/demo_XX.py`
6. **更新本文件路由表**（如新增分类目录）

### 约束

- Demo 仅用于**演示和验证**，不承担生产逻辑
- 大型示例资源（数据文件、配置）放 `docs/archive/legacy_20260428/examples/`，不放 demo 脚本内
- `RUN_ALL.sh` 中所有 demo 必须在干净环境中 exit 0
- Demo 测试放 `docs/archive/legacy_20260428/demos/tests/`，不放 `tests/unit/`（性质不同）

## 🔗 依赖关系

- **依赖**：`nucleus/`, `organs/`（被 demo 脚本导入）
- **依赖**：`docs/archive/legacy_20260428/demos/examples/`（复杂示例数据和简单示例代码）
- **依赖**：`config/env/`（运行时配置，需预先准备）
- **关联**：`docs/30-user-guides/`（用户操作手册与 demo 互相参照）
- **关联**：`bin/`（demo 可能调用 CLI 工具）

## ✅ 验证与测试

```bash
# 运行快速入门 demo（验证环境）
python3 docs/archive/legacy_20260428/demos/01-quickstart/demo_01_system_boot.py

# 运行所有 demo（CI 验证）
bash docs/archive/legacy_20260428/demos/RUN_ALL.sh
python3 docs/archive/legacy_20260428/demos/tools/run_all_demos.py --list
python3 docs/archive/legacy_20260428/demos/tools/run_all_demos.py --only governance-cockpit
bash docs/archive/legacy_20260428/demos/RUN_ALL.sh --only governance-cockpit

# 运行 demo 专项测试
python3 -m pytest docs/archive/legacy_20260428/demos/tests/ -v \
  --override-ini="addopts=" --timeout=120

# 检查所有 demo 脚本语法
python3 -m py_compile docs/archive/legacy_20260428/demos/**/*.py && echo "All demos: syntax OK"

# 列出所有可运行 demo
find docs/archive/legacy_20260428/demos/ -name "demo_*.py" | sort

# 运行实验脚本
python3 docs/archive/legacy_20260428/demos/experiments/attack_recursion_bomb.py
```

## 📚 文档位置

- **Demo 体系总览**：`docs/archive/legacy_20260428/demos/README.md`
- **用户操作手册**：`docs/30-user-guides/`
- **系统快速入门**：`docs/00-overview/02-quick-start.md`
- **B-OS 架构**：`docs/20-architecture/21-b-os-architecture.md`

## 🔄 如何更新本文件

新增 demo 分类时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate docs/archive/legacy_20260428/demos/AGENTS.md`
