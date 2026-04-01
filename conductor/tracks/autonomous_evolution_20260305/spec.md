---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# 规格说明 (Specification): 全域自主演化与知识图谱强化

## 1. 概述 (Overview)
本 Track 旨在将 SharedBrain B-OS 从“被动维护”推向“主动演化”。我们将通过三大支柱——自主演化闭环（Genesis Recursion）、结构化事实图谱（Structured Blackboard）和分布式 P2P 神经网络（P2P Neural Net），让系统具备自我优化、深度逻辑推理和算力边界扩张的能力。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 智能进化层：真·循环演化 (Genesis Recursion)
- **目标**: 实现“系统自我编写并替换代码”的闭环。
- **机制**: 
  - 启动 `AutonomousEvolver` 后台任务，定期从 `B-OS Arena` 提取失败案例或低分案例。
  - 调用 LLM 生成优化后的 `Archetype`。
  - **动态演化门控**: 
    - 低 TL 变更 (<3): @Devil 自动审计后执行热覆盖。
    - 高 TL 变更 (>=3): 放入 Staging，弹出 TUI 通知由 @Prime 授权。

### 2.2 记忆深度层：结构化事实图谱 (Structured Blackboard)
- **目标**: 用“事实图谱”取代目前的“纯文本/向量块”。
- **技术栈**: 基于 SQLite JSON1 + Recursive CTE。
- **功能**:
  - **Entity-Relation 存储**: 记录 `(Subject, Predicate, Object)`。
  - **逻辑推理接口**: 允许 Agent 查询“与 X 相关的三层依赖实体”。
  - **Holographic Sync**: 确保图谱事实能跨节点同步。

### 2.3 物理扩张层：多脑 P2P 协议 (P2P Neural Net)
- **目标**: 实现真正的多节点能力撮合与负载均衡。
- **功能**:
  - **服务自动发现 (mDNS/Gossip)**: 节点上线自动广播自己的 Capabilities。
  - **透明任务外包**: 当本地 EU 紧张或 CPU 繁忙时，`Router` 自动根据负载将 `bos://` 调用转发至空闲节点。

## 3. 验收标准 (Acceptance Criteria)
- **演化验证**: 启动演化任务，观察到一个旧器官的代码通过了 `Arena` 并在不中断 Daemon 的情况下完成了物理替换。
- **记忆验证**: 执行复杂的 SQL 递归查询，能正确返回知识图谱中的多层关联事实。
- **分布式验证**: 启动双节点，关闭 A 节点的本地 LLM 支持，发起大模型调用请求，验证其是否透明转发至 B 节点并成功返回。

## 4. 范围外 (Out of Scope)
- 不涉及公网环境下的高强度加密传输（本期仅限受信局域网/内网环境）。
- 不涉及大规模分布式数据库的分片存储。
