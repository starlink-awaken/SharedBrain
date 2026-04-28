# SharedBrain B-OS Architecture

## Overview

SharedBrain B-OS is best understood as a **constitutional swarm operating system**. It preserves the strict runtime dependency law:

`organs/D-* → nucleus/Z-Microkernel → nucleus/Z-Core → nucleus/Z-Spore`

At the same time, the system now needs two explicit higher semantic overlays above the kernel/domain stack:

- **Coordination Layer** — workflow, conductor, orchestration, scheduler, delegation, control plane
- **Sovereign Lifeform Layer** — HiveNode, NodeAssembly, lineage, possession, cockpit, native / collective runtime modes

Together the recommended architecture is expressed as:

1. **Primal Substrate Layer** — `nucleus/Z-Spore`
2. **Constitution & Law Layer** — `SOUL.md`, `nucleus/Z-Core`
3. **Kernel Substrate Layer** — `nucleus/Z-Microkernel`
4. **Capability Domains Layer** — `organs/D-*`
5. **Coordination Layer** — cross-domain orchestration overlay
6. **Sovereign Lifeform Layer** — cross-domain hive/lifeform overlay
7. **External Surfaces Layer** — `bin/`, CLI, daemon, API, MCP, cockpit

The current second-stage extension is now named **Project HIVE-CONTINUUM / 蜂巢连续体计划**.
It keeps the same stack, but makes four additional seams explicit:

- **Multimodal Surface Mesh** — `D-Voice`, dashboard, voice MCP ingress
- **Continuity Plane** — session persistence, sync, migration, conflict convergence
- **Federation & Collective Cognition Plane** — family hive, deliberation, federated cognition
- **Legacy Continuity Subplane** — export, transfer, archive, restore

## Core Principles

### Constitution Before Capability
Constitutional rules in `SOUL.md` and `nucleus/Z-Core` define the hard boundaries for every higher layer.

### Kernel Stays Thin
`Z-Microkernel` provides substrate services such as routing, session management, event transport, and daemon infrastructure; it should not absorb domain logic.

### Contracts Before Implementations
Coordination and lifeform concerns must be expressed through canonical contracts before proliferating runtime realizers.

### Controlled Mapping Before Directory Remap
Semantic architecture and physical architecture should be linked through a controlled mapping layer, not a one-to-one directory remap. The canonical registry for `owner / truth / surface / implementation / verification` now lives in `docs/20-architecture/42-semantic-physical-mapping-matrix.md`.

### Local Mode as a Swarm Degenerate Case
Single-node execution should remain compatible with future multi-machine, multi-role, multi-level swarm operation.

## Recommended Layer Model

```mermaid
flowchart TB
    U["User / @Prime / External Agents"] --> SURF["External Surfaces Layer<br/>bin / CLI / daemon / API / MCP / cockpit"]

    SURF --> COORD["Coordination Layer<br/>workflow / conductor / orchestration / scheduler / control plane"]
    SURF --> LIFE["Sovereign Lifeform Layer<br/>HiveNode / NodeAssembly / lineage / possession / native / collective / cockpit"]

    COORD --> DOM["Capability Domains Layer<br/>D-Execution / D-Continuity / D-Memory / D-Gateway / D-Governance / D-Genesis / D-Immunity / D-Monitoring / D-Economy / D-Logos / D-Harvest / D-KnowledgeIntegration / D-Excretion / D-Voice / D-Extension / D-Intelligence / D-Harness / D-Cloud"]
    LIFE --> DOM

    DOM --> MK["Kernel Substrate Layer<br/>Z-Microkernel<br/>routing / session / EventBus / syscall / rpc / transport"]
    MK --> CORE["Constitution & Law Layer<br/>Z-Core<br/>axioms / intent / protocols / governance law"]
    CORE --> SPORE["Primal Substrate Layer<br/>Z-Spore<br/>base membrane / base event / genome substrate"]
```

## Layer Responsibilities

| Layer | Primary Role | Primary Code Surfaces |
|---|---|---|
| **External Surfaces Layer** | Public ingress for users and operators | `bin/`, daemon/API/MCP surfaces |
| **Coordination Layer** | Workflow, conductor, orchestration, scheduler, control plane | `organs/D-Governance/organs/execution`, `organs/D-Governance/organs/voting`, `organs/D-Execution`, `nucleus/interfaces` |
| **Sovereign Lifeform Layer** | Nodes, hives, assembly, lineage, possession, cockpit | `nucleus/interfaces`, `organs/D-Genesis`, `organs/D-Memory`, `organs/D-Gateway` |
| **Capability Domains Layer** | Domain-specific business/runtime capabilities | `organs/D-*` |
| **Kernel Substrate Layer** | Routing, sessions, event transport, daemon substrate | `nucleus/Z-Microkernel` |
| **Constitution & Law Layer** | Axioms, intent, governance law | `SOUL.md`, `nucleus/Z-Core` |
| **Primal Substrate Layer** | Base membrane, events, primordial substrate | `nucleus/Z-Spore` |

### Nucleus Extension Packages

The following nucleus sub-packages provide **interface contracts** consumed by the Capability Domains Layer. They live outside the three canonical nucleus layers but follow the same dependency direction:

| Package | Files | Purpose | Dependency Position |
|---------|-------|---------|---------------------|
| **Z-Extension** | 4 | Extension/plugin interface contracts (`ExtensionInterface`, `PluginBase`) | Sits alongside Z-Microkernel; consumed by D-Extension |
| **Z-Gateway** | 3 | Federation protocol interface (`IFederationProtocol`) | Sits alongside Z-Microkernel; consumed by D-Gateway |
| **Z-Genesis** | 7 | Evolution engine contracts (`EvolutionEngine`, `MutationRegistry`, `FitnessEvaluator`) | Sits alongside Z-Microkernel; consumed by D-Genesis |

These are **interface-only** packages; implementations live in their corresponding D-* domains.

## Active Extension — Project HIVE-CONTINUUM

The current layer model remains valid, and current code makes three wave-2 seams and one subplane explicit:

- **Multimodal Surface Mesh** — `organs/D-Voice/**`, `bin/bos_web_dashboard.py`, voice handlers in `organs/D-Gateway/organs/mcp_tools.py`
- **Continuity Plane** — `organs/D-Continuity/organs/session/session_store.py`, `organs/D-Continuity/organs/session/session_sync.py`, `organs/D-Continuity/organs/continuity/context_migration.py`, `organs/D-Continuity/organs/continuity/conflict_resolution.py`
- **Federation & Collective Cognition Plane** — `organs/D-Governance/organs/governance/federation/family_hive.py`, `organs/D-Governance/organs/governance/collaboration/collective_mind.py`, `organs/D-Governance/organs/voting/approval_router.py`, `organs/D-Governance/organs/uri/uri_registrar.py`, `organs/D-Genesis/organs/queen_system.py`
- **Legacy Continuity Subplane** — `organs/D-Memory/organs/legacy_keeper.py`

