---
Status: ACTIVE
Version: 1.0.0
Owner: '@Worker-Antigravity'
Authority: 08-infrastructure/04-operators/INDEX.md
Created: '2026-02-20'
Updated: '2026-02-21'
Layer: L4
Constraint: REQUIRED
Type: Knowledge
---

# Operator Manual

> **"How to interact with SharedBrain physically"**

This document provides technical instructions for human operators and platform-specific CLI tools.

## 🧠 Core CLI: `./brain`

The primary interface for SharedBrain is the `./brain` wrapper.

### Commands

| Command | Alias | Description |
| :--- | :--- | :--- |
| `ask` | `提问` | Inject a query with **Intent Penetration** and **Pro-GENE** assembly. |
| `status` | `状态` | Check system health and Epoch status. |
| `v5_status` | | View sovereign telemetry, **Logic Modules**, and EU balances. |
| `complete` | `完成` | Finalize a task and trigger economic reward minting. |
| `metabolize`| `代谢` | Distill session residuals into DNA traits. |
| `sync` | `同步` | Sync governance data from Git. |
| `visualize` | `展示` | Generate system coherence graphs. |
| `check` | `自检` | Run localized governance checks. |

## 🌐 V5 Sovereign Operations

### 1.1 Pro-GENE Logic Scaffolding
When running `ask`, the system now performs:
1. **Sovereign Handshake**: Validates hardware context (ZK-PoA).
2. **Intent Deconstruction**: Analyzes query risk and maps to 10-pillar primitives.
3. **Logic Assembly**: Fetches HMAC-signed GENE fragments from SQLite.

### 1.2 Cognitive Lock
If a fragment's signature is invalid, the `L0 Auditor` will:
- Trigger a `COGNITIVE_TAMPER` violation.
- Freeze the Agent's EU balance to `-1.0`.
- Block further execution of that fragment.

## 📖 Detailed Manuals

- [**Standard Operating Procedures (SOPs)**](./04-governance/04-sops/)
- [**Operational Protocols**](./04-governance/03-standards/operational-protocols.md)
- [**Operator Manual (Full)**](./04-governance/03-standards/operator-manual.md)

---
*Operational continuity is maintained through strict adherence to the protocols listed above.*
