---
title: Glossary — 术语表
domain: docs
layer: documentation
status: active
Authority: docs/AGENTS.md
---

# Glossary — 术语表

## 核心概念

| 术语 | 英文 | 定义 |
|------|------|------|
| **B-OS** | Bio-inspired Operating System | SharedBrain 的核心操作系统，模拟生物有机体 |
| **docs/archive/root_cleanup_20260428/SOUL.md** | System Operating Universal Law | 系统宪法，定义不可违反的物理法则 |
| **Epoch** | — | 系统演化纪元（当前：Omega） |
| **Phase** | — | 当前阶段（Federated Sovereignty） |
| **Domain Organ** | — | 业务域，系统的功能器官（共 12 个） |
| **Nucleus** | — | 核心层，包含微内核、法律层、基因组 |
| **Z-Microkernel** | — | 微内核，负责 URI 路由和事件总线 |
| **Z-Core** | — | 法律层，定义宪法规则和 BaseMembrane |
| **Z-Spore** | — | 基因组层，定义原型和身份 |
| **BaseMembrane** | — | 所有 Organ 的基类，强制继承 |
| **bos://** | B-OS URI | 统一资源标识符，用于跨域调用 |
| **URI Router** | — | 微内核中的路由器，解析 bos:// 调用 |
| **EventBus** | — | 事件总线，异步发布-订阅消息 |
| **Synapse** | — | 连接器，Organ 之间的通信桥梁 |
| **Chakra** | — | 7-Chakra 微内核设计中的能量中心 |

## 架构术语

| 术语 | 定义 |
|------|------|
| **Layer Arrow** | 层级依赖方向：organs → microkernel → core → spore |
| **Topology Violation** | 违反层级依赖的导入 |
| **Frontmatter** | `.py` 文件顶部的 YAML 元数据块 |
| **Symlink Alias** | `D_*` → `D-*` 的下划线别名（Python 导入兼容） |
| **Federation** | 多节点 P2P 协作能力 |
| **Consensus** | 多 Agent 共识决策机制 |
| **DurableMessageBridge** | 持久化消息桥梁 |
| **Control Plane** | 控制面，负责策略执行和角色门禁 |

## 开发术语

| 术语 | 定义 |
|------|------|
| **Ruff** | Python linter，替代 flake8/pylint |
| **Metadata Audit** | `bin/metadata_audit.py --strict` 拓扑验证 |
| **Pulse** | `bos pulse` 系统实时事件流 |
| **Pre-commit hooks** | Git 提交前自动检查 |
| **TDD** | Test-Driven Development，测试驱动开发 |
| **RFC** | Request for Comments，变更提案 |
| **ADR** | Architecture Decision Record，架构决策记录 |