These are not new root runtime domains. They are reviewable semantic seams crossing External Surfaces, Coordination, Sovereign Lifeform, and their owning domains.

## Key Architecture Documents

### Core Architecture
- [B-OS Architecture](docs/20-architecture/README.md) - Detailed system design with layer decomposition, domain responsibilities, and communication patterns
- [vNext Layer Model](docs/20-architecture/40-vnext-layer-model.md) - Recommended formal layering with Coordination and Sovereign Lifeform overlays
- [Omega Hive Routing](docs/20-architecture/epoch_omega_hive_routing.md) - Decentralized task orchestration and auction-based routing protocol (Epoch Omega)
- [HIVE-CONTINUUM Contract Map](docs/20-architecture/41-hive-continuum-contract-map.md) - Contract routing for multimodal surfaces, continuity, federation, and legacy continuity

## Hive Market Dynamics (Epoch Omega)

SharedBrain B-OS utilizes a competitive auction model for distributed task orchestration. To maintain a healthy, diverse, and resilient swarm, the following market mechanisms are enforced:

1.  **Epsilon-Greedy Fairness**: A portion of tasks (default 5%) are awarded via randomized exploration to prevent node starvation and ensure swarm diversity.
2.  **Reputation Floor**: Malicious or low-trust nodes are strictly excluded from the exploration path.
3.  **Adaptive Pricing**: Nodes implement loss-aversion feedback loops, automatically reducing Nectar bid prices after consecutive losses to remain competitive.
4.  **Batch Orchestration**: Visions are bundled into multi-task RFPs to minimize DHT network pressure and optimize message efficiency.

## Hive Market Governance (TRK-040)

To ensure long-term economic stability and prevent monopoly by high-resource nodes, B-OS implements a dynamic governance layer for market parameters:

-   **Decoupled Constants**: All market coefficients (Weights, Epsilon, Floor) are managed in `config/core/market_params.json`.
-   **Automated Tuning**: The `MarketTuner` tool utilizes Gini Coefficient analysis to find the "Sweet Spot" between rewarding efficiency and maintaining swarm diversity.
-   **Price Ceilings**: Mandatory bid caps are enforced per-RFP to prevent Nectar inflation and metabolic over-spend.
- [Semantic / Physical Mapping Matrix](docs/20-architecture/42-semantic-physical-mapping-matrix.md) - Controlled mapping registry for owner domains, truth objects, surfaces, and verification evidence

### Technical Blueprint
- [Technical Blueprint](docs/20-architecture/38-technical-blueprint.md) - Implementation blueprint covering component specifications, data models, and integration patterns

### Architecture Directory
- [Architecture Directory](docs/20-architecture/) - Complete collection of architecture documents including:
  - Agent execution system (22-intent-metabolism-system.md)
  - Autonomous phygocytosis loop (24-autonomous-phygocytosis-loop.md)
  - Functional decomposition (25-functional-architecture.md)
  - Universal Synapse analysis (26-universal-synapse-analysis.md)
  - Microkernel decoupling (27-microkernel-decoupling-design.md)
  - Rule matrix architecture (28-rule-matrix-architecture.md)
  - Universal Synapse architecture (29-universal-synapse-architecture.md)
  - BOS-URI protocol (30-bos-uri-contract-protocol.md)

## Current-State Packet

Use the packet below before changing runtime control-plane or federation behavior:

- `docs/20-architecture/40-vnext-layer-model.md` — current layer names, owner domains, and surface-vs-truth boundaries
- `docs/20-architecture/41-hive-continuum-contract-map.md` — current truth objects, blast radius, and the federation approval journey
- `docs/20-architecture/42-semantic-physical-mapping-matrix.md` — canonical concern registry tying semantic seams to owner/truth/surface/verification
- `ARCHITECTURE.md` — root overview and domain catalog
- `docs/99-internal/05-wip/active/20260327-hive-next-phase-plan.md` — active implementation / next-slice companion packet
- `docs/99-internal/05-wip/active/release-readiness-checklist.md` — active seam-aware release gate

The current operator surface set now includes `GET /approval/pending`, `GET /approval/pending/{proposal_id}`, `bos federation approval-pending`, `bos federation approval-show`, and `bos federation approval-submit`, all mapped back to the control-plane truth objects documented in `41-hive-continuum-contract-map.md`.

Daemon `/health` and `/status` surfaces now expose control-plane posture as a surface projection only; they do not become a second truth store for approval or routing state.

## Domain Architecture

| Domain | Purpose | Key Components |
|---------|---------|---------------|
| D-Execution | Agent orchestration | SwarmLifecycleManager, WorkerPool, A2A Protocol, LifecycleOrchestrator, SwarmDiscoveryBridge, ComputeWorkerBridge, EgoTaskBridge |
| D-Memory | Knowledge management | FactGraph, SemanticSearch, InformationPipeline, Adaptive Freshness, CRDT Sync, NumpyVectorStore |
| D-Economy | Resource allocation | EnergyLedger, EnergyOptimizer |
| D-Gateway | External interfaces | MCP Server, HTTP RPC, Cognitive Gateway |
| D-Immunity | Security & protection | ImmunityGuard, ResourceLock, RateLimiter, FederationHealer, Security Policies (10) |
| D-Logos | Truth management | ValidationHistory, TruthAudit |
| D-Excretion | Archive & cleanup | ArchiveManager, KnowledgeDistiller |
| D-Genesis | Metabolic learning | MemRL Engine, ExplorationEngine, TaskRewardComputer, AutoDeployer, RetroDnaPersister |
| D-Monitoring | Observability | MetricsCollector, AlertRouter, SLA Calculator |
| D-Governance | Governance, approval routing, and federation policy | ApprovalQueue, ApprovalRouter, FamilyHiveNode, DeliberationSession |
| D-Continuity | Session and migration continuity | SessionState, SessionSync, MigrationManifest, ConflictRecord |
| D-Harvest | Knowledge harvesting | HarvestScheduler, Web/API/Document Harvesters |
| D-KnowledgeIntegration | Knowledge pipelines | HarvestIntegrationBridge (deprecated), KnowledgeToTripleTransformer |
| D-Voice | Multimodal voice ingress | VoiceSessionManager, VoiceIntentDigestor, WhisperAdapter, TTS/STT provider factories. **Note:** D-Voice uses a flat structure (no `organs/` sub-nesting) by design — it is a leaf-surface organ that publishes its submodules (`interfaces/`, `stt/`, `tts/`) directly without the organ-of-organs layering used by orchestration domains. |
| D-Extension | Extension & plugin lifecycle | ExtensionLoader, ExtensionManager, PluginRegistry, PluginBase, ToolDispatcher, SkillExtractor, MarketAPI, ClaudeCodeAdapter |
| D-Intelligence | Perception & reasoning | IntentClassifier, SemanticMatcher, PerceptionManager, ReasoningEngine, InferenceEngine, HypothesisPipeline, SmartAssistant |
| D-Harness | Testing & validation harness | ArenaHarness, HarnessController, SnapshotManager, ModelValidator, OutputReshaper, CrystallizationEngine |
| D-Cloud | Multi-tenant cloud services | TenantManager, QuotaEnforcer, BillGenerator, SubscriptionManager, StripeIntegration, UsageTracker, CloudGateway |

