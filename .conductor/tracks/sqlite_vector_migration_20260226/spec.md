---
Type: Document
Status: ACTIVE
Version: 1.0
Owner: '@System'
Created: 2026-02-26
Layer: L4
---

# 规范: RFC-028 语义内存 SQLite 化与性能加固

## 概述 (Overview)
本任务旨在将 SharedBrain 的语义向量缓存从庞大且缓慢的 `vectors.json` 迁移到结构化的 **标准 SQLite** 数据库。目标是实现毫秒级的加载与检索性能，降低内存占用，并确立 V5.2+ 时代的结构化记忆标准。

## 功能需求 (Functional Requirements)
- **SQLite 向量存储**:
    - 在 `07-memory/03-vector/embeddings.sqlite` 建立持久化存储。
    - 表结构需包含：
        - `path` (TEXT PRIMARY KEY): 唯一文件路径。
        - `content_hash` (TEXT): 增量索引校验。
        - `vector` (BLOB): BGE-M3 向量的二进制表示。
        - `metadata` (JSON): 包含 layer, pillar, title 等便于 SQL 检索的字段。
        - `usage_stats` (JSON): 追踪访问频率、最后点击时间。
- **自动迁移桥接 (Bridge)**:
    - 实现 `JsonToSqliteMigrator`，自动检测并摄取旧有的 `.brain/vectors.json`。
    - 在首次 `synapse build` 时无缝完成数据转换。
- **瞬时感知 (Flash Search)**:
    - 升级 `SemanticSovereigntyEngine`，将 I/O 耗时从秒级降低至 10ms 以内。
    - 支持增量更新，仅对 Hash 变化的文件调用 Ollama。

## 非功能需求 (Non-Functional Requirements)
- **架构一致性与品味**:
    - 严守 Ring Architecture，所有数据库操作需原子化。
    - 保持 Zero-Footprint 理念，优先使用标准库 `sqlite3`。
    - 代码需具备防御性，妥善处理并发读写竞态。

## 验收标准 (Acceptance Criteria)
- [ ] 成功从 JSON 迁移数据到 SQLite，且无精度损失。
- [ ] `./brain find` 响应速度提升 > 90%。
- [ ] 增量索引逻辑正常工作，文件变更后能准确更新对应向量。

## 超出范围 (Out of Scope)
- 引入复杂的专用向量数据库（如 Milvus/Chroma）。
- 实现 3D 视觉引力场的实时渲染（由 RFC-016 处理）。
