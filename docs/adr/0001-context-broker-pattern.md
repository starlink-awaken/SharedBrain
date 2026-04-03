# ADR-0001: Context Broker Pattern (bos:// URI Routing)

**状态:** Accepted  
**日期:** 2026-01-15  
**作者:** @Prime

## 背景

在B-OS早期架构中，organ之间的直接导入导致了严重的层违规：
- D-Execution直接导入D-Memory
- D-Governance耦合D-Immunity
- 测试难以隔离，循环依赖频繁

需要一种解耦机制，让organs能够通信而不破坏架构层次。

## 决策

采用**Context Broker Pattern**，通过`bos://` URI进行路由：

```python
# 旧方式 - 层违规
from organs.D_Memory.organs.store import MemoryStore

# 新方式 - 通过broker路由
result = await broker.call("bos://D-Memory/store/get", {"key": "..."})
```

### 核心组件

1. **URI Scheme**: `bos://{domain}/{resource}/{action}`
2. **Broker**: 中央路由协调器
3. **Membrane**: 边界封装层
4. **Resolver**: URI到实现的映射

## 影响

### 正面影响

- ✅ 层违规从50个降至0
- ✅ 测试可mock broker，实现完全隔离
- ✅ 支持运行时插件替换
- ✅ 联邦部署时跨节点路由自然延伸

### 负面影响

- ⚠️ 函数调用变为异步，增加复杂度
- ⚠️ 性能开销（约5-10%）
- ⚠️ 调试堆栈更深

### 缓解措施

- 热点路径使用`@lru_cache`缓存
- 提供`broker.call_sync()`同步包装（仅测试使用）
- 增强日志记录完整调用链

## 替代方案

### 直接依赖注入

**拒绝原因**: 仍需编译时依赖，无法解决循环依赖

### gRPC/HTTP API

**拒绝原因**: 过度设计，增加部署复杂度，延迟更高

### 消息队列（Redis/RabbitMQ）

**拒绝原因**: 引入外部依赖，与单节点部署冲突

## 实施

- [x] 设计 bos:// URI 规范
- [x] 实现 BaseMembrane 基类
- [x] 创建 URIResolver
- [x] 迁移所有9个organs
- [x] 架构CI检查防止回退

## 参考

- [BOS URI Specification](../../docs/60-api/bos-uri-spec.md)
- [Migration Guide](../../docs/40-operations/broker-migration.md)
- [PR #123: Implement Context Broker](https://github.com/starlink-awaken/SharedBrain/pull/123)
