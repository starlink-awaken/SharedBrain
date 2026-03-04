# 规格说明 (Specification): SharedBrain B-OS 战略迭代与全域演进方案

## 1. 概述 (Overview)
本方案基于 2026-03-04 的架构审计报告，旨在通过系统性的重构与功能补齐，将 SharedBrain B-OS 从目前的“基础骨架”推向具备自愈、自进化能力的“数字生命体”。演进路径将严格遵循 Rule-A (对称美学) 与 Rule-R (能量守恒)，确保架构优雅且严谨。

## 2. 功能需求与演进策略 (Strategic Evolution)

### 2.1 底层清理与稳固 (P0: Foundation Hardening)
- **SSOT 归一化**: 物理消除 `nucleus/Z-Core/L0-Genome` 与 `nucleus/Z-Spore/dna` 的重复，通过软链接或只读映射建立唯一的基因真值源。
- **内脏归整**: 清理 `organs/` 下所有重复的 `D_` 目录，统一使用 `D-` 命名规范，并更新全量引用，消除“幻影器官”。

### 2.2 功能断层闭环 (P1: Loop Closure)
- **Symphony 物理闭环**: 实现 `D-Execution` 的 `structural_merger.py` (合并器器官)，支持基于 AST 的代码差异提取与冲突自动仲裁。
- **持久化状态机**: 将 `RoleRuntimeState` 升级为基于 SQLite 的持久化存储，确保系统重启后 Agent 的任务上下文、会话进度不丢失。

### 2.3 治理与性能优化 (P2: Governance Optimization)
- **法律精简 (Law Distillation)**: 将 90+ 条碎片化法律压缩为核心宪法+动态策略层，引入“规则缓存”降低 PreAudit 延迟。
- **物理 EU 映射**: 在 `BaseMembrane` 中引入真实的系统资源监控 (CPU/IO)，使能量代谢 (EU) 与物理开销挂钩。

### 2.4 长远愿景 (Long-term Vision)
- **初步自愈能力**: 系统监控审计链，能自动回滚非授权的 SACRED 路径篡改。
- **基因自动进化**: `D-Genesis` 能够自动从历史成功任务中提取“技能原型”并将其编码回 DNA。
- **全域分布式协同**: 重构 `URIRouter` 为分布式 DHT 或 Gossip 协议，支持跨节点的 `bos://` 透明寻址。

## 3. 审美与质量标准 (Aesthetics & Quality)
- **Rule-A (Symmetry)**: 保持器官间交互的对称性，所有跨膜调用必须经过标准化上报。
- **严谨意志**: 所有核心 DNA 变更必须附带形式化验证描述或详尽的契约测试。
- **代码整洁**: 消除所有硬编码路径，逻辑必须通过配置或环境解析器动态发现。

## 4. 验收标准 (Acceptance Criteria)
- 成功消除所有重复目录且系统通过 E2E 测试。
- 模拟 Daemon 崩溃重启，Agent 能够自动接续未完成的任务。
- 规则匹配性能提升 40% 以上。
- 交付包含“全域分布式”演进蓝图的技术白皮书。

## 5. 范围外 (Out of Scope)
- 具体的分布式集群部署实施（本 Track 仅负责架构设计与原型验证）。