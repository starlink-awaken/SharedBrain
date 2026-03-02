---
Type: Markdown
Status: Active
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
---

# SharedBrain 深度理解

## 文档结构

本文档提供了 SharedBrain 系统的深度理解，包括架构概览、核心组件详解、运行流程和导航指南。

## 文档索引

### 阶段 1：架构概览

- [architecture-overview.md](./architecture-overview.md) - 7-Chakra 微内核分形架构可视化
- [design-philosophy.md](./design-philosophy.md) - 设计哲学与核心公理

### 阶段 2：核心组件详解

- [component-z-spore.md](./component-z-spore.md) - Z-Spore 生命种子组件
- [component-z-core.md](./component-z-core.md) - Z-Core 绝对集权组件
- [component-z-microkernel.md](./component-z-microkernel.md) - Z-Microkernel 神经微内核
- [component-d-execution.md](./component-d-execution.md) - D-Execution 执行域
- [component-d-memory.md](./component-d-memory.md) - D-Memory 记忆域
- [component-d-economy.md](./component-d-economy.md) - D-Economy 能量域
- [component-d-immunity.md](./component-d-immunity.md) - D-Immunity 免疫域
- [component-d-genesis.md](./component-d-genesis.md) - D-Genesis 萌发域
- [component-d-excretion.md](./component-d-excretion.md) - D-Excretion 排泄域

### 阶段 3：运行流程

- [startup-flow.md](./startup-flow.md) - 系统启动流程
- [bos-uri-routing.md](./bos-uri-routing.md) - BOS-URI 全息路由机制
- [symphony-protocol.md](./symphony-protocol.md) - Symphony 协议多 Agent 协同

### 阶段 4：导航指南

- [navigation-files.md](./navigation-files.md) - 关键文件导航清单
- [quick-reference.md](./quick-reference.md) - 快速参考指南
- [further-exploration.md](./further-exploration.md) - 后续深入探索建议

## 快速开始

### 启动系统

```bash
python -m bin.bos_daemon.main
```

### 查看系统状态

```bash
./bin/bos status
```

### 查询文档

如果您是第一次阅读，建议按以下顺序：

1. 先阅读 [architecture-overview.md](./architecture-overview.md) 了解整体架构
2. 然后阅读 [design-philosophy.md](./design-philosophy.md) 理解设计哲学
3. 接着阅读您感兴趣的组件详解文档
4. 阅读 [startup-flow.md](./startup-flow.md) 了解系统如何启动
5. 阅读 [bos-uri-routing.md](./bos-uri-routing.md) 了解 URI 路由机制
6. 使用 [quick-reference.md](./quick-reference.md) 快速查阅常用命令

## 深入探索

如需更深入的理解，请参考 [further-exploration.md](./further-exploration.md) 中的探索建议。

## 适用场景

| 场景 | 建议文档 |
|------|----------|
| 了解整体架构 | architecture-overview.md, design-philosophy |
| 学习特定组件 | component-*.md |
| 理解数据流 | startup-flow.md, bos-uri-routing.md |
| 开发新 Agent/Tool | component-z-spore.md (原型库) |
| 系统调试 | quick-reference.md, further-exploration.md |

## 联系方式

如有问题或需要进一步帮助，请参考项目根目录的 SOUL.md 和 README.md。