### Domain Naming and Import Convention

All `organs/D-*` directories support **both** hyphen and underscore import paths via symlinks in `organs/`:

- `D_Execution → D-Execution` (and 15 others): allow `from organs.D_Execution.organs import …` from external code that uses Python-safe underscore identifiers.
- `D-Harvest → D_Harvest` and `D-KnowledgeIntegration → D_KnowledgeIntegration`: the hyphenated names are symlinks to the underscore-prefixed canonical directories — the underscore versions are the actual code roots.
- `D-Cloud → D_Cloud`: the hyphenated name is a symlink to the underscore-prefixed canonical directory for multi-tenant cloud services.

The canonical underscore directories (`D_Harvest`, `D_KnowledgeIntegration`, `D_Cloud`) are the real code locations. Do not delete the hyphen→underscore symlinks.

## Cognitive Functions Architecture

### Overview

The Cognitive Functions architecture (TRK-013 through TRK-017) represents the evolution of SharedBrain B-OS from reactive automation to proactive intelligence. These five interconnected systems enable:

- **Intelligent Decision Making**: Reputation-weighted agent selection prioritizes high-performing nodes
- **Self-Protecting Isolation**: Circuit breaker pattern automatically quarantines underperforming nodes
- **Efficient Knowledge Retrieval**: Edge caching reduces query latency by 30%
- **Autonomous Exploration**: Boredom threshold triggers spontaneous discovery after inactivity
- **Adaptive Motivation**: Dopamine mechanism reinforces successful behaviors with temporary threshold adjustments

### Implementation Matrix

| Track | Core File | Key Features | Integration Point |
|-------|-----------|--------------|-------------------|
| **TRK-013** | `organs/D-Execution/organs/symphony/agent_matcher.py` | Reputation-weighted matching (15%), circuit breaker exclusion | D-Execution ↔ D-Economy |
| **TRK-014** | `organs/D-Economy/organs/reputation_ledger.py` | Auto-isolation at 0.3 threshold, time decay, IQR anomaly detection | D-Economy self-governance |
| **TRK-015** | `organs/D-Memory/organs/fact_graph.py` | QueryCache edge layer (300s TTL, 500 entries), pattern invalidation | D-Memory query optimization |
| **TRK-016** | `organs/D-Genesis/organs/ego_engine.py` | Boredom threshold (3600s), exploration history (20 entries), metacognition | D-Genesis autonomous exploration |
| **TRK-017** | `organs/D-Genesis/organs/ego_engine.py` | Dopamine duration (300s), max consecutive success (5), adaptive thresholds | D-Genesis motivation reinforcement |

### Knowledge Harvest Downstream Processing

D-Harvest outputs knowledge to FactGraph via multiple synchronized paths:

| Component | File | Quality Threshold | Notes |
|-----------|------|-------------------|-------|
| **KnowledgeStore** | `D_Harvest/storage/knowledge_store.py` | N/A | Primary storage, dual sync flags |
| **FactGraphImporter** | `D_Harvest/organs/factgraph_importer.py` | ≥ 0.6 | Batch async import |
| **FactGraphSubscriber** | `D_Harvest/integration/subscribers/factgraph_subscriber.py` | N/A | Event-driven real-time sync |
| **HarvestIntegrationBridge** | `D_KnowledgeIntegration/organs/harvest_integration_bridge.py` | ≥ 0.6 | **DEPRECATED** - uses separate DB |
| **KnowledgeToTripleTransformer** | `D_Harvest/shared/knowledge_transformer.py` | N/A | Unified transformer (new) |

**Unified Triple Schema:**
```
(knowledge_{id}, "rdf_type", "KnowledgeItem")
(knowledge_{id}, "dct_title", title[:500])
(knowledge_{id}, "dct_source", uri[:1000])
(knowledge_{id}, "dct_description", body[:2000])
(knowledge_{id}, "bos_qualityScore", score)
(knowledge_{id}, "bos_harvestedAt", timestamp)
(knowledge_{id}, "bos_visibility", visibility)
(source_{domain}, "rdf_type", "KnowledgeSource")
(knowledge_{id}, "dct_sourceRef", source_{domain})
```

### Cross-Domain Collaboration

The cognitive functions form an interconnected intelligence system:

```
D-Economy (ReputationLedger)
    │
    │ get_reputation(node_id)
    │ is_node_circuit_open(node_id)
    ↓
D-Execution (AgentMatcher) ──┐
    │                         │
    │ reputation_score (15%)  │
    ↓                         │
Agent Selection ──────────────┘
    │
    │ task assignment
    ↓
D-Genesis (EgoEngine) ───────┐
    │                         │
    │ autonomous exploration   │
    ↓                         │
Vision Generation ───────────┘
    │
    │ knowledge queries
    ↓
D-Memory (FactGraph)
    │
    │ cached results (300s TTL)
    ↓
Response (30% latency reduction)
```

**Data Flow**:
1. **Reputation Query**: AgentMatcher queries ReputationLedger for candidate node scores
2. **Circuit Check**: Nodes with `circuit_open=true` are excluded from matching
3. **Task Assignment**: Selected agents receive tasks with reputation context
4. **Autonomous Trigger**: EgoEngine monitors idle time, triggers exploration after 3600s
5. **Knowledge Retrieval**: FactGraph serves cached results when available
6. **Feedback Loop**: Task results update reputation scores, closing the loop

### Design Principles

