---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# Organ Domains Review — D-* 器官域深度审查报告

**审查日期**: 2026-03-26
**审查范围**: D-Execution, D-Memory, D-Economy, D-Gateway, D-Immunity, D-Logos, D-Excretion, D-Genesis, D-Monitoring, D-Governance, D-Harvest, D-KnowledgeIntegration
**审查人**: organ-reviewer (code-reviewer agent)

---

## 📋 执行摘要

| 维度 | 统计 |
|------|------|
| 审查器官数 | 12 个 (含 2 个符号链接别名) |
| 发现 CRITICAL 问题 | 1 |
| 发现 MAJOR 问题 | 4 |
| 发现 MINOR 问题 | 4 |
| 关键文件验证通过 | 5/5 |

**总体评估**: 🟡 需要修复 — 1 个安全关键问题必须解决

---

## 一、AGENTS.md 覆盖率

| 器官 | AGENTS.md | 状态 |
|------|-----------|------|
| D-Execution | ✅ | ACTIVE, Updated 2026-03-26 |
| D-Memory | ✅ | ACTIVE, Updated 2026-03-14 |
| D-Economy | ✅ | ACTIVE, Updated 2026-03-07 |
| D-Gateway | ✅ | ACTIVE, Updated 2026-03-14 |
| D-Immunity | ✅ | ACTIVE, Updated 2026-03-10 |
| D-Logos | ✅ | ACTIVE, Updated 2026-03-07 |
| D-Excretion | ✅ | ACTIVE, Updated 2026-03-07 |
| D-Genesis | ✅ | ACTIVE, Updated 2026-03-26 |
| D-Monitoring | ✅ | ACTIVE, Updated 2026-03-09 |
| D-Governance | ✅ | ACTIVE, Updated 2026-03-08 |
| D-Harvest | ✅ | ACTIVE, Updated 2026-03-21 |
| D-KnowledgeIntegration | ✅ | ACTIVE, Updated 2026-03-25 |

**覆盖率**: 12/12 (100%) ✅ 所有器官均有 AGENTS.md

---

## 二、关键文件验证

| 文件 | 路径 | 验证结果 | 备注 |
|------|------|----------|------|
| evolution_loop.py | D-Genesis/organs/ | ✅ 通过 | TRK-033 AST patch `_apply_proposal()` 存在 |
| privacy_vault.py | D-Immunity/organs/ | ✅ 通过 | Fernet (AES-GCM) 加密已实装 |
| extension_sandbox.py | D-Immunity/organs/ | ⚠️ 部分通过 | `force_terminate()` 仅为 stub |
| ethical_governance.py | D-Governance/organs/ | ✅ 通过 | `FairnessMetric` 枚举及真实计算逻辑 |
| unified_metrics_facade.py | D-Monitoring/organs/ | ✅ 通过 | `UnifiedMetricsFacade` 存在并集成 D-Harvest |
| event_bus.py | nucleus/Z-Microkernel/ | ✅ 通过 | `DOC_BEFORE_UPDATE`/`DOC_AFTER_UPDATE` 事件存在 |

---

## 三、跨域依赖验证

### ✅ D-Harvest → D-Memory (FactGraphImporter)
- `D-Harvest/organs/factgraph_importer.py` 存在并包含 `FactGraphImporter` 类
- D-Harvest 的 factgraph_subscriber.py 向 FactGraph 写入三元组 (bos_qualityScore, bos_harvestedAt, bos_visibility)
- D-Harvest/integration/ 子目录包含完整的下游触发集成

### ⚠️ D-Execution ↔ D-Economy (reputation ledger)
- `D-Economy/organs/reputation_ledger.py` ✅ 存在
- `D-Execution/organs/execution_coordinator.py` 引用了 reputation_ledger
- ⚠️ 但 grep 未在 D-Execution 中找到实际的 `import.*reputation` 语句，集成可能不完整
- D-Economy 中存在 `reputation_ledger.pyi` 存根文件，暗示接口已定义但实现可能尚未完成

### ✅ D-Genesis ↔ D-Memory (MemRL, EgoEngine)
- `D-Genesis/organs/memrl/memrl_engine.py` ✅ 存在
- `D-Genesis/organs/ego_engine.py` ✅ 存在

### ⚠️ D-Immunity → D-Monitoring (FaultTolerancePolicy)
- `FaultTolerancePolicy` 在 D-Immunity 的 policies/ 目录中**不存在**
- AGENTS.md 声明引用了 FaultTolerancePolicy，但实际文件中无此文件
- D-Monitoring/unified_metrics_facade.py 存在且功能完整

