---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Track: Omni-Sovereign Swarm & Proactive Healing (TRK-024-EVO)

## Overview
SharedBrain 目前的自愈能力（AutoHealer）局限于本地节点。本 Track 旨在将其联邦化，通过 P2P 网络实现跨节点的主动故障感知与协同自愈。当一个节点发现重复失败模式时，它可以向联邦广播“免疫补丁”或请求周边节点的“架构算力”进行联合诊断。

## Functional Requirements
### 1. 分布式免疫探针 (Proactive Probes)
- 实装 `SwarmHealer` 协议，支持节点间交换 `FailurePattern` (创伤记忆)。
- 建立“全域故障热力图”数据交换。

### 2. 跨节点补丁分发 (Immunity Distribution)
- 当一个节点成功自愈后，将补丁作为 `Fact` 广播至联邦。
- 其他节点接收到相似 `FailurePattern` 时，优先匹配联邦补丁库。

### 3. 协同诊断 (Swarm Deliberation)
- 当本地 `@Devil` 或 `@Sage` 推理能力不足时，通过 `bos://gateway/p2p/call` 请求远程节点的委员会角色参与审议。

## Acceptance Criteria
- [ ] 节点 A 模拟逻辑故障，节点 B 感知到故障并生成诊断建议。
- [ ] 联邦内至少两个节点能就同一个 RFC 提案完成跨节点加权投票。
- [ ] 补丁信息能通过 `FactGraph` 的 CRDT 机制实现全局最终一致。
