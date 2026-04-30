---
Type: DomainNavigator
Layer: L1
Domain: scripts
Status: ACTIVE
Updated: 2026-04-30
Authority: 3
Compiled-From: []
Keywords: [scripts, facade, cli, ops, one-shot, delegation, workflows-canonical]
---

# 🛠️ scripts — CLI / facade / 一次性运维入口层

## ⚡ 快查

- 想新增可组合管线 step 或 scenario → **不要写在这里**，去 `workflows/<recipe>/`
- 想加 CLI 子命令 → 去 `bin/bos`，再由 `bin/bos_cli/` 实现
- 想跑一次性数据修复 / 验证 → 这里 OK，但请加 frontmatter 并起 `inject_*.py` / `verify_*.py` 名
- 想跑 facade 入口（保留向后兼容）→ `python -m scripts.<recipe>.<step>` 会转发到 `workflows.<recipe>.<step>`
- 想审计文档 / docstring → `python3 scripts/devtools/audit_docs.py`
- 想回滚 phase 3 → `bash scripts/rollback/disable_phase3.sh`

## 🗺️ 位置与职责

> `scripts/` 是 SharedBrain B-OS 的 **CLI / facade / 一次性运维**层。它**不是业务实现层**：
>
> 1. **Facade 子目录**（`perception/` `reflection/` `scenario2/` `scenario3/` `personal_ingest/`）已迁移为 thin re-export，全部转发到 canonical `workflows/<recipe>/`。
> 2. **Ops 子目录**（`devtools/` `rollback/`）放纯运维 / 文档审计 / 回滚等支撑工具，不调 organ 业务能力。
> 3. **顶层脚本** 主要是历史一次性数据修复、验证、压测、CI 门槛工具——新增前请先问：能否走 `bin/bos` 子命令或 `workflows/` recipe？
>
> 此目录受治理测试套 `tests/unit/test_script_artifact_hygiene.py` 强制约束，绝不允许在 facade 子目录内复活 organ 实现。

## 📁 路由表

### Facade 子目录（→ delegate to `workflows/`）

| 路径 | 转发目标 | 治理测试 |
|------|----------|----------|
| `perception/` | `workflows.perception.*` | `test_script_workflow_compat_modules_delegate_to_workflows` |
| `reflection/` | `workflows.reflection.bridge` | `test_script_workflow_compat_modules_delegate_to_workflows` |
| `scenario2/` | `workflows.scenario2.*` | `test_script_scenario_modules_delegate_to_workflows` |
| `scenario3/` | `workflows.scenario3.*` | `test_script_scenario_modules_delegate_to_workflows` |
| `personal_ingest/` | `workflows.personal_ingest.*` | `test_script_personal_ingest_compat_modules_delegate_to_workflows` |
| `dgenesis/` | `workflows.dgenesis.*`（已甩开为 .gitignore，0 tracked）| `test_scripts_dgenesis_has_no_tracked_files` |

### Ops 子目录（独立运维支撑）

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `devtools/` | 文档审计 / 治理小工具（`audit_docs.py`） | 跑离线文档质量检查时 |
| `rollback/` | 阶段性回滚脚本（`disable_phase3.sh`） | 紧急回滚 phase 3 启用项时 |

### 顶层载荷脚本（按用途分组）

| 类别 | 代表文件 | 何时进入 |
|------|---------|---------|
| **CLI / planner 入口** | `autonomous_planner.py`、`bootstrap.py`、`planner_state.py` | 自动规划器、bootstrap 流程；新增 CLI 命令请优先 `bin/bos` |
| **CI 门槛 / 治理** | `ci-architecture-check.sh`、`detect_api_drift.py`、`generate_protocol_compatibility.py`、`collect_baseline.py`、`generate_release_baseline.py`、`generate_phase6_release_plan.py`、`generate_evaluation_hub.py` | CI 流水线 / 发布门控 |
| **回归 / 压测** | `robustness_regression.py`、`run_fault_stress_checks.py`、`run_round11_longcycle_validation.py`、`run_benchmarks.sh`、`docker_smoke_test.sh`、`hot_reload_telomere_scorer.py` | 性能 / 韧性回归 |
| **故障注入 / chaos** | `simulate_brain_failure.py`、`simulate_registry_failure.py`、`trigger_hitl_intervention.py` | chaos / 韧性手动触发 |
| **一次性数据修复**（legacy）| `inject_conflict.py`、`inject_conflicting_facts.py`、`inject_conflicting_longevity.py`、`inject_longevity*.py`、`inject_real_longevity.py`、`merge_longevity_nodes.py`、`update_coffee_consensus.py`、`update_source_reputation.py`、`migrate_timestamps.py` | 历史数据修复——一次跑完即弃，**不要扩张** |
| **一次性验证**（legacy）| `verify_coffee_consensus.py`、`verify_dlq_routing.py`、`verify_eu_preallocation.py`、`verify_knowledge_injection.py`、`verify_resilience_final.py`、`verify_wal_recovery.py` | 历史验证——一次性证据，新场景请走 `tests/integration/` |
| **本地测试 helper** | `test_autonomous_planner.py`、`test_llm_resilience.py`、`test_phase2_resilience.py`、`test_phase4_stress.py`、`test_state_persistence.py` | 长跑 / 集成场景手动 harness（**注意**：这些是脚本而非 pytest，命名请勿与 unit/integration test 混淆） |
| **业务执行 helper** | `execute_evolved_analysis.py`、`run_council_debate.py` | 演化结果执行 / 委员会议事手动触发 |

