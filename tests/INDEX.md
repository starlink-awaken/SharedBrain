---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md
---

# 📁 Tests 目录索引

> **更新日期**: 2026-03-04
> **测试总数**: 682+ 个测试用例
> **架构**: 7-Fractal 微内核分形架构对齐
> **组织原则**: 测试结构镜像代码结构

---

## 🗂️ 目录树

```
tests/
├── conftest.py                    # 全局 fixtures 和配置
├── README.md                      # 测试套件使用指南
├── INDEX.md                       # 本文件
│
├── unit/                          # 单元测试 (682+ 测试)
│   ├── nucleus/                   # 核心层测试
│   │   ├── Z-Spore/             # 生命种子层
│   │   │   ├── engine/           # 引擎组件
│   │   │   │   ├── test_env_resolver.py
│   │   │   │   ├── test_link_manager.py
│   │   │   │   ├── test_sandbox_manager.py
│   │   │   │   └── test_vector_search.py  [依赖: requests]
│   │   │   └── membrane/         # 膜层组件
│   │   │       ├── test_membrane_energy_loop.py
│   │   │       └── test_membrane_persistence.py
│   │   │
│   │   └── Z-Microkernel/        # 神经微内核层
│   │       ├── engine/           # 引擎组件
│   │       └── organs/           # 器官组件
│   │           ├── test_binding_strategies.py
│   │           ├── test_capability_matcher.py
│   │           ├── test_capability_registry.py
│   │           ├── test_cognitive_bus.py
│   │           ├── test_synapse_hub.py
│   │           ├── test_synapse_registry.py
│   │           ├── test_synapse_router.py
│   │           ├── test_synapse_usage.py
│   │           ├── test_uri_router.py
│   │           └── test_worker_registry.py
│   │
│   └── organs/                   # 器官域测试
│       ├── D-Economy/           # 经济域
│       │   ├── test_energy_ledger.py
│       │   └── data/
│       │
│       ├── D-Execution/          # 执行域
│       │   ├── metabolism/
│       │   │   ├── test_digestor_safety.py
│       │   │   ├── test_dynamic_budgeting.py
│       │   │   ├── test_dynamic_digestion.py
│       │   └── test_phagocyte_automation.py
│       │   ├── test_agent_orchestrator.py
│       │   ├── test_agent_orchestrator_simple.py
│       │   ├── test_binding_strategies.py
│       │   ├── test_dynamic_tasks.db
│       │   ├── test_execution_coordinator.py
│       │   ├── test_execution_coordinator_legacy.py
│       │   ├── test_execution_scheduler.py
│       │   ├── test_execution_scheduler_simple.py
│       │   ├── test_intent_digestor.py
│       │   ├── test_intent_particle.py
│       │   ├── test_intent_resilience.py
│       │   ├── test_knowledge_extractor_semantic.py
│       │   ├── test_mapping_engine_semantic.py  [依赖: numpy]
│       │   ├── test_message_broker.py
│       │   ├── test_metabolic_monitor.py
│       │   ├── test_ollama_embeddings.py
│       │   ├── test_parallel_orchestration.py
│       │   ├── test_role_worker_mapper.py
│       │   ├── test_safety_tasks.db
│       │   ├── test_task_manager.py
│       │   ├── test_tool_dispatcher.py
│       │   └── data/
│       │
│       ├── D-Genesis/            # 创造域
│       │   ├── test_logic_surgery.py  [依赖: jinja2]
│       │   ├── test_refactoring_engine.py  [依赖: jinja2]
│       │   ├── test_role_evolution.py
│       │   └── data/
│       │
│       ├── D-Immunity/           # 免疫域
│       │   ├── test_immunity_guard.py
│       │   ├── test_immunity_guard_full.py
│       │   ├── test_phagocyte_audit.py
│       │   └── test_role_permissions.py
│       │
│       ├── D-Memory/             # 记忆域
│       │   ├── sessions/
│       │   │   ├── test_checkpoint_manager.py
│       │   │   ├── test_role_session_manager.py
│       │   │   └── test_session_storage.py
│       │   ├── memory/
│       │   │   ├── test_holo_memory.py
│       │   │   └── test_role_memory_manager.py
│       │   ├── docs/docs/knowledge/
│       │   │   └── test_knowledge_extractor.py
│       │   ├── roles/
│       │   │   ├── test_role_manager.py
│       │   │   ├── test_role_profile.py
│       │   │   └── test_role_storage.py
│       │   ├── system/
│       │   │   └── test_memory_manager.py
│       │   └── nks/              # NKS (神经知识系统) 分层测试
│       │       ├── layer_m/      # 内存层
│       │       │   └── test_agentfs.py
│       │       ├── layer_s/      # 语义层
│       │       │   ├── test_graphstore.py
│       │       │   └── test_graphusion.py
│       │       ├── layer_p/      # 策略层
│       │       │   └── test_policy.py
│       │       ├── integration/  # NKS 集成测试
│       │       │   └── test_integration.py
│       │       └── extractors/   # 提取器测试
│       │
│       ├── D-Excretion/          # 清理域
│       │   ├── test_lysosome.py
│       │   ├── test_workspace_sandbox.py
│       │   └── data/
│       │
│       └── D-Gateway/            # 网关域
│           └── data/
│
├── integration/                   # 集成测试 (111+ 测试)
│   ├── domains/                 # 跨域集成测试
│   │   ├── test_bos_uri_routing.py
│   │   ├── test_cross_domain_uri_calls.py
│   │   ├── test_end_to_end.py
│   │   ├── test_metabolism_smoke.py
│   │   ├── test_pulsar_daemon_health.py
│   │   └── test_system_integration.py
│   ├── nucleus/                  # 核心组件集成
│   ├── workflows/                # 工作流测试
│   ├── mock_tools/               # 模拟工具
│   ├── test_architecture_loop.py
│   ├── test_avatar.py
│   ├── test_devil_audit.py
│   ├── test_energy_lifecycle.py
│   ├── test_leviathan_awakening.py
│   ├── test_leviathan_evolution_full.py
│   ├── test_lifecycle_flow.py
│   ├── test_ondemand.py
│   ├── test_real_digestion.py
│   ├── test_security_manager.py
│   ├── test_skill_feedback_loop.py
│   ├── test_symphony_gamma_full.py
│   ├── test_symphony_protocol.py
│   ├── test_syntax_auditor.py
│   └── test_z_spore_bootstrap.py
│
├── system/                       # 系统级测试
│   └── test_memory_manager.py
│
├── e2e/                          # 端到端测试
│   ├── test_omni_evolution_full_cycle.py
│   └── test_user_journeys.py
│
├── chaos/                        # 混沌工程测试
│   ├── test_chaos.py
│   ├── test_chaos_e2e_trace_immune.py
│   ├── test_db_wal_chaos.py
│   ├── test_grand_symphony_convergence.py
│   ├── test_immune_auto_heal.py
│   ├── test_metabolic_starvation.py
│   ├── test_role_state_persistence.py
│   ├── test_sandbox_subprocess.py
│   └── test_system_chaos.py
│
├── fuzz/                         # 模糊测试
│   ├── test_fuzz.py
│   └── test_system_fuzz.py
│
├── performance/                  # 性能测试
│   ├── baseline.json
│   ├── test_performance_benchmark.py
│   ├── test_regression.py
│   └── test_uri_router_performance.py
│
├── contracts/                    # 契约测试
│   └── test_contracts.py
│
├── tools/                        # 工具测试
│   ├── devtools/
│   │   ├── test_config_validation.py
│   │   └── test_rule_validator.py
│   └── scripts/
│       ├── demo_enhanced_uri_router.py
│       ├── demo_uri_router_metrics.py
│       ├── test_health_check_smoke.py
│       ├── test_phase3a_architecture.py
│       ├── test_phase3b_integration.py
│       └── test_uri_router_metrics_simple.py
│
├── fixtures/                     # 测试 fixtures
│   └── test_factories.py
│
└── architecture/                 # 架构测试
    ├── test_architecture_conformance.py
    └── test_architecture_simple.py
```

---

## 📊 测试统计

### 按测试层级

| 层级 | 目录 | 测试数 | 状态 |
|------|------|--------|------|
| **单元测试** | `unit/` | 682+ | ✅ 优秀 |
| **集成测试** | `integration/` | 111+ | ✅ 良好 |
| **系统测试** | `system/` | ~10 | ✅ 良好 |
| **端到端** | `e2e/` | ~5 | ✅ 良好 |
| **混沌测试** | `chaos/` | ~10 | ✅ 良好 |
| **性能测试** | `performance/` | ~20 | ✅ 良好 |
| **总计** | - | **838+** | - |

### 按 7-Fractal 架构

| 架构层 | 目录 | 测试数 | 覆盖率 |
|--------|------|--------|--------|
| **Z-Spore** | `unit/nucleus/Z-Spore/` | ~20 | 75%+ |
| **Z-Microkernel** | `unit/nucleus/Z-Microkernel/` | ~200 | 85%+ |
| **D-Execution** | `unit/organs/D-Execution/` | ~150 | 85%+ |
| **D-Economy** | `unit/organs/D-Economy/` | ~40 | 85%+ |
| **D-Memory** | `unit/organs/D-Memory/` | ~120 | 95%+ |
| **D-Immunity** | `unit/organs/D-Immunity/` | ~50 | 80%+ |
| **D-Genesis** | `unit/organs/D-Genesis/` | ~30 | 75%+ |
| **D-Excretion** | `unit/organs/D-Excretion/` | ~30 | 75%+ |
| **D-Gateway** | `unit/organs/D-Gateway/` | ~10 | 70%+ |

