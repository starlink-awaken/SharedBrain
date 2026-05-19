---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# ADR-0002: State Management Abstraction (IStateBackend Protocol)

**状态:** Accepted  
**日期:** 2026-02-20  
**作者:** @Architect

## 背景

B-OS需要支持多种部署环境：
- 单节点开发：SQLite足够
- 生产部署：PostgreSQL提供ACID
- 边缘计算：嵌入式RocksDB
- 联邦节点：分布式DHT

硬编码SQLite导致扩展困难。

## 决策

定义**IStateBackend Protocol**，抽象状态存储：

```python
class IStateBackend(ABC):
    @abstractmethod
    async def get(self, key: str) -> State | None: ...
    
    @abstractmethod
    async def set(self, key: str, state: State) -> None: ...
    
    @abstractmethod
    async def watch(self, keys: list[str]) -> AsyncIterator[State]: ...
```

### 实现矩阵

| 实现 | 场景 | 特性 |
|------|------|------|
| InMemoryStateBackend | 测试/开发 | 快速，非持久 |
| SQLiteStateBackend | 单节点 | 零配置，文件级 |
| PostgreSQLStateBackend | 生产 | 并发，复制 |
| EncryptedStateBackend | 隐私 | 端到端加密 |
| DistributedStateBackend | 联邦 | CRDT合并 |

## 影响

### 正面影响

- ✅ 测试使用InMemory后端，速度提升10x
- ✅ 生产环境切换存储无需代码改动
- ✅ 加密层可透明叠加
- ✅ 联邦部署支持无冲突复制

### 负面影响

- ⚠️ 异步接口强制全链路async
- ⚠️ 序列化开销（State对象<->JSON）

## 替代方案

### ORM (SQLAlchemy)

**拒绝原因**: 过度抽象，性能不可控，迁移复杂

### Key-Value Store (Redis)

**拒绝原因**: 需要额外进程，边缘场景不适用

## 参考

- [IStateBackend Interface](../../nucleus/Z-Microkernel/interfaces/state_backend.py)
- State Management Guide
