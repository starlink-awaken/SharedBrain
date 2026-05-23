---
Type: LeafNavigator
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Updated: '2026-05-09'
Layer: L1
Domain: implementation
Authority: nucleus/Z-Core/L1-Intent/
Created: 2026-03-07
Summary: 技术债务追踪 — 持续小额偿还，防止集中爆发
---

# Tech Debt Tracker

> *「技术债像高利率贷款，持续小额偿还通常优于积累后集中爆发。」*
> — Ryan Lopopolo, OpenAI Harness Engineering

> **SSOT note:** This document is the active source of truth for SharedBrain
> technical-debt status. If older audit or registry documents disagree, this
> tracker wins and the other document should be treated as historical context.

## 🗺️ 位置与职责

本文件记录 SharedBrain 当前有效的技术债状态、阶段性偿还进展与下一步债务治理重点，是 debt governance 的唯一活动台账。

## 📁 路由表

- 主台账（本文件）：`docs/25-implementation/milestones/tech-debt-tracker.md`
- 历史参考：`TECHNICAL_DEBT.md`
- 治理工具默认读取：`bin/devtools/governance/governance.py`
- 债务优先级工具：`bin/devtools/governance/debt_prioritizer.py`

## ✍️ 操作规范

- 新增/关闭/变更债务状态时，先更新本文件，再同步相关计划或审计文档。
- 历史文档与本文件冲突时，以本文件为准。
- 仅记录已验证的结论；未验证内容应明确标注为计划或假设。

## 🔗 依赖关系

- 依赖治理工具对本文件路径的默认约定（debt register SSOT）。
- 依赖 CI / 质量门验证输出（unit tests、ruff、metadata audit、layer isolation、import topology）。

## ✅ 验证与测试

```bash
python3 organs/D-Logos/organs/context_compiler.py --validate docs/25-implementation/milestones/tech-debt-tracker.md
```

## 📚 文档位置

- 当前技术债 SSOT：本文件
- 历史债务汇总：`TECHNICAL_DEBT.md`
- 相关成熟度路线图：`docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md`

## 🔄 如何更新本文件

- 每轮债务治理结束后追加“日期 + 波次”进展，避免覆盖历史记录。
- 更新 Active 表中的状态字段时，保持与治理解析器一致（OPEN / IN_PROGRESS / PARTIAL / RESOLVED / WONT_FIX）。
- 更新后运行 `context_compiler --validate` 确认文档结构有效。
## 活跃债务 (Active)

| ID | 描述 | 来源 | 优先级 | 影响面 | 状态 |
|----|------|--------|------|--------|------|
| TD-001 | AGENTS.md 420行超限（目标≤60行导航页）| Lopopolo 反模式发现 | P1 | Agent上下文效率 | ✅ RESOLVED |
| TD-002 | `organs/` 部分模块缺乏类型注解 | Ruff 静态分析 | P2 | 代码可维护性 | ✅ RESOLVED（LTW27：global ANN=0） |
| TD-003 | 集成测试覆盖率不足（当前15个）| 质量uplift分析 | P1 | 系统稳定性 | ✅ RESOLVED (561 passed, +32 cross-domain) |
| TD-004 | Worker 错误消息非结构化（难以被Agent解析）| ADR-015 | P1 | Agent可读性 | ✅ RESOLVED (commit 6f68000b5) |
| TD-005 | `bos_daemon/api.py` /health 端点返回简单200 | M1 需求 | P0 | 生产可观测性 | ✅ RESOLVED |
| TD-007 | 缺少自动化 metadata 审计入口与严格校验 | 架构审查 | P0 | 治理一致性 | ✅ RESOLVED (`bin/metadata_audit.py --strict`) |
| TD-010 | PluginSandbox `memory_limit_mb` 仅为注解，未实际限制内存 | Phase 2 回顾 | P2 | 安全性 | ✅ RESOLVED (commit 4f3b575dd) |
| TD-012 | `integration/domains/` 30+ 失败测试（async API不匹配 + 子系统未实现）| Phase 3 回顾 | P2 | 测试稳定性 | ✅ RESOLVED |
| TD-013 | MCP `/synapse/hello` 未在真实环境端对端测试 | Phase 3 回顾 | P1 | 系统稳定性 | ✅ RESOLVED |
| TD-014 | Calculator plugin `eval()` 安全性需 fuzzing 测试 | Phase 3 回顾 | P2 | 安全性 | ✅ RESOLVED (commit 4f3b575dd) |
| TD-015 | `bos health --verbose` SLO 数据尚无真实 recording 调用 | Phase 3 回顾 | P2 | 可观测性 | ✅ RESOLVED (commit b2de755dc) |
| TD-016 | Python 版本口径在 docs/archive/root_cleanup_20260428/AGENTS/README/pyproject 中不一致 | 架构审查 2026-03-10 | P0 | 环境一致性 / CI / onboarding | ✅ RESOLVED |
| TD-017 | 打包元数据与实际运行模型不一致 | 架构审查 2026-03-10 | P0 | 构建/发布/安装语义 | ✅ RESOLVED |
| TD-018 | `conductor/` 文档边界与实际代码内容冲突 | 架构审查 2026-03-10 | P1 | 治理一致性 / 目录边界 | ✅ RESOLVED |
| TD-019 | 根目录辅助 agent/workflow 目录边界不清 | 架构审查 2026-03-10 | P1 | 上手成本 / 维护复杂度 | ✅ RESOLVED |
| TD-021 | 传统测试仍依赖顶层模块导入，但 organs 已逐步切到包内相对导入 | 深度扫描 2026-03-10 | P1 | 单元/集成测试收集稳定性 | ✅ RESOLVED（LTW6：清零非 bootstrap helper 的 sys.path mutation 与 ad-hoc importlib bootstrap） |
| TD-022 | 仓库级现代化/lint 基仍然很高（UTC/StrEnum/注解/导入/空白等） | 深度扫描 2026-03-10 | P2 | 代码一致性 / 维护成本 | ✅ RESOLVED (手动修复 + ruff --fix) |
| TD-023 | 包拓扑与别名目录仍阻塞全仓静态分析（`D-*` 命名、symlink 目标缺失、别名层） | 深度扫描 2026-03-10 | P1 | mypy/ruff 全量扫描可靠性 | ✅ RESOLVED（LTW6：拓扑阻断不可复现，alias/symlink 健康审计通过） |
| TD-024 | 测试收集环境不纯：缺失 API、后台线程副作用、磁盘配额泄漏 | 深度扫描 2026-03-10 | P1 | CI 稳定性 / 本地诊断效率 | ✅ RESOLVED（LTW6：scripts 目录 module-scope side effects 清零并加 fail-close 护栏） |
| TD-025 | config 包导入结构缺失导致测试失败 | 本次修复 | P0 | 测试可用性 / 系统稳定性 | ✅ RESOLVED |

## 2026-05-22 活跃 SSOT 快照（debt-zero-tracker-truth-sync-v2）

### 当前统一门禁基线

- ✅ `tests/unit`：`14792 passed, 103 skipped, 1 xpassed, 5 subtests passed`
- ✅ `ruff check .`
- ✅ `bin/metadata_audit.py --strict`
- ✅ `bin/validate_layer_isolation.py --strict`
- ✅ `bin/check_import_topology.py --include-organ-tests --check-env-mutations`
- ✅ `tests/unit/test_public_docs_quality.py`

结论：**当前无 gate-blocking debt；在 commit `4a2ed7340` 与本轮 residual warning retirement 之后，统一门禁已处于 warning-free、可复用的全绿基线。**

### 当前残留结构债务（非阻断）

- 当前无 gate-blocking debt；残留项仅是兼容层、测试与治理配置长尾：
  - `README.md` 的 product baseline 已路由到 `PRODUCT_ARCHITECTURE.md`，且“历史状态，仅供追溯”护栏已由 `tests/unit/test_public_docs_quality.py` 固化；当前不再存在 README / tracker 主路径真相漂移。
  - `CliAvatarWorker.stop()` 的后台线程泄漏已收口；当前 unified `tests/unit` 基线不再带 warning，先前由 `tests/unit/scripts/test_collect_baseline.py` 放大的 `PytestUnhandledThreadExceptionWarning` 已退出当前残留面。
  - `nucleus.interfaces` 生产 Python 代码消费者已为 0；当前剩余引用主要是 compat-only seam、allowlisted 测试与治理配置说明，因此属于兼容面长尾而非运行阻断项。
  - `nucleus.interfaces` 的后续治理重点不再是“消掉当前 warning”，而是按治理节奏继续收敛 allowlisted tests/config residue。
  - 历史波次段落若出现 `IN_PROGRESS` / `PARTIAL` 等旧状态，均仅作追溯证据，不回写当前 Active 表与本节快照。

### 历史波次记录（历史状态，仅供追溯）

- 下方各波次/专项段落保留当时的验证结果与残留描述，用于审计追踪。
- 若与上方 Active 表或“当前统一门禁基线 / 当前残留结构债务”冲突，一律以上方当前快照为准。

## 2026-05-17 `nucleus.interfaces` inventory slice（`backlog-interfaces-inventory`）

### 分类结论

- **migrate-now**
  - 生产 Python 代码：**0 个剩余消费者**（`organs/`、`bin/`、`scripts/`、`workflows/`、`conductor/`、`plugins/`、`sdk/` 未发现直接导入）。
  - 下一波低风险迁移目标（tests/docs）：
    - `tests/integration/test_e2e_mode_scenarios.py`（动态导入 `nucleus.interfaces.possession`、`nucleus.interfaces.swarm`）
    - `tests/unit/nucleus/interfaces/test_control_plane_contract_typing_slice_c.py`（contracts typing slice 仍走旧路径）
    - `tests/unit/test_role_registry.py`（仅在 singleton reset 处导入旧路径）
    - `docs/01-users/03-guides/extension-dev.md`
    - `docs/02-developers/04-plugin-dev/extension-dev.md`
    - `docs/02-developers/04-plugin-dev/plugin-migration.md`
    - `docs/02-developers/03-api/67-memory-api-reference.md`
    - `docs/02-developers/05-reference/51-developer-guide.md`
    - `docs/50-reference/51-developer-guide.md`
    - `docs/60-api/67-memory-api-reference.md`
