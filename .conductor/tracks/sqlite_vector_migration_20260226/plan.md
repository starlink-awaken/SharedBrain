---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-26
Layer: L4
---

# 实施计划: RFC-028 语义内存 SQLite 化

## Phase 1: 存储层构建与架构适配
- [ ] Task: 在 `07-memory/03-vector/` 初始化 `embeddings.sqlite`。
- [ ] Task: 编写 `VectorStoreManager` 核心类，实现 TDD 增删改查。
- [ ] Task: Conductor - User Manual Verification 'Storage Layer' (Protocol in workflow.md)

## Phase 2: 迁移逻辑与引擎集成
- [ ] Task: 实现 `JsonToSqliteMigrator` 自动迁移桥接。
- [ ] Task: 升级 `SemanticSovereigntyEngine` 使用新数据库后端。
- [ ] Task: 在 `synapse.py` 的 build 流程中注入迁移触发器。
- [ ] Task: Conductor - User Manual Verification 'Migration & Integration' (Protocol in workflow.md)

## Phase 3: 性能加固与环境清理
- [ ] Task: 执行性能基准测试（JSON vs SQLite 检索对比）。
- [ ] Task: 实现增量更新逻辑的稳健性校验。
- [ ] Task: 彻底下线并物理删除 `.brain/vectors.json` 缓存文件。
- [ ] Task: Conductor - User Manual Verification 'Performance & Hardening' (Protocol in workflow.md)
