---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# OpenViking: AI Agent 的上下文数据库

链接: https://zhuanlan.zhihu.com/p/2019757186197254679

## 项目概述

OpenViking 是由 **ByteDance 火山引擎 Viking 团队**开源的专为 AI Agent 设计的上下文数据库（Context Database）。

## 核心创新

### 文件系统范式

不同于传统方案将数据分散在向量库、KV存储和代码库中，OpenViking 创新性地引入了**"文件系统范式"**：

- 将 Agent 的三大核心要素统一映射为虚拟文件系统中的目录与文件
- **记忆 (Memory)**
- **资源 (Resource)**
- **技能 (Skill)**

通过标准的 `viking://` 协议进行统一寻址与管理。

## 技术架构

### 目录递归检索策略

OpenViking 摒弃了传统 RAG 扁平化的向量存储模式，转而采用**目录递归检索策略**（Directory Recursive Retrieval）。

**优势**:
- 结合目录结构的层级上下文信息
- 结合向量语义检索
- 大幅提升检索的全局性和准确性

### L0/L1 压缩

为了解决大模型 Context Window 的限制与 Token 成本问题，OpenViking 设计了：
- **L0 (Abstract)**: 抽象层压缩
- **L1 (Overview)**: 概览层压缩

---

**开发者**: ByteDance 火山引擎 Viking 团队
**发布时间**: 2026年1月5日
**GitHub**: 18.5k+ Star（不到三个月）
**版本**: 8个版本迭代，50+ 贡献者

**标签**: #Context #Agent #数据库 #字节跳动
**收集时间**: 2026-03-25
