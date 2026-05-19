---
Type: Document
Status: ACTIVE
Authority: conductor/AGENTS.md
---
# Specification: Epoch Zeta+3: Multi-Domain Refactor & Swarm Sync (TRK-034-EVO)

## Overview
Perform deep architectural remediation and foundational swarm expansion. This track targets three critical areas identified in the Review: the circular dependencies in `D_KnowledgeIntegration`, the lack of hardware-level isolation in `D_Execution`, and the missing trust protocol in `D_Gateway`.

## Functional Requirements
- **Circular Dependency Resolution (D_KI)**:
    - Decouple `interfaces.py` from concrete service implementations.
    - Standardize on a centralized `ServiceRegistry` within the Microkernel.
- **Execution Sandbox v2 (D_Execution)**:
    - Migrate from simple `asyncio` tasks to `multiprocessing.Process` or `concurrent.futures.ProcessPoolExecutor` for Sub-Agent isolation.
    - Implement a "State Serialization Bridge" to pass context between the main B-OS process and isolated Agent processes.
- **Swarm Identity & Reputation (D_Gateway)**:
    - Implement a `ReputationLedger` to track node reliability.
    - Define the initial "Gene Exchange" handshake protocol.
- **Directory Canonicalization**:
    - Finalize the transition to underscore-only naming (`D_Name`).
    - Standardize `sys.path` and import hygiene to eliminate symlink dependency.

## Non-Functional Requirements
- **Strict Security**: All refactored code MUST pass `SecuritySanitizer` static analysis.
- **Backwards Compatibility**: Maintain `bos://` URI stability despite internal class refactors.

## Acceptance Criteria
- [ ] `circular_dep_detector.py` reports 0 cycles in `D_KnowledgeIntegration`.
- [ ] Sub-Agent tasks run in separate OS process IDs (verified via test).
- [ ] Nodes can perform a signed handshake via the `D_Gateway` P2P layer.
- [ ] `metadata_audit.py --strict` passes with 100% compliance on new underscore paths.

## Out of Scope
- Full implementation of AMM-based nectar trading (handled in next track).
- Hardware acceleration (GPU) for vector embeddings.
