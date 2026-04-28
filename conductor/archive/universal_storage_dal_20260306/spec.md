---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: 存储统一抽象与分布式架构演进 (Universal Storage DAL & Distributed Evolution)

## 1. 概述 (Overview)
随着 B-OS 演进至 Epoch Gamma 阶段并引入了多节点 P2P 联邦能力，现有的存储结构（如分散在 `D_Memory`, `D_Economy`, `D_Execution` 等处的多个 SQLite 文件及向量存储）逐渐暴露出物理位置耦合过深、难以透明扩展到真实分布式存储环境的问题。
本次架构升级旨在**通过架构师视角推演长期存储战略**，并全面实施**数据访问层 (DAL) 抽象与全量重构迁移**。系统中的所有存储类型（关系型 DB、键值/文档、向量索引、文件系统产物）将被统一包装为一层抽象接口，彻底屏蔽上层 Organs/Workers 对底层物理存储媒介的使用细节，为未来平滑切换至分布式 SQLite、NewSQL、KV集群或完全的 P2P 联邦存储铺平道路。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 长期架构推演与设计文档 (Architectural RFC & Design)
- **目标**: 编写详细的存储层重构提案 (RFC/ADR)。
- **内容**: 论证为什么需要通用 DAL，设计支持多模态分布式存储的模型（结合全息路由 `bos://storage/`），并给出未来引入真实分布式存储的路线图。

### 2.2 统一数据访问层抽象 (Universal Data Access Layer - DAL)
- **目标**: 建立一套不依赖于具体实现（如 SQLite 或本地 File API）的标准接口协议。
- **机制**:
  - 设计针对结构化关系的 `IRelationalProvider`。
  - 设计针对无模式数据的 `IKVProvider` / `IDocumentProvider`。
  - 设计针对大文件/产物的 `IBlobProvider`。
  - 设计针对向量检索的 `IVectorProvider`。
  - 上层建筑（器官与细胞）通过微内核的资源依赖注入获取 Provider，**严禁越权直连底层存储**。

### 2.3 物理数据重构与全量适配 (Full Migration & Refactoring)
- **目标**: 消除系统中的直接 DB 耦合，重构现有各个领域的数据访问模式。
- **机制**:
  - 全局重构所有存在 `sqlite3.connect` 等调用的模块（如 `PersistenceProvider`, `base_membrane.py`, `D_Memory` 等）。
  - 开发 `SQLiteRelationalPlugin` 和 `LocalBlobPlugin` 作为默认实现插件，无缝继承现有的数据。
  - 重组散落在各个器官 `data/` 目录下的碎片化文件管理逻辑，建立统一的系统级存储网关管理模式（屏蔽绝对路径和文件系统强绑定）。

## 3. 非功能需求 (Non-Functional Requirements)
- **健壮与解耦**: DAL 必须处理好底层的并发、重试、错误屏蔽（如封装特定的 DB 异常为通用的 StorageException），提供高度的内聚性。
- **低延迟约束**: 即便增加了抽象层，原本的高频调用（如 Traces, Logs 写入队列）仍需保证高并发性能。
- **架构纯洁性 (Rule-A)**: 代码彻底收敛，抹除各层重复的 Schema 管理代码，实现声明式的数据结构映射。

## 4. 验收标准 (Acceptance Criteria)
1. **架构文档产出**: 输出详尽的《B-OS 存储大一统与分布式演进白皮书》(RFC)。
2. **代码级去耦合**: 全局业务逻辑中（除底层插件驱动外），不再出现直接的 `sqlite3` 库引用或裸的 SQL 拼接暴露在器官层。
3. **无损迁移与全面连通**: 现有的所有核心测试（P2P 联通、FactGraph、Agent 派发与流转）在替换底层数据访问层后，功能依然完美联通可用。
4. **健壮性测试通过**: 提供新的针对 DAL 层的并发和异常边界测试用例。

## 5. 范围外 (Out of Scope)
- 实际部署一个真正的第三方分布式数据库集群（如真实的 Redis/etcd/TiDB 服务器集群）。本次 Track 的物理底座依然是以本机（如 SQLite/本地文件）作为插件承载，重点在于完成**架构接口和业务层的全量解耦改造**。