1. **Reputation Weight**: 15% influence in agent matching (balanced with capability 42%, performance 18%, load 15%, specialization 10%)
2. **Circuit Threshold**: Auto-isolation triggers at reputation < 0.3 with 3600s recovery duration
3. **Cache Configuration**: 300-second TTL, 500-entry capacity, pattern-based invalidation on writes
4. **Boredom Trigger**: 3600 seconds (1 hour) of inactivity before spontaneous exploration
5. **Dopamine Duration**: 300 seconds of reduced cooldown (60s→30s) after successful tasks
6. **Consecutive Limit**: Maximum 5 consecutive successes before mandatory rest period

### Observability

All cognitive functions emit Prometheus metrics:

- **Reputation System**: `reputation_node_score`, `circuit_breaker_state`
- **Agent Matching**: `agent_match_reputation_weight`, `candidates_excluded_count`
- **Edge Caching**: `factgraph_cache_hit_rate`, `factgraph_cache_size`
- **Ego Engine**: `ego_boredom_state`, `ego_exploration_count`, `ego_dopamine_active`

See [Grafana Dashboard](monitoring/grafana/dashboards/cognitive-functions.json) for visualization.

## Related Documentation

- [Quick Start](docs/00-overview/02-quick-start.md) - Get started with B-OS
- [Developer Guide](docs/50-reference/51-developer-guide.md) - Development workflow
- [Operations Guide](docs/40-operations/README.md) - Operations guide
- [API Reference](docs/60-api/) - API documentation

## Layer Assignment Rules

SharedBrain now distinguishes between **physical runtime layers** and **semantic overlays**.

### Physical runtime dependency law

1. **Organs (D-*)** depend on **Z-Microkernel**
2. **Z-Microkernel** depends on **Z-Core**
3. **Z-Core** depends on **Z-Spore**

This law remains mandatory and is the enforceable import/runtime hierarchy.

### Semantic overlays

4. **Coordination Layer** spans `D-Governance` execution / voting seams, `D-Execution`, `nucleus/interfaces`, and kernel substrate seams for workflow, orchestration, scheduling, and control-plane propagation
5. **Sovereign Lifeform Layer** spans `nucleus/interfaces`, `D-Genesis`, `D-Memory`, `D-Gateway`, and governance seams for nodes, hives, assembly, lineage, possession, cockpit, and runtime modes
6. **External Surfaces Layer** is expressed through `bin/`, daemon, API, and MCP ingress surfaces and must not become a truth-source for contracts

The rule of thumb is: **preserve the physical dependency law while elevating coordination and lifeform semantics through contracts, ownership, and review gates rather than ad hoc code paths.**

## Architecture Patterns

### Facade Pattern

The Facade pattern provides a simplified interface for Organs (L2) to access Z_Core (L0) and Z_Spore (L0) functionality without violating layer boundaries.

**Purpose**: Prevent direct cross-layer imports while maintaining clean APIs

**Implementation**:
```python
# ❌ Violation: Direct import from L0
from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

# ✅ Compliant: Use Facade from L1
from nucleus.Z_Microkernel.facades import get_path_resolver
resolver = get_path_resolver()
path = resolver.resolve("config/settings.yaml")
```

**Available Facades**:

| Facade | Location | Purpose |
|--------|----------|---------|
| **PathResolverFacade** | `nucleus/Z-Microkernel/facades/path_resolver_facade.py` | Path resolution and project root access |
| **GovernanceFacade** | `nucleus/Z-Microkernel/facades/governance_facade.py` | Permission checks and decision submission |

**Key Characteristics**:
- **Lazy Loading**: Components are imported only when needed
- **Singleton Pattern**: Single instance per Facade to reduce overhead
- **Fallback Support**: Graceful degradation when underlying service unavailable
- **Type Safety**: Full type annotations with Protocol definitions

See [Facade Pattern Documentation](docs/20-architecture/facade-pattern.md) for detailed usage.

### Gateway Pattern

The Gateway pattern provides dynamic component access for cross-layer communication, focusing on runtime component discovery and proxy access.

**Purpose**: Enable dynamic access to Z_Spore components with caching and version support

**Implementation**:
```python
# ❌ Violation: Direct import from L0
from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin

# ✅ Compliant: Use Gateway from L1
from nucleus.Z_Microkernel.gateways import get_spore_gateway
spore = get_spore_gateway()
ShieldMixin = spore.shield_mixin() or object

class MyOrgan(ShieldMixin):
    pass
```

**Available Gateways**:

| Gateway | Location | Purpose |
|---------|----------|---------|
| **SporeGateway** | `nucleus/Z-Microkernel/gateways/spore_gateway.py` | Access to Z_Spore components (Mixin, Config, Validator) |
| **MembraneGateway** | `nucleus/Z-Microkernel/gateways/membrane_gateway.py` | Membrane validation services |
| **CognitiveGateway** | `nucleus/Z-Microkernel/gateways/cognitive_gateway.py` | Cognitive processing services |

**Facade vs Gateway**:

| Aspect | Facade | Gateway |
|--------|--------|---------|
| **Access Pattern** | Service method calls | Dynamic component retrieval |
| **Return Type** | Operation results | Component classes |
| **Caching** | Service instances | Component classes |
| **Use Case** | Path resolution, governance | Mixin inheritance, component creation |

See [Gateway Pattern Documentation](docs/20-architecture/gateway-pattern.md) for detailed usage.

### Migration from Direct Imports

To migrate existing code from direct imports to Facade/Gateway pattern:

1. **Identify violations**: Run `python3 bin/validate_layer_isolation.py --json`
2. **Choose pattern**: Service operations → Facade, Component access → Gateway
3. **Update imports**: Replace direct imports with Facade/Gateway imports
4. **Adapt calls**: Adjust for any API differences
5. **Verify**: Run tests and validation again

See [Migration Guide](docs/30-user-guides/migration-guide.md) for step-by-step instructions.

## Architecture Compliance

This architecture is enforced through:

- **EnvResolver** - All paths resolved logically, no hardcoding
- **Single Source of Truth** - All code exists in seed repo, mapped to runtime locations
- **Thread-Safe Primitives** - All concurrent operations use locks or async/await
- **Materialization** - Behavior from code + configuration, never hardcoded
- **Observability** - All operations produce metrics and health signals

---

## Phase 3: Advanced Knowledge Management

### Overview

Phase 3 introduces two advanced features to FactGraph (D-Memory):

1. **Adaptive Freshness (智能衰减)** - Time-based knowledge aging with access patterns
2. **CRDT Distributed Sync (分布式同步)** - Conflict-free multi-node replication

