---
Type: Document
Status: ACTIVE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
# 🧪 SharedBrain B-OS 测试套件

> **Version**: 2.0.0
> **Status**: ACTIVE
> **Architecture**: 微内核分形架构对齐

---

## 📁 目录结构

测试套件按照 B-OS 的微内核分形架构组织，与生产代码一一对应：

```
tests/
├── conftest.py              # 全局 fixtures 和配置
├── README.md                # 本文档
│
├── unit/                    # 单元测试 (80%+)
│   ├── Z-Microkernel/       # 微内核单元测试
│   │   ├── engine/          # 引擎组件
│   │   └── organs/          # 器官组件
│   │
│   ├── D-Execution/         # 执行域单元测试
│   ├── D-Economy/           # 经济域单元测试
│   ├── D-Immunity/          # 免疫域单元测试
│   ├── D-Memory/            # 记忆域单元测试
│   ├── D-Genesis/           # 创世域单元测试
│   └── D-Excretion/         # 排泄域单元测试
│
├── integration/             # 集成测试 (15%)
│   ├── domains/             # 跨域集成测试
│   └── Z-Core/              # 核心层集成测试
│
├── system/                  # 系统级测试 (5%)
│   └── ...                  # 端到端场景测试
│
└── benchmark/               # 性能基准测试
    └── test_performance_benchmark.py
```

---

## 🎯 测试分类

### 单元测试 (Unit Tests)

**位置**: `tests/unit/<Domain>/`

**目的**: 验证单一模块/函数的正确性

**特点**:
- 快速执行 (< 10ms/测试)
- 无外部依赖
- 100% 隔离
- 覆盖率目标：85%+

**示例**:
```bash
# 运行 D-Economy 域单元测试
python3 -m pytest tests/unit/D-Economy/ -v

# 运行 Z-Microkernel 单元测试
python3 -m pytest tests/unit/Z-Microkernel/ -v
```

### 集成测试 (Integration Tests)

**位置**: `tests/integration/`

**目的**: 验证模块间交互和接口契约

**特点**:
- 中等执行时间 (< 1s/测试)
- 可能涉及多个域
- 验证接口兼容性
- 覆盖率目标：关键路径 100%

**示例**:
```bash
# 运行跨域集成测试
python3 -m pytest tests/integration/domains/ -v

# 运行 BOS-URI 路由测试
python3 -m pytest tests/integration/domains/test_bos_uri_routing.py -v
```

### 系统级测试 (System Tests)

**位置**: `tests/system/`

**目的**: 验证完整业务流程和端到端场景

**特点**:
- 较长执行时间 (< 10s/测试)
- 涉及多个域协同
- 验证业务价值交付
- 覆盖率目标：核心场景 100%

**示例**:
```bash
# 运行系统级测试
python3 -m pytest tests/system/ -v

# 运行架构环路测试
python3 -m pytest tests/system/test_architecture_loop.py -v
```

### 性能基准测试 (Benchmark Tests)

**位置**: `tests/benchmark/`

**目的**: 建立和监控性能基准

**特点**:
- 使用 pytest-benchmark
- 统计显著性验证
- 性能回归检测
- 阈值告警

**示例**:
```bash
# 运行性能基准测试
python3 -m pytest tests/benchmark/ --benchmark-only -v

# 对比历史基准
pytest-benchmark compare
```

---

## 🚀 快速开始

### 运行测试

```bash
# 运行所有测试
python3 -m pytest tests/ -v

# 运行特定域测试
python3 -m pytest tests/unit/D-Execution/ -v

# 运行特定测试文件
python3 -m pytest tests/unit/D-Economy/test_energy_ledger.py -v

# 运行特定测试类
python3 -m pytest tests/unit/D-Economy/test_energy_ledger.py::TestEnergyLedger -v

# 运行特定测试方法
python3 -m pytest tests/unit/D-Economy/test_energy_ledger.py::TestEnergyLedger::test_initial_balance -v
```

### 覆盖率检查

```bash
# 生成覆盖率报告
python3 -m pytest tests/ --cov=. --cov-report=term-missing

# 生成 HTML 报告
python3 -m pytest tests/ --cov=. --cov-report=html
open htmlcov/index.html

# 生成 XML 报告 (CI/CD)
python3 -m pytest tests/ --cov=. --cov-report=xml
```