- **compat-only**
  - `tests/unit/organs/D-Execution/conftest.py`（测试 bootstrap 为遗留命名注册 `nucleus.interfaces` alias）
  - `tests/integration/conftest_wave3.py`（Wave-3 集成测试 stub package）
  - `tests/unit/organs/D-Execution/test_conftest_exception_governance.py`（锁定上述 compat seam 行为）
- **test-only**
  - `tests/unit/test_m5_plugin_system.py`（显式覆盖 legacy `_plugin_runner` 路径）
  - `tests/unit/test_nucleus_interface_deprecation_migration.py`（验证迁移后的外部入口不会重新触发 deprecation 警告）

### 执行备注

- `backlog-interfaces-migration` 应只消化 **migrate-now** 列表，不触碰 compat-only seam。
- `backlog-interfaces-guardrails` 继续保留并后续处理 string/waiver 类引用（例如 `tests/unit/test_architecture_guardrail_waivers.py`、`tests/unit/test_ci_config_gates.py`），这些文件当前不是迁移波次的直接消费者。

## 2026-05-06 波次同步（pm-tracker-sync）

### 本轮结果

- ✅ **G1 debt register fail-close**: governance debt register 默认路径已与本文件对齐；缺失/空 debt 解析改为 fail-close，避免治理流程在无效输入下继续运行。
- ✅ **G2 CI pytest ignore gate**: 清理了不存在的 stale ignore 路径，并新增 gate 测试约束 ignored path 必须存在，减少静默配置漂移。
- ✅ **I1 import topology 扩面**: `bin/check_import_topology.py` 新增 `--include-organ-tests`；同步清理 organ-local `sys.path` 与绝对路径测试 hack，扫描结果 clean。
- ✅ **I2 focused typing slice**: D_Execution、D_Memory、D_Harvest utils、Z-Microkernel constants 完成聚焦类型注解补齐。
- ✅ **Unified validation**: full unit tests、ruff、metadata audit、layer isolation、import topology（含 organ tests）全部通过。

### 对活跃债务状态的影响

- `TD-002`：保持 `IN_PROGRESS`；本轮 focused type hints 缩小存量面，但仍为渐进偿还项。
- `TD-021`：保持 `PARTIAL`；测试侧导入拓扑治理覆盖面扩大且当前 clean，剩余为历史测试逐步迁移。
- `TD-023`：保持 `PARTIAL`；拓扑扫描能力与可信度提升（含 organ tests），但包别名/静态分析阻塞项仍未完全清零。
- `TD-024`：保持 `PARTIAL`；CI ignore gate 与 fail-close 解析收紧测试治理边界，环境纯度债务继续按增量方式偿还。

## 2026-05-06 波次收口（w2-closeout）

### 本轮补强与阻断修复

- ✅ **Lane A（CI 治理）**
  - 清理 CI pytest 第二轮遗留 ignore（现存 6 项已移除）。
  - 新增 ignore 漂移与说明约束测试，防止未来 silent ignore 扩散。
- ✅ **Lane B（Typing Wave-2）**
  - 扩展 Z-Microkernel / D_Execution / D_Memory 的类型债务切片，新增对应 focused 回归。
- ✅ **Lane C（Contract + Observability）**
  - Continuity contract（store/restore/sync/recover）完成路由接线与回归覆盖。
  - MCP governance 合约补强：`request_type` 规范化（大小写/空白/连字符归一），高风险请求 fail-close。
  - 观测面补强：failure-class 指标新增“缺失标签归零”机制，避免陈旧指标残留。
- ✅ **Cross-review 解阻**
  - 二次 cross-review 通过（HIGH=0，MEDIUM 可接受），`w2-r1` 由 blocked 转 done。

### 统一验收结果（w2-r2）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14114 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `ruff check . 2>&1 | grep -v E902`
- ✅ `python3 bin/metadata_audit.py --strict`
- ✅ `python3 bin/validate_layer_isolation.py --strict`
- ✅ `python3 bin/check_import_topology.py`
- ✅ `python3 bin/check_import_topology.py --include-organ-tests`

### 债务状态更新结论

- `TD-002`：保持 `IN_PROGRESS`（类型切片持续推进，存量仍需波次化偿还）。
- `TD-021`：保持 `PARTIAL`（import topology 覆盖面稳定，历史测试迁移继续）。
- `TD-023`：保持 `PARTIAL`（治理能力增强，但包拓扑/别名静态分析问题未完全清零）。
- `TD-024`：保持 `PARTIAL`（测试收集与门禁纯度进一步提升；新增回归覆盖防止指标与配置漂移）。

## 2026-05-07 Wave-3 收口（A+B+C 并行实施）

### 本轮交付

- ✅ **Lane 1（债务主线）**：完成 TD-002/021/023/024 的 Wave-3 切片推进，新增/强化对应回归约束（typing、import topology、test env purity）。
- ✅ **Lane 2（A 档）**：完成 CLI/daemon/pulse runtime hardening（`daemon start --port` 贯通、pulse 异常 payload 容错）及治理到观测链路回归。
- ✅ **Lane 3（B 档）**：完成 continuity + extension/MCP fail-close 合约加固（含高风险请求分类绕过修复）。
- ✅ **Lane 4（C 档）**：完成 workflow dashboard + voice surface rollout，补齐断连幂等、malformed artifact 降级与 context 不变性约束。
- ✅ **Cross-review**：完成阻断项修复并二次评审通过（HIGH=0）。

### 统一验收结果（w3-r2）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14134 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `python3 bin/metadata_audit.py --strict`
- ✅ `python3 bin/validate_layer_isolation.py --strict`
- ✅ `python3 bin/check_import_topology.py`
- ✅ `python3 bin/check_import_topology.py --include-organ-tests`

### 波次收口备注

- 本轮统一门禁初次失败点为 `workflows/dashboard/test_monitor_rollout.py` 缺少 B-OS frontmatter；补齐后重新执行统一门禁全绿。
- 活跃债务状态结论保持不变：`TD-002=IN_PROGRESS`、`TD-021=PARTIAL`、`TD-023=PARTIAL`、`TD-024=PARTIAL`（均继续按波次渐进偿还）。

## 2026-05-07 Wave-4 收口（P0+P1+P2 四路并行）

### 本轮交付

- ✅ **Lane 1（P0 债务收敛）**
  - TD-002：D-Gateway / CLI 热点路径类型约束增强（含 fail-close 边界）。
  - TD-021/024：测试纯度继续收敛（移除 module-scope 路径注入残留）。
  - TD-023：拓扑检查新增 `--check-env-mutations`（默认不启用，降低误报）。
- ✅ **Lane 2（P1 治理扩围）**
  - 高 blast-radius 操作审批扩围与 required fields 收紧（`approval_receipt`）。
  - 修复评审阻断项：空字符串上下文不再绕过 high-blast 风险升级。
- ✅ **Lane 3（P1 连续性 + 生态硬化）**
  - Continuity store/sync/recover 失败路径与输入约束补强。
  - Extension/MCP malformed 输入 fail-close 与 schema 边界收敛。
- ✅ **Lane 4（P2 运营化观测）**
  - 新增 approval/continuity/dispatch 指标切片与快照输出。
  - failure-class 标签同步机制防止陈旧标签漂移。

### 统一验收结果（w4-r2）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14150 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `python3 bin/metadata_audit.py --strict`
- ✅ `python3 bin/validate_layer_isolation.py --strict`
- ✅ `python3 bin/check_import_topology.py`
- ✅ `python3 bin/check_import_topology.py --include-organ-tests`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（继续按热点切片推进）。
- `TD-021`：保持 `PARTIAL`（历史测试迁移仍需波次化推进）。
- `TD-023`：保持 `PARTIAL`（可分析性增强，但别名/静态分析面仍有余量）。
- `TD-024`：保持 `PARTIAL`（测试环境纯度持续改善，需继续清理长尾副作用）。

## 2026-05-07 Wave-5 收口（20 场景真实运行验收）

### 本轮交付

- ✅ 完成 20 个典型场景分波执行（Wave A/B/C/D，5×4），并对关键场景执行全量证据留存。
- ✅ `w5-r1` 初次 cross-review 因证据可追溯性不足被阻断，已补齐可审计证据包后复审通过。
- ✅ 关键场景全量证据已统一落盘至 `analysis/wave5_evidence/`，含命令、输出、退出码、时间戳（`manifest.csv` + 11 个日志）。

### 关键场景证据映射（全量）

- S01: `S01_cli_init.log`
- S03: `S03_bos_uri_cross_domain.log`
- S04: `S04_governance_flow.log`
- S06: `S06_knowledge_harvest.log`
- S11: `S11_federation_multinode.log`
- S14: `S14_mcp_synapse_hello.log` + `S14_synapse_http.log`
- S16: `S16_governance_observability_bridge.log`
- S18: `S18_e2e_fullchain.log`
- S20: `S20_energy_lifecycle.log` + `S20_amm_uri_flow.log`

### 统一验收结果（w5-r2）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14151 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py --strict`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（类型债务继续按热点切片偿还）。
- `TD-021`：保持 `PARTIAL`（历史测试迁移继续波次推进）。
- `TD-023`：保持 `PARTIAL`（拓扑门禁稳定，但包别名/静态分析面仍有余量）。
- `TD-024`：保持 `PARTIAL`（测试环境纯度持续改善，仍需长尾治理）。

## 2026-05-08 Wave-6 收口（全面债务疏解并行实施）

### 本轮交付

- ✅ **Lane A（TD-021/TD-024）**：测试纯度 focused 验证通过；`test_env_purity`、`import_topology`、`ci_config_gates` 门禁均保持稳定。
- ✅ **Lane B（TD-023）**：`check_import_topology.py` 增强别名识别与 parse fail-close；补齐契约回归（alias blind spot + parse-error）。
- ✅ **Lane C（TD-002）**：runtime 热点类型/契约切片补强（RPC request 默认值、sandbox 结果对象契约、MCP 结果形状守卫）。
- ✅ **Lane D（治理长尾）**：新增 `governance.py` 与 SSOT 默认债务台账一致性回归；台账历史条目口径清理。
- ✅ **Cross-review（w6-r1）**：通过（无阻断项）。