### Adaptive Freshness Architecture

```
┌─────────────────────────────────────────────────────────┐
│              Freshness Decay Pipeline                   │
├─────────────────────────────────────────────────────────┤
│  1. HarvestScheduler triggers decay task               │
│     └─ Schedule: "0 2 * * *" (daily at 2 AM)           │
│                                                         │
│  2. FactGraph.apply_freshness_decay()                  │
│     ├─ Find stale facts (threshold_days, access_count) │
│     ├─ Calculate decay factor (importance * 0.5)       │
│     └─ Update importance in transaction                │
│                                                         │
│  3. Prometheus metrics recorded                         │
│     ├─ factgraph_freshness_decay_executions_total      │
│     └─ factgraph_freshness_updated_facts              │
│                                                         │
│  4. Alerts triggered if failures detected              │
│     └─ FreshnessDecayFailed [critical]                │
└─────────────────────────────────────────────────────────┘
```

#### Freshness Score Formula

```python
# Time decay (exponential with importance-scaled half-life)
half_life = FRESHNESS_HALF_LIFE_BASE_DAYS * importance  # 30 * importance
time_decay = 2.0 ** (-age_days / half_life)

# Access bonus (logarithmic scale, capped)
access_bonus = min(FRESHNESS_ACCESS_BONUS_MAX,
                   FRESHNESS_ACCESS_BONUS_BASE * (1 + access_count) ** 0.3)

# Combined score (0.0 - 1.0)
freshness = time_decay + access_bonus
score = max(0.0, min(1.0, freshness))
```

#### Configuration Constants

| Constant | Default | Description |
|----------|---------|-------------|
| `FRESHNESS_HALF_LIFE_BASE_DAYS` | 30 | Base half-life in days |
| `FRESHNESS_ACCESS_BONUS_MAX` | 0.3 | Maximum access bonus |
| `FRESHNESS_ACCESS_BONUS_BASE` | 0.1 | Access bonus multiplier |
| `FRESHNESS_DECAY_THRESHOLD_DAYS_DEFAULT` | 90 | Days before decay applies |
| `FRESHNESS_DECAY_FACTOR_DEFAULT` | 0.5 | Importance reduction factor |
| `FRESHNESS_QUERY_CANDIDATE_MULTIPLIER` | 2 | Query optimization multiplier |

### CRDT Distributed Sync Architecture

```
┌─────────────────────────────────────────────────────────────┐
│              CRDT Sync Flow                                 │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Node A                          Node B                     │
│  ┌──────────────┐              ┌──────────────┐            │
│  │ FactGraph    │              │ FactGraph    │            │
│  │ - facts      │              │ - facts      │            │
│  │ - vector_clks│              │ - vector_clks│            │
│  └──────┬───────┘              └───────┬──────┘            │
│         │                              │                    │
│         │ 1. generate_sync_snapshot()  │                    │
│         │    - Include vector_clock   │                    │
│         │    - Include source_node_id  │                    │
│         │    - Increment lamport_clk   │                    │
│         │                              │                    │
│         ├─────────────────────────────>│                    │
│         │   2. HTTP/JSON Snapshot      │                    │
│         │                              │                    │
│         │                              │ 3. merge_remote_snapshot() │
│         │                              │    - Compare vector_clocks │
│         │                              │    - Apply causality rule  │
│         │                              │    - Resolve conflicts    │
│         │                              │    - Update vector_clock  │
│         │                              │                    │
│         │                              ├─ 4. Return sync_status │
│         │                              │                    │
│         │<─────────────────────────────┤                    │
│         │   5. Sync Status (applied,   │                    │
│         │      skipped, conflicts)     │                    │
│         │                              │                    │
│  ┌──────▼───────┐              ┌───────▼──────┐            │
│  │ Prometheus   │              │ Prometheus   │            │
│  │ - sync metrics             │ - sync metrics             │
│  └──────────────┘              └──────────────┘            │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

#### Conflict Resolution Rules

1. **Lamport Clock Ordering**: Higher clock value wins
2. **Vector Clock Comparison**: Most recent wins
3. **Source Node Tracking**: Track knowledge provenance
4. **UNIQUE Constraint**: `(sub, pred, obj)` prevents duplicates

#### CRDT Data Model

```sql
CREATE TABLE fact_triples (
    id TEXT PRIMARY KEY,
    sub TEXT NOT NULL,
    pred TEXT NOT NULL,
    obj TEXT NOT NULL,
    metadata TEXT,
    timestamp REAL DEFAULT (unixepoch('now', 'subsec')),
    importance REAL DEFAULT 1.0,
    access_count INTEGER DEFAULT 0,
    vector_clock TEXT,      -- JSON: {"node1": 3, "node2": 5}
    lamport_clock INTEGER DEFAULT 0,
    source_node_id TEXT,
    UNIQUE(sub, pred, obj) ON CONFLICT REPLACE
);
```

### Monitoring and Alerting

#### Prometheus Metrics

| Metric | Type | Labels | Purpose |
|--------|------|--------|---------|
| `factgraph_freshness_decay_executions_total` | Counter | status | Decay execution tracking |
| `factgraph_freshness_updated_facts` | Gauge | - | Facts updated per decay |
| `factgraph_crdt_sync_snapshots_generated_total` | Counter | node_id, snapshot_type | Snapshot generation |
| `factgraph_crdt_sync_snapshots_merged_total` | Counter | source_node, status | Snapshot merge tracking |
| `factgraph_crdt_sync_facts_per_snapshot` | Histogram | - | Snapshot size distribution |
| `factgraph_fact_freshness_score` | Gauge | age_bucket | Freshness distribution |

#### Alert Rules

See [monitoring/prometheus/alerts/phase3_rules.yml](monitoring/prometheus/alerts/phase3_rules.yml)

**Critical Alerts**:
- `FreshnessDecayFailed` - Decay operations failing
- `CRDTSyncFailed` - Sync failure rate > 10%

**Warning Alerts**:
- `LargeSnapshotSize` - 95th percentile > 5000 facts
- `StaleDataRatio` - 90+ day old facts > 30%

**Info Alerts**:
- `LowFreshnessDecayActivity` - No decay in 24h
- `DefaultNodeIDInUse` - Using default "local" node ID

### Configuration

#### Environment Variables

```bash
# Required for production multi-node deployments
export BOS_NODE_ID="node-$(hostname)-$(uuidgen | cut -c1-8)"
```

#### Harvest Scheduler Config

```toml
# /etc/b-os/harvest_scheduler.toml
[hypothesis.phase3]
enable_freshness_decay = true
decay_schedule = "0 2 * * *"  # Daily at 2 AM
threshold_days = 90
decay_factor = 0.5