## ✍️ 操作规范

### 命名规范

- 顶层脚本：`snake_case.py`，加可执行 shebang `#!/usr/bin/env python3`
- 子目录脚本：与 `workflows/<recipe>/` 同名（facade 必须）
- 一次性脚本：`inject_*` / `verify_*` / `migrate_*` 前缀，跑完后**应**删除或归档
- Frontmatter：所有**新建** `.py` 文件首行必须含
  ```python
  # ---
  # domain: scripts
  # layer: tool
  # status: active
  # ---
  ```

### 约束（已被治理测试强制）

| 规则 | 测试 |
|------|------|
| Facade 模块必须委托到 workflows/ | `test_script_workflow_compat_modules_delegate_to_workflows` |
| Scenario facade 必须委托到 workflows/ | `test_script_scenario_modules_delegate_to_workflows` |
| Personal ingest facade 必须委托到 workflows/ | `test_script_personal_ingest_compat_modules_delegate_to_workflows` |
| `scripts/dgenesis/` 必须保持 0 tracked | `test_scripts_dgenesis_has_no_tracked_files` |
| 源代码不得 `import scripts.dgenesis` | `test_no_source_imports_from_scripts_dgenesis` |
| `scripts/devtools/` 不得含硬编码绝对路径 | `test_scripts_devtools_helpers_use_no_hardcoded_absolute_paths` |
| 新增 helper 必须有 frontmatter | `test_new_script_helpers_have_frontmatter` |

### 不要做

- **不要**在 `scripts/` 下新增 organ 业务实现——一律落 `organs/D-*/` 或 `workflows/`
- **不要**在 facade 子目录里写真逻辑——facade 只能 `runpy.run_path` 或 thin re-export
- **不要**复活 `scripts/dgenesis/` 任何 tracked 文件（已被 .gitignore 完全甩开）
- **不要**在 `scripts/devtools/` 写硬编码 `/Volumes/...` `/Users/...` 一次性路径
- **不要**用 `python3 scripts/<recipe>/<step>.py` 启动子进程，请用 `[sys.executable, "-m", "workflows.<recipe>.<step>"]`

### 关键命令

```bash
# Facade 入口（向后兼容）
python -m scripts.perception.run_perception      # → workflows.perception.run_perception
python -m scripts.scenario2.run_pipeline         # → workflows.scenario2.run_pipeline
python -m scripts.personal_ingest.run_pipeline   # → workflows.personal_ingest.run_pipeline

# Ops
python3 scripts/devtools/audit_docs.py
bash scripts/rollback/disable_phase3.sh

# CI 门槛
bash scripts/ci-architecture-check.sh
python3 scripts/detect_api_drift.py
python3 scripts/collect_baseline.py
```

## 🔗 依赖关系

- **依赖于**：
  - `workflows/<recipe>/`（facade 转发目标）
  - `bin/bos_cli/`（autonomous_planner 等借用 CLI 共享代码）
  - `organs/D-*`（顶层 ops 脚本通过 `bos://` 或直接 import 调用）
- **被依赖于**：
  - `bin/bos` 部分子命令通过 facade 入口
  - CI 流水线（`scripts/ci-architecture-check.sh` 等）
  - autonomous_planner 通过 `scripts/autonomous_planner.py` 入口
- **对外接口**：
  - `python -m scripts.<recipe>.<step>`（facade）
  - `python3 scripts/<top_level_script>.py`（CLI / ops 一次性）
  - shell wrappers（`run_benchmarks.sh`、`docker_smoke_test.sh`、`ci-architecture-check.sh`）

## ✅ 验证与测试

```bash
# 完整 scripts/ 治理测试
.venv/bin/python -m pytest tests/unit/test_script_artifact_hygiene.py -q --override-ini="addopts=" --timeout=60

# 提交前必跑
.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no
ruff check . 2>&1 | grep -v E902
python3 bin/metadata_audit.py --strict
```

## 📚 文档位置

- 历史 facade 迁移路线：`tests/unit/test_script_artifact_hygiene.py`（治理 SSOT）
- Canonical recipe 层：`workflows/AGENTS.md`
- CLI 总线：`bin/AGENTS.md`
- Architecture：根 `AGENTS.md`、`docs/20-architecture/`

## 🔄 如何更新本文件

- 新增 facade 子目录 → 同步加到「Facade 子目录」表 + 治理测试 `required_facade_routes` 列表
- 新增 ops 子目录 → 同步加到「Ops 子目录」表
- 新增顶层脚本 → 归入「顶层载荷脚本」对应类别；若属一次性范畴，跑完后删除
- 删除/归档历史脚本 → 同步从「一次性数据修复」/「一次性验证」类别移除
- 修改后跑：
  ```bash
  python3 organs/D-Logos/organs/context_compiler.py --validate scripts/AGENTS.md
  ```
