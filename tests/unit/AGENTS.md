---
Type: ModuleNavigator
Layer: L2
Domain: tests
Module: unit
Status: ACTIVE
Updated: 2026-03-07
Authority: 3
Compiled-From: [tests/README.md, tests/conftest.py]
Keywords: [unit-tests, pytest, mirror, test-file, naming, coverage]
---

# 🔬 tests/unit/ — Unit Test Navigator

## ⚡ 快查

- 为 `organs/D-Foo/organs/bar.py` 写测试 → `tests/unit/organs/D-Foo/test_bar.py`
- 为 `nucleus/Z-Bar/organs/baz.py` 写测试 → `tests/unit/nucleus/Z-Bar/test_baz.py`
- 运行当前目录测试 → `python3 -m pytest tests/unit/ --override-ini="addopts=" -q`
- conftest fixtures → `tests/conftest.py`（根级）或就近 conftest.py

## 🗺️ 位置与职责

> `tests/unit/` 是单元测试根目录，**镜像源码目录结构**（`nucleus/` + `organs/`）。
> 每个源码模块对应一个 `test_{module_name}.py` 文件，保持一一映射关系。
> 包含针对文档文件的测试（`test_devtools_catalog.py`）。

## 📁 路由表

| 路径 | 职责 | 何时进入 |
|------|------|---------|
| `nucleus/` | 微内核层单元测试 | 修改 `nucleus/` 相关代码 |
| `nucleus/Z-Microkernel/` | 微内核核心测试 | Z-Microkernel 变更 |
| `nucleus/Z-Spore/` | Z-Spore 层测试 | Z-Spore 变更（权威层）|
| `organs/` | 各域器官测试 | 修改 `organs/` 域代码 |
| `organs/D-Gateway/` | 网关域测试（517 tests）| D-Gateway 变更 |
| `organs/D-Memory/` | 记忆域测试 | D-Memory 变更 |
| `organs/D-Logos/` | Logos 域测试 | D-Logos 变更 |
| `organs/D-Execution/` | 执行域测试 | D-Execution 变更 |
| `organs/D-Economy/` | 经济域测试 | D-Economy 变更 |
| `organs/D-Immunity/` | 免疫域测试 | D-Immunity 变更 |
| `organs/D-Genesis/` | 创世域测试 | D-Genesis 变更 |
| `organs/D-Excretion/` | 排泄域测试 | D-Excretion 变更 |
| `bin/` | bin/ 工具单元测试 | 修改 `bin/` 脚本 |
| `config/` | 配置模块测试 | 修改 `config/` 逻辑 |
| `domain/` | 域层抽象测试 | 域抽象变更 |
| `execution/` | 执行层测试 | 执行层变更 |
| `interfaces/` | 接口层测试 | 接口定义变更 |
| `membrane/` | Membrane 层测试 | Membrane 变更 |
| `M4/` | M4 里程碑测试 | M4 功能 |
| `test_devtools_catalog.py` | **⚠️ 受保护** — 验证 `52-devtools-catalog.md` 章节 | 修改 devtools 目录后必跑 |
| `test_version_consistency.py` | 版本一致性检查 | 版本号变更后 |
| `test_bos_dev.py` | B-OS 开发工具测试 | bos_dev 工具变更 |
| `test_dashboard_enhancement.py` | 仪表板增强测试 | 仪表板功能变更 |
| `test_role_soul.py` | 角色灵魂测试 | docs/archive/root_cleanup_20260428/SOUL.md / 角色系统变更 |
| `test_session_manager.py` | 会话管理测试 | 会话管理器变更 |
| `test_fact_graph.py` | 事实图测试 | FactGraph 变更 |
| `test_holo_memory_graph.py` | Holo 记忆图测试 | Holo 记忆系统变更 |
| `test_holographic_routing.py` | 全息路由测试 | 路由系统变更 |
| `test_distributed_routing.py` | 分布式路由测试 | 分布式路由变更 |
| `test_uri_router_token.py` | URI 路由器令牌测试 | URI 路由变更 |
| `test_workspace_manager.py` | 工作空间管理测试 | 工作空间管理器变更 |
| `test_cognitive_guardrails.py` | 认知护栏测试 | 认知护栏系统变更 |
| `test_autonomous_evolver.py` | 自主进化测试 | 自主进化系统变更 |
| `test_immunity_performance.py` | 免疫性能测试 | 免疫系统性能 |
| `test_traceability.py` | 可追溯性测试 | 追踪 / 溯源系统变更 |
| `test_true_genesis_loop.py` | 真创世循环测试 | 创世循环变更 |