[crdt_sync]
enable = true
remote_nodes = ["node1.example.com", "node2.example.com"]
sync_interval_seconds = 300
max_snapshot_size = 5000
enable_incremental_sync = true
```

### Documentation References

- [Operations Guide](docs/40-operations/README.md)
- [Runbook](docs/40-operations/46-runbook.md)
- [Deployment Guide](docs/40-operations/42-deployment-guide.md)
- [SLO Baseline](docs/40-operations/43-slo-baseline.md)
- [Grafana Dashboard](monitoring/grafana/dashboards/phase3_overview.json)

---

## Phase 7: Simulation→Reality (P0 Gap Closure)

### Overview

Phase 7 replaces simulation stubs with production-grade implementations, closing all P0 gaps identified during integration testing. The phase transitions B-OS from a prototype with mocked transports and placeholder stores into a system with real TCP federation, self-contained vector search, deterministic RL rewards, and automated deployment.

### New Components

| Component | Path | Purpose |
|-----------|------|---------|
| **TcpFederationTransport** | `nucleus/Z-Microkernel/mesh/protocols/tcp_federation_transport.py` | Real TCP transport layer with TcpServer, TcpClient, and TcpFederationTransport replacing mock federation channels |
| **NumpyVectorStore** | `organs/D-Memory/organs/numpy_vector_store.py` | Self-contained numpy-based vector store with SHA-256 text→vector hashing; zero external dependencies |
| **TaskRewardComputer** | `organs/D-Genesis/organs/task_reward_computer.py` | Deterministic RL reward pipeline computing task-level rewards for the MemRL engine |
| **AutoDeployer** | `organs/D-Genesis/organs/auto_deployer.py` | Real subprocess-based RFC→Deploy pipeline replacing manual deployment steps |

### TCP Federation Transport Architecture

```
┌──────────────────┐         TCP          ┌──────────────────┐
│   Node A         │◄───────────────────►│   Node B         │
│  ┌─────────────┐ │                      │ ┌─────────────┐  │
│  │ TcpServer   │ │   TcpFederation     │ │ TcpServer   │  │
│  │ TcpClient   │◄──► Transport ◄───────►│ TcpClient   │  │
│  └─────────────┘ │                      │ └─────────────┘  │
│       ↑          │                      │       ↑          │
│  Z-Microkernel   │                      │  Z-Microkernel   │
│  mesh/protocols  │                      │  mesh/protocols  │
└──────────────────┘                      └──────────────────┘
```

---

## Phase 7-5: Integration Bridges

### Overview

Phase 7-5 introduces six integration bridges that connect previously isolated subsystems into a cohesive runtime. Each bridge follows the adapter pattern — translating events between two subsystems without coupling them directly.

### Bridge Components

| Bridge | Path | Connects | Direction |
|--------|------|----------|-----------|
| **SwarmDiscoveryBridge** | `organs/D-Execution/organs/engine/swarm_discovery_bridge.py` | SwarmLifecycleManager → DHT + CRDT | Swarm topology changes propagate to distributed state |
| **RetroDnaPersister** | `organs/D-Genesis/organs/retro_dna_persister.py` | Retrotranscription → DNA persistence | Evolution results persist as genome snapshots |
| **ComputeWorkerBridge** | `organs/D-Execution/organs/engine/compute_worker_bridge.py` | ComputePool → WorkerRegistry | Worker capacity syncs to registry for scheduling |
| **SynapseHeartbeatBridge** | `nucleus/Z-Microkernel/mesh/synapse/synapse_heartbeat_bridge.py` | SynapseHealthProbe → BOS Daemon | Health probes feed daemon-level liveness detection |
| **EgoTaskBridge** | `organs/D-Execution/organs/engine/ego_task_bridge.py` | EgoEngine → TaskManager | Autonomous exploration goals route as executable tasks |
| **IntegrationCoordinator** | `nucleus/Z-Microkernel/mesh/integration_coordinator.py` | All bridges → Unified lifecycle | Coordinates bridge startup, shutdown, and health checks |

### Integration Topology

```
                    IntegrationCoordinator
                    (Z-Microkernel/mesh/)
                           │
        ┌──────────┬───────┼───────┬──────────┐
        ↓          ↓       ↓       ↓          ↓
   SwarmDisc   ComputeWkr EgoTask SynapseHB RetroDna
   Bridge      Bridge     Bridge  Bridge    Persister
     │            │         │       │          │
     ↓            ↓         ↓       ↓          ↓
   DHT+CRDT   WorkerReg  TaskMgr  Daemon   DNA Store
```

---

## Phase 7-6: Operations Hardening

### Overview

Phase 7-6 adds production-grade security policies, SLO-based alerting, and disaster recovery procedures.

### Security Policies

Ten security policies under `organs/D-Immunity/organs/policies/`:

| Policy | File | Purpose |
|--------|------|---------|
| Rate Limiting | `rate_limit.py` | Request rate caps per identity |
| Input Sanitizer | `input_sanitizer.py` | Injection and XSS prevention |
| Privilege Escalation | `privilege_escalation.py` | Prevents unauthorized elevation |
| Session Timeout | `session_timeout.py` | Idle session expiration |
| Resource Quota | `resource_quota.py` | Per-agent resource caps |
| Audit Trail | `audit_trail.py` | Immutable action logging |
| Network Isolation | `network_isolation.py` | Cross-domain network boundaries |
| Secret Rotation | `secret_rotation.py` | Automated credential cycling |
| Integrity Check | `integrity_check.py` | Binary and config hash validation |
| Anomaly Detection | `anomaly_detection.py` | Behavioral drift alerting |

### SLO-Based Alerting

Prometheus alert rules in `monitoring/alert_rules.yaml` define SLO targets:

- **Availability SLO** — 99.9% uptime target with multi-window burn rate alerts
- **Latency SLO** — P99 latency budgets per API endpoint
- **Error Rate SLO** — Error budget tracking with automatic page escalation

### Disaster Recovery

Full DR runbook at `docs/40-operations/disaster_recovery_runbook.md` covering:

- Node failure recovery procedures
- Data restoration from CRDT snapshots
- Federation partition healing
- Rollback and state reconciliation

---

## Phase 8: Final Gap Closure

### Overview

Phase 8 closes the remaining integration gaps by introducing end-to-end lifecycle orchestration, knowledge pipeline bridging, and cross-node healing. With this phase, the system achieves full operational completeness across all 25 capabilities at ≥95% coverage.

**Current stats**: 12 domains · 40+ CLI commands · 7,140+ Python files · 11,000+ unit tests · 25 capabilities ≥ 95%

### New Components

| Component | Path | Purpose |
|-----------|------|---------|
| **LifecycleOrchestrator** | `organs/D-Execution/organs/engine/lifecycle_orchestrator.py` | End-to-end lifecycle: Bootstrap → Ego → Harvest → Evolve → Retrotranscribe |
| **HarvestIntegrationBridge** | `organs/D-KnowledgeIntegration/organs/harvest_integration_bridge.py` | Connects D-Harvest output to FactGraph ingestion pipeline |
| **FederationHealer** | `organs/D-Immunity/organs/federation_healer.py` | Cross-node healing with broadcast protocol for partition recovery |

### Lifecycle Orchestrator Pipeline

```
┌─────────┐    ┌─────┐    ┌─────────┐    ┌────────┐    ┌─────────────────┐
│Bootstrap│───►│ Ego │───►│ Harvest │───►│ Evolve │───►│ Retrotranscribe │
└─────────┘    └─────┘    └─────────┘    └────────┘    └─────────────────┘
     │            │            │              │                  │
     ↓            ↓            ↓              ↓                  ↓
  Init agent   Generate    Collect &      Apply RL           Persist
  context      vision &    integrate      rewards &          results
               goals       knowledge      evolve DNA         to genome