### ✅ D-Execution → D-Gateway (MCP/HTTP)
- D-Gateway 端口 7420 配置正确
- `nks_mcp_bridge.py` 存在但为 stub（graceful degradation）

---

## 四、问题清单

### 🔴 CRITICAL (必须修复 — 阻塞生产)

**[CRITICAL-1] extension_sandbox.py:force_terminate() 仅发送 SIGTERM，无完整进程终止**
- **文件**: `organs/D-Immunity/organs/extension_sandbox.py:496`
- **问题**: 代码在 line 496 打印警告 "WARNING: Sandbox force_terminate is a stub - process termination not fully implemented"，仅发送 `os.kill(pid, signal.SIGTERM)`。对于恶意或失控的沙箱进程，仅发 SIGTERM 不够——需要 SIGKILL；也无等待确认、重置 cgroup、清理文件句柄等后续处理。
- **严重性**: CRITICAL — 安全边界可能被绕过
- **修复建议**:
  1. 实现完整终止流程: SIGTERM → 等待 5s → SIGKILL
  2. 添加 cgroup 强制清理 (如适用)
  3. 添加进程状态验证和报告
  4. 移除 WARNING log 或将方法标记为 `@required_implementation`

---

### 🟠 MAJOR (应在下一版本修复)

**[MAJOR-1] D-Harvest 和 D-KnowledgeIntegration 存在双向符号链接**
- **文件**: `organs/`
- **问题**: `D-Harvest → D_Harvest` (符号链接指向自身) 且 `D_Harvest → D-Harvest`；`D-KnowledgeIntegration → D_KnowledgeIntegration` 且 `D_KnowledgeIntegration → D-KnowledgeIntegration`。这导致同一目录有两个名称，Python import 路径不一致（`from organs.D-Harvest` vs `from organs.D_Harvest`），且 ls 行为不可预测。
- **严重性**: MAJOR — 命名不一致导致 import 错误风险
- **修复建议**: 删除其中一组符号链接，统一使用带连字符的规范名称 (D-Harvest, D-KnowledgeIntegration)。Python 包应使用连字符风格目录名或纯下划线名，禁止混用。

**[MAJOR-2] PrometheusBridge 实现为 stub，无真实 Prometheus 指标**
- **文件**: `organs/D-Monitoring/organs/prometheus_bridge.py:14`
- **问题**: 文件头部注明 "This is a stub implementation that provides the interface for Prometheus"，所有方法体为 `pass`。D-Gateway AGENTS.md 声称 `/metrics` 端点返回 Prometheus text format，但实际依赖此 stub。
- **严重性**: MAJOR — 监控指标不可用
- **修复建议**:
  1. 确认是否有其他模块实际提供 Prometheus 指标（如 bos_daemon）
  2. 如 PrometheusBridge 应为真实实现，则补全 registry、counter、gauge、histogram 逻辑
  3. 或将 prometheus_bridge.py 重命名为 prometheus_bridge_stub.py 以明确用途

**[MAJOR-3] D-Gateway 中大量 stub 实现**
- **文件**: `organs/D-Gateway/organs/` (多个文件)
- **问题**: 以下关键功能为 stub：`p2p_discovery.py` (多处于 pass)、`nks_mcp_bridge.py` (stub 注释)、`oauth2_server.py`、`cross_node_synapse.py`、`extension_market_client.py` (文件头部标注 "STUB / TODO")、`peer_discovery.py` 等。`extension_market_client.py` 有 800+ 行但包含大量设计注释。
- **严重性**: MAJOR — API 功能不完整
- **修复建议**: 将 stub 文件分类：
  - 对于有意设计的 graceful degradation（无 nucleus 时）：保留 stub 并确保 fallback 路径被测试
  - 对于未完成功能：明确标记 `TODO:` 并在 AGENTS.md 路由表中标注状态为 `PLANNED`
  - `extension_market_client.py` 需要明确是设计文档还是实现代码

**[MAJOR-4] FaultTolerancePolicy 文件缺失**
- **文件**: `organs/D-Immunity/organs/policies/`
- **问题**: D-Immunity AGENTS.md 和 D-Immunity→D-Monitoring 依赖关系声明中提到 `FaultTolerancePolicy`，但 `organs/D-Immunity/organs/policies/` 目录下无此文件。现有 policies 为: anomaly_detection_policy, audit_trail_policy, input_sanitizer_policy, integrity_check_policy, network_isolation_policy, privilege_escalation_policy, rate_limit_policy, resource_quota_policy, secret_rotation_policy, session_timeout_policy。
- **严重性**: MAJOR — 依赖关系无法满足
- **修复建议**: 创建 `fault_tolerance_policy.py` 实现故障容错策略，或更新 AGENTS.md 和依赖声明移除对不存在文件的引用。

