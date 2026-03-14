---
Title: RFC 003 - Universal Storage Data Access Layer (DAL) & Distributed Evolution
Status: ACTIVE
Type: Architecture
Layer: L2
Owner: '@Architect'
Created: 2026-03-06
Authority: docs/AGENTS.md
Updated: '2026-03-14'
Summary: RFC proposing a universal data access layer to decouple storage consumers from physical engines.
Tags:
- architecture
- rfc
- storage
- dal
---

## 0. 形式化摘要 ≝

```logic
Document(RFC003UniversalStorageDAL) :
    Define(Goal)    : 提议以统一 DAL 解除应用层与底层存储引擎的物理绑定
    Define(Scope)   : PersistenceProvider 演进、分布式存储适配与跨节点持久化抽象
□ (RFC_003_Clear ↔ Readers_can_evaluate_the_case_for_a_universal_storage_contract)
Constraint: "[!!] RFCs must state motivation and proposal clearly without implying acceptance as current architecture"
```

## 🤖 AI Semantic Context

> **AI 指引**: 当任务涉及存储抽象、DAL 契约或分布式持久化演进路线时，可参考本 RFC。
>
> **使用时机**:
> 1. 分析单机 SQLite 绑定问题时
> 2. 讨论未来分布式存储演化路径时
>
> **禁止行为**:
> - 不要把 RFC 提案内容直接当作当前已实现的持久化架构

# 1. 摘要 (Summary)
SharedBrain B-OS 在 Epoch Gamma 阶段正式确立了多节点 P2P 联邦网络（Synapse Link）。然而，目前的持久化系统严重依赖分散各处的单机 SQLite 实例（由 `PersistenceProvider` 提供基础包装），这种高度物理耦合阻止了我们无缝挂载真正的分布式数据库引擎（如 TiDB, Redis Cluster, 或 rqlite）。
本提案（RFC-003）详细阐述了**通用数据访问层 (Universal DAL)** 的设计。通过引入统一接口契约，切断应用层代码与底层存储引擎的物理绑定，支持在未来无损演进为全分布式存储。

# 2. 动机 (Motivation)
目前代码库中存在大量类似以下的硬编码：
```python
import sqlite3
db_path = os.path.join(os.environ.get("BOS_ROOT", "."), "organs/D-Memory/data/fact_graph.db")
conn = sqlite3.connect(db_path)
```
**问题点：**
1. **测试困难**：很难将所有的 DB 切换为内存模式。
2. **集群限制**：在跨机联邦（Phase 2/3）时，我们只能通过 HTTP API 透传，节点本身无法作为集群的一员直接读写分布式存储。
3. **架构污染**：违反了 Rule-A（纯粹性），器官层不仅关心业务，还关心数据库锁（RWLock/WAL）与连接池。
4. **扩展性极差**：未来若要引入高速缓存（RedisKV）或海量长文本存储（S3/MinIO/Blob），目前的底盘必须被推倒重来。

# 3. 架构设计 (Design)

我们将采取 **"Facade Pattern + Strategy Pattern"** 的融合架构。

## 3.1 核心抽象接口 (Interfaces)
位于 `nucleus/Z-Microkernel/interfaces/storage/`：

- **`IStorageProvider`**: 基础驱动接口，管理连接生命周期与健康检查。
- **`IRelationalProvider`**: 核心 SQL 驱动，屏蔽 Dialect（方言），只抛出标准化泛型异常 `StorageException`。
- **`IKVProvider`**: 针对高速键值对（例如配置、分布式锁）。
- **`IBlobProvider`**: 处理大型二进制或非结构化文件。

## 3.2 自定义异常集 (Custom Exceptions)
不再抛出 `sqlite3.OperationalError`。我们将建立 `nucleus/Z-Microkernel/engine/storage_exceptions.py`：
- `StorageConnectionError`
- `EntityNotFoundError`
- `TransactionFailedError`

## 3.3 第一阶段实现 (Phase 1 Implementations)
为保持向前兼容与平滑迁移，首先提供以下适配器插件：
- **`SQLiteRelationalPlugin`**: 封装旧版的 `PersistenceProvider`。
- **`LocalFSBlobPlugin`**: 封装本地 `os.path` 读写。
这些插件会在系统启动阶段（`bootloader.py`）被统一注册到微内核的 `ResourceLocator` 中。

## 3.4 路由分发 (The Storage Router)
业务层不再关心存储引擎类别，而是使用 `StorageRouter.get_connection("d-memory")`。微内核将根据注册表（可动态注入）返回相应的 `IRelationalProvider` 实例。

# 4. 迁移路径 (Migration Path)
1. **接口定义**：实现 `interfaces/storage/` 下的协议契约。
2. **底层插件实现**：开发并测试 `SQLiteRelationalPlugin`。
3. **分域重构**：逐个替换 `D-Economy`, `D-Memory`, `D-Execution` 的裸 sqlite 调用。
4. **清除旧代码**：移除旧的 `PersistenceProvider` 对业务层的直接暴露，收敛为内部实现细节。

# 5. 远景推演 (Long-Term distributed Evolution)
一旦所有组件切换为统一的 DAL 接口：
- **Raft 集群支持**：只需开发 `RqliteProvider` 插件，无需修改业务层的一行代码即可将 SharedBrain 转变为强一致性的主从架构。
- **混合云支持**：`IBlobProvider` 可以平滑切换为 `S3BlobProvider`，将所有执行产生的 Artifact 自动上传到云端。
- **跨界锁**：`IKVProvider` 借助 Redis，可实现跨服务器物理节点的全局互斥锁。
