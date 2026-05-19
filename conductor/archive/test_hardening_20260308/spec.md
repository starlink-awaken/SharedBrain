---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: 测试基建加固与系统功能闭环 (Test Hardening & Functional Closure)

## 1. 概述 (Overview)
随着 B-OS 进入多节点分布式阶段，现有的测试套件表现出严重的环境耦合与状态污染问题（如 `DiskQuotaExceededError` 和单例残留）。同时，核心领域器官中仍存在关键的逻辑残差（TODOs）。本 Track 旨在通过构建严格的测试隔离沙盒，彻底消除 Flaky Tests，并同步完成意图分解、代码感知等核心逻辑的“最后一公里”实装。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 测试沙盒与隔离 (Test Sandbox & Isolation)
- **虚拟根目录**: 强制所有测试在独立的 `tmp_path` 下运行，通过全局 Fixture 注入 `BOS_ROOT`，杜绝测试修改真实开发环境数据。
- **状态重置引擎**: 实现自动化的单例重置机制（针对 `Tracer`, `SynapseRegistry`, `ExecutionCoordinator`），确保用例间的完全独立。
- **持久化标准化**: 移除测试中所有 `:memory:` SQLite 连接，统一使用物理临时文件，以支持并发下的 schema 验证。

### 2.2 核心逻辑补全 (Functional Closure)
- **意图分形分解 (D_Execution)**: 实现 `MetaEvolveEngine.breakdown_vision_to_symphony()`，支持将“Vision”级指令递归展开为 Symphony 协议任务流。
- **代码符号感知 (Kernel Gateway)**: 实现基于 AST 的轻量级符号检索接口，供 Worker 准确识别项目结构。
- **内存索引优化 (D_Memory)**: 补全 `role_manager.py` 中的角色索引逻辑，提升大规模角色查询性能。

## 3. 非功能需求 (Non-Functional Requirements)
- **测试稳定性**: 全量测试（Unit + Integration）通过率必须达到 100%。
- **无残留**: 解决 `ResourceWarning`，确保所有数据库连接和线程在测试结束后正确关闭。

## 4. 验收标准 (Acceptance Criteria)
1. 执行 `pytest tests/` 无 Collection Errors 且全部通过。
2. 演示一个 Vision 指令被自动拆解并指派给不同 Worker 的完整链路。
3. 验证 `BOS_ROOT` 指向的临时目录在测试结束后可安全清理。

## 5. 范围外 (Out of Scope)
- 大规模的 UI/UX 更改（已在 CLI Enhancement Track 完成）。
- 对 P2P 网络协议层进行破坏性重构。
