---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-GN01-02_genesis.md
---

# 📁 Tests 目录索引

> **更新日期**: 2026-03-03  
> **测试总数**: 44 个 Python 文件  
> **架构**: 微内核分形架构对齐

---

## 🗂️ 目录树

```
tests/
│
├── conftest.py                    # 全局 fixtures 和配置
├── README.md                      # 测试套件使用指南
│
├── unit/                          # 单元测试 (24 个文件)
│   ├── D-Economy/                 # 经济代谢域
│   │   └── test_energy_ledger.py  # EU 账本测试 (36 测试)
│   │
│   ├── D-Execution/               # 执行域 (13 个文件)
│   │   ├── test_agent_orchestrator_simple.py    # Agent 编排器 (17 测试)
│   │   ├── test_agent_orchestrator.py           # Agent 编排器 (备用)
│   │   ├── test_binding_strategies_simple.py    # 绑定策略 (14 测试)
│   │   ├── test_binding_strategies.py           # 绑定策略 (备用)
│   │   ├── test_execution_components.py         # 执行组件 (17 测试)
│   │   ├── test_synapse_hub.py                  # 突触中枢 (25 测试)
│   │   ├── test_intent_digestor.py              # 意图消化器
│   │   ├── test_intent_particle.py              # 意图粒子
│   │   ├── test_intent_resilience.py            # 意图弹性
│   │   ├── test_metabolic_monitor.py            # 代谢监控
│   │   ├── test_message_broker.py               # 消息代理
│   │   └── test_role_worker_mapper.py           # 角色工人映射
│   │
│   ├── D-Immunity/                # 免疫域 (2 个文件)
│   │   ├── test_immunity_guard_full.py          # 免疫守卫 (29 测试)
│   │   └── test_role_permissions.py             # 角色权限 (2 测试)
│   │
│   ├── D-Memory/                  # 记忆域 (4 个文件)
│   │   ├── test_role_manager.py                 # 角色管理器 (5 测试)
│   │   ├── test_role_memory_manager.py          # 角色记忆管理器 (3 测试)
│   │   ├── test_role_profile.py                 # 角色配置文件 (3 测试)
│   │   └── test_role_storage.py                 # 角色存储 (4 测试)
│   │
│   └── Z-Microkernel/             # 微内核 (5 个文件)
│       ├── engine/
│       │   ├── test_env_resolver.py             # 环境解析器
│       │   ├── test_link_manager.py             # 链接管理器
│       │   └── test_sandbox_manager.py          # 沙盒管理器
│       │
│       └── organs/
│           ├── test_capability_matcher.py       # 能力匹配器
│           └── test_worker_registry.py          # Worker 注册表 (5 测试)
│
├── integration/                   # 集成测试 (6 个文件)
│   └── D-Domains/                 # 跨域集成
│       ├── test_bos_uri_routing.py              # BOS-URI 路由
│       ├── test_cross_domain_uri_calls.py       # 跨域 URI 调用
│       ├── test_end_to_end.py                   # 端到端测试 (1 测试)
│       ├── test_metabolism_smoke.py             # 代谢烟雾测试
│       ├── test_pulsar_daemon_health.py         # Pulsar 守护进程健康
│       └── test_system_integration.py           # 系统集成 (13 测试)
│
├── system/                        # 系统级测试 (10 个文件)
│   ├── test_architecture_loop.py                # 架构环路测试
│   ├── test_avatar.py                           # Avatar 测试
│   ├── test_cognitive_bus.py                    # 认知总线 (8 测试)
│   ├── test_immunity_guard.py                   # 免疫守卫 (8 测试)
│   ├── test_immunity_sandbox.py                 # 免疫沙盒
│   ├── test_memory_manager.py                   # 记忆管理器 (68 测试)
│   ├── test_security_manager.py                 # 安全管理器 (9 测试)
│   ├── test_syntax_auditor.py                   # 语法审计器 (27 测试)
│   ├── test_workspace_sandbox.py                # 工作空间沙盒 (49 测试)
│   └── test_z_spore_bootstrap.py                # Z-Spore 引导 (13 测试)
│
└── benchmark/                     # 性能基准 (1 个文件)
    └── test_performance_benchmark.py            # 性能基准 (14 测试)
```

---

## 📊 测试统计

### 按类别