```

The LifecycleOrchestrator drives the full agent lifecycle as a single coordinated pipeline, ensuring each stage completes before the next begins and emitting EventBus signals at each transition.

### Cross-Node Healing

FederationHealer monitors federation health and broadcasts healing requests when partition events are detected:

```
Node A ──partition──► Node B
   │                     │
   └── FederationHealer ─┘
          │
          ├─ Detect: missing heartbeats
          ├─ Diagnose: CRDT divergence check
          ├─ Heal: broadcast reconciliation
          └─ Verify: post-heal consistency
```

---

## Epoch Omega Architecture (v7.0.0)

### Cross-Context Association
- `AssociationEngine` discovers latent similarity across memory domains
- `ProceduralMapper` maps procedural knowledge for reuse
- Integrated into `InferenceOracle` with bounded memory constraints

### Physical Resource Enforcement
- Linux cgroups v2 memory limits for worker sandboxing
- Sigmoid-scaled reputation feedback loop in D-Economy
- Real psutil-based telemetry (CPU, memory, disk)

### Federated Self-Healing
- `AutoHealer` with procedural memory distillation
- Cross-federation fact broadcasting for repair knowledge sharing
- `DurableMessageBridge` for reliable cross-node messaging

### Neural Topology Monitoring
- D-Monitoring domain with topology visualization
- D-Logos fault tolerance policy enforcement

---

## State Management Architecture (v9.0.0 - v10.0.0)

### Overview

StateMgmt provides centralized state management for Z-Microkernel components with atomic transitions, persistence, and distributed consistency.

### Components

| Component | Layer | Purpose | Key Features |
|-----------|-------|---------|--------------|
| **StateMgmt** | L1 (Z-Microkernel) | Centralized state management | Atomic transitions, SQLite persistence, hooks |
| **EncryptedStateMgmt** | L1 (Z-Microkernel) | Encrypted state storage | AES-256 metadata encryption, PBKDF2 key derivation |
| **DistributedStateMgmt** | L1 (Z-Microkernel) | Distributed state consistency | Leader-Follower replication, event sourcing |
| **SemanticCacheV2** | L0 (Z-Spore) | Intelligent intent caching | Embedding-based similarity, LRU eviction |

### StateMgmt Features

```python
# Core state management
state_mgmt = StateMgmt(db_path=":memory:")
transition = await state_mgmt.transition(
    entity_id="organ-1",
    to_state="running",
    state_type=StateType.ORGAN,
    metadata={"version": "1.0.0"}
)
```

**Key Capabilities:**
- Atomic state transitions with SQLite persistence
- Transition history tracking (1000 entries in-memory)
- Hook system for reactive behavior
- WAL mode for improved concurrency
- Persistent connections (50x performance improvement)

### EncryptedStateMgmt

Transparent encryption for sensitive metadata:

```python
from nucleus.Z_Microkernel.organs.state_mgmt_encrypted import (
    EncryptedStateMgmt, generate_encryption_key
)

key = generate_encryption_key()
sm = EncryptedStateMgmt(db_path="state.db", encryption_key=key)

# If you use a password-like string instead, set BOS_STATEMGMT_SALT
# (or pass key_derivation_salt) explicitly.
```

**Security Features:**
- AES-256 encryption for metadata at rest
- Direct Fernet key storage (`BOS_STATEMGMT_ENCRYPTION_KEY`)
- PBKDF2 key derivation (100,000 iterations) for password-like key material with explicit `BOS_STATEMGMT_SALT`
- Backward compatible with unencrypted data

### DistributedStateMgmt

Event-sourced replication for multi-node consistency:

```python
sm = DistributedStateMgmt(
    node_id="node-1",
    peers=["node-2:8080", "node-3:8080"]
)
sm.become_leader()  # Promote to leader
```

**Distributed Features:**
- Leader-Follower architecture
- Event sourcing replication log
- Async replication to peers
- Cluster status reporting

### SemanticCacheV2

Embedding-based semantic similarity for intent classification:

```python
from nucleus.Z_Spore.archetypes.semantic_cache_v2 import SemanticCacheV2