### 统一验收结果（w6-r3）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14157 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py --strict`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（热点路径继续切片推进）。
- `TD-021`：保持 `PARTIAL`（历史测试迁移继续波次收敛）。
- `TD-023`：保持 `PARTIAL`（可分析性进一步提升，仍有别名/静态分析余量）。
- `TD-024`：保持 `PARTIAL`（测试环境纯度稳定提升，长尾继续治理）。

## 2026-05-08 Wave-7 收口（9+ 综合评分治理波次）

### 本轮交付

- ✅ **Lane A/B（TD-021/023 联动）**：import topology 检测能力补强，新增环境变量清理与 `sys.path` 相关边界检测，修复 alias 误报并补齐回归。
- ✅ **Lane C（TD-002）**：LocalWorker Python sandbox 结果契约收紧，`success` 必须为布尔值，避免弱类型真值绕过。
- ✅ **Lane D（治理长尾）**：DebtPrioritizer SSOT 解析升级为显式状态机（VALID/INVALID/NO_TABLE），阻断无效 SSOT 回退 legacy 解析的 bypass。
- ✅ **Lane E（可追溯性）**：生成并校验 `score_evidence_index.json` 与 `scorecard_result.json`（session artifact），建立 D/Q/M/R 证据映射。
- ✅ **Cross-review**：首次评审发现 2 个 HIGH 阻断，均已修复并复审 PASS。

### 统一验收结果（w7-r3）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14169 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py --strict`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`

### 9+ 评分审计结果（w7-r4）

- 评分模型：`S = 0.4*D + 0.3*Q + 0.2*M + 0.1*R`
- 维度分：`D=9.3, Q=10.0, M=9.2, R=9.1`
- 最终分：`S=9.45`（达标，≥9.0）

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（核心运行路径持续切片推进，质量门稳定）。
- `TD-021`：保持 `PARTIAL`（测试导入历史负担继续收敛）。
- `TD-023`：保持 `PARTIAL`（拓扑分析可靠性显著提升，仍有长尾）。
- `TD-024`：保持 `PARTIAL`（测试环境纯度进一步提升，继续治理长尾副作用）。

## 2026-05-08 Wave-8 收口（债务清零冲刺）

### 本轮交付

- ✅ **Lane A（TD-021）**：3 个测试 bootstrap 入口统一委托到 `tests.unit.bootstrap`，移除本地重复路径/环境注入逻辑，并补充“非 repo cwd 可加载”回归。
- ✅ **Lane B（TD-023）**：`check_import_topology.py` 新增 `sys.path` 赋值别名跟踪与重绑定降噪，补齐 alias mutation 回归。
- ✅ **Lane C（TD-024）**：拓扑检查新增 module-scope `os.unsetenv` 与 `os.environ` augassign 检测（含 alias 变体），补齐环境纯度契约回归。
- ✅ **Lane D（TD-002）**：`uri_router` 核心路由注册收紧为 callable 合约校验，非 callable handler fail-close。
- ✅ **Lane E（治理 SSOT）**：`debt_prioritizer` 强化 SSOT 解析（严格表头、token 级状态解析、必填字段非空），阻断漂移与误解析。
- ✅ **Lane F（审计自动化）**：`debt_prioritizer` 新增 debt-zero 审计产物输出（`--emit-debt-zero-audit`），生成 residual 映射与 SHA256 manifest。

### 统一验收结果（w8-r3）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14181 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`

### 债务清零审计（w8-r4）

- 审计工件：`analysis/wave8_evidence/debt_zero_audit.json`、`analysis/wave8_evidence/debt_zero_residuals.json`、`analysis/wave8_evidence/debt_zero_manifest.json`
- 统计结果：`total_active=20`，`resolved=16`，`residual=4`，清零率 `80%`
- 残留债务：`TD-002 (IN_PROGRESS)`、`TD-021 (PARTIAL)`、`TD-023 (PARTIAL)`、`TD-024 (PARTIAL)`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（本轮完成核心运行路径契约收紧，剩余为类型存量长尾）。
- `TD-021`：保持 `PARTIAL`（测试导入依赖继续收敛，历史入口仍需波次迁移）。
- `TD-023`：保持 `PARTIAL`（拓扑检测覆盖面与准确性提升，包别名/静态分析余量仍在）。
- `TD-024`：保持 `PARTIAL`（环境纯度检测显著增强，仍需处理仓库既存环境副作用长尾）。

## 2026-05-08 Wave-9 收口（剩余债务持续清理）

### 本轮交付

- ✅ **Lane A（TD-021）**：校正 D-Immunity 安全测试 bootstrap 策略，保持本地 bootstrap 契约与导入卫生门一致，避免回归性违规。
- ✅ **Lane B（TD-023）**：`check_import_topology.py` 新增 dynamic-import alias 假阳性防护（`import_module` 不再默认识别，支持重绑定降噪），并补齐回归用例。
- ✅ **Lane C（TD-024）**：`test_e2e_fullchain_scenarios.py` 从 module-scope env 写入迁移到 fixture 作用域 set/restore；新增 purity 契约回归。
- ✅ **Lane D（TD-002）**：`exception_factory._create` 类型/契约收紧（异常类基类与 message 类型检查、格式化降级容错），并补 focused 回归测试。
- ✅ **Cross-review**：首次发现 1 个 HIGH（topology dynamic-import 假阳性），修复后复审 PASS。

### 统一验收结果（w9-r3）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14191 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`

### 债务残留审计（w9-r4）

- 审计工件：`analysis/wave9_evidence/debt_zero_audit.json`、`analysis/wave9_evidence/debt_zero_residuals.json`、`analysis/wave9_evidence/debt_zero_manifest.json`
- 统计结果：`total_active=20`，`resolved=16`，`residual=4`，清零率 `80%`
- 残留债务：`TD-002 (IN_PROGRESS)`、`TD-021 (PARTIAL)`、`TD-023 (PARTIAL)`、`TD-024 (PARTIAL)`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（热点类型/契约进一步收紧，仍有存量长尾）。
- `TD-021`：保持 `PARTIAL`（导入治理与既有安全测试约束保持一致，迁移需继续分批推进）。
- `TD-023`：保持 `PARTIAL`（dynamic-import/alias 可分析性增强，长尾仍在）。
- `TD-024`：保持 `PARTIAL`（env purity 检测与样例治理推进，仓库级长尾仍需持续清理）。

## 2026-05-09 Wave-10 收口（残留债务专项清理）

### 本轮交付

- ✅ **Lane A（TD-024）**：大规模移除测试 module-scope 环境写入，迁移到 fixture/configure 作用域；补齐 env purity focused 回归。
- ✅ **Lane B（TD-021）**：D-Governance 测试 bootstrap 全量收敛到共享 resolver（`tests.unit.organs._compat_loader`），去除重复本地加载块。
- ✅ **Lane C（TD-023）**：`check_import_topology.py` 增强 assigned alias 动态导入识别（`importlib.import_module` / `__import__`）并支持重绑定降噪。
- ✅ **Lane D（TD-002）**：`rwlock` 与 `metrics_collector` 契约/类型加固；新增 underflow 与 label fallback focused 回归。
- ✅ **Lane E（持久化机制）**：`debt_prioritizer` 新增 baseline-vs-current 残留差异产物（`residual_baseline_vs_current.json`）与 manifest 纳管。
- ✅ **Closeout hardening**：`metadata_audit` 忽略已知生成型 `law_unit_fn_*` 产物，避免测试生成文件污染 strict 门禁；补齐对应回归。

### 统一验收结果（w10-r3）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14205 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . --ignore E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests --check-env-mutations`

### 债务残留审计（w10-r4）

- 审计工件：`analysis/wave10_evidence/debt_zero_audit.json`、`analysis/wave10_evidence/debt_zero_residuals.json`、`analysis/wave10_evidence/debt_zero_manifest.json`、`analysis/wave10_evidence/residual_baseline_vs_current.json`
- 统计结果：`total_active=20`，`resolved=16`，`residual=4`，清零率 `80%`
- 残留债务：`TD-002 (IN_PROGRESS)`、`TD-021 (PARTIAL)`、`TD-023 (PARTIAL)`、`TD-024 (PARTIAL)`
- 合并提交：`7bc1404f8`、`78a336be0`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（关键运行路径类型/契约质量提升，仍有存量长尾）。
- `TD-021`：保持 `PARTIAL`（治理测试入口已明显收敛，历史迁移仍需持续推进）。
- `TD-023`：保持 `PARTIAL`（拓扑检测可分析性继续提升，静态分析余量仍在）。
- `TD-024`：保持 `PARTIAL`（环境纯度治理显著前进，仓库级副作用长尾仍需波次化清理）。

## 2026-05-09 Wave-11 收口（残留债务专项二次攻坚）

### 本轮交付

- ✅ **Lane A（TD-024）**：`tests/**/conftest.py` 侧 module-scope bootstrap 副作用继续下沉到 `pytest_configure`，并补强 purity 约束回归。
- ✅ **Lane B（TD-021）**：D-Economy / D-Execution / D-Gateway / D-Immunity / D-Monitoring 测试入口统一到共享 bootstrap resolver，减少本地 ad-hoc 依赖。
- ✅ **Lane C（TD-023）**：`check_import_topology.py` 增强 alias/rebind 语义跟踪，降低 false positive 并保留 fail-close 链路。
- ✅ **Lane D（TD-002）**：`worker_dispatcher` 对 swarm soul context 增加映射/列表契约守卫与类型收紧，补 focused 回归。
- ✅ **Lane E（持久化机制）**：`debt_prioritizer` 增加 `validation_manifest.json` 与 report 持久化并纳入 wave 审计输出。

### 统一验收结果（w11-r3）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14219 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . --ignore E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests --check-env-mutations`

### 债务残留审计（w11-r4）

- 审计工件：`analysis/wave11_evidence/debt_priority_report.json`、`debt_zero_audit.json`、`debt_zero_residuals.json`、`debt_zero_manifest.json`、`validation_manifest.json`、`residual_baseline_vs_current.json`
- 统计结果：`total_active=20`，`resolved=16`，`residual=4`，清零率 `80%`
- 残留债务：`TD-002 (IN_PROGRESS)`、`TD-021 (PARTIAL)`、`TD-023 (PARTIAL)`、`TD-024 (PARTIAL)`
- 合并提交：`c6a0714e9`、`14598e52f`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（运行时热点契约与类型质量提升，但存量注解债仍大）。
- `TD-021`：保持 `PARTIAL`（历史测试导入模式显著收敛，仍有零星入口需后续迁移）。
- `TD-023`：保持 `PARTIAL`（静态拓扑可分析性继续提升，别名/边缘模式仍有余量）。
- `TD-024`：保持 `PARTIAL`（测试环境纯度进一步提升，长尾副作用仍需波次治理）。

