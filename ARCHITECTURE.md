# SharedBrain B-OS Architecture

## Overview

SharedBrain B-OS is a biologically-inspired operating system built on the principle of soft-coding and anatomical mapping. The system follows a strict layer dependency model: organs → Z-Microkernel → Z-Core → Z-Spore.

## Core Principles

### Single Source of Truth (SSOT)
Configuration and state managed centrally through `nucleus/Z-Microkernel/` with logical path resolution to physical locations.

### Thread-Safe State Management
All shared state protected by locks or async primitives to prevent race conditions in concurrent agent execution.

### Soft-Coding Axiom
Behavior driven by configuration rather than hardcoded logic, enabling flexible runtime adaptation.

### Materialization Axiom
Runtime behavior derived from the combination of code and configuration working together.

## System Layers

```
┌─────────────────────────────────────────┐
│         Organs (D-*)                │  ← Application Logic
│  D-Execution, D-Memory, D-Economy    │
│  D-Immunity, D-Logos, D-Excretion  │
│  D-Gateway, D-Monitoring, D-Governance  │
├─────────────────────────────────────────┤
│      Z-Microkernel                 │  ← Cross-Domain Coordination
│  PathResolver, EventBus, StateMgmt    │
│  ResourceLock, CausalityEngine      │
├─────────────────────────────────────────┤
│        Z-Core                       │  ← Core Services
│  BOSUri, ValidationHistory, Project  │
│  PathResolver, FactGraph, Metrics    │
├─────────────────────────────────────────┤
│        Z-Spore                      │  ← Primordial Base
│  BaseMembrane, BaseEvent, etc.     │
└─────────────────────────────────────────┘
```

## Key Architecture Documents

### Core Architecture
- [B-OS Architecture](docs/20-architecture/21-b-os-architecture.md) - Detailed system design with layer decomposition, domain responsibilities, and communication patterns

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

## Domain Architecture

| Domain | Purpose | Key Components |
|---------|---------|---------------|
| D-Execution | Agent orchestration | SwarmLifecycleManager, WorkerPool, A2A Protocol |
| D-Memory | Knowledge management | FactGraph, SemanticSearch, InformationPipeline, Adaptive Freshness, CRDT Sync |
| D-Economy | Resource allocation | EnergyLedger, EnergyOptimizer |
| D-Gateway | External interfaces | MCP Server, HTTP RPC, Cognitive Gateway |
| D-Immunity | Security & protection | ImmunityGuard, ResourceLock, RateLimiter |
| D-Logos | Truth management | ValidationHistory, TruthAudit |
| D-Excretion | Archive & cleanup | ArchiveManager, KnowledgeDistiller |
| D-Genesis | Metabolic learning | MemRL Engine, ExplorationEngine |
| D-Monitoring | Observability | MetricsCollector, AlertRouter, SLA Calculator |
| D-Governance | Decision making | CognitiveLoop, HarvestScheduler, Evolution Metrics |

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
- [Operator Manual](docs/30-user-guides/32-operator-manual.md) - Operations guide
- [API Reference](docs/60-api/) - API documentation

## Layer Assignment Rules

Each architectural component follows strict layer assignment:

1. **Organs (D-*)** - Application logic and domain-specific behaviors
2. **Z-Microkernel** - Cross-domain coordination and infrastructure
3. **Z-Core** - Core shared services and state management
4. **Z-Spore** - Primordial base types and interfaces

Components must only depend on layers at or below their own level in the hierarchy. This ensures clear separation of concerns and enables independent evolution of each layer.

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

- [Phase 3 Operations Manual](docs/operations/phase3_operations_manual.md)
- [Phase 3 Alert Runbook](docs/monitoring/phase3_alerts_runbook.md)
- [Canary Deployment Plan](docs/deployment/phase3_canary_plan.md)
- [Rollback Runbook](docs/deployment/phase3_rollback_runbook.md)
- [Grafana Dashboard](monitoring/grafana/dashboards/phase3_overview.json)
