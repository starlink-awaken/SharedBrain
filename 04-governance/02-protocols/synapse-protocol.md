---
Synapse:
  source: "06-context/30-areas/rfc/active/RFC_SYNAPSE_PROTOCOL_v1.md"
  mode: "Strict"
  last_sync: "2026-02-22T04:15:14.644226+00:00"
  hash: "077b0e6f66873c1d9d678e4101423815e9b5aebc5cfd0604b8d4ab5ecb997908"
---
---
Type: Protocol
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Antigravity'
Authority: .sisyphus/INDEX.md
Created: '2026-02-21'
Layer: L2
---

# RFC: Synapse Protocol v1 (SSOT & Holographic Entanglement)

## 0. Formalized Abstract ≝
**SSOT** ≝ { $\forall$ Snapshot $S$ of Source $A$: $S$ is entangled with $A$ such that any drift in $S$ or $A$ is detectable via cryptographic linkage, enforcing absolute consistency of the global intelligence state. }

## 1. Problem Statement
The SharedBrain system currently suffers from **Contextual Fragmentation**. Core definitions, protocols, and architectural rules are frequently snapshotted into local agent contexts for efficiency. However, there is no automated mechanism to ensure these snapshots stay synchronized with their sources. Drift leads to "hallucination by outdated context" and architectural erosion.

## 2. Protocol Goals
1.  **Enforce SSOT**: Establish clear primary sources for all shared knowledge.
2.  **Holographic Consistency**: Ensure every view (snapshot) of a truth is bit-identical to the source.
3.  **Automated Governance**: Prevent commits that violate binding rules.

## 3. Metadata Schema Definition
Files participating in the Synapse Protocol must include a `Synapse` block in their YAML frontmatter:

```yaml
Synapse:
  source: "path/to/source.file"      # Absolute path from root
  mode: "Strict" | "Loose" | "TwoWay" # Enforcement mode
  last_sync: "ISO8601_TIMESTAMP"     # Last verified sync time
  hash: "SHA256_HASH"                # Hash of the source at last sync
```

## 4. Binding Modes
*   **Strict**: Read-only snapshot. Any change to the snapshot file or mismatch with the source hash triggers a pre-commit block.
*   **Loose**: Read-only snapshot. Drift is allowed during development but triggers warnings.
*   **TwoWay**: Bidirectional synchronization. Snapshots can be edited and "pushed" back to the source, or "pulled" to update from the source.

## 5. Conflict Resolution Policy
The system follows a **Fail-Closed** policy for conflicts:
1.  If both Source and Snapshot have changed since `last_sync`, the state is marked as **CONFLICT**.
2.  Automated merging is **FORBIDDEN** to prevent logic corruption.
3.  The user/agent must manually resolve the conflict and update the `hash` and `last_sync`.

## 6. Performance & Security Constraints
*   **Integrity Enforcement**: Must be checked via Git `pre-commit` hooks.
*   **Performance**: Total check time for 100 bound files must be < 5 seconds.
*   **Security**: The protocol tool must only modify files explicitly bound via the `Synapse` metadata.

## 7. Delivery Traceability
This RFC is the foundational contract for the `synapse_tool.py` implementation (Task 2).
