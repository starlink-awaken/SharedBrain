---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Swarm Gene Exchange (Collective Evolution)

## Overview
Enable SharedBrain B-OS nodes to share autonomously distilled logic (Archetypes) across the P2P network. This transforms individual node learning into a collective evolutionary process, where successful traits (genes) are propagated via a trust-aware Gossip protocol.

## Functional Requirements
- **GenePackage Standard**: 
    - Implement a container format that bundles the `.py` source code, its original `FactGraph` context, and basic validation metadata.
- **Gossip Push Protocol**:
    - Trigger: When `SporeDistiller` (TRK-025) successfully commits a high-utility archetype.
    - Action: Broadcast the `GenePackage` to all known peers with a Reputation Score > 0.7.
- **Trust-Auto-Load Engine**:
    - Receiver logic: Verify the sender's reputation in `ReputationLedger` (TRK-034).
    - If Score > 0.8: Automatically run `SecuritySanitizer` (TRK-032) and trigger `HotLoader` (TRK-026) + `InstanceSurgeon` (TRK-027).
    - If 0.5 < Score <= 0.8: Submit to `CommitteeHall` for deliberation.
    - If Score <= 0.5: Silently drop the package.
- **Gene Flow Visualization**:
    - Integrate with the TUI Dashboard to show inbound/outbound gene synchronization events.

## Non-Functional Requirements
- **Atomic Persistence**: Incoming genes must be written to `nucleus/Z-Spore/archetypes/cells/` atomically.
- **Bandwidth Efficiency**: Packages should be compressed and limited to <50KB.

## Acceptance Criteria
- [ ] Node A distills a new skill; Node B receives and automatically reloads it without restart.
- [ ] Malicious or low-reputation nodes are blocked from injecting code.
- [ ] TUI shows "Gene Received: [Module Name]" notifications.

## Out of Scope
- Full IPFS-style content addressing (postponed to next epoch).
- Inter-node state migration (live objects stay local).