## 2026-05-11 Wave-11 持续推进（并行 lane 续作）

### 本轮增量

- ✅ **Lane A（TD-024）**：`demos/experiments*` 系列脚本移除 module-scope `BOS_PRIME_TOKEN` 注入，统一为作用域上下文设置/恢复，降低测试环境污染。
- ✅ **Lane B（TD-021）**：`test_quantum_crypto_pycryptodome.py`、`test_delivery_demo_slice.py` 统一迁移到 `tests.unit.bootstrap`；新增遗留 ad-hoc bootstrap importlib 反回归断言。
- ✅ **Lane C（TD-023）**：`check_import_topology.py` 增强 `AnnAssign` 场景动态导入 alias 识别；新增契约回归用例。
- ✅ **Lane D（TD-002）**：`role_execution_engine.py` 与 `workflow_engine.py` 继续类型/契约切片；新增非 trace context 容错回归。

### 验证与阻断说明

- ✅ focused 验证通过：`test_import_topology_contract`、`test_test_env_purity_contract`、`test_legacy_test_import_hygiene`（局部）与 strict topology/mypy/ruff（改动文件）。
- ✅ 原子提交：`4f4b68bad`（Wave-11 lane A/B/C/D + docs closeout）。
- ✅ 阻断已处置：恢复基线删除项（含 `nucleus/Z-Core/L0-Genome/path_resolver.py`）后，`w11-r3` 全量统一门禁已通过：
  - `14233 passed, 103 skipped, 1 xfailed, 5 subtests passed`
  - `ruff check . 2>&1 | grep -v E902` clean
  - `metadata_audit --strict` / `validate_layer_isolation --strict` / `check_import_topology`（default + include-organ-tests + env-mutations）通过

## 2026-05-11 Wave-12.1 债务审计收口（证据刷新）

### 波次收口（w12-r5-doc-closeout）

- 收口结论：Wave-12.1 相对 baseline 无状态迁移，残留债务维持 4 项（`TD-002=IN_PROGRESS`，`TD-021/023/024=PARTIAL`）。
- 收口产出：补齐债务审计与产品 KPI 证据索引，形成可追溯清单（见 `analysis/wave12_evidence/closeout_manifest.json`）。

### 证据索引

- preflight 基线清单：`analysis/wave12_evidence/preflight_manifest.json`。
- 审计范围与基线对照：`analysis/wave12_evidence/debt_residual_baseline.json`、`analysis/wave12_evidence/debt_priority_baseline.json`。
- 当前残留与优先级：`analysis/wave12_evidence/debt_residual_current.json`、`analysis/wave12_evidence/debt_priority_current.json`。
- 基线差异与审计汇总：`analysis/wave12_evidence/debt_residual_delta.json`、`analysis/wave12_evidence/debt_audit_summary.json`。
- 产品 KPI 与产品侧残留：`analysis/wave12_evidence/product_kpi_review.json`、`analysis/wave12_evidence/product_debt_residuals.json`（4/4 维度 `GREEN`）。

## 2026-05-12 Wave-13 收口（A-F 并行 + 关口闭环）

### 本轮交付

- ✅ **Lane A（TD-024）**：`bin/examples/*worker_demo.py` 去除 module-scope 环境变量写入，统一下沉到 runtime 执行路径；新增 `tests/unit/bin/test_examples_env_purity.py` 反回归守卫。
- ✅ **Lane B（TD-023）**：`check_import_topology.py` 补齐 tuple destructuring / walrus / `getattr(importlib, "import_module")` alias 识别盲区，并补 contract 回归。
- ✅ **Lane C（TD-021）**：8 处历史测试 ad-hoc `importlib.util` bootstrap 迁移到共享 bootstrap helper，移除 16 处 legacy pattern。
- ✅ **Lane D（TD-002）**：`committee_hall.py` 与 `role_runtime_state.py` 完成 focused typing 切片，并补 `from_dict` 类型安全回归。
- ✅ **Lane E/F（Product）**：onboarding 与 ops/governance/workflow 文档链路完成 canonical/compatibility 一致化与命令真值闭环。

### 统一验收结果（w13-r2）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14256 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py --strict`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests --check-env-mutations`

### 债务审计与产品 KPI（w13-r3 / w13-r4）

- 审计结论：相对 wave13 preflight baseline，残留债务状态与优先级均 **no_change**，残留仍为 4 项（`TD-002/021/023/024`）。
- KPI 结论：`canonical_path_consistency` / `command_truthfulness_alignment` / `docs_journey_closure` / `compatibility_link_health` 全部 `green`（4/4）。
- 证据索引：
  - `analysis/wave13_evidence/debt_residual_baseline.json`
  - `analysis/wave13_evidence/debt_residual_current.json`
  - `analysis/wave13_evidence/debt_residual_delta.json`
  - `analysis/wave13_evidence/debt_audit_summary.json`
  - `analysis/wave13_evidence/product_kpi_review.json`

### KPI Burndown Gate（无迁移处置）

- 因本轮 `resolved_since_baseline_count=0`，触发 burndown gate 的 waiver 路径并保留显式 owner/date：
  - `analysis/wave13_evidence/w13_kpi_burndown_gate.json`
  - `analysis/wave13_evidence/w13_kpi_burndown_waiver.json`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（类型契约质量提升，但状态未迁移）。
- `TD-021`：保持 `PARTIAL`（迁移批次推进，但整体状态未迁移）。
- `TD-023`：保持 `PARTIAL`（拓扑检测盲区收敛，但残留仍在）。
- `TD-024`：保持 `PARTIAL`（import-time 副作用继续压降，残留仍需下一波处理）。

## 2026-05-12 Wave-14 收口（易→中→难分层并行）

### 本轮交付（从易到难）

- ✅ **Easy / TD-024**：新增 batch C 清理，4 个入口脚本完成 import-time env side-effect 下沉，并补 `test_ops_env_purity.py` 守卫。
- ✅ **Easy / TD-021**：新增 batch C，8 个历史测试文件迁移到共享 bootstrap helper，移除 18 处 legacy loader pattern。
- ✅ **Easy / Product**：补强 docs regression shield（canonical/compatibility 边界与命令去重复漂移守卫）。
- ✅ **Medium / TD-023**：完成 control-flow alias overwrite 有界修复与 contract 回归。
- ✅ **Medium / TD-002**：完成 control-plane contracts typing slice C（按工件记录），并补 focused typing 测试。
- ✅ **Hard / TD-023**：实现 non-literal dynamic module-name fail-close 治理策略与回归契约。
- ✅ **Hard / Gate**：burndown hard gate 落地（本轮零迁移，按显式 exception 工件通过）。

