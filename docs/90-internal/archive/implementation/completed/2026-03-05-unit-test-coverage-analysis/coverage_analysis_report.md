---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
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



# 单元测试覆盖率分析报告

**分析日期**: 2026-03-05
**分析范围**: SharedBrain 核心模块
**测试工具**: pytest + coverage.py

---

## 执行摘要

### 当前覆盖率统计

| 指标 | 数值 |
|------|------|
| 分析模块总数 | 18 |
| 总语句数 | 2718 |
| 未覆盖语句 | 2558 |
| 总分支数 | 680 |
| **整体覆盖率** | **5.9%** |
| 目标覆盖率 | 85% |
| 覆盖率缺口 | 79.1% |

### 覆盖率分布

| 覆盖率范围 | 模块数量 | 占比 |
|-----------|---------|------|
| 0% | 16 | 88.9% |
| 1-49% | 1 | 5.6% |
| 50-84% | 1 | 5.6% |
| 85%+ | 0 | 0% |

---

## 1. 覆盖率低于 85% 的模块分析

### 1.1 严重程度分级

#### P0 级别 - 严重不足 (0% 覆盖率，核心模块)

| 模块路径 | 语句数 | 分支数 | 影响范围 |
|----------|--------|--------|---------|
| **Symphony Protocol** | | | |
| organs/D-Execution/organs/symphony/state_machine.py | 84 | 26 | 状态机核心 |
| organs/D-Execution/organs/symphony/trigger_engine.py | 90 | 24 | 触发器引擎 |
| organs/D-Execution/organs/symphony/stage_manager.py | 128 | 14 | 阶段管理 |
| organs/D-Execution/organs/symphony/agent_matcher.py | 111 | 34 | Agent 匹配 |
| organs/D-Execution/organs/symphony/models.py | 82 | 2 | 数据模型 |
| organs/D-Execution/organs/symphony/__init__.py | 8 | 0 | 模块导出 |
| **Z-Microkernel 核心** | | | |
| nucleus/Z-Microkernel/organs/domain/security.py | 255 | 60 | 域安全 |
| nucleus/Z-Microkernel/organs/metabolic_watchdog.py | 216 | 40 | 代谢监控 |
| nucleus/Z-Microkernel/organs/synapse_registry.py | 207 | 60 | 突触注册 |
| nucleus/Z-Microkernel/organs/synapse_router.py | 186 | 60 | 突触路由 |
| nucleus/Z-Microkernel/organs/uri_router.py | 194 | 26 | URI 路由 |
| nucleus/Z-Microkernel/organs/domain/domain_bus.py | 182 | 24 | 域总线 |
| nucleus/Z-Microkernel/organs/domain/di_container.py | 200 | 64 | 依赖注入 |
| nucleus/Z-Microkernel/organs/uri/parser.py | 157 | 40 | URI 解析 |
| nucleus/Z-Microkernel/organs/uri/registry.py | 136 | 44 | URI 注册 |

#### P1 级别 - 不足 (1-49% 覆盖率)

| 模块路径 | 覆盖率 | 语句数 | 关键未覆盖行 |
|----------|--------|--------|-------------|
| organs/D-Immunity/organs/immunity_guard.py | 32% | 318 | 103-153, 229-285, 553-578, 582-606, 610-628 |

#### P2 级别 - 接近达标 (50-84% 覆盖率)

| 模块路径 | 覆盖率 | 语句数 | 关键未覆盖行 |
|----------|--------|--------|-------------|
| organs/D-Execution/organs/arbitrator.py | 84% | 49 | 34, 98-111 |

---

## 2. 测试文件分布统计

### 2.1 按目录分布

| 测试目录 | 测试文件数 | 占比 |
|---------|-----------|------|
| tests/integration | 17 | 39.5% |
| tests/chaos | 10 | 23.3% |
| tests/unit | 4 | 9.3% |
| tests/performance | 3 | 7.0% |
| tests/e2e | 2 | 4.7% |
| tests/fuzz | 2 | 4.7% |
| tests/architecture | 2 | 4.7% |
| tests/fixtures | 1 | 2.3% |
| tests/system | 1 | 2.3% |
| tests/contracts | 1 | 2.3% |
| **总计** | **43** | **100%** |

