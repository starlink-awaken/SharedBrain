---
Authority: docs/AGENTS.md
---

---
Version: 1.0.0
---

---
Status: ACTIVE
---

---
Type: Unknown
---

---
Owner: '@Unassigned'
---

---
Version: 1.0.0
---

---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]



# AGENTS.md — SharedBrain B-OS Agent Architecture

> Authoritative reference for AI coding agents, contributors, and automated tooling
> operating on this codebase.

---

## 1. Project Orientation

SharedBrain B-OS is a self-sustaining Digital Lifeform OS built on a
7-Chakra Microkernel Fractal Architecture.  Key directories:

| Path | Role |
|------|------|
| `nucleus/interfaces/` | Core abstract interfaces (ISynapseWorker, IRole, …) |
| `nucleus/interfaces/microkernel/` | Microkernel-specific interfaces (storage providers, LLM adapters) |
| `nucleus/Z-Microkernel/organs/` | Runtime infrastructure (registry, router, adapters) |
| `nucleus/Z-Microkernel/infrastructure/` | Infrastructure services (config, monitoring) |
| `nucleus/Z-Microkernel/mesh/routing/` | Mesh networking and routing |
| `nucleus/Z-Microkernel/syscall/security/` | Security and validation |
| `organs/D-*/` | Domain organs implementing the interfaces |
| `tests/unit/nucleus/` | Unit tests for microkernel components |

**Deprecated Paths (2025-Q1 redirects, 2025-Q2 removal):**
- `nucleus/Z-Microkernel/shared/router` → use `nucleus/Z-Microkernel/mesh/routing`
- `nucleus/Z-Microkernel/config` → use `nucleus/Z-Microkernel/infrastructure/config`
- `nucleus/Z-Microkernel/logging` → use `nucleus/Z-Microkernel/infrastructure/monitoring`
- `nucleus/Z-Microkernel/metrics` → use `nucleus/Z-Microkernel/infrastructure/monitoring`
- `nucleus/Z-Microkernel/security` → use `nucleus/Z-Microkernel/syscall/security`
- `nucleus/Z-Microkernel/interfaces` → use `nucleus/interfaces/microkernel`

---

## 2. Code Conventions

- **Python ≥ 3.10** — use native `X | Y` unions, `match`, PEP 604.
- **Ruff** for lint + format (`pyproject.toml` config).
  Run: `python3 -m ruff check . --fix --unsafe-fixes`
- **Pytest** for all tests.
  Run: `python3 -m pytest tests/ -q --timeout=60`
- All public modules carry a YAML frontmatter docstring (Type/Status/Layer/Summary).
- `_log = logging.getLogger(__name__)` — standard logger name.

---

## 3. Integration Layer — Current Status ✅

The **Universal Synapse Architecture** integration layer is **complete and
production-ready**.  It provides a unified execution bus connecting every
Worker type through the `ISynapseWorker` contract.

### 3.1 Interfaces (`nucleus/interfaces/`)

| Symbol | Location | Status |
|--------|----------|--------|
| `ISynapseWorker` | `nucleus/interfaces/synapse.py` | ✅ Complete |
| `MessageEnvelope` | `nucleus/interfaces/synapse.py` | ✅ Complete |
| `AgentCard` | `nucleus/interfaces/synapse.py` | ✅ Complete |
| `Receipt` | `nucleus/interfaces/synapse.py` | ✅ Complete |

**Package exports** (`nucleus/interfaces/__init__.py`):
```python
from nucleus.interfaces import ISynapseWorker, MessageEnvelope, AgentCard, Receipt
```

### 3.2 Infrastructure (`nucleus/Z-Microkernel/organs/`)

| Component | File | Status |
|-----------|------|--------|
| `SynapseRegistry` | `synapse_registry.py` | ✅ Complete |
| `SynapseRouter` | `synapse_router.py` | ✅ Complete |
| `LLMSynapseAdapter` | `llm_synapse_adapter.py` | ✅ Complete |
| `AgentDaemonBase` | `agent_daemon_base.py` | ✅ Implements ISynapseWorker |
| `A2AProtocol v1.1` | `a2a_protocol.py` | ✅ Bridges to SynapseRouter |
| `RoleExecutionEngine` | `role_execution_engine.py` | ✅ Available |

### 3.3 Component Responsibilities

**`SynapseRegistry`** — runtime dynamic registration and discovery of
`ISynapseWorker` instances.  Persists to SQLite; supports capability-based
lookup, health-check heartbeats, and quarantine.

**`SynapseRouter`** — intelligent routing of `MessageEnvelope` payloads to the
best registered `ISynapseWorker`.  Strategies: `COST_OPTIMIZED`, `PERFORMANCE`,
`ROUND_ROBIN`, `CAPABILITY_MATCH`, `EU_BUDGET`.  Includes circuit-breaker and
exponential-backoff retry.

**`LLMSynapseAdapter`** — wraps the `StandardAdapter` (OpenAI-compatible LLM)
as an `ISynapseWorker`.  Exposes `llm.chat`, `llm.embed`, `llm.mock`
capabilities; tracks EU budget per call.

**`AgentDaemonBase`** — base class for all long-running agent daemons.
Implements the full `ISynapseWorker` contract (`describe`, `accept`,
`heartbeat`) while providing MCP polling, sandbox execution, and arterial
feedback loop.

**`A2AProtocol v1.1`** — JSON-RPC 2.0 agent-to-agent swarm protocol.
Primary routing path is now through `SynapseRouter` (via `frame_to_envelope`
→ `_route_via_synapse`); falls back to `CapabilityRegistry` for legacy agents.

**`RoleExecutionEngine`** — bridges the `IRole` system to the
`ISynapseWorker` execution layer.  Manages `RoleSession` EU budgets, context
synthesis (persona + memory snapshot + permissions → `MessageEnvelope`), and
structured `ExecutionResult` return.

### 3.4 Integration Architecture

```
IRole / external caller
        │
        ▼
 RoleExecutionEngine   ← session EU budgeting, context synthesis
        │
        ▼ MessageEnvelope
  SynapseRouter         ← strategy-based routing, circuit-breaker
        │
        ▼ ISynapseWorker.accept(envelope) → Receipt
  ┌─────────────────────────────────────┐
  │  AgentDaemonBase   LLMSynapseAdapter │  … other workers
  └─────────────────────────────────────┘
        │
  SynapseRegistry       ← registration, discovery, health-check

A2AProtocol v1.1 ──→ frame_to_envelope() ──→ SynapseRouter (primary)
                  ──→ CapabilityRegistry      (fallback)
```

---

## 4. Running the Test Suite

```bash
# Integration tests (must show 18 passed)
python3 -m pytest tests/unit/nucleus/Z-Microkernel/organs/test_synapse_integration.py -q --timeout=30

# Broader unit tests
python3 -m pytest tests/unit/nucleus/ tests/unit/organs/ -q --timeout=60 \
  --continue-on-collection-errors \
  --ignore=tests/unit/nucleus/Z-Microkernel/organs/test_health_check.py \
  --ignore=tests/unit/organs/D-Memory/nks
```

---

## 5. Making Changes

1. Interfaces in `nucleus/interfaces/` are **frozen contracts** — do not
   remove or rename public symbols without a migration.
2. Every new `ISynapseWorker` implementation must pass the three-method
   contract (`describe`, `accept`, `heartbeat`).
3. Run `python3 -m ruff check . --fix` before committing.
4. Commit message format: `type(scope): summary\n\nCo-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>`