## ✍️ 操作规范

### 命名规范

```
tests/unit/{source_path}/test_{module_name}.py
```

| 要素 | 规则 | 示例 |
|------|------|------|
| 文件名 | `test_{source_module}.py` | `test_fact_graph.py` |
| 测试类 | `Test{ClassName}` — PascalCase | `TestFactGraph` |
| 测试方法 | `test_{behavior}_{condition}` — snake_case | `test_query_returns_empty_on_missing_node` |

### 新增测试文件流程

1. **定位源码路径**：确认源码文件位置（如 `organs/D-Memory/organs/fact_graph.py`）
2. **创建镜像路径**：`tests/unit/organs/D-Memory/test_fact_graph.py`
3. **TDD 顺序**：先写失败测试（Red）→ 实现代码（Green）→ 重构（Refactor）
4. **使用共享 fixture**：从 `tests/fixtures/` 导入，不在文件内重复定义
5. **标记慢测试**：`@pytest.mark.slow`

### 约束

- **镜像结构**：`tests/unit/` 目录结构必须与源码结构一一对应
- **禁止跨域测试**：跨域交互测试放 `tests/integration/`，不放 `tests/unit/`
- **最小化 Mock**：优先使用真实对象；Mock 仅用于外部 I/O（网络、文件系统）
- **`test_devtools_catalog.py` 不可修改保护逻辑**：该测试是文档完整性的守护者

### 🚨 test_devtools_catalog.py — 关键守护测试

```python
# 此测试验证 docs/50-reference/52-devtools-catalog.md 包含以下精确章节：
# "## B-OS Runtime"
# "## Developer Tools"
# "## Governance Tools"
# "## Operations Tools"
```

修改 `52-devtools-catalog.md` 后**必须**运行：
```bash
python3 -m pytest tests/unit/test_devtools_catalog.py -v \
  --override-ini="addopts=" --timeout=60
```

## 🔗 依赖关系

- **测试目标**：`nucleus/`, `organs/`, `docs/50-reference/52-devtools-catalog.md`
- **依赖**：`tests/fixtures/`（共享 fixture）
- **依赖**：`tests/conftest.py`（全局 fixture、sys.path 注入）
- **被引用**：`tests/AGENTS.md`（上层导航）

## ✅ 验证与测试

```bash
# 运行所有单元测试（推荐：干净模式）
python3 -m pytest tests/unit/ -q --timeout=60 \
  --override-ini="addopts=" --continue-on-collection-errors --tb=no

# 运行 D-Gateway 域（517 tests，主力域）
python3 -m pytest tests/unit/organs/D-Gateway/ -v \
  --override-ini="addopts=" --timeout=60

# 运行关键守护测试
python3 -m pytest tests/unit/test_devtools_catalog.py \
  tests/unit/test_version_consistency.py \
  -v --override-ini="addopts=" --timeout=60

# 收集测试（不执行，验证结构）
python3 -m pytest tests/unit/ --collect-only \
  --override-ini="addopts=" -q 2>&1 | tail -5
```

## 📚 文档位置

- **父级导航**：`tests/AGENTS.md`
- **测试索引**：`tests/INDEX.md`
- **全局 fixtures**：`tests/conftest.py`
- **共享 fixtures**：`tests/fixtures/`
- **守护测试**：`tests/unit/test_devtools_catalog.py`

## 🔄 如何更新本文件

新增测试子目录时同步**路由表**；更新 `Updated:` 字段（`YYYY-MM-DD`）。
验证：`python3 organs/D-Logos/organs/context_compiler.py --validate tests/unit/AGENTS.md`
