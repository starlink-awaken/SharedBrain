---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# BOS-URI 全息路由机制

## URI 格式

### 标准格式

```
bos://{Ring}/{Domain}/{Organ}:{Interface}
```

### 环层级说明

| 环 | 范围 | 说明 |
|---|----|------|
| Ring 0 | 核心公理 | 系统的绝对集权区 |
| Ring 1 | 战略意图 | 意图和愿景 |
| Ring 2 | 法律协议 | 治理和规范 |
| Ring 3 | 功能实现 | 各个 D-Domains |
| Ring 4 | 运营数据 | 执行数据、日志等 |
| Ring 5 | 存档数据 | 长期存储的知识 |

### Domain 说明

| Domain | 说明 |
|--------|------|
| sys | 系统级资源 |
| l4 | L4-Law (法律层) |
| l3 | L3 (功能实现层) |
| l2 | L2-Law (法律层) |
| l1 | L1-Intent (意图层) |
| l0 | L0-Genome (基因层) |

### Organ 说明

D-Domains 提供的器官，如 agent, tool, execution, microkernel

### Interface 说明

具体的操作接口

## 支持资源类型

| 资源类型 | URI 前缀 | 示例 |
|-----------|---------|------|
| Agent Workers | `agent` | `bos://agent/kiro-cli/start` |
| CLI Tools | `tool` | `bos://tool/docker/ps` |
| Execution | `execution` | `bos://execution/status` |
| Microkernel | `microkernel` | `bos://microkernel/gateway` |

## 路由示例

### Agent 调用

```
bos://agent/kiro-cli/start
```

路由到 `D-Execution.URIRouter`，然后到 `D-Execution.AgentOrchestrator.start_agent()`

### Tool 调用

```
bos://tool/docker/ps
```

路由到 `D-Execution.URIRouter`，然后到 `D-Execution.ToolDispatcher.call()`

### 系统状态查询

```
bos://execution/status
```

路由到 `D-Execution.URIRouter`，返回执行系统状态

## 总结

BOS-URI 实现了统一的全息拓扑路由，所有资源都通过统一的 URI 格式访问。