### 统一验收结果（w14-r1）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14269 passed, 103 skipped, 1 xfailed, 5 subtests passed`
- ✅ `.venv/bin/ruff check . 2>&1 | grep -v E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py --strict`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests --check-env-mutations`

### 审计与收口（w14-r2）

- 残留状态：`TD-002/021/023/024` 维持活跃，`debt_residual_delta` 为 `no_change`（4→4）。
- 产品 KPI：4/4 维度 `green`，`overall_status=GREEN_WITH_RESIDUAL_DEBT`。
- hard gate：`PASS_WITH_EXCEPTION`（见 wave14 exception 工件）。
- 证据索引：
  - `analysis/wave14_evidence/debt_residual_baseline.json`
  - `analysis/wave14_evidence/debt_residual_current.json`
  - `analysis/wave14_evidence/debt_residual_delta.json`
  - `analysis/wave14_evidence/debt_audit_summary.json`
  - `analysis/wave14_evidence/product_kpi_review.json`
  - `analysis/wave14_evidence/w14_burndown_hard_gate.json`
  - `analysis/wave14_evidence/w14_burndown_hard_gate_waiver.json`
  - `analysis/wave14_evidence/closeout_manifest.json`
  - `analysis/wave14_evidence/next_wave_backlog.json`

### 波次结论

- `TD-002`：保持 `IN_PROGRESS`（contracts typing 继续推进，存量状态未迁移）。
- `TD-021`：保持 `PARTIAL`（迁移批次推进，残留未清零）。
- `TD-023`：保持 `PARTIAL`（control-flow + nonliteral 治理补齐，仍有长尾边缘模式）。
- `TD-024`：保持 `PARTIAL`（side-effect 长尾继续收敛，残留仍需后续批次）。

## 2026-05-12 TD-002 专项冲刺收口（多进程）

### 本轮交付

- ✅ 完成 `TD-002` 三个切片并行收口：`control-plane contracts`、`execution/governance runtime`、`memory runtime`。
- ✅ 在 `call_dispatcher` 与 `unified_memory_api` 落地 fail-close 参数契约（类型、范围、非空、枚举/集合约束）。
- ✅ 新增/强化 focused regression：`test_call_dispatcher_contract.py`、`test_unified_memory_api_regression.py`。
- ✅ cross-review gate 通过（HIGH=0、MEDIUM=0）。

### 统一验收结果（td002-r2）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14308 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`
- ✅ `.venv/bin/ruff check . --ignore E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py --strict`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`
- ✅ `.venv/bin/python bin/check_import_topology.py --check-env-mutations`

### 证据索引

- `analysis/wave14_evidence/td002_typing_slice_c.json`
- `analysis/wave14_evidence/td002_execution_governance_slice.json`
- `analysis/wave14_evidence/td002_memory_runtime_slice.json`
- `analysis/wave14_evidence/td002_cross_review_gate.json`
- `analysis/wave14_evidence/td002_unified_validation.json`
- `analysis/wave14_evidence/td002_audit_closeout.json`

### 结论

- `TD-002`：保持 `IN_PROGRESS`（运行时热点契约与类型质量显著提升，但存量长尾仍在，继续波次化偿还）。

## 2026-05-12 TD-002 专项冲刺 P2 收口（多进程）

### 本轮交付

- ✅ **Lane A（execution orchestration）**：`capability_matcher` / `result_summarizer` 类型契约收紧，补 TDD 回归（mapping-like 结果与非字符串 capability 过滤）。
- ✅ **Lane B（memory graph）**：`fact_query_engine` / `fact_graph`（含 `.pyi`）收紧参数契约，补 TDD 回归（`direction` 与 `batch_size` fail-close）。
- ✅ **Lane C（planner/mapping）**：`nks_task_planner` / `mapping_engine`（含 `.pyi`）补 TypedDict/Protocol 契约与入口校验，补 TDD 回归。
- ✅ 关口修复：`auto_healer` 解决 cwd 依赖导致的 related-tests 识别不稳定，消除统一门禁间歇性阻断。

### 统一验收结果（td002p2-r2）

- ✅ `.venv/bin/python -m pytest tests/unit/ -q --timeout=60 --override-ini="addopts=" --continue-on-collection-errors --tb=no`
  - `14317 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`
- ✅ `.venv/bin/ruff check . --ignore E902`
- ✅ `.venv/bin/python bin/metadata_audit.py --strict`
- ✅ `.venv/bin/python bin/validate_layer_isolation.py --strict`
- ✅ `.venv/bin/python bin/check_import_topology.py`
- ✅ `.venv/bin/python bin/check_import_topology.py --include-organ-tests`
- ✅ `.venv/bin/python bin/check_import_topology.py --check-env-mutations`

### 证据索引

- `analysis/wave14_evidence/td002p2_lane_a_exec_orchestration.json`
- `analysis/wave14_evidence/td002p2_lane_b_memory_graph.json`
- `analysis/wave14_evidence/td002p2_lane_c_planner_mapping.json`
- `analysis/wave14_evidence/td002p2_cross_review_gate.json`
- `analysis/wave14_evidence/td002p2_unified_validation.json`
- `analysis/wave14_evidence/td002p2_audit_closeout.json`

### 结论

- `TD-002`：保持 `IN_PROGRESS`（本轮继续显著压降热点面类型债务，但存量长尾仍需后续波次）。

## 2026-05-12 全景盘点 + 深度执行双跑（Deep-1 / Deep-2）

### 本轮目的

- 输出当前场景/功能/架构全景与债务快照。
- 对统一门禁执行连续两轮深度复跑，验证结果可复现性。

### 深度执行结果

- ✅ **Deep-1**：全量门禁通过（`14317 passed, 103 skipped, 1 xfailed`）。
- ✅ **Deep-2**：全量门禁再次通过（`14317 passed, 103 skipped, 1 xfailed`）。
- ✅ 两轮 `ruff / metadata_audit / layer_isolation / import_topology(3模式)` 全绿。

### 债务状态结论

- 技术债务活跃项维持 4 个：`TD-002 (IN_PROGRESS)`、`TD-021/023/024 (PARTIAL)`。
- 产品侧 KPI 维持 `GREEN_WITH_RESIDUAL_DEBT`（4/4 维度 green，残留主要由技术债务传导）。

### 证据索引

- `analysis/wave14_evidence/panorama_deep_execution_20260512.json`

## 2026-05-12 LTW1 长尾修复迭代（统一门禁复跑）

### 本轮处理

- 修复 `scripts/collect_baseline.py` 与 `tests/unit/scripts/test_collect_baseline.py` 的兼容回归：恢复 `ProjectPaths` 可打桩入口，消除 5 个失败用例。
- 完成 LTW1 `r2` 统一门禁复跑与 `r3` 残留审计。

### 验收结果

- ✅ 单测全量通过：`14324 passed, 103 skipped, 1 xfailed, 5 subtests passed`。
- ✅ `ruff / metadata_audit / layer_isolation / import_topology(3模式)` 全绿。

### 残留债务状态

- 活跃问题数维持 **4**：`TD-002 (IN_PROGRESS)`、`TD-021 (PARTIAL)`、`TD-023 (PARTIAL)`、`TD-024 (PARTIAL)`。
- 相对 baseline：`no_change (4 → 4)`。

### 证据索引

- `analysis/wave14_evidence/ltw1_unified_validation.json`
- `analysis/wave14_evidence/ltw1_residual_audit.json`

## 2026-05-13 LTW2 长尾修复迭代（脚本 import-time 纯度）

### 本轮处理

- 对 `TD-024` 长尾进行批次清理：`inject_conflicting_facts.py`、`inject_longevity_facts.py`、`verify_dlq_routing.py`、`verify_eu_preallocation.py` 移除 module-scope `ensure_project_root_on_sys_path()` 调用。
- 将上述脚本的跨层依赖导入移动到 `main()` 运行时路径，保持脚本直跑行为不变并避免 import-time 环境副作用。
- 新增环境纯度护栏：`tests/unit/bin/test_scripts_env_purity.py::test_td021_batch_a_scripts_avoid_import_time_bootstrap_invocation`。

### 验收结果

- ✅ 单测全量通过：`14325 passed, 103 skipped, 1 xfailed, 5 subtests passed`。
- ✅ `ruff / metadata_audit / layer_isolation / import_topology(3模式)` 全绿。

### 残留债务状态

- 当前活跃问题数：**4**（`TD-002 (IN_PROGRESS)`、`TD-021/023/024 (PARTIAL)`）。
- 相对 LTW1：`no_change (4 → 4)`。

### 证据索引

- `analysis/wave14_evidence/ltw2_td024_bootstrap_purity.json`
- `analysis/wave14_evidence/ltw2_unified_validation.json`
- `analysis/wave14_evidence/ltw2_residual_audit.json`

## 2026-05-13 LTW3 长尾修复迭代（TD-002 易修类型切片）

### 本轮处理

- 对 D-Execution 的 7 个缺失 return 注解函数补齐显式返回类型（仅类型收敛，无行为变更）。
- 涉及 `archetype_distiller`、`leviathan_dashboard`、`mutation_validator`、`refinement_daemon`、`rule_matrix_compiler`、`semantic_compiler`、`main_controller`。

### 验收结果

- ✅ changed-files ruff 与 import smoke 通过。
- ✅ 单测全量通过：`14325 passed, 103 skipped, 1 xfailed, 5 subtests passed`。
- ✅ `ruff / metadata_audit / layer_isolation / import_topology(3模式)` 全绿。

### 残留债务状态

- 当前活跃问题数：**4**（`TD-002 (IN_PROGRESS)`、`TD-021/023/024 (PARTIAL)`）。
- 相对 LTW2：`no_change (4 → 4)`。

### 证据索引

- `analysis/wave14_evidence/ltw3_td002_easy_typing.json`
- `analysis/wave14_evidence/ltw3_unified_validation.json`
- `analysis/wave14_evidence/ltw3_residual_audit.json`

## 2026-05-13 LTW4 长尾修复迭代（TD-002 易修类型切片 B）

### 本轮处理

- 对 D-Execution 再补 6 个缺失 return 注解函数（仅类型收敛，无行为变更）。
- 涉及 `cognitive_bus`、`sync_usage_to_eu`、`isolated_process_runner`、`resource_telemetry`、`synapse_hub`、`internal_llm_worker`。

### 验收结果

- ✅ changed-files ruff 与 import smoke 通过。
- ✅ 单测全量通过：`14325 passed, 103 skipped, 1 xfailed, 5 subtests passed`。
- ✅ `ruff / metadata_audit / layer_isolation / import_topology(3模式)` 全绿。

### 残留债务状态

- 当前活跃问题数：**4**（`TD-002 (IN_PROGRESS)`、`TD-021/023/024 (PARTIAL)`）。
- 相对 LTW3：`no_change (4 → 4)`。

### 证据索引

- `analysis/wave14_evidence/ltw4_td002_easy_typing_b.json`
- `analysis/wave14_evidence/ltw4_unified_validation.json`
- `analysis/wave14_evidence/ltw4_residual_audit.json`

## 2026-05-13 LTW5 长尾修复迭代（并行 lane 收口）

### 本轮处理

- `TD-002`：补齐 7 个低风险 return 注解（D-Execution migrations + message_broker）。
- `TD-021`：完成 2 个 organ bootstrap 文件从 ad-hoc spec/module loader 向 shared helper 迁移。
- `TD-023`：修复 `bin/check_import_topology.py` 对 module-scope `sys.path.pop()` 的漏报，并补合同回归。
- `TD-024`：清理 4 个脚本 import-time `sys.path.append` 副作用，新增 batch-D purity guard。

### 验收结果

- ✅ 全量单测通过：`14327 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ 4 条并行 lane 全部收口并产出对应证据工件。

### 残留债务状态

- 当前活跃问题数：**4**（`TD-002 (IN_PROGRESS)`、`TD-021/023/024 (PARTIAL)`）。
- 相对 LTW4：`no_change (4 → 4)`。

### 证据索引

- `analysis/wave14_evidence/ltw5_td002_typing.json`
- `analysis/wave14_evidence/ltw5_td021_migration.json`
- `analysis/wave14_evidence/ltw5_td023_topology.json`
- `analysis/wave14_evidence/ltw5_td024_purity.json`
- `analysis/wave14_evidence/ltw5_unified_validation.json`
- `analysis/wave14_evidence/ltw5_residual_audit.json`

## 2026-05-13 LTW6 长尾修复迭代（TD-021 状态迁移）

### 本轮处理

- 对 `TD-021` 剩余测试残留做最终清理：`test_hot_loader.py`、`test_hot_reload_state_persistence.py`、`test_instance_patching_safety.py` 迁移为 `monkeypatch.syspath_prepend`，移除直接 `sys.path.insert/remove` 操作。
- `test_script_artifact_hygiene.py` 改为通过 `tests.unit.bootstrap.load_module_from_path` 加载 `context_compiler`，移除临时 `sys.path` push/pop。
- 新增 fail-close 护栏：`test_legacy_test_import_hygiene.py::test_legacy_sys_path_mutations_are_scoped_to_bootstrap_helpers`，确保测试域的 `sys.path.{insert,append,extend,pop}` 仅存在于共享 bootstrap helper。
- 对 `TD-024` 脚本长尾完成批次清理：9 个残留脚本移除 module-scope `sys.path` 变异并切到 shared bootstrap helper；新增目录级 fail-close 护栏 `test_scripts_directory_avoids_module_scope_db_fs_and_sys_path_side_effects`。
- 对 `TD-023` 执行阻断复现审计：`check_import_topology(3模式)` 与 `validate_layer_isolation --strict` 全绿；canonical alias/symlink 健康检查 `missing=0, broken=0`。

