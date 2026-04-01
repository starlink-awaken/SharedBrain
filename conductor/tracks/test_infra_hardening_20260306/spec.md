---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 规格说明 (Specification): 测试基建加固与状态隔离 (Test Infrastructure Hardening)

## 1. 概述 (Overview)
当前 SharedBrain B-OS 的单元测试在单独运行时通过率 100%，但在全量执行时由于全局单例（Singletons）的生命周期污染和环境变量（`BOS_ROOT`）的跨测试泄漏，导致近百个用例失败。本 Track 旨在重构测试基础设施，实现绝对的测试沙盒隔离，使全量测试跑通率恢复至 100%。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 全局运行环境隔离 (Global Test Sandbox)
- **BOS_ROOT 劫持**: 在 `conftest.py` 中创建顶层 Fixture，利用 Pytest 的 `tmp_path` 为每一个独立的测试函数（或类）生成专属的虚拟 `BOS_ROOT`。
- **配置覆盖**: 通过 `monkeypatch` 确保所有子系统在寻找数据库和配置文件时，自动路由到当前的虚拟路径。

### 2.2 单例生命周期重置 (Singleton Lifecycle Management)
- **状态清理器**: 在 `conftest.py` 中实现统一的 Singleton 清理逻辑。在每个测试开始前/结束后，强制重置核心器官（如 `ExecutionCoordinator`, `FactGraph`, `EnergyLedger`, `SynapseRegistry`, `Tracer`）的内部状态和数据库连接，释放已关闭的 SQLite 句柄。

### 2.3 临时物理数据库管理 (Tmp Path Database)
- **规避内存库陷阱**: 废弃在部分测试中强行注入的 `:memory:` SQLite 模式。统一让单例在 `tmp_path` 生成真实的物理 `.db` 文件，以真实模拟并发、WAL 模式和文件锁，测试完成后由 Pytest 自动销毁文件。

## 3. 验收标准 (Acceptance Criteria)
- **全量无污染**: 执行 `pytest tests/unit/` 必须实现 100% Pass，无任何因为文件占用、数据库表不存在、或遗留数据导致的断言失败。
- **无资源泄漏警告**: 消除测试输出中常见的 `ResourceWarning: unclosed database in <sqlite3.Connection object>` 警告。
- **生产代码零破坏**: 生产环境的代码架构（如全局导出 `Ledger` 的形式）不发生破坏性重构，修改尽最大限度收敛在 `tests/` 目录下。

## 4. 范围外 (Out of Scope)
- 编写全新的业务测试用例（仅修复现有用例的运行环境）。
- 重构复杂的生产环境多线程/异步锁（除非它们是导致测试挂起的直接元凶）。