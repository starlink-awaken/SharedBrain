# 🏗️ ARCHITECTURE — 7-Chakra System

> **FOR AI AGENTS** - System architecture you must understand

**Version:** v10.0.0  
**Pattern:** 7-Chakra Microkernel + 13 Domain Organs

---

## 🎯 30-SECOND OVERVIEW

```
┌─────────────────────────────────────────────────────────────┐
│                    B-OS (v10.0.0)                          │
├─────────────────────────────────────────────────────────────┤
│  LAYER 0 (Z-Spore) - Genome & DNA                           │
│  ├── Core constants, path resolution, identity              │
│  └── NO external dependencies                               │
├─────────────────────────────────────────────────────────────┤
│  LAYER 1 (Z-Microkernel) - Routing & Law                    │
│  ├── BOS-URI routing, state management, logging             │
│  └── Facade pattern for L0 access                           │
├─────────────────────────────────────────────────────────────┤
│  LAYER 2 (D-Domains) - Business Logic                       │
│  ├── D-Gateway: P2P communication                           │
│  ├── D-Execution: Task orchestration                        │
│  ├── D-Memory: Knowledge storage                            │
│  ├── D-Governance: Role & policy                            │
│  └── ... (13 domains total)                                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 KEY DIRECTORIES

| Directory | Layer | Purpose | Authority |
|-----------|-------|---------|-----------|
| `nucleus/Z-Spore/` | L0 | Genome, constants, DNA | @Prime |
| `nucleus/Z-Microkernel/` | L1 | Routing, facades | @Prime |
| `organs/D-*/` | L2 | Business logic | Domain owners |
| `bin/` | L2 | CLI tools | @Builder |
| `docs/` | - | Human documentation | @Prime |
| `docs/archive/root_cleanup_20260428/AGENTS/` | - | **Agent context (you are here)** | @Prime |

---

## 🌐 BOS-URI PROTOCOL

**The universal addressing scheme:**

```
bos://<domain>/<resource>/<action>
```

**Examples:**
```python
# Call execution domain
await call_uri("bos://D-Execution/task/submit", {...})

# Access memory
await call_uri("bos://D-Memory/store", {...})

# Governance query
await call_uri("bos://D-Governance/policy/check", {...})
```

**Rules:**
- ALWAYS use `bos://` for cross-domain calls
- NEVER direct import across domains
- Domains expose capabilities via URI contracts

---

## 🔄 LAYER DEPENDENCY RULES

```
ALLOWED:  L0 → L1 → L2
FORBIDDEN: L2 → L1 → L0 (reverse)
FORBIDDEN: L0 → L2 (skip)
```

**Visualization:**
```
    ┌─────────────┐
    │   L2 Organs │ ← Your code here
    │  (D-*)      │
    └──────┬──────┘
           │ use facades
           ▼
    ┌─────────────┐
    │ L1 Z-Micro  │ ← Routing & Law
    │  (facades)  │
    └──────┬──────┘
           │ use abstractions
           ▼
    ┌─────────────┐
    │  L0 Z-Spore │ ← Genome (immutable)
    │   (DNA)     │
    └─────────────┘
```

---

## 🧬 THE 13 DOMAINS (D-*)

| Domain | Role | Key Files |
|--------|------|-----------|
| **D-Gateway** | P2P, federation, identity | `organs/D_Gateway/` |
| **D-Execution** | Task orchestration, swarm | `organs/D_Execution/` |
| **D-Memory** | Knowledge, RAG, storage | `organs/D_Memory/` |
| **D-Governance** | Roles, policies, approval | `organs/D_Governance/` |
| **D-Economy** | EU (Energy Unit) management | `organs/D_Economy/` |
| **D-Harvest** | Data ingestion, crawling | `organs/D_Harvest/` |
| **D-Logos** | Documentation, LLM assist | `organs/D_Logos/` |
| **D-Monitoring** | Metrics, alerts, health | `organs/D_Monitoring/` |
| **D-Immunity** | Security, audit, threats | `organs/D_Immunity/` |
| **D-Excretion** | Cleanup, garbage collection | `organs/D_Excretion/` |
| **D-Knowledge** | Semantic search, FactGraph | `organs/D_KnowledgeIntegration/` |
| **D-Genesis** | Bootstrapping, evolution | `organs/D_Genesis/` |
| **D-Voice** | Audio, speech, voice | `organs/D_Voice/` |

---

## 🔧 CORE MECHANISMS

### 1. BaseMembrane Pattern
All organs must inherit from `BaseMembrane`:

```python
from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class MyOrgan(BaseMembrane):
    async def on_birth(self):
        # Initialize
        pass
    
    async def on_pulse(self, eu: float):
        # Handle energy pulse
        pass
```

### 2. BOS-URI Routing
Cross-domain communication:

```python
# Inside an organ (inherits BaseMembrane)
result = await self.call_uri(
    "bos://D-Memory/store",
    {"key": "value", "ttl": 3600}
)
```

### 3. Energy Unit (EU)
- All operations consume EU
- AMM converts Reputation ↔ EU
- Bounded execution guaranteed

### 4. Soul Handshake
Agent identity verification:

```python
from nucleus.Z_Spore.dna.identity import SoulHandshake

handshake = SoulHandshake(agent_id="@Builder")
await handshake.perform()
```

---

## ⚠️ ANTI-PATTERNS (NEVER DO)

| Anti-Pattern | Why Bad | Correct Way |
|--------------|---------|-------------|
| `sys.path.insert` | Breaks isolation | Use `bos://` |
| Direct L2→L0 import | Violates layering | Via L1 facade |
| `from D_* import *` | Tight coupling | URI calls |
| Hardcoded paths | Not portable | `bos://` or relative |
| Circular imports | Runtime failure | Re-architect |

---

## 🎯 BOUNDARY CLASSES

```
nucleus/          ← Core runtime (L0-L1)
organs/           ← Business logic (L2)
bin/              ← CLI tools
config/           ← Static configuration
docs/             ← Human documentation
docs/archive/root_cleanup_20260428/AGENTS/           ← **Agent context**
```

---

## 📊 CURRENT STATE

- **Tests:** 44/44 passing (100%)
- **Layer Violations:** 46 detected (documented)
- **Version:** v10.0.0 (Next Generation)
- **Maturity:** 99%+

---

*Next: [CONSTRAINTS.md](CONSTRAINTS.md)*