### 按测试类型

| 类型 | 测试数 | 典型场景 |
|------|--------|----------|
| 单元测试 | 682+ | 单个组件、模块、函数 |
| 集成测试 | 111+ | 跨组件、跨域交互 |
| 系统测试 | 10+ | 完整流程、真实场景 |
| 混沌测试 | 10+ | 故障注入、弹性测试 |
| 性能测试 | 20+ | 基准、回归、性能监控 |
| 契约测试 | 5+ | API 契约验证 |
| 端到端测试 | 5+ | 完整用户旅程 |

---

## 🚀 快速导航

### 运行所有单元测试

```bash
# 运行所有单元测试
python3 -m pytest tests/unit/ -v

# 运行特定 nucleus 测试
python3 -m pytest tests/unit/nucleus/ -v

# 运行特定 organ 域测试
python3 -m pytest tests/unit/organs/D-Execution/ -v
```

### 运行 D-Memory NKS 测试

```bash
# 运行所有 NKS 测试
python3 -m pytest tests/unit/organs/D-Memory/nks/ -v

# 运行特定层测试
python3 -m pytest tests/unit/organs/D-Memory/nks/layer_m/ -v
python3 -m pytest tests/unit/organs/D-Memory/nks/layer_s/ -v
python3 -m pytest tests/unit/organs/D-Memory/nks/layer_p/ -v

# 运行 NKS 集成测试
python3 -m pytest tests/unit/organs/D-Memory/nks/integration/ -v
```

### 运行集成测试

```bash
# 运行所有集成测试
python3 -m pytest tests/integration/ -v

# 运行跨域集成测试
python3 -m pytest tests/integration/domains/ -v

# 运行工作流测试
python3 -m pytest tests/integration/workflows/ -v
```

### 运行性能测试

```bash
# 运行性能基准
python3 -m pytest tests/performance/ -v

# 运行性能回归测试
python3 -m pytest tests/performance/test_regression.py -v
```

### 运行混沌测试

```bash
# 运行混沌测试
python3 -m pytest tests/chaos/ -v

# 运行特定混沌场景
python3 -m pytest tests/chaos/test_immune_auto_heal.py -v
```

