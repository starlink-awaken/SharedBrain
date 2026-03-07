---
Type: Index
Status: ACTIVE
Layer: L4
Summary: API documentation section index — BOS capabilities catalog and NKS neural knowledge store API reference
Updated: '2026-03-07'
Authority: docs/AGENTS.md
---

# API 文档 (API Reference)

本层包含 SharedBrain B-OS 对外暴露的 API 和能力目录的完整参考文档。

**目标受众**: 开发者、系统集成者、Synapse 扩展开发者

## 本节文档

| 文件 | 描述 |
|------|------|
| [60-bos-capabilities-catalog.md](60-bos-capabilities-catalog.md) | BOS 能力目录——所有注册 Worker 能力、Synapse 接口和 `bos://` URI 路由规则 |
| [61-nks-api-reference.md](61-nks-api-reference.md) | NKS API 参考——Neural Knowledge Store 语义搜索、存储和检索接口文档 |

## 快速参考

### BOS-URI 协议
```
bos://domain/resource/action
bos://node-{node_id}/domain/resource/action   # 跨节点
```

### 核心接口
- **ISynapseWorker**: `describe()` / `accept(envelope)` / `heartbeat()` — 见 [05-agents.md](../00-overview/05-agents.md)
- **NKS**: 语义检索、向量存储 — 见 [61-nks-api-reference.md](61-nks-api-reference.md)
- **UnifiedMemoryAPI**: KV + 向量 + 图谱并行查询

## 相关文档

- [Agent 架构](../00-overview/05-agents.md) — ISynapseWorker 接口规范
- [架构文档](../20-architecture/) — 系统整体架构
- [用户指南](../30-user-guides/) — 操作手册

---

**维护者**: 架构团队 | **更新频率**: API 变更时
