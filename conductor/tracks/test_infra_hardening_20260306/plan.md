---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 实施计划 (Implementation Plan): 测试基建加固与状态隔离

## Phase 1: 顶层测试沙盒构建 (Global Test Sandbox)
- [ ] Task: 在 `tests/conftest.py` 中创建全局 `autouse=True` 的 Pytest Fixture。
- [ ] Task: 在 Fixture 中利用 `tmp_path_factory` 动态生成虚拟项目根目录，并通过 `monkeypatch` 将其安全注入到 `os.environ["BOS_ROOT"]`。
- [ ] Task: 在虚拟目录中自动创建 B-OS 运行所需的默认标准子目录结构（如 `nucleus/Z-Microkernel/data`, `organs/D_Memory/data` 等）。
- [ ] Task: Conductor - User Manual Verification 'Phase 1: 顶层测试沙盒构建' (Protocol in workflow.md)

## Phase 2: 单例状态重置引擎 (Singleton Reset Engine)
- [ ] Task: 在 `conftest.py` 中编写 `reset_bos_singletons` Fixture。
- [ ] Task: 针对 `TraceProvider (Tracer)`、`SynapseRegistry` 和 `ExecutionCoordinator` 等强状态核心，强制重置其内存变量并重新调用 `_init_db()` 以绑定到新的虚拟路径。
- [ ] Task: 修复 `AsyncDBQueue` 的测试生命周期，确保在每个测试结束时执行 `queue.shutdown()` 并释放后台线程。
- [ ] Task: Conductor - User Manual Verification 'Phase 2: 单例状态重置引擎' (Protocol in workflow.md)

## Phase 3: 脆弱测试用例大扫除 (Flaky Test Cleanup)
- [ ] Task: 扫描并移除各个测试文件中手动使用 `tempfile` 修改 `BOS_ROOT` 的冗余代码（统一交由 `conftest.py` 管理）。
- [ ] Task: 替换所有使用 `:memory:` 作为 SQLite db_path 的用例，使其使用全局传入的 `tmp_path` 物理文件，防止并发空隔离问题。
- [ ] Task: 修复测试中的硬编码 Schema 路径寻找逻辑（例如 `test_role_storage.py` 中的 `roles_schema.sql` 回退路径错乱）。
- [ ] Task: Conductor - User Manual Verification 'Phase 3: 脆弱测试用例大扫除' (Protocol in workflow.md)

## Phase 4: 全量回归与内存泄漏排查 (Full Suite Verification)
- [ ] Task: 执行全量测试命令 `pytest tests/unit/`。
- [ ] Task: 定位并解决运行中产生的 `ResourceWarning: unclosed database`（追踪未正确 `.close()` 的 SQLite 句柄）。
- [ ] Task: 确保测试基线输出为 0 Failed，系统全域 100% 通过。
- [ ] Task: Conductor - User Manual Verification 'Phase 4: 全量回归与内存泄漏排查' (Protocol in workflow.md)