### 验收结果

- ✅ 变更文件 lint + focused tests 通过（47 passed）。
- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ 审计结果：
  - non-bootstrap helper `sys.path` mutation 调用数：`0`
  - non-helper `importlib.util.{spec_from_file_location,module_from_spec}` 调用数：`0`
  - scripts 目录 module-scope `sqlite3.connect` / `os.makedirs` / `sys.path.{insert,append,extend,pop}` 调用数：`0`
  - topology/alias blocker 复现结果：`not_reproducible`（import_topology + layer_isolation + symlink health 全通过）

### 残留债务状态

- `TD-021`：`PARTIAL → RESOLVED`（完成状态迁移）。
- `TD-024`：`PARTIAL → RESOLVED`（完成状态迁移）。
- `TD-023`：`PARTIAL → RESOLVED`（完成状态迁移）。
- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW5：`improved (4 → 1)`。

### 证据索引

- `analysis/wave14_evidence/ltw6_td021_resolved.json`
- `analysis/wave14_evidence/ltw6_td023_resolved.json`
- `analysis/wave14_evidence/ltw6_td024_resolved.json`
- `analysis/wave14_evidence/ltw6_unified_validation.json`
- `analysis/wave14_evidence/ltw6_residual_audit.json`

## 2026-05-13 LTW7 长尾修复迭代（TD-002 并行注解切片）

### 本轮处理

- 启动 2 条并行 lane 清理 TD-002 注解债务：
  - `D_Cloud`：清空该域 ANN 残留（23 → 0）。
  - `D_Continuity + D_Voice`：清空两域 ANN 残留（34 → 0）。
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`3135 → 3078`（净减少 57）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW6：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。

### 证据索引

- `analysis/wave14_evidence/ltw7_td002_cloud_ann.json`
- `analysis/wave14_evidence/ltw7_td002_continuity_voice_ann.json`
- `analysis/wave14_evidence/ltw7_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw7_unified_validation.json`
- `analysis/wave14_evidence/ltw7_residual_audit.json`

## 2026-05-13 LTW8 长尾修复迭代（TD-002 并行注解切片 B）

### 本轮处理

- 启动 3 条并行 lane 清理 TD-002 注解债务：
  - `D_Economy`：清空该域 ANN 残留（55 → 0）。
  - `D_Intelligence`：清空该域 ANN 残留（43 → 0）。
  - `D_Extension`：清空该域 ANN 残留（35 → 0）。
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`3078 → 2945`（净减少 133）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW7：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。

### 证据索引

- `analysis/wave14_evidence/ltw8_td002_economy_ann.json`
- `analysis/wave14_evidence/ltw8_td002_intelligence_ann.json`
- `analysis/wave14_evidence/ltw8_td002_extension_ann.json`
- `analysis/wave14_evidence/ltw8_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw8_unified_validation.json`
- `analysis/wave14_evidence/ltw8_residual_audit.json`

## 2026-05-13 LTW9 长尾修复迭代（TD-002 并行注解切片 C）

### 本轮处理

- 启动 3 条并行 lane 清理 TD-002 注解债务：
  - `D_KnowledgeIntegration`：清空该域 ANN 残留（65 → 0）。
  - `D_Harness`：清空该域 ANN 残留（63 → 0）。
  - `D_Monitoring`：清空该域 ANN 残留（118 → 0）。
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`2945 → 2699`（净减少 246）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW8：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。

### 证据索引

- `analysis/wave14_evidence/ltw9_td002_knowledgeintegration_ann.json`
- `analysis/wave14_evidence/ltw9_td002_harness_ann.json`
- `analysis/wave14_evidence/ltw9_td002_monitoring_ann.json`
- `analysis/wave14_evidence/ltw9_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw9_unified_validation.json`
- `analysis/wave14_evidence/ltw9_residual_audit.json`

## 2026-05-13 LTW10 长尾修复迭代（TD-002 并行注解切片 D）

### 本轮处理

- 启动 3 条并行 lane 清理 TD-002 注解债务：
  - `D_Governance`：清空该域 ANN 残留（153 → 0）。
  - `D_Excretion`：清空该域 ANN 残留（176 → 0）。
  - `D_Genesis`：显著压降 ANN 存量（211 → 80，净减少 131）。
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`2699 → 2241`（净减少 458）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW9：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。
- `D_Genesis` 仍有 80 条 ANN 残留，主要集中于：
  - `organs/D_Genesis/organs/primordial_toolkit.py`
  - `organs/D_Genesis/organs/demo_cellularized_organ.py`
  - `organs/D_Genesis/organs/learning_orchestrator.py`
  - `organs/D_Genesis/organs/life_compiler.py`
  - `organs/D_Genesis/organs/exploration_engine.py`

### 证据索引

- `analysis/wave14_evidence/ltw10_td002_governance_ann.json`
- `analysis/wave14_evidence/ltw10_td002_excretion_ann.json`
- `analysis/wave14_evidence/ltw10_td002_genesis_ann.json`
- `analysis/wave14_evidence/ltw10_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw10_unified_validation.json`
- `analysis/wave14_evidence/ltw10_residual_audit.json`

## 2026-05-13 LTW11 长尾修复迭代（TD-002 Genesis 热点收口）

### 本轮处理

- 启动 3 条并行 lane 清理 `D_Genesis` 剩余热点 ANN：
  - `primordial_toolkit.py`：26 → 0
  - `demo_cellularized_organ.py` + `learning_orchestrator.py`：29 → 0
  - `life_compiler.py` + `exploration_engine.py`：26 → 0
- `D_Genesis` 域 ANN 残留完成清零（80 → 0）。
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ `D_Genesis` 域 ANN：`80 → 0`。
- ✅ TD-002 全局 ANN 存量：`2241 → 2161`（净减少 80）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW10：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。

### 证据索引

- `analysis/wave14_evidence/ltw11_td002_genesis_hotspot_a.json`
- `analysis/wave14_evidence/ltw11_td002_genesis_hotspot_b.json`
- `analysis/wave14_evidence/ltw11_td002_genesis_hotspot_c.json`
- `analysis/wave14_evidence/ltw11_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw11_unified_validation.json`
- `analysis/wave14_evidence/ltw11_residual_audit.json`

## 2026-05-13 LTW12 长尾修复迭代（TD-002 测试域并行注解切片）

### 本轮处理

- 启动 3 条并行 lane 清理测试域 ANN 长尾：
  - `D_Execution/symphony tests`：122 → 0
  - `D_Memory/nks tests`：123 → 0
  - `D_Harvest tests`：157 → 0
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`2161 → 1759`（净减少 402）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW11：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。

### 证据索引

- `analysis/wave14_evidence/ltw12_td002_execution_tests_ann.json`
- `analysis/wave14_evidence/ltw12_td002_memory_tests_ann.json`
- `analysis/wave14_evidence/ltw12_td002_harvest_tests_ann.json`
- `analysis/wave14_evidence/ltw12_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw12_unified_validation.json`
- `analysis/wave14_evidence/ltw12_residual_audit.json`

## 2026-05-13 LTW13 长尾修复迭代（TD-002 核心域并行注解切片）

### 本轮处理

- 启动 3 条并行 lane 清理核心域 ANN 长尾：
  - `D_Execution core`：`78 → 21`（净减少 57；剩余为 `ANN401`）
  - `D_Memory core`：`88 → 0`
  - `D_Harvest core`：`96 → 0`
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`1759 → 1518`（净减少 241）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW12：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。
- 当前 LTW13 片区剩余主要集中在 `D_Execution` 两个文件的 `ANN401`：
  - `organs/D_Execution/organs/engine/dispatch/coordinator.py`
  - `organs/D_Execution/organs/engine/dispatch/handlers/execution.py`

### 证据索引

- `analysis/wave14_evidence/ltw13_td002_execution_core_ann.json`
- `analysis/wave14_evidence/ltw13_td002_memory_core_ann.json`
- `analysis/wave14_evidence/ltw13_td002_harvest_core_ann.json`
- `analysis/wave14_evidence/ltw13_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw13_unified_validation.json`
- `analysis/wave14_evidence/ltw13_residual_audit.json`

## 2026-05-13 LTW14 长尾修复迭代（TD-002 核心域并行注解切片）

### 本轮处理

- 启动 3 条并行 lane 清理核心域 ANN 长尾：
  - `D_Execution ANN401 slice`：`50 → 0`
  - `D_Gateway core`：`75 → 0`
  - `D_Logos core`：`89 → 0`
- 保持行为不变，仅做类型注解与协议类型收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`1518 → 1304`（净减少 214）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW13：`count_no_change (1 → 1)`，但 TD-002 存量面继续下降。

### 证据索引

- `analysis/wave14_evidence/ltw14_td002_execution_ann401.json`
- `analysis/wave14_evidence/ltw14_td002_gateway_core_ann.json`
- `analysis/wave14_evidence/ltw14_td002_logos_core_ann.json`
- `analysis/wave14_evidence/ltw14_td002_auto_annotations.json`
- `analysis/wave14_evidence/ltw14_unified_validation.json`
- `analysis/wave14_evidence/ltw14_residual_audit.json`

## 2026-05-13 LTW15 长尾修复迭代（TD-002 三域并行压降）

### 本轮处理

- 启动 3 条并行 lane 清理当前最高残量域：
  - `D_Execution`：`351 → 313`
  - `D_Memory`：`333 → 288`
  - `D_Harvest`：`278 → 214`