### 2.2 按被测模块分布

| 被测试模块 | Python 文件数 | 测试文件数 | 测试密度 |
|-----------|--------------|-----------|---------|
| D-Execution organs | 120 | ~15 | 12.5% |
| Z-Microkernel organs | 54 | ~8 | 14.8% |
| D-Memory organs | 37 | ~10 | 27.0% |
| D-Immunity organs | 33 | ~5 | 15.2% |
| D-Economy organs | 12 | ~4 | 33.3% |
| D-Execution symphony | 6 | 5 | 83.3% |

---

## 3. 关键模块详细分析

### 3.1 Symphony Protocol (organs/D-Execution/organs/symphony/)

**状态**: 严重不足 - 所有核心模块 0% 覆盖率

**问题分析**:
- 测试文件已存在但无法运行
- 测试导入路径配置错误
- 测试用例未实际执行到被测试代码

**未覆盖文件详情**:

| 文件 | 行数 | 主要功能 | 测试状态 |
|------|------|---------|---------|
| state_machine.py | 357 | 形式化状态机 | 测试存在但 0% 覆盖 |
| trigger_engine.py | 313 | 触发器引擎 | 测试存在但 0% 覆盖 |
| stage_manager.py | 372 | 阶段管理器 | 测试存在但 0% 覆盖 |
| agent_matcher.py | 426 | Agent 匹配算法 | 测试存在但 0% 覆盖 |
| models.py | 254 | 数据模型定义 | 测试存在但 0% 覆盖 |
| __init__.py | 118 | 模块导出 | 无测试 |

**需要补充的测试**:

```python
# test_state_machine.py 需要补充
- test_initial_state_transition()     # 覆盖行 36-43
- test_anchoring_to_scaffolding()     # 覆盖行 44-63
- test_scaffolding_to_implementation()# 覆盖行 64-83
- test_implementation_to_polishing()  # 覆盖行 84-110
- test_invalid_transition()           # 覆盖行 150-180
- test_concurrent_transitions()       # 覆盖行 200-250

# test_trigger_engine.py 需要补充
- test_register_trigger()             # 覆盖行 51-60
- test_evaluate_and_trigger()         # 覆盖行 84-150
- test_async_monitoring()             # 覆盖行 200-250
- test_trigger_history()              # 覆盖行 160-190

# test_stage_manager.py 需要补充
- test_stage_lifecycle()              # 覆盖行 50-150
- test_context_update()               # 覆盖行 200-250
- test_invariant_enforcement()        # 覆盖行 280-320
- test_stage_helpers()                # 覆盖行 330-372
```

### 3.2 Z-Microkernel 核心模块 (nucleus/Z-Microkernel/organs/)

**状态**: 严重不足 - 所有分析模块 0% 覆盖率

**未覆盖的关键模块**:

| 文件 | 行数 | 主要功能 | 优先级 |
|------|------|---------|-------|
| domain/security.py | 706 | 域安全策略 | P1 |
| metabolic_watchdog.py | 481 | 代谢监控 | P1 |
| synapse_registry.py | 567 | 突触注册表 | P1 |
| di_container.py | 475 | 依赖注入容器 | P1 |
| uri_router.py | 467 | URI 路由器 | P1 |
| synapse_router.py | 455 | 突触路由器 | P1 |
| domain_bus.py | 519 | 域总线通信 | P1 |
| uri/parser.py | 368 | URI 解析器 | P2 |
| uri/registry.py | 327 | URI 注册表 | P2 |

**需要创建的测试文件**:

```
nucleus/Z-Microkernel/organs/tests/
├── test_synapse_registry.py      # 新建
├── test_domain_bus.py            # 新建
├── test_di_container.py          # 新建
├── test_metabolic_watchdog.py    # 新建
└── test_domain_security.py       # 新建
```

### 3.3 D-Immunity 安全模块 (organs/D-Immunity/organs/)

**状态**: 不足 - immunity_guard.py 仅 32% 覆盖率

**immunity_guard.py 详细分析**:

| 行范围 | 功能描述 | 覆盖率 | 建议测试 |
|--------|---------|--------|---------|
| 35 | 环境变量检查 | 已覆盖 | - |
| 44-46 | base_membrane 导入 | 已覆盖 | - |
| 78-96 | __init__ 初始化 | 部分覆盖 | - |
| 97-102 | check_permission | 已覆盖 | - |
| 103-153 | 威胁检测核心逻辑 | 未覆盖 | test_threat_detection() |
| 162-163 | 辅助方法 | 未覆盖 | - |
| 229-285 | 异常处理流程 | 未覆盖 | test_exception_handling() |
| 292-301 | 隔离区操作 | 未覆盖 | test_quarantine_operation() |
| 310-316 | 安全扫描 | 未覆盖 | test_security_scan() |
| 320-329 | 审计日志 | 未覆盖 | test_audit_logging() |
| 333-348 | 权限验证 | 未覆盖 | test_permission_verification() |
| 352-364 | 路径保护 | 未覆盖 | test_path_protection() |
| 370-388 | 白名单检查 | 未覆盖 | test_whitelist_check() |
| 399-413 | 威胁响应 | 未覆盖 | test_threat_response() |
| 430-454 | 文件操作监控 | 未覆盖 | test_file_monitoring() |
| 479-483 | 进程终止 | 未覆盖 | test_process_termination() |
| 553-578 | 隔离区管理 | 未覆盖 | test_quarantine_management() |
| 582-606 | 安全扫描机制 | 未覆盖 | test_scan_mechanism() |
| 610-628 | 审计日志记录 | 未覆盖 | test_audit_logging() |
| 637-655 | 恢复机制 | 未覆盖 | test_recovery_mechanism() |
| 659-667 | 清理操作 | 未覆盖 | test_cleanup_operation() |

---

## 4. 测试导入问题识别

### 4.1 当前存在的导入错误

| 测试文件 | 错误类型 | 缺失模块/原因 |
|---------|---------|--------------|
| tests/integration/test_security_manager.py | ModuleNotFoundError | rbac 模块不存在 |
| tests/tools/scripts/test_health_check_smoke.py | FileNotFoundError | health_check.py 文件不存在 |
| tests/unit/config/test_config_system.py | ModuleNotFoundError | watchdog 依赖缺失 |
| tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py | ImportError | get_health_check 导出错误 |
| tests/unit/organs/D-Execution/test_agent_orchestrator.py | TypeError | CapabilityMatcher 缺少 role_manager 参数 |
| tests/unit/organs/D-Execution/test_execution_coordinator.py | TypeError | 同上 |

### 4.2 修复建议

1. **tests/integration/test_security_manager.py**
   - 创建 `organs/D-Immunity/rbac.py` 或在 `__init__.py` 中导出 `is_allowed`

2. **tests/tools/scripts/test_health_check_smoke.py**
   - 将文件移动到正确位置：`nucleus/Z-Microkernel/organs/health_check.py`

3. **tests/unit/config/test_config_system.py**
   - 安装依赖：`pip install watchdog`

4. **tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py**
   - 修复导入：`from health_check import get_health_checker`

5. **tests/unit/organs/D-Execution/test_agent_orchestrator.py**
   - 修复 CapabilityMatcher 初始化，传入 role_manager 参数

---

## 5. 测试补充建议优先级

### P0 优先级 - Symphony Protocol (本周)

| 测试文件 | 目标模块 | 需要补充的测试用例数 | 预计工作量 |
|---------|---------|-------------------|-----------|
| test_state_machine.py | state_machine.py | 6 | 4 小时 |
| test_trigger_engine.py | trigger_engine.py | 4 | 3 小时 |
| test_stage_manager.py | stage_manager.py | 4 | 3 小时 |
| test_agent_matcher.py | agent_matcher.py | 4 | 3 小时 |
| test_models.py | models.py | 3 | 2 小时 |
| **总计** | | **21** | **15 小时** |