### 性能基准

```bash
# 运行基准测试
python3 -m pytest tests/benchmark/ --benchmark-only

# 保存基准数据
python3 -m pytest tests/benchmark/ --benchmark-only --benchmark-json=benchmark.json

# 对比历史数据
pytest-benchmark compare benchmark.json previous.json
```

---

## 📋 测试规范

### 命名约定

```python
# 测试文件：test_<module>.py
test_energy_ledger.py
test_binding_strategies.py

# 测试类：Test<Module>
class TestEnergyLedger:
    pass

# 测试方法：test_<method>_<condition>_<expected>
def test_deduct_eu_success():
    pass

def test_deduct_eu_insufficient_balance_raises_error():
    pass
```

### Fixture 使用

```python
# 全局 fixtures 在 conftest.py 中定义
@pytest.fixture
def tmp_archetypes(tmp_path):
    """创建临时原型目录"""
    ...

@pytest.fixture
def ledger(tmp_path, monkeypatch):
    """创建隔离的 EnergyLedger 实例"""
    ...

# 测试中使用
def test_balance(ledger):
    assert ledger.get_balance() == 100_000.0
```

### 标记测试

```python
@pytest.mark.benchmark
def test_performance():
    """性能基准测试"""
    pass

@pytest.mark.integration
def test_cross_domain():
    """集成测试"""
    pass

@pytest.mark.slow
def test_long_running():
    """慢测试"""
    pass
```

---

## 🔧 配置

### pytest 配置 (pyproject.toml)

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
python_classes = ["Test*"]
python_functions = ["test_*"]
addopts = [
    "-ra",
    "-q",
    "--strict-markers",
    "--timeout=60",
]
markers = [
    "benchmark: marks tests as benchmark tests",
    "integration: marks tests as integration tests",
    "slow: marks tests as slow tests",
    "e2e: marks tests as end-to-end tests",
]
```

### 全局 conftest.py

提供全局 fixtures:
- `project_root`: 项目根目录
- `tests_root`: 测试根目录
- `sqlite_db`: SQLite 数据库 fixture
- `temp_dir`: 临时目录 fixture
- `mock_logger`: Mock 日志器
- `sample_agent_config`: 示例 Agent 配置
- `performance_thresholds`: 性能阈值配置

---

## 📊 测试统计

### 当前状态

| 类别 | 测试数 | 覆盖率 | 执行时间 |
|------|--------|--------|----------|
| **单元测试** | 40+ | 87%+ | ~5s |
| **集成测试** | 6 | - | ~0.1s |
| **系统测试** | 10 | - | ~3s |
| **性能基准** | 14 | - | ~0.1s |
| **总计** | **70+** | **87%+** | **~8s** |

### 历史趋势

| 阶段 | 测试数 | 覆盖率 | 日期 |
|------|--------|--------|------|
| 初始 | 219 | 85% | 2026-02-18 |
| Phase 1 | 284 | 87% | 2026-03-02 |
| 当前 | 326+ | 87%+ | 2026-03-03 |

---

## 🐛 故障排查

### 常见问题

**Q: 测试导入失败**
```bash
# 确保 BOS_ROOT 环境变量正确
export BOS_ROOT=/Volumes/Model/Workspace/SharedBrain

# 或使用绝对路径运行
python3 -m pytest /Volumes/Model/Workspace/SharedBrain/tests/ -v
```

**Q: ResourceWarning**
```bash
# 检查 SQLite 连接是否正确关闭
python3 -m pytest tests/ -W "error::ResourceWarning"
```

**Q: 测试超时**
```bash
# 增加超时时间
python3 -m pytest tests/ --timeout=120
```

### 调试技巧

```bash
# 详细输出
python3 -m pytest tests/ -vvv -s

# 失败即停
python3 -m pytest tests/ -x

# 上次失败的测试
python3 -m pytest tests/ --lf

# 使用 pdb 调试
python3 -m pytest tests/ --pdb
```

---

## 📖 相关文档

- [测试标准与规范](./docs/90-internal/testing/TESTING_STANDARDS.md)
- [测试流程与工作流](./docs/90-internal/testing/TESTING_WORKFLOW.md)

---

**签署**: @Prime
**日期**: 2026-03-03
**版本**: 2.0.0