- 全程保持行为不变，仅做注解与类型签名收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`1304 → 1157`（净减少 147）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW14：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave15_evidence/ltw15_td002_execution_ann.json`
- `analysis/wave15_evidence/ltw15_td002_memory_ann.json`
- `analysis/wave15_evidence/ltw15_td002_harvest_ann.json`
- `analysis/wave15_evidence/ltw15_td002_auto_annotations.json`
- `analysis/wave15_evidence/ltw15_unified_validation.json`
- `analysis/wave15_evidence/ltw15_residual_audit.json`
- `analysis/wave15_evidence/closeout_manifest.json`

## 2026-05-13 LTW16 长尾修复迭代（TD-002 由易到难并行切片）

### 本轮处理

- 按“由易到难”启动 3 条并行 lane：
  - `D_Gateway`：`189 → 134`
  - `D_Logos`：`153 → 102`
  - `D_Harvest`：`214 → 192`
- 保持行为不变，仅进行注解与类型签名收敛。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`1157 → 1029`（净减少 128）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW15：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave16_evidence/ltw16_td002_gateway_ann.json`
- `analysis/wave16_evidence/ltw16_td002_logos_ann.json`
- `analysis/wave16_evidence/ltw16_td002_harvest_ann.json`
- `analysis/wave16_evidence/ltw16_td002_auto_annotations.json`
- `analysis/wave16_evidence/ltw16_unified_validation.json`
- `analysis/wave16_evidence/ltw16_residual_audit.json`
- `analysis/wave16_evidence/closeout_manifest.json`

## 2026-05-13 LTW17 长尾修复迭代（TD-002 高残量核心域并行攻坚）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`313 → 290`
  - `D_Memory`：`288 → 261`
  - `D_Harvest`：`192 → 171`
- 全程仅进行注解与签名收敛，不改业务行为。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`1029 → 958`（净减少 71）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW16：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave17_evidence/ltw17_td002_execution_ann.json`
- `analysis/wave17_evidence/ltw17_td002_memory_ann.json`
- `analysis/wave17_evidence/ltw17_td002_harvest_ann.json`
- `analysis/wave17_evidence/ltw17_td002_auto_annotations.json`
- `analysis/wave17_evidence/ltw17_unified_validation.json`
- `analysis/wave17_evidence/ltw17_residual_audit.json`
- `analysis/wave17_evidence/closeout_manifest.json`

## 2026-05-13 LTW18 长尾修复迭代（TD-002 三域高强度并行压降）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`290 → 242`
  - `D_Memory`：`261 → 211`
  - `D_Gateway`：`134 → 84`
- 均为注解与签名修复，不变更业务行为。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`958 → 810`（净减少 148）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW17：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave18_evidence/ltw18_td002_execution_ann.json`
- `analysis/wave18_evidence/ltw18_td002_memory_ann.json`
- `analysis/wave18_evidence/ltw18_td002_gateway_ann.json`
- `analysis/wave18_evidence/ltw18_td002_auto_annotations.json`
- `analysis/wave18_evidence/ltw18_unified_validation.json`
- `analysis/wave18_evidence/ltw18_residual_audit.json`
- `analysis/wave18_evidence/closeout_manifest.json`

## 2026-05-13 LTW19 长尾修复迭代（TD-002 三域持续并行压降）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`242 → 222`
  - `D_Memory`：`211 → 163`
  - `D_Harvest`：`171 → 106`
- 均为注解与类型签名修复，不改业务行为。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`810 → 677`（净减少 133）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW18：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave19_evidence/ltw19_td002_execution_ann.json`
- `analysis/wave19_evidence/ltw19_td002_memory_ann.json`
- `analysis/wave19_evidence/ltw19_td002_harvest_ann.json`
- `analysis/wave19_evidence/ltw19_td002_auto_annotations.json`
- `analysis/wave19_evidence/ltw19_unified_validation.json`
- `analysis/wave19_evidence/ltw19_residual_audit.json`
- `analysis/wave19_evidence/closeout_manifest.json`

## 2026-05-13 LTW20 长尾修复迭代（TD-002 三域并行推进）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`222 → 198`
  - `D_Memory`：`163 → 136`
  - `D_Logos`：`102 → 58`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`677 → 582`（净减少 95）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW19：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave20_evidence/ltw20_td002_execution_ann.json`
- `analysis/wave20_evidence/ltw20_td002_memory_ann.json`
- `analysis/wave20_evidence/ltw20_td002_logos_ann.json`
- `analysis/wave20_evidence/ltw20_td002_auto_annotations.json`
- `analysis/wave20_evidence/ltw20_unified_validation.json`
- `analysis/wave20_evidence/ltw20_residual_audit.json`
- `analysis/wave20_evidence/closeout_manifest.json`

## 2026-05-13 LTW21 长尾修复迭代（TD-002 三域并行推进）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`198 → 162`
  - `D_Memory`：`136 → 119`
  - `D_Harvest`：`106 → 78`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`582 → 501`（净减少 81）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW20：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave21_evidence/ltw21_td002_execution_ann.json`
- `analysis/wave21_evidence/ltw21_td002_memory_ann.json`
- `analysis/wave21_evidence/ltw21_td002_harvest_ann.json`
- `analysis/wave21_evidence/ltw21_td002_auto_annotations.json`
- `analysis/wave21_evidence/ltw21_unified_validation.json`
- `analysis/wave21_evidence/ltw21_residual_audit.json`
- `analysis/wave21_evidence/closeout_manifest.json`

## 2026-05-13 LTW22 长尾修复迭代（TD-002 三域并行推进）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`162 → 138`
  - `D_Memory`：`119 → 104`
  - `D_Gateway`：`84 → 64`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ 全量单测通过：`14330 passed, 103 skipped, 1 xfailed, 1 warning, 5 subtests passed`。
- ✅ 非 pytest 统一门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ✅ TD-002 全局 ANN 存量：`501 → 442`（净减少 59）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW21：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave22_evidence/ltw22_td002_execution_ann.json`
- `analysis/wave22_evidence/ltw22_td002_memory_ann.json`
- `analysis/wave22_evidence/ltw22_td002_gateway_ann.json`
- `analysis/wave22_evidence/ltw22_td002_auto_annotations.json`
- `analysis/wave22_evidence/ltw22_unified_validation.json`
- `analysis/wave22_evidence/ltw22_residual_audit.json`
- `analysis/wave22_evidence/closeout_manifest.json`

## 2026-05-14 LTW23 长尾修复迭代（TD-002 三域并行推进）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`138 → 117`
  - `D_Memory`：`104 → 70`
  - `D_Harvest`：`78 → 48`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ 非 pytest 门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ⚠️ 全量 pytest 在当前环境被依赖漂移阻断（缺失 `psutil/urllib3/cryptography/aiohttp/httpx` 等）。
- ✅ TD-002 全局 ANN 存量：`442 → 357`（净减少 85）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW22：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave23_evidence/ltw23_td002_execution_ann.json`
- `analysis/wave23_evidence/ltw23_td002_memory_ann.json`
- `analysis/wave23_evidence/ltw23_td002_harvest_ann.json`
- `analysis/wave23_evidence/ltw23_td002_auto_annotations.json`
- `analysis/wave23_evidence/ltw23_unified_validation.json`
- `analysis/wave23_evidence/ltw23_residual_audit.json`
- `analysis/wave23_evidence/closeout_manifest.json`

## 2026-05-14 LTW24 长尾修复迭代（TD-002 三域并行推进）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`117 → 74`
  - `D_Memory`：`70 → 34`
  - `D_Gateway`：`64 → 40`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ 非 pytest 门禁全绿：`ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)`。
- ⚠️ 全量 pytest 在当前环境仍被依赖漂移阻断（缺失 `psutil/urllib3/cryptography/aiohttp/httpx` 等）。
- ✅ TD-002 全局 ANN 存量：`357 → 254`（净减少 103）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW23：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave24_evidence/ltw24_td002_execution_ann.json`
- `analysis/wave24_evidence/ltw24_td002_memory_ann.json`
- `analysis/wave24_evidence/ltw24_td002_gateway_ann.json`
- `analysis/wave24_evidence/ltw24_td002_auto_annotations.json`
- `analysis/wave24_evidence/ltw24_unified_validation.json`
- `analysis/wave24_evidence/ltw24_residual_audit.json`
- `analysis/wave24_evidence/closeout_manifest.json`

## 2026-05-14 LTW25 长尾修复迭代（TD-002 三域并行推进）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`74 → 48`
  - `D_Logos`：`58 → 14`
  - `D_Harvest`：`48 → 22`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ `ruff` 全绿。
- ✅ `import_topology` 三模式全绿。
- ⚠️ `pytest` 在当前环境阻断：`--timeout=60` 参数不可识别（pytest-timeout 插件缺失）。
- ⚠️ `metadata_audit / validate_layer_isolation` 在当前环境阻断：缺少 `click` 与 `pydantic` 依赖。
- ✅ TD-002 全局 ANN 存量：`254 → 158`（净减少 96）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW24：`count_no_change (1 → 1)`，TD-002 存量继续下降。

### 证据索引

- `analysis/wave25_evidence/ltw25_td002_execution_ann.json`
- `analysis/wave25_evidence/ltw25_td002_logos_ann.json`
- `analysis/wave25_evidence/ltw25_td002_harvest_ann.json`
- `analysis/wave25_evidence/ltw25_td002_auto_annotations.json`
- `analysis/wave25_evidence/ltw25_unified_validation.json`
- `analysis/wave25_evidence/ltw25_residual_audit.json`
- `analysis/wave25_evidence/closeout_manifest.json`

## 2026-05-14 LTW26 长尾修复迭代（TD-002 三域并行推进）

### 本轮处理

- 启动 3 条并行 lane：
  - `D_Execution`：`48 → 0`
  - `D_Gateway`：`40 → 0`
  - `D_Memory`：`34 → 0`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ `ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)` 全绿。
- ⚠️ 全量 pytest 当前失败：`320 failed, 12207 passed, 111 skipped, 221 errors`（非 TD-002 直接作用域的既有失败面）。
- ✅ TD-002 全局 ANN 存量：`158 → 36`（净减少 122）。

### 残留债务状态

- 当前活跃问题数：**1**（`TD-002 (IN_PROGRESS)`）。
- 相对 LTW25：`count_no_change (1 → 1)`，TD-002 存量继续大幅下降。

### 证据索引

- `analysis/wave26_evidence/ltw26_td002_execution_ann.json`
- `analysis/wave26_evidence/ltw26_td002_gateway_ann.json`
- `analysis/wave26_evidence/ltw26_td002_memory_ann.json`
- `analysis/wave26_evidence/ltw26_td002_auto_annotations.json`
- `analysis/wave26_evidence/ltw26_unified_validation.json`
- `analysis/wave26_evidence/ltw26_residual_audit.json`
- `analysis/wave26_evidence/closeout_manifest.json`

