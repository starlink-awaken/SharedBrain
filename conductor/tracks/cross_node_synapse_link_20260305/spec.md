---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: 跨机突触联动 (Cross-Node Synapse Link)

## 1. 概述 (Overview)
随着 B-OS 内部微内核架构、事实图谱 (FactGraph) 与演化机制的成熟，当前系统已被证明能在单节点环境中实现深度的“意图-执行”闭环。本 Track 将打破物理节点的限制，利用 `D-Gateway` 与 P2P Neural Net 的能力，实现在局域网或广域网中多台设备（机器）间通过 `bos://` 协议相互感知与协同，从而完成真正的**分布式数字生命蜂群协作**。

## 2. 核心功能需求 (Functional Requirements)

### 2.1 分布式节点发现与握手 (P2P Discovery)
- **目标**: 自动在同一局域网（或指定对等网络）内发现其他活跃的 B-OS 节点。
- **机制**:
  - `D-Gateway` 中引入 UDP 广播或 mDNS 机制寻找节点。
  - 发现后执行 "Soul Handshake (灵魂握手)"，双方交换节点 ID、状态、能力清单和可用的 Worker。
  - 成功握手后，在本地的分布式路由表中注册该远程节点。

### 2.2 跨节点任务调度 (Cross-Node Task Routing)
- **目标**: 当本地 `CapabilityMatcher` 发现本地缺乏某种能力（例如本地没有可用的大显存 GPU 跑某个专用模型），能够通过 `bos://` 将任务推送到具有该能力的远程节点执行。
- **机制**:
  - `ArterialOrchestrator` 调度时，若本地匹配失败，查询全局路由表。
  - 包装 IntentParticle 与相关 payload 通过 HTTP/RPC 协议穿透 `D-Gateway` 发送到目标节点。
  - 远程节点以异步方式接纳并返回执行句柄 (Task Handle)。

### 2.3 事实图谱联合 (FactGraph Federation)
- **目标**: 实现不同节点间的任务产物（Artifacts）与经验（Experiences）的跨界可见性。
- **机制**:
  - 提供远程读取接口 `bos://<remote-node>/memory/fact_graph`。
  - 允许主导节点通过 `Symphony Master` 将远程子任务的输出提取并写入自己的事实图谱。

### 2.4 安全与鉴权边界 (Security & Authentication)
- **目标**: 防治恶意节点接入。
- **机制**:
  - 在 `D-Immunity` 及 `D-Gateway` 中强化 `Soul Token` 鉴权。
  - 只有在初始握手时提供了匹配的环境密钥 (Cluster Key) 才能相互通信。

## 3. 验收标准 (Acceptance Criteria)
1. **启动测试**: 在同一机器的两个不同端口启动两个 B-OS Daemon 实例（模拟不同机器），它们应能自动发现彼此。
2. **任务分发**: 在节点 A 发起一个愿景，但明确要求使用仅注册在节点 B 上的特殊 Capability。验证节点 A 能否成功把任务发给节点 B，并拿到节点 B 生成的产物。
3. **图谱沉淀**: 验证跨机执行产生的 Artifact 是否能通过 `record_artifact` 被成功查询并在主节点的生命周期中闭环。

## 4. 范围外 (Out of Scope)
- 大规模广域网下的 NAT 穿透。本期重点为局域网或有直连 IP 的集群环境。
- 全局分布式存储（如 Raft 同步所有 SQLite）。我们采用的是松耦合的“联邦”模式，而非强一致的分布式数据库。