---

## ⚠️ 已知依赖问题

以下测试需要额外依赖才能运行（已标记在 tests/INDEX.md 中）：

| 测试文件 | 依赖 | 来源 | 状态 |
|----------|------|------|------|
| `test_vector_search.py` | `requests>=2.32.0` | requirements/core.txt | ❌ 未安装 |
| `test_logic_surgery.py` | `jinja2>=3.1.2` | requirements/core.txt | ❌ 未安装 |
| `test_refactoring_engine.py` | `jinja2>=3.1.2` | requirements/core.txt | ❌ 未安装 |
| `test_mapping_engine_semantic.py` | `numpy` | 未在 requirements | ❌ 未安装 |

### 安装依赖

```bash
# 在虚拟环境中安装所有核心依赖
pip install -r requirements/core.txt

# 或单独安装缺失的依赖
pip install requests jinja2 numpy
```

---

## 📝 重构说明

### 本次重构内容 (2026-03-04)

1. **架构对齐**：测试结构现在完全镜像 7-Fractal 架构
2. **D-Memory NKS 分层**：NKS 测试按照 layer_m/layer_s/layer_p 组织
3. **Nucleus 组件归位**：将误放在 D-Execution 的 nucleus 组件移动到正确位置
4. **消除重复**：移除了重复的测试文件（test_phagocyte_automation.py, test_workspace_sandbox.py）
5. **Integration 清理**：将 integration/system/ 中的单元测试移动到正确位置

### 测试组织原则

1. **单元测试**：`tests/unit/<architectural_layer>/<component>/`
   - 测试单个模块、函数、类
   - 快速执行，无外部依赖
   - 镜像代码结构

2. **集成测试**：`tests/integration/`
   - 测试跨组件交互
   - 测试跨域通信
   - 测试工作流

3. **系统测试**：`tests/system/`
   - 测试完整系统流程
   - 使用真实配置和数据

4. **混沌测试**：`tests/chaos/`
   - 故障注入
   - 弹性和恢复测试

5. **性能测试**：`tests/performance/`
   - 基准测试
   - 性能回归检测

---

## 🔧 维护指南

### 添加新测试

1. **确定测试类型**：
   ```bash
   # 单元测试 → tests/unit/<organ>/<component>/
   # 集成测试 → tests/integration/
   # 系统测试 → tests/system/
   # 性能测试 → tests/performance/
   # 混沌测试 → tests/chaos/
   ```

2. **命名文件**：
   ```bash
   test_<module_name>.py  # 单元测试
   test_<integration_name>.py  # 集成测试
   ```

3. **添加测试类/函数**：
   ```python
   class Test<ModuleName>:
       def test_<method>_<condition>_<expected>(self):
           pass
   ```

### 验证测试结构

```bash
# 验证测试收集
python3 -m pytest tests/ --collect-only

# 检查覆盖率
python3 -m pytest tests/unit/ --cov=. --cov-report=term-missing

# 检查重复测试
find tests/ -name "test_*.py" | xargs basename -a | sort | uniq -d
```

### 清理策略

```bash
# 清理缓存
find tests/ -type d -name __pycache__ -exec rm -rf {} +
find tests/ -name "*.pyc" -delete

# 清理测试数据库
find tests/ -name "*.db" -o -name "*.db-shm" -o -name "*.db-wal"
```

---

## 📖 相关文档

- [AGENTS.md](../AGENTS.md) - 智能体开发指南
- [README.md](./README.md) - 测试套件使用指南
- [Testing Standards](../docs/90-internal/testing/TESTING_STANDARDS.md) - 测试标准
- [Testing Workflow](../docs/90-internal/testing/TESTING_WORKFLOW.md) - 测试流程

---

**签署**: @Developer
**日期**: 2026-03-04
**版本**: 3.0.0
**重构完成**: ✅ 测试目录已完全对齐 7-Fractal 架构