---

### 🟡 MINOR (建议修复)

**[MINOR-1] D-Execution 中大量 stub 和 pass 实现**
- **文件**: `organs/D-Execution/organs/` (50+ 处 pass/Stub)
- **问题**: D-Execution 是最复杂的器官，包含大量 stub 占位符 (`harness_controller.py`, `output_reshaper.py`, `plugin_base.py`, `workflow_engine_v4.py`, `symphony/stage_manager.py`, `symphony/state_machine.py`, `symphony/trigger_engine.py`, `symphony/agent_matcher.py`, `mapping/role_worker_mapper.py`, `mapping/worker_abstraction.py`, `engine/worker_affinity_scheduler.py`, `engine/possession_multi_session.py` 等)。这些均标注 "Minimal stub used when the nucleus is not present."，属于 graceful degradation。
- **严重性**: MINOR — 属于有意设计的 fallback
- **修复建议**: 确认这些 stub 路径在 CI 中被测试覆盖；考虑增加注释说明 nucleus 激活后的预期行为。

**[MINOR-2] D-Monitoring 中多个 pass stub**
- **文件**: `organs/D-Monitoring/organs/` (prometheus_bridge.py, grafana_exporter.py, cognitive_trigger.py, slo_recorder.py 等)
- **问题**: 多处 `pass` 空方法实现，slo_recorder.py 有 `except ImportError: # fallback stub` 分支。
- **严重性**: MINOR — graceful degradation 模式
- **修复建议**: 同上，确保 fallback 路径有测试覆盖。

**[MINOR-3] D-Governance 中少数 stub**
- **文件**: `organs/D-Governance/organs/approval_router.py:97`
- **问题**: `approval_router.py` 中有一处 stub 注释："Minimal stub for environments where the microkernel is absent."
- **严重性**: MINOR
- **修复建议**: 同 graceful degradation 建议。

**[MINOR-4] D-Gateway cross_node_extension_discovery.py 含多个 TODO**
- **文件**: `organs/D-Gateway/organs/cross_node_extension_discovery.py:589-635`
- **问题**: `TODO: Get from config`, `TODO: Calculate reputation`, `TODO: Check requester reputation`, `TODO: Rate limiting`, `TODO: Access control`, `TODO: Start temporary HTTP server` 等 6 个未完成的 TODO。
- **严重性**: MINOR
- **修复建议**: 将 TODO 转换为 issue tracker 条目，或在代码中补充最小可行实现。

---

## 五、线程安全审查

### ✅ 已正确使用线程同步的模块
- `D-Immunity/organs/metabolic_lock.py` — 使用 `threading.Lock` + `resource.setrlimit`
- `D-Immunity/organs/runtime_call_tracker.py` — 模块级锁保护滑动窗口
- `D-Immunity/organs/resource_lock.py` — 专用资源锁
- `D-Immunity/organs/persistent_rate_limiter.py` — Redis 后端支持分布式锁
- `D-Immunity/organs/behavioral_fingerprint.py` — Welford 算法线程安全
- `D-Immunity/organs/anomaly_detection_policy.py` — `threading.Lock` 保护 deque

### ⚠️ 未检查并发安全的模块
- `D-Execution/organs/atomic_state_manager.py` — 多处 `pass` 但状态机核心可能需要锁保护
- `D-Execution/organs/execution_coordinator.py` — 多个 `pass` 占位区域无法评估线程安全性

**结论**: D-Immunity 的线程安全做得最好（有专门的 `metabolic_lock.py` 和 `resource_lock.py`），其他器官线程安全实践不一致。

---

## 六、Prometheus 指标命名一致性

### ✅ 命名规范 (带 `bos_` 前缀)
- `D-Harvest/shared/knowledge_transformer.py`: `bos_qualityScore`, `bos_harvestedAt`, `bos_visibility`, `bos_meta_*`
- `D-Harvest/organs/factgraph_importer.py`: `bos_qualityScore`, `bos_harvestedAt`, `bos_visibility`
- `D-Harvest/integration/subscribers/factgraph_subscriber.py`: 同上
- `D-Monitoring/organs/metric_forwarder.py`: 过滤 `bos_` 前缀指标

### ⚠️ 不一致项
- `D-Monitoring/organs/prometheus_bridge.py` 为 stub，命名规范尚未建立
- 无统一的 `bos_` 前缀强制检查（建议在 CI 中添加命名规范检查）