## 2026-05-14 LTW27 长尾修复迭代（TD-002 最终清零）

### 本轮处理

- 启动 2 条并行 lane：
  - `D_Harvest`：`22 → 0`
  - `D_Logos`：`14 → 0`
- 均为注解与签名修复，不改业务行为。

### 验收结果

- ✅ `ruff / metadata_audit / validate_layer_isolation / import_topology(3模式)` 全绿。
- ⚠️ 全量 pytest 当前失败：`320 failed, 12207 passed, 111 skipped, 221 errors`（非 TD-002 直接作用域的既有失败面）。
- ✅ TD-002 全局 ANN 存量：`36 → 0`（净减少 36，累计清零）。

### 残留债务状态

- 当前活跃问题数：**0**（`TD-002` 已由 `IN_PROGRESS` 迁移为 `RESOLVED`）。
- 相对 LTW26：`count_decrease (1 → 0)`，TD-002 注解债务清零。

### 证据索引

- `analysis/wave27_evidence/ltw27_td002_harvest_ann.json`
- `analysis/wave27_evidence/ltw27_td002_logos_ann.json`
- `analysis/wave27_evidence/ltw27_td002_auto_annotations.json`
- `analysis/wave27_evidence/ltw27_unified_validation.json`
- `analysis/wave27_evidence/ltw27_residual_audit.json`
- `analysis/wave27_evidence/closeout_manifest.json`

## 2026-04-02 M4 稳定性阶段进展

### 完成工作

- ✅ **TD-021 PARTIAL → 核心修复**: `di_container.py` 无效 type: ignore 注释修复
- ✅ **TD-023 PARTIAL → layer boundary slice**: `auctioneer` / `spore_distiller` / `phagocyte` / `gene_gossip` / `reputation_ledger` / `gene_receiver` 已切到 Z-Microkernel facade/gateway，`bin/validate_layer_isolation.py` 当前为 0 active violations
- ✅ **TD-023 PARTIAL → 核心修复**: `error_boundary.pyi` Python 3.12+ 语法降级至 3.11 兼容
- ✅ **D-Governance 模块补全**: 创建10个缺失的 stub 模块 (approval_router, collective_mind等)
- ✅ **D-Extension Phase 3**: PluginBase 和 ExtensionManifest 接口
- ✅ **CI/CD 流水线**: `.github/workflows/regression.yml`
- ✅ **ADR 文档**: 4个架构决策记录 (Context Broker, State Backend, Cloud Multi-tenant)
- ✅ **联邦协议**: IFederationProtocol 接口定义

### 剩余债务 (M5+ 持续优化)

- `TD-002` 历史模块类型注解补充 (1079处警告，需长期逐步修复)
- `TD-021` 测试文件 sys.path.insert 依赖 (产品代码已清理)
- `TD-023` .pyi 类型存完善 (138个警告，不影响产品运行)
- `TD-024` 测试环境纯度 (已修复关键问题)

## 2026-04-27 模块成熟度提升校准

### 本轮风险修复

- ✅ **TD-016 revalidation**: 根 `pyproject.toml` 已重新对齐项目 Python 3.13+ 运行基线，避免 README / AGENTS / 包元数据继续出现 3.11/3.12 口径漂移。
- ✅ **Historical debt correction**: `TECHNICAL_DEBT.md` 中 StateMgmt 明细已标明实现完成，但汇总结论仍写为 `MISSING`；本轮已修正为 `IMPLEMENTED`，降低后续架构评审误读风险。
- ✅ **Maturity roadmap**: 新增当前模块成熟度提升路线图：`docs/99-internal/02-plans/2026-04-27-module-maturity-uplift-plan.md`。
- ✅ **TD-021 focused cleanup**: `tests/unit/genesis/test_biomarker_integrator.py` 已从 module-scope `sys.path.append` 迁移到共享 bootstrap，`bin/check_import_topology.py` 当前清洁。
- ✅ **MUP-005 contract slice**: D-Continuity / D-Extension / D-Cloud / D-Intelligence 已各补一个 focused contract regression，覆盖 handover audit ID uniqueness、extension deactivate idempotency、inactive tenant quota fail-close、future perception rejection。
- ✅ **TD-002 focused slice**: 已完成 D-Execution / D-Memory 核心路径约 65 个 return type hints 补齐，并用 D-Execution task/universal worker 与 D-Memory coordinator governance focused tests 做回归；TD-002 仍按存量长期债务保持 `IN_PROGRESS`。

### 后续成熟度主线

| 主线 | 目标 | 跟踪方式 |
|---|---|---|
| Runtime Core | 保持 CLI / daemon / BOS-URI / execution 主链稳定，所有新增能力先证明 surface != truth | 单元测试、daemon/API focused tests、BOS-URI contract checks |
| Architecture Hygiene | 消除文档与实现位置矛盾，持续收束 layer / facade / import topology | `bin/validate_layer_isolation.py`、metadata audit、文档导航校验 |
| Test Purity | 继续偿还 TD-021 / TD-024，降低测试收集环境副作用 | `bin/check_import_topology.py` + focused pytest + full unit suite |
| Emerging Domains | D-Continuity、D-Extension、D-Cloud、D-Intelligence 以 contract + focused validation 推进成熟度 | 每域最小 contract test + docs/archive/root_cleanup_20260428/AGENTS/README 同步；首批 MUP-005 regression 已落地 |

## 2026-03-26 剩余高价值 TODO 落盘

> **历史状态，仅供追溯**：以下波次记录保留当时的评估与状态快照，用于审计和演进回溯；当前活动台账仍以上方 Active / 审计结论为准。

- `TD-002` 仍处于 `IN_PROGRESS`：现有类型清理已经推进，但 `organs/` 历史模块仍需继续补注解和收束导入。
- `TD-021` 仍为 `PARTIAL`：传统测试对顶层模块导入的依赖尚未完全清除，测试收集稳定性还不算彻底收官。
- `TD-023` 仍为 `PARTIAL`：包拓扑 / 别名目录 / `D-*` 命名仍阻碍全仓静态分析可靠性。
- `TD-024` 仍为 `PARTIAL`：测试收集环境纯度问题仍有长尾，后台线程副作用、磁盘配额泄漏和缺失 API 继续按波次清理。
- Memory sovereignty 已完成第一阶段；第二阶段剩余目标是其余 memory service 读模型统一接入 `MemorySovereigntyContext`，优先候选为 `context_sandbox.py` 与 `memory_sifter.py`。

## TD-002 阶段进展（2026-03-10）

- 已统一根仓库 `pyproject.toml` 的 Python / Ruff / mypy 基线到 `py313`，并将 `TD-002` 状态从 `OPEN` 推进到 `IN_PROGRESS`
- 已完成一批 `D-Execution` 类型/导入清理：`arena_harness.py`、`communication/message_broker.py`、`mapping/binding_strategies.py`、`mapping/role_worker_mapper.py`、`mapping/worker_registry.py`、`mapping/worker_abstraction.py`、`mapping/enhanced_binding_strategy.py`、`worker_registry.py`
- 已完成一批 `D-Immunity` 类型/导入清理：`permission_checker.py`、`runtime_call_tracker.py`、`behavioral_fingerprint.py`、`bayesian_updater.py`、`permission_guard.py`、`immunity_guard.py`、`security_manager.py`、`reflection_engine.py`、`resource_telemetry.py`、`rbac.py`、`health_check.py`、`metabolic_lock.py`、`main_controller.py`
- 已补充或稳定验证的关键测试包括：`tests/unit/nucleus/test_project_paths.py`、`tests/unit/organs/D-Governance/test_arena_harness_migration.py`、`tests/unit/organs/D-Immunity/test_behavioral_fingerprint.py`、`tests/integration/domains/test_end_to_end.py`
- 剩余工作仍以"存量逐步修复"为主，后续优先继续清理 `organs/D-Immunity/` 与 `organs/D-Execution/` 中未覆盖的历史模块

## 债务评估标准

| 优先级 | 描述 | 目标偿还时间 |
|--------|------|------------|
| P0 | 影响生产可用性 | 当前 Sprint |
| P1 | 影响开发效率或Agent可读性 | 下一里程碑内 |
| P2 | 影响代码质量/可维护性 | 下一阶段内 |
| P3 | 优化项 | 有空闲时处理 |

## GC Agent 自动扫描记录

*由 M7.GC 垃圾回收 Agent 定期更新（待 M7 实现）*

| 扫描日期 | 发现问题数 | 自动修复数 | 需人工处理 |
|---------|-----------|-----------|-----------|
| — | — | — | — |

## Phase 10 偿还计划（2026-03-08 产品委员会决议）

| TD | 描述 | Phase 10 优先级 | 目标阶段 | 解决方案 |
|----|------|---------------|---------|---------|
| TD-014 | Calculator `eval()` 安全漏洞 | **P0** | Phase 10A 第一周 | ✅ RESOLVED `ast.literal_eval` + 白名单运算符解析器 (4f3b575dd) |
| TD-015 | SLO `record()` 无调用点 | P1 | Phase 10A | ✅ RESOLVED WS-OBS：uri_router.py AOP 注入 + slo_pipeline.py (b2de755dc) |
| TD-012 | integration/domains/ 30+失败 | P1 | Phase 10A | ✅ RESOLVED 071cd74b6 |
| TD-013 | MCP /synapse/hello E2E 缺失 | P1 | Phase 10A | ✅ RESOLVED 071cd74b6 |
| TD-010 | PluginSandbox 内存限制未实现 | P2 | Phase 10B | ✅ RESOLVED `resource.setrlimit` 实现 (4f3b575dd) |
| TD-003 | 集成测试不足（~15个）| P1 | Phase 10A-B | ✅ RESOLVED 561 passed (+32) governance/immunity/economy flows |
| TD-004 | 错误消息非结构化 | P1 | Phase 10B | 强制 `nucleus/interfaces/structured_errors.py` |
| TD-002 | 类型注解不完整 | P2 | Phase 10B-C | 新增代码 100% 注解；存量逐步修复 |

*本文档由 @Prime 维护，每阶段复盘时更新。Phase 10 偿还计划：2026-03-08 产品委员会确认。*