**预期覆盖率提升**: 0% → 80%+

### P1 优先级 - Z-Microkernel (本月)

| 测试文件 | 目标模块 | 需要补充的测试用例数 | 预计工作量 |
|---------|---------|-------------------|-----------|
| test_synapse_registry.py | synapse_registry.py | 6 | 4 小时 |
| test_uri_router.py | uri_router.py | 6 | 4 小时 |
| test_domain_bus.py | domain_bus.py | 6 | 4 小时 |
| test_di_container.py | di_container.py | 6 | 4 小时 |
| test_metabolic_watchdog.py | metabolic_watchdog.py | 5 | 3 小时 |
| test_domain_security.py | domain/security.py | 8 | 5 小时 |
| **总计** | | **37** | **24 小时** |

**预期覆盖率提升**: 0% → 70%+

### P2 优先级 - D-Immunity (本月)

| 测试文件 | 目标模块 | 需要补充的测试用例数 | 预计工作量 |
|---------|---------|-------------------|-----------|
| test_immunity_guard.py (增强) | immunity_guard.py | 12 | 8 小时 |
| test_syntax_auditor.py (增强) | syntax_auditor.py | 6 | 4 小时 |
| test_secret_shield.py (新建) | secret_shield.py | 5 | 3 小时 |
| test_self_healer.py (新建) | self_healer.py | 5 | 3 小时 |
| **总计** | | **28** | **18 小时** |

**预期覆盖率提升**: 32% → 85%+

---

## 6. 行动建议

### 6.1 立即行动 (本周)

1. **修复测试导入问题**
   - 修复 6 个测试文件的导入错误
   - 确保所有测试可以正常运行

2. **Symphony Protocol 测试补充**
   - 为 state_machine.py 编写 6 个核心测试用例
   - 为 trigger_engine.py 编写 4 个核心测试用例
   - 目标覆盖率：80%+

3. **immunity_guard.py 测试增强**
   - 补充威胁检测逻辑测试
   - 补充异常处理流程测试
   - 目标覆盖率：60%+

### 6.2 短期目标 (本月)

1. **Symphony Protocol 完整覆盖**
   - 所有 6 个核心模块覆盖率达到 80%+
   - 建立测试用例文档

2. **Z-Microkernel 核心模块覆盖**
   - 创建 6 个新的测试文件
   - 覆盖率达到 70%+

3. **D-Immunity 安全模块覆盖**
   - immunity_guard.py 达到 85%+
   - 其他安全模块达到 70%+

### 6.3 中期目标 (本季度)

1. **覆盖率目标达成**
   - 所有核心模块覆盖率达到 85%+
   - 建立覆盖率监控仪表盘

2. **CI/CD 集成**
   - 将覆盖率检查集成到 CI/CD 流程
   - 设置覆盖率阈值告警

3. **测试质量提升**
   - 建立测试用例审查流程
   - 引入变异测试验证测试质量

---

## 7. 附录

### 7.1 测试命令

```bash
# 运行覆盖率检查
python3 -m pytest tests/ --cov=. --cov-report=term-missing

# 生成 HTML 报告
python3 -m pytest tests/ --cov=. --cov-report=html:coverage_report

# 查看特定模块覆盖率
python3 -m coverage report --include="organs/D-Execution/organs/symphony/*" --show-missing

# 查看未覆盖的行号
python3 -m coverage report --include="organs/D-Immunity/organs/*" --show-missing --fail-under=0
```

### 7.2 覆盖率报告位置

- HTML 报告：`/Volumes/Model/Workspace/SharedBrain/coverage_report/index.html`
- PRD 文档：`MEMORY/WORK/20260305-081403_unit-test-coverage-analysis/PRD.md`

---

**报告生成时间**: 2026-03-05T08:30:00+08:00
**下次分析计划**: 2026-03-12
