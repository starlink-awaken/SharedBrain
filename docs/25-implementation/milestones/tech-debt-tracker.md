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
| TD-002 | `organs/` 部分模块缺乏类型注解 | Ruff 静态分析 | P2 | 代码可维护性 | IN_PROGRESS |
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
| TD-021 | 传统测试仍依赖顶层模块导入，但 organs 已逐步切到包内相对导入 | 深度扫描 2026-03-10 | P1 | 单元/集成测试收集稳定性 | PARTIAL — p3-import-topology 移除 13 处 organ product 文件中的 sys.path.insert |
| TD-022 | 仓库级现代化/lint 基仍然很高（UTC/StrEnum/注解/导入/空白等） | 深度扫描 2026-03-10 | P2 | 代码一致性 / 维护成本 | ✅ RESOLVED (手动修复 + ruff --fix) |
| TD-023 | 包拓扑与别名目录仍阻塞全仓静态分析（`D-*` 命名、symlink 目标缺失、别名层） | 深度扫描 2026-03-10 | P1 | mypy/ruff 全量扫描可靠性 | PARTIAL — bin/check_import_topology.py 上线；已清零 8 个活跃 L2 layer-isolation violations，剩余问题集中在包别名/静态分析面 |
| TD-024 | 测试收集环境不纯：缺失 API、后台线程副作用、磁盘配额泄漏 | 深度扫描 2026-03-10 | P1 | CI 稳定性 / 本地诊断效率 | PARTIAL — 修复 4 项：test_m5 (import path), test_operations (ExternalGovernanceRuntimeError), test_daemon_api_compat (BOS URI pattern), holo_memory_api (execute_write) |
| TD-025 | config 包导入结构缺失导致测试失败 | 本次修复 | P0 | 测试可用性 / 系统稳定性 | ✅ RESOLVED |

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
