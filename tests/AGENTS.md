---
Type: DomainNavigator
Layer: L1
Domain: tests
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: [tests/README.md, tests/conftest.py, pyproject.toml]
Keywords: [tests, pytest, unit, integration, e2e, coverage, conftest]
---

# 🧪 tests/ — Test Suite Domain Navigator

## ⚡ 快查

- 运行所有单元测试 → `python3 -m pytest tests/unit/ -q --override-ini="addopts="`
- 运行单个测试文件 → `python3 -m pytest tests/unit/path/to/test_xxx.py -v`
- 新增单元测试 → `tests/unit/`（镜像源码目录结构）
- 集成测试 → `tests/integration/`

## 🗺️ 位置与职责

> `tests/` 是 SharedBrain B-OS 的完整测试套件根目录，按微内核分形架构组织，
> 涵盖单元测试、集成测试、端到端测试、架构约束测试、混沌工程、性能基准等。
> 当前规模：**3372+ 测试用例**。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `unit/` | 单元测试（镜像源码结构）| 新增模块 / 修复 bug / TDD 开发 |
| `integration/` | 集成测试（跨域交互）| 测试域间接口 / 服务集成 |
| `e2e/` | 端到端测试 | 完整用户流程验证 |
| `architecture/` | 架构约束测试 | 验证架构规则未被违反 |
| `contracts/` | 契约测试 | API 接口契约验证 |
| `system/` | 系统级测试 | 全链路场景测试 |
| `performance/` | 性能基准测试 | 性能回归检测 |
| `benchmark/` | 微基准测试 | 细粒度性能测量 |
| `chaos/` | 混沌工程测试 | 故障注入 / 韧性验证 |
| `harness/` | 测试框架 / 脚手架 | 复杂测试编排 |
| `fixtures/` | 共享测试夹具 | 跨测试文件复用 fixture |
| `fuzz/` | 模糊测试 | 随机输入边界检测 |
| `property/` | 属性测试 | 属性约束验证（Hypothesis）|
| `tools/` | 测试工具 | 测试辅助脚本 |
| `conftest.py` | 全局 pytest 配置 + fixtures | 全局 fixture 定义 / sys.path 设置 |
| `INDEX.md` | 测试索引 | 快速定位测试文件 |
| `README.md` | 套件说明 | 测试架构总览 |

## ✍️ 操作规范

### 🚨 关键命令 — ALWAYS 使用 `--override-ini="addopts="`

`pyproject.toml` 通过 `[tool.pytest.ini_options]` 设置了全局 `addopts`（包含 `-ra -q --strict-markers --import-mode=importlib`）。运行特定测试子集时**务必覆盖**，否则严格模式可能干扰输出。

```bash
# ✅ 标准：运行完整单元测试套件（干净输出）
python3 -m pytest tests/unit/ -q --timeout=60 \
  --override-ini="addopts=" --continue-on-collection-errors --tb=no

# ✅ 带失败详情
python3 -m pytest tests/unit/ --timeout=60 \
  --override-ini="addopts=" --continue-on-collection-errors

# ✅ 运行单个测试文件
python3 -m pytest tests/unit/test_devtools_catalog.py -v \
  --override-ini="addopts=" --timeout=60

# ✅ 运行特定域的测试
python3 -m pytest tests/unit/organs/D-Gateway/ -v \
  --override-ini="addopts=" --timeout=60

# ❌ 禁止：不加 --override-ini 运行（可能被全局 addopts 干扰）
python3 -m pytest tests/unit/  # 缺少 --override-ini="addopts="
```

### 命名规范

- 测试文件：`test_{source_module}.py`（镜像源码路径）
- 测试类：`Test{ClassName}`（PascalCase）
- 测试方法：`test_{behavior}_{condition}`（snake_case）
- 示例：`test_fact_graph_returns_empty_on_missing_node`

### 约束

- **测试先行（TDD）**：测试必须在实现代码之前编写（Red → Green → Refactor）
- **慢测试标记**：耗时 > 1s 的测试必须标记 `@pytest.mark.slow`
- **真实依赖优先**：优先使用真实数据库 / 服务（Article IX），最小化 Mock
- **fixture 复用**：共享 fixture 放 `tests/fixtures/`，不在测试文件内重复定义
- **不修改 conftest.py** 的 `_restore_bos_root_and_graph_singleton` fixture——它保护全局单例不被测试污染

### conftest.py 全局行为

`tests/conftest.py` 自动执行：
1. 将项目根和各域 organs 路径加入 `sys.path`（支持遗留导入）
2. `autouse` fixture `_restore_bos_root_and_graph_singleton`：
   - 恢复 `os.environ["BOS_ROOT"]`
   - 恢复 `FactGraph` 单例
   - 恢复 `EmbeddingEngine._model` 单例

## 🔗 依赖关系

- **测试目标**：`nucleus/`, `organs/`, `docs/50-reference/52-devtools-catalog.md`
- **配置来源**：`pyproject.toml` → `[tool.pytest.ini_options]`
- **关联**：`tests/fixtures/` ← 被 `tests/unit/` 和 `tests/integration/` 使用
- **关联**：`tests/unit/test_devtools_catalog.py` → `docs/50-reference/52-devtools-catalog.md`

## ✅ 验证与测试

```bash
# 验证整体测试套件健康度
python3 -m pytest tests/unit/ -q --timeout=60 \
  --override-ini="addopts=" --continue-on-collection-errors --tb=no

# 检查收集错误（不运行测试）
python3 -m pytest tests/unit/ --collect-only \
  --override-ini="addopts=" --continue-on-collection-errors -q 2>&1 | tail -20

# 运行关键回归测试
python3 -m pytest tests/unit/test_devtools_catalog.py \
  tests/unit/test_version_consistency.py \
  -v --override-ini="addopts=" --timeout=60
```

## 📚 文档位置

- **测试套件说明**：`tests/README.md`
- **测试索引**：`tests/INDEX.md`
- **单元测试导航**：`tests/unit/AGENTS.md`
- **全局 fixtures**：`tests/conftest.py`
- **pytest 配置**：`pyproject.toml` → `[tool.pytest.ini_options]`

## 🔄 如何更新本文件

新增测试类型/目录时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate tests/AGENTS.md`