| 类别 | 文件数 | 测试数 | 执行时间 |
|------|--------|--------|----------|
| **单元测试** | 24 | 200+ | ~5s |
| **集成测试** | 6 | 20+ | ~0.5s |
| **系统测试** | 10 | 180+ | ~4s |
| **性能基准** | 1 | 14 | ~0.1s |
| **总计** | **41** | **414+** | **~10s** |

### 按 D-Domain

| Domain | 文件数 | 测试数 | 覆盖率 |
|--------|--------|--------|--------|
| **D-Execution** | 13 | 100+ | 85%+ |
| **D-Economy** | 1 | 36 | 85%+ |
| **D-Immunity** | 2 | 31 | 80%+ |
| **D-Memory** | 4 | 15 | 95%+ |
| **Z-Microkernel** | 5 | 10+ | 75%+ |

---

## 🎯 快速导航

### 运行特定域测试

```bash
# D-Economy (经济域)
python3 -m pytest tests/unit/D-Economy/ -v

# D-Execution (执行域)
python3 -m pytest tests/unit/D-Execution/ -v

# D-Immunity (免疫域)
python3 -m pytest tests/unit/D-Immunity/ -v

# D-Memory (记忆域)
python3 -m pytest tests/unit/D-Memory/ -v

# Z-Microkernel (微内核)
python3 -m pytest tests/unit/Z-Microkernel/ -v
```

### 运行特定测试文件

```bash
# EnergyLedger 测试
python3 -m pytest tests/unit/D-Economy/test_energy_ledger.py -v

# SynapseHub 测试
python3 -m pytest tests/unit/D-Execution/test_synapse_hub.py -v

# MemoryManager 测试
python3 -m pytest tests/system/test_memory_manager.py -v

# 性能基准
python3 -m pytest tests/benchmark/test_performance_benchmark.py --benchmark-only -v
```

### 运行特定测试类

```bash
# EnergyLedger 余额测试
python3 -m pytest tests/unit/D-Economy/test_energy_ledger.py::TestGetBalance -v

# MemoryManager 性能测试
python3 -m pytest tests/system/test_memory_manager.py::TestPerformance -v
```

---

## 📝 文件命名规范

| 模式 | 用途 | 示例 |
|------|------|------|
| `test_<module>.py` | 单元测试 | `test_energy_ledger.py` |
| `test_<component>_full.py` | 完整测试 | `test_immunity_guard_full.py` |
| `test_<component>_simple.py` | 简化测试 | `test_binding_strategies_simple.py` |
| `test_<integration>.py` | 集成测试 | `test_system_integration.py` |
| `test_<e2e>.py` | 端到端测试 | `test_end_to_end.py` |
| `test_<benchmark>.py` | 性能基准 | `test_performance_benchmark.py` |

---

## 🔧 维护指南

### 添加新测试

1. **确定类别**:
   - 单一模块 → `unit/<Domain>/`
   - 跨模块 → `integration/D-Domains/`
   - 完整流程 → `system/`
   - 性能基准 → `benchmark/`

2. **命名文件**:
   ```bash
   # 遵循命名规范
   test_<module>.py
   ```

3. **添加测试类**:
   ```python
   class Test<ModuleName>:
       def test_<method>_<condition>_<expected>(self):
           pass
   ```

### 清理旧测试

```bash
# 查找重复测试
find tests/ -name "*_backup.py" -o -name "*_old.py"

# 查找空测试文件
find tests/ -name "test_*.py" -empty

# 清理 __pycache__
find tests/ -type d -name __pycache__ -exec rm -rf {} +
```

### 验证测试

```bash
# 运行新测试
python3 -m pytest tests/unit/D-NewDomain/test_new_module.py -v

# 检查覆盖率
python3 -m pytest tests/unit/D-NewDomain/ --cov=. --cov-report=term-missing

# 验证无 ResourceWarning
python3 -m pytest tests/ -W "error::ResourceWarning"
```

---

## 📖 相关文档

- [测试标准与规范](../../docs/90-internal/testing/TESTING_STANDARDS.md)
- [测试流程与工作流](../../docs/90-internal/testing/TESTING_WORKFLOW.md)
- [测试套件 README](./README.md)

---

**签署**: @Developer  
**日期**: 2026-03-03  
**版本**: 2.0.0