cache = SemanticCacheV2(
    similarity_threshold=0.85,
    max_size=10000
)
```

**Caching Features:**
- Cosine similarity matching
- Optional sentence-transformers integration
- Hash-based fallback embeddings
- LRU eviction with TTL expiration

### Performance Characteristics

| Component | Metric | Value |
|-----------|--------|-------|
| StateMgmt (persistent) | Connection overhead | ~0.1ms (50x improvement) |
| StateMgmt | Transition latency | ~0.01ms |
| SemanticCacheV2 | Exact match lookup | ~0.001ms |
| DHT Federation | HTTP connection reuse | >80% |

### Security Considerations

1. **Encryption**: Metadata encrypted with AES-256-GCM via Fernet
2. **Key Management**: Keys derived from environment or provided explicitly
3. **Input Validation**: All public methods validate inputs (type, length, format)
4. **SQL Injection**: All queries use parameterized statements

### Observability

State management components emit metrics:
- `statemgmt_transition_total` - Total state transitions
- `statemgmt_transition_latency_seconds` - Transition latency
- `intent_classifier_cache_hit_rate` - Cache hit rate
- `dht_node_count` - DHT ring node count

See [Prometheus Exporter](monitoring/prometheus_exporter.py) for implementation.

---

## Configuration & Database Management (v9.0.0+)

### Overview

Unified configuration and database path management for consistent, maintainable, and observable B-OS deployments.

### Components

| Component | Purpose | Location |
|-----------|---------|----------|
| **DatabaseConfig** | Unified database path management | `nucleus/Z_Microkernel/constants/database_config.py` |
| **SQLiteConfig** | SQLite optimization settings | `nucleus/Z_Microkernel/constants/database_config.py` |
| **ConnectionPoolConfig** | Connection pool defaults | `nucleus/Z_Microkernel/constants/database_config.py` |
| **bos_config_validate** | Configuration validation CLI | `bin/bos_config_validate.py` |

### Database Path Management

**Unified Database Directory Structure:**
```
~/.bos/data/db/
├── core/              # Core system databases
│   └── registry.db
├── state/             # State management databases
│   └── state_mgmt.db
└── organs/            # Domain-specific databases
    ├── memory/memory.db
    ├── economy/metabolic.db
    ├── immunity/audit_log.db
    └── execution/task_state.db
```

**Environment Variables:**

| Variable | Default | Purpose |
|----------|---------|---------|
| `BOS_ROOT` | `~/.bos` | BOS root directory |
| `BOS_STATEMGMT_DB` | `~/.bos/data/db/state/state_mgmt.db` | StateMgmt database path |
| `BOS_REGISTRY_DB` | `~/.bos/data/db/core/registry.db` | Registry database |
| `BOS_MEMORY_DB` | `~/.bos/data/db/organs/memory/memory.db` | Memory database |
| `BOS_TEST_MODE` | `0` | Test mode (uses :memory: databases) |

**Usage:**
```python
from nucleus.Z_Microkernel.constants import DatabaseConfig

# Get unified database path
db_path = DatabaseConfig.get_state_mgmt_db()
# Returns: ~/.bos/data/db/state/state_mgmt.db

# Get component database
db_path = DatabaseConfig.get_component_db("memory")
# Returns: ~/.bos/data/db/state/memory/memory.db

# Get custom path via environment
import os
os.environ["BOS_STATEMGMT_DB"] = "/custom/path/state.db"
db_path = DatabaseConfig.get_state_mgmt_db()
# Returns: /custom/path/state.db
```

### SQLite Configuration

**Centralized PRAGMA Settings:**

| Setting | Value | Purpose |
|---------|-------|---------|
| `journal_mode` | `WAL` | Write-ahead logging for concurrency |
| `synchronous` | `NORMAL` | Balance between safety and speed |
| `busy_timeout` | `5000ms` | Wait for locks instead of failing |
| `cache_size` | `-64000` | 64MB page cache |
| `journal_size_limit` | `67108864` | 64MB WAL size limit |

**Usage:**
```python
from nucleus.Z_Microkernel.constants import SQLiteConfig

# Apply optimizations to connection
conn = sqlite3.connect(db_path)
SQLiteConfig.apply_optimizations(conn)
```

### Configuration Validation

**CLI Tool:**
```bash
# Validate all configurations
python bin/bos_config_validate.py

# Check specific areas
python bin/bos_config_validate.py --check-db
python bin/bos_config_validate.py --check-env
python bin/bos_config_validate.py --check-constants
```

**Validation Output:**
```
============================================================
  Database Configuration
============================================================
  Status: OK
============================================================
  Paths:
    bos_root: /Users/xiamingxing/.bos
    state_mgmt_db: /Users/xiamingxing/.bos/data/db/state/state_mgmt.db
    ...
============================================================
  ✅ All checks passed!
============================================================
```

### Migration from Hardcoded Paths

**Before:**
```python
# Hardcoded path
db_path = str(Path.home() / ".bos" / "state_mgmt.db")
```

**After:**
```python
# Unified configuration
from nucleus.Z_Microkernel.constants import DatabaseConfig
db_path = DatabaseConfig.get_state_mgmt_db()
```

### Benefits

1. **Consistency**: All components use unified path management
2. **Configurability**: Environment variables for customization
3. **Testability**: Easy switch to in-memory databases for testing
4. **Observability**: Validation tools for quick diagnostics
5. **Performance**: Centralized SQLite optimizations

## Hive Immune Response Model (TRK-042)

Epoch Omega introduces the **Hive Immune Response**, a decentralized self-healing mechanism that leverages swarm intelligence to resolve local execution failures.

### Component Topology

1.  **Emergency Audit Request (EAR)**: Triggered by local hard failures. Contains exception type, traceback, and failing code snippet.
2.  **Expert Discovery**: Uses `ReputationLedger` to identify neighbors with the `@Devil` (SecurityAudit) role.
3.  **Distributed RCA**: Auditor nodes perform post-mortem analysis using their local LLM Gateway.
4.  **Hive Fix Package**: A remediated code patch with a confidence score.
5.  **Autonomous Recovery**: High-confidence fixes (Ω ≥ 0.9) are automatically injected via `HotLoader`.

### Recovery Lifecycle

```mermaid
sequenceDiagram
    participant NodeA as Failing Node
    participant Swarm as Swarm Experts (@Devil)
    participant HL as HotLoader

    NodeA->>NodeA: Hard Failure Detected
    NodeA->>Swarm: Broadcast EAR (Traceback + Code)
    Swarm->>Swarm: Distributed RCA (LLM Analysis)
    Swarm-->>NodeA: Return Hive Fix Package
    alt Confidence >= 0.9
        NodeA->>HL: Trigger safe_reload()
        HL-->>NodeA: System Healed
    else Confidence < 0.9
        NodeA->>NodeA: Apply Organ Quarantine
    end
```

### Observability & Alerts

- **Red Alert State**: Triggered in TUI during active EAR broadcast.
- **Quarantine Registry**: Persistent log of isolated organs at `quarantine.db`.

## 最新架构拓扑 (Synced 2026-04-28)
```mermaid
graph TD
    Z_Microkernel[Z-Microkernel] --> D_Execution[D_Execution]
    Z_Microkernel --> D_Memory[D_Memory]
    D_Execution --> D_Gateway[D_Gateway]
    D_Execution --> D_Genesis[D_Genesis]
    D_Memory --> D_Economy[D_Economy]
    D_Immunity[D_Immunity] -.-> Z_Microkernel
```
