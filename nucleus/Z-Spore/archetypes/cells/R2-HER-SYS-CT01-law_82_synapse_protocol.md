---
Type: Protocol
Status: ACTIVE
Version: 1.0
Owner: '@Worker-Sec'
Authority: nucleus/Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Created: '2026-02-21'
Layer: L2
Protection: SACRED
Membrane:
  Protocol: Constitutional_Contract_v1
  Interfaces:
  - name: query_rights
    desc: 查询 Agent 在此法框架下的权限边界。
  Constraints:
  - trigger: SENSITIVE_OP
    action: InquisitionEngine.check_authority
    desc: 敏感操作必须匹配宪法授权。
Class: Cell
Updated: '2026-03-01'
Upstream: Z-Core/L1-Intent/rules/R1-ACT-SYS-VS01-int_01_vision_statement.md
Summary: 关于 R2-HER-SYS-CT01-law_82_synapse_protocol.md 的定义，主要涵盖 ---。
Tags:
- cell
- system-core
---

# RFC: Synapse Protocol v1 (SSOT & Holographic Entanglement)
## 0. 形式化摘要 ≝

```logic
Archetype ≡ Template + Parameters + Instantiation
Interface ≡ Input + Output + State
Authority ≡ Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
```





## 🤖 AI Semantic Context
> **AI 指引**: 这是系统的宪法。它规定了 Agent 的权限边界和核心禁令。你在执行敏感操作（如删除资产、跨域访问）前，必须检索此文件。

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

## 元机制族引用

- 元机制族引用：`data/organs/memory/05-docs/docs/knowledge/distilled/active/pack--egmp-meta-mechanisms--20260216/README.md`
