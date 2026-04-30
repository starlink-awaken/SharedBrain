---
Type: DomainNavigator
Layer: L1
Domain: workflows
Status: ACTIVE
Updated: 2026-04-30
Authority: 4
Compiled-From: []
Keywords: [workflows, recipes, pipeline, scenario, perception, reflection, dgenesis, dashboard, ingest]
---

# 🧪 workflows — Canonical recipes & pipeline steps

## ⚡ 快查

- 触发完整知识管线 → `python -m workflows.scenario2.run_pipeline` (或 `workflows.scenario3.run_pipeline`)
- 触发感知（外部 web → FactGraph）→ `python -m workflows.perception.run_perception`
- 触发反思（retrospective → lessons）→ `python -m workflows.reflection.bridge`
- 触发个人摄取（笔记/微信/书签）→ `python -m workflows.personal_ingest.run_pipeline`
- 启动监控仪表盘 → `uvicorn workflows.dashboard.monitor:app --port 8081`
- 演化萌发桥（dgenesis）→ `python -m workflows.dgenesis.bridge`

## 🗺️ 位置与职责

> `workflows/` 是 SharedBrain B-OS 的**可组合管线层**——把单一原子能力（ingest / council / analyze / perceive / reflect / evolve）按场景编排成命名 scenario，对外作为 `python -m workflows.<recipe>.<entry>` 入口。它**不是 organ 实现层**，所有运行时逻辑必须由 `nucleus/` 与 `organs/D-*` 提供；`workflows/` 只负责编排与 IO 胶水。
>
> 历史上同名的 `scripts/<recipe>/` 仍存在，但已退化为薄 facade（`runpy.run_path` 或 thin re-export）指向 `workflows/<recipe>/`。**新增能力一律落在 `workflows/`**，不要再写 `scripts/<recipe>/<step>.py` 实现。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|----------|
| `__init__.py` | 顶层 docstring：列出所有 scenarios 与 steps | 想知道有哪些 recipe 可用时 |
| `SCENARIOS.py` | 命名 scenario → step 序列的 SSOT | 新增/调整命名 scenario 时 |
| `progress_tracker.py` | 跨 step 的运行时状态共享辅助 | 编排嵌套 pipeline 时 |
| `planner_state.py` | autonomous_planner 的恢复点持久化 | 修改自动规划器中断/恢复语义时 |
| `perception/` | 外部 web 搜索 + 抓取 + FactGraph 注入（fact_injector / scrape / search / run_perception） | 接入新的外部知识源时 |
| `reflection/` | 复盘记录 + lesson 提取桥接（bridge） | 修改反思流程时 |
| `dgenesis/` | 演化萌发桥（autonomous_planner 调用方） | 演化/自举工作流变更时 |
| `scenario2/` | 个人冲突注入 → 议会审议 → 加权合并 → 召回验证全链路 | 修改场景 2 端到端管线时 |
| `scenario3/` | 知识检索 → 洞察生成的端到端管线 | 修改场景 3 端到端管线时 |
| `personal_ingest/` | 笔记/微信/书签解析 + FactGraph 注入 + tracker | 接入新的个人数据源时 |
| `dashboard/` | FastAPI 监控仪表盘（`monitor:app`，标题 "SharedBrain Monitor"） | 修改实时观测 UI 时 |
| `first_principles/` | 第一性原理分析器 | 接入新的分析视角时 |
| `tools/` | 预留：跨 recipe 共享的小工具（当前为空） | 抽出第二个 recipe 复用的工具时再创建 |
| `experiments/` | 预留：未提升为 scenario 的探索性管线（当前为空） | 实验性 recipe 还未稳定时落地这里 |

## ✍️ 操作规范

### 命名规范

- 目录名：`<recipe_name>/`，`snake_case`，与 `scripts/<recipe_name>/` facade 同名
- 入口模块：每个 recipe 至少一个 `run_*.py` 或 `bridge.py` 作为 `python -m` 入口
- 包标志：每个 recipe 目录必须含 `__init__.py`（带 frontmatter）——已被治理测试 `test_workflow_recipe_directories_with_python_modules_have_packages` 强制
- Frontmatter：每个 `.py` 文件首行必须含
  ```python
  # ---
  # domain: workflows
  # layer: tool
  # status: active
  # ---
  ```
  已被 `test_workflow_modules_have_frontmatter` 强制

### 约束

- **canonical-on-workflows 原则**：新代码只能落在 `workflows/`；`scripts/` 只允许放 facade（`runpy.run_path` 转发或 thin re-export）。已被以下治理测试强制：
  - `test_script_workflow_compat_modules_delegate_to_workflows`
  - `test_script_scenario_modules_delegate_to_workflows`
  - `test_script_personal_ingest_compat_modules_delegate_to_workflows`
- **子进程契约**：在 recipe 内 `subprocess` 调用其他 recipe 模块时，使用 `[sys.executable, "-m", "workflows.<recipe>.<step>"]` 形式，**不要**用 `["python3", "scripts/<recipe>/<step>.py"]`
- **跨域调用**：访问 organ 能力一律走 `bos://` URI，不要 `from organs.D_X.organs.... import ...`
- **不要**在 `workflows/` 内放 organ 业务逻辑——这里只编排，不实现

### 关键命令

```bash
# 完整 scenario
python -m workflows.scenario2.run_pipeline
python -m workflows.scenario3.run_pipeline

# 单一 step
python -m workflows.perception.run_perception
python -m workflows.reflection.bridge
python -m workflows.personal_ingest.run_pipeline
python -m workflows.dgenesis.bridge

# 长驻 UI
uvicorn workflows.dashboard.monitor:app --host 0.0.0.0 --port 8081

# 测试
.venv/bin/python -m pytest tests/unit/test_script_artifact_hygiene.py -q
```

## 🔗 依赖关系

- **依赖于**：
  - `organs/D-*`（通过 `bos://` URI 调用领域能力）
  - `nucleus/Z-Microkernel`（路由 / 协议）
  - `scripts/`（仅作为反向 facade 入口；运行时 `workflows/` 不主动导入 `scripts/`）
- **被依赖于**：
  - `scripts/<recipe>/`（facade 转发到这里）
  - `bin/bos`（CLI 子命令转发某些 scenario）
  - `conductor/`（编排文档引用 scenario 名）
  - autonomous_planner / 各 demos
- **对外接口**：`python -m workflows.<recipe>.<entry>`、`uvicorn workflows.dashboard.monitor:app`

## ✅ 验证与测试

### Recipe 治理测试（必跑）

```bash
.venv/bin/python -m pytest tests/unit/test_script_artifact_hygiene.py -q --override-ini="addopts=" --timeout=60
```

覆盖：
- frontmatter 完整性（`test_workflow_modules_have_frontmatter`）
- recipe 包标志完整性（`test_workflow_recipe_directories_with_python_modules_have_packages`）
- scripts/ facade 委托正确性（`test_script_*_compat_modules_delegate_to_workflows`）
- AGENTS.md 路由完整性（`test_workflows_root_has_navigator_agents_md`）

### 提交前必跑

```bash
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902
python3 bin/metadata_audit.py --strict
```

## 📚 文档位置

- Recipe SSOT：`workflows/__init__.py` 顶层 docstring
- 命名 scenario → step 序列：`workflows/SCENARIOS.py`
- 历史 dual-track 决策（`scripts/dgenesis` 已甩开 → `workflows/dgenesis` canonical）：`tests/unit/test_script_artifact_hygiene.py::test_scripts_dgenesis_*`
- Architecture 上下文：`docs/20-architecture/`、根 `AGENTS.md`

## 🔄 如何更新本文件

- 新增 recipe → 在「路由表」追加一行，并保证治理测试中
  `required_recipe_routes` 列表也同步更新
- 删除或重命名 recipe → 同步更新本文件、`workflows/__init__.py` docstring、`workflows/SCENARIOS.py` 与对应 facade
- 更新 `Updated:` 字段
- 任何修改后跑：
  ```bash
  python3 organs/D-Logos/organs/context_compiler.py --validate workflows/AGENTS.md
  ```