**建议**: 在 `organs/D-Monitoring/organs/prometheus_bridge.py` 补全时，强制所有指标使用 `bos_` 前缀。

---

## 七、正向观察 (Reinforcing Good Practices)

以下做得好的方面应予保持：

1. **AGENTS.md 100% 覆盖** — 所有 12 个器官均有完整 AGENTS.md，包含路由表、约束、依赖关系、验证命令
2. **D-Immunity 安全架构完整** — ZeroTrust 强制、TL0-TL5 威胁分级、SACRED 路径保护、贝叶斯更新、因果共振引擎
3. **Fernet 加密已实装** — privacy_vault.py 从 XOR 升级到 AES-GCM，符合安全最佳实践
4. **TRK-033 AST patch 存在** — evolution_loop.py 实现了 `_apply_proposal` 作为真实演化机制
5. **FairnessMetric 真实实现** — ethical_governance.py 包含 DEMOGRAPHIC_PARITY、EQUAL_OPPORTUNITY、CALIBRATION 三个量化指标
6. **DOC_BEFORE_UPDATE/DOC_AFTER_UPDATE 事件存在** — event_bus.py 定义完整
7. **D-Harvest 完整集成** — 有 factgraph_importer、downstream_trigger、realtime_integration 多层集成
8. **D-Economy 能量守恒数学模型** — `validate_internal_state()` 验证 Σbalance = initial + credits - debits

---

## 八、问题汇总

| # | 严重性 | 器官 | 文件 | 问题 |
|---|--------|------|------|------|
| 1 | 🔴 CRITICAL | D-Immunity | extension_sandbox.py:496 | force_terminate() stub，无完整进程终止 |
| 2 | 🟠 MAJOR | 全局 | organs/ | D-Harvest/D_Harvest 双向符号链接 |
| 3 | 🟠 MAJOR | D-Monitoring | prometheus_bridge.py | PrometheusBridge 全 stub |
| 4 | 🟠 MAJOR | D-Gateway | 多个文件 | 大量 stub 实现未完成 |
| 5 | 🟠 MAJOR | D-Immunity | policies/ | FaultTolerancePolicy 文件缺失 |
| 6 | 🟡 MINOR | D-Execution | 多个文件 | 50+ stub/pass 实现 |
| 7 | 🟡 MINOR | D-Monitoring | 多个文件 | graceful degradation stub |
| 8 | 🟡 MINOR | D-Governance | approval_router.py | 1 处 stub |
| 9 | 🟡 MINOR | D-Gateway | cross_node_extension_discovery.py:589-635 | 6 个 TODO 未处理 |

---

## 九、推荐行动

### 立即行动 (当前 sprint)
1. **[CRITICAL]** 完成 `extension_sandbox.py:force_terminate()` — SIGTERM→等待→SIGKILL 完整终止流程
2. **[MAJOR]** 删除 D-Harvest/D_KnowledgeIntegration 双向符号链接，统一命名

### 下一 sprint
3. **[MAJOR]** 补全 `prometheus_bridge.py` 或重命名为 stub
4. **[MAJOR]** 创建 `fault_tolerance_policy.py` 或更新 AGENTS.md 移除引用
5. **[MAJOR]** D-Gateway stub 文件分类 — 设计文档 vs 实现代码

### 后续优化
6. **[MINOR]** D-Execution stub 覆盖 CI 测试验证
7. **[MINOR]** cross_node_extension_discovery.py 的 6 个 TODO 转化为 issue
8. **[MINOR]** 统一 Prometheus 指标 `bos_` 前缀命名规范

---

## 十、验证命令

```bash
# 验证 extension_sandbox force_terminate 是否为 stub
grep -n "WARNING.*stub.*force_terminate" organs/D-Immunity/organs/extension_sandbox.py

# 验证双向符号链接
ls -la organs/ | grep "D.Harvest\|D.Knowl"

# 验证 FaultTolerancePolicy 是否存在
ls organs/D-Immunity/organs/policies/fault_tolerance_policy.py

# 验证 PrometheusBridge stub
grep -n "stub implementation" organs/D-Monitoring/organs/prometheus_bridge.py

# 验证关键集成文件
ls organs/D-Harvest/organs/factgraph_importer.py
ls organs/D-Genesis/organs/ego_engine.py
ls organs/D-Genesis/organs/memrl/memrl_engine.py
```

---

*审查完成。发现 1 个 CRITICAL、4 个 MAJOR、4 个 MINOR 问题。关键文件 (evolution_loop, privacy_vault, ethical_governance, unified_metrics_facade, event_bus) 均已验证存在且实现真实。*
