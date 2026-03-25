# Digital Twin Pipeline

The SharedBrain system implements a **Perception → Cognition → Memory → Action** (PCMA) loop as its digital twin core. Each "D-organ" is a specialized module that maintains synchronized state across distributed nodes.

> **Naming convention note:** Directory names use `D-Harvest` (hyphen) format, while Python import paths use `D_Harvest` (underscore) format due to Python package name restrictions. Both refer to the same organ. See `organs/D-Harvest → D_Harvest` symlink.

---

## Layer Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    D-HARVEST (Perception)                       │
│  HarvestPipeline → VectorEmbeddingPipeline → KnowledgeSyncEventBus│
│ 感知层：多源知识抽取、向量化、同步事件广播                          │
└────────────────────────────┬────────────────────────────────────┘
                             │ publish_knowledge_created / updated
                             │ via KnowledgeSyncEventBus
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                     D-MEMORY (Storage)                           │
│  HoloMemory (WM/LTM dual-store)  ↔  FactGraph (TripleStore)    │
│  ↕ (bidirectional sync)                                          │
│                  D-LOGOS (Documentation Intelligence)             │
│  记忆层：短期/长期记忆体 · Ebbinghaus 遗忘曲线 · CRDT 分布式同步   │
└────────────────────────────┬────────────────────────────────────┘
                             │ EventBus: MEMORY_WRITTEN / _READ /
                             │ _CONSOLIDATED / _FORGOTTEN
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                D-EXECUTION (Cognition)                          │
│  ExecutionCoordinator.call() via BOS-URI routing               │
│  执行层：CLI 工具调度 · Agent 编排 · 关联引擎                     │
│  ├─ bos://agent/*      → CLI avatar / plugin workers           │
│  ├─ bos://tool/*       → ToolDispatcher (archetype YAML)        │
│  ├─ bos://execution/*  → Intent digest, task spawn/rollback     │
│  ├─ bos://economy/*    → EnergyLedger, ReputationLedger         │
│  ├─ bos://genesis/*    → EvolutionForge archetype distillation  │
│  └─ bos://memory/*     → UnifiedMemoryAPI                       │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                  D-GATEWAY (Output / Action)                    │
│  URIRegistrar → APIGateway / P2PDiscovery / FederationRouter   │
│  网关层：HTTP/WS 服务 · P2P 广播 · 跨节点联邦 · 愈合修复          │
│  ├─ bos://gateway/p2p/*         → P2P broadcast / query         │
│  ├─ bos://gateway/federation/* → Cross-node routing            │
│  ├─ bos://gateway/healing/*     → Federated self-healing       │
│  └─ bos://gateway/memory/flow/* → Memory flow tracking stats    │
└────────────────────────────┬────────────────────────────────────┘
                             │ HarvestEvolutionBridge
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   D-GENESIS (Evolution)                         │
│  EvolutionLoop ← HarvestEvolutionBridge                          │
│  进化层：候选抽取 → 适应度评估 → 审计 → 应用                       │
│  输出：ArchetypeStore → ToolDispatcher (新工具注册)              │
└─────────────────────────────────────────────────────────────────┘
```

---

## Data Flow Description

### 1. Perception (D-Harvest)

D-Harvest ingests raw data from external sources and converts it into structured knowledge.

**Pipeline:**
```
Input Sources → HarvestPipeline → Extractors → KnowledgeFact[]
                                              ↓
                        VectorEmbeddingPipeline → EmbeddingResult[]
                                              ↓
                        KnowledgeSyncEventBus.publish_knowledge_created()
```

**Key APIs:**

| Class | Method | Signature |
|-------|--------|-----------|
| `HarvestPipeline` | `harvest_file` | `(file_path) -> list[KnowledgeFact]` |
| `HarvestPipeline` | `harvest_path` | `(path) -> list[KnowledgeFact]` |
| `HarvestPipeline` | `register_extractor` | `(extractor: BaseExtractor) -> None` |
| `VectorEmbeddingPipeline` | `process_item` | `(item_id, title, body, metadata?) -> EmbeddingResult` |
| `VectorEmbeddingPipeline` | `process_batch` | `(items) -> list[EmbeddingResult]` |
| `KnowledgeSyncEventBus` | `publish_knowledge_created` | `(item_id, uri, title, quality_score, metadata?) -> str` |
| `KnowledgeSyncEventBus` | `publish_knowledge_updated` | `(item_id, uri, title, quality_score, changes?, metadata?) -> str` |
| `KnowledgeSyncEventBus` | `subscribe` | `(subscriber: IKnowledgeSubscriber) -> None` |

**Event Types Published:**
- `KnowledgeCreatedEvent`
- `KnowledgeBatchCreatedEvent`
- `KnowledgeUpdatedEvent`
- `KnowledgeDeletedEvent`

---

### 2. Documentation Intelligence (D-Logos)

D-Logos provides document governance, schema validation, and content intelligence for the entire system. It enforces AGENTS.md compliance, manages document freshness, and ensures architecture-code isomorphism.

**Architecture:**
```
D-Harvest events → SectionIndexBuilder → Document Genome
D-Memory writes  → ContextCompiler → AgentContextStep
nucleus/Z-Core/L2-Law/rules/ → MetaValidate → Alignment checks
```

**Key APIs:**

| Class | Method | Signature |
|-------|--------|-----------|
| `Pipeline` | `run` | `(dry_run=False) -> PipelineResult` |
| `ContextCompiler` | `compile_context` | `(task) -> AgentContext` |
| `MetaValidate` | `validate` | `(doc_path, doc_type) -> ValidationResult` |
| `SectionIndexer` | `build_index` | `(root_dir) -> SectionIndex` |

**D-Logos is invoked cross-layer:** all other organs delegate documentation governance to D-Logos for compliance checking, freshness validation, and RFC alignment. It operates bidirectionally with D-Memory, reading graph state and writing document metadata.

---

### 3. Memory (D-Memory)

D-Memory provides dual-tier storage (Working Memory + Long-Term Memory) with Ebbinghaus forgetting and CRDT-based distributed sync.

**Architecture:**
```
D-Harvest events → FactGraphSubscriber → FactGraph → TripleStore (SQLite)
                                                     ↓
                              HoloMemory ← CRDTEngine (conflict resolution)
                              (WM/LTM)        ↓
                               FTS/Vector search
```

**HoloMemory (Dual-Tier Store):**

| Method | Signature | Description |
|--------|-----------|-------------|
| `write` | `(key, value, importance=0.5, ttl=3600, sacred=False, tags?, memory_type?)` | Write to WM; auto-promotes to LTM |
| `read` | `(key) -> str \| None` | WM priority, falls back to LTM |
| `forget` | `(key) -> bool` | Explicit deletion with tombstone |
| `consolidate` | `(key) -> bool` | WM → LTM transfer |
| `keyword_search` | `(query, limit=5) -> list` | FTS5 full-text search |
| `semantic_search` | `(query, limit=5) -> list` | Vector similarity search |
| `extract_and_store_facts` | `(source_text, source_uri) -> int` | Extract and store KnowledgeFacts |
| `query_graph` | `(start_entity, max_depth=2, direction="forward") -> list` | Graph traversal |

**FactGraph (Graph Facade):**

| Method | Signature | Description |
|--------|-----------|-------------|
| `add_fact` | `(sub, pred, obj, metadata?) -> str` | Add single fact; returns fact ID |
| `add_facts` | `(facts, _remote_sync=False) -> list[str]` | Batch add |
| `query` | `(sub?, pred?, obj?) -> list[dict]` | Triple pattern query |
| `recursive_query` | `(start_node, max_depth=5, direction="forward") -> list` | Multi-hop traversal |
| `causal_query` | `(start_node, max_depth=5) -> list` | Causal chain traversal |
| `fts_search` | `(query_text, limit=100) -> list` | Full-text search |
| `get_diff` | `(params) -> dict` | CRDT diff for sync |
| `apply_sync` | `(params) -> dict` | Apply remote CRDT snapshot |
| `generate_sync_snapshot` | `(since_timestamp?) -> dict` | Generate snapshot |
| `merge_remote_snapshot` | `(remote_snapshot) -> dict` | Merge remote state |
| `federated_query` | `(params) -> dict` | P2P neighbor sync query |

**Events Published via EventBus:**
- `MEMORY_WRITTEN`, `MEMORY_READ`, `MEMORY_EXPIRED`
- `MEMORY_CONSOLIDATED`, `MEMORY_FORGOTTEN`
- `MEMORY_SYNC_REQUESTED`

---

### 4. Cognition (D-Execution)

D-Execution routes all execution RPC via BOS-URI (`bos://domain/resource/action`) through an `ExecutionCoordinator`.

**Routing Table:**

| BOS-URI Domain | Handler | Target |
|----------------|---------|--------|
| `bos://agent/*` | `_handle_agent_call` | CLI avatar workers, plugin bridges |
| `bos://tool/*` | `_handle_tool_call` | ToolDispatcher → archetype YAML |
| `bos://execution/*` | `_handle_execution_call` | Intent digest, task spawn/rollback |
| `bos://economy/*` | `_handle_economy_call` | EnergyLedger, ReputationLedger |
| `bos://genesis/*` | `_handle_genesis_call` | EvolutionForge archetype distillation |
| `bos://memory/*` | `_handle_memory_call` | UnifiedMemoryAPI |

**ExecutionCoordinator:**

```python
class ExecutionCoordinator(BaseMembrane):
    async def call(self, uri: str, params: dict = None) -> Any
    def health_check() -> dict  # {status, tools_registered, execution_log_size}
    async def agent_call_tool(agent_id, tool_id, action, params) -> dict
```

**ToolDispatcher:**

```python
class ToolDispatcher(BaseMembrane):
    def load_archetypes() -> None   # Load YAML synapse definitions
    def call(tool_id: str, action: str, params: dict) -> dict
    # Returns: {status, data, stderr, exit_code, affordance}
    # Security: validates shell metacharacters via shlex.quote
```

---

### 5. Action (D-Gateway)

D-Gateway exposes the digital twin's capabilities via HTTP/WebSocket APIs and coordinates cross-node federation.

**Route Registration:**

```python
def register_gateway_routes(router: Any) -> None
# Registers handlers for:
# bos://gateway/p2p/*         → P2P discovery, broadcast, query
# bos://gateway/swarm/*        → Swarm coordination
# bos://gateway/federation/*   → Cross-node routing
# bos://gateway/healing/*      → Federated self-healing
# bos://gateway/memory/*       → Memory sync operations
# bos://gateway/memory/flow/*  → Flow tracking stats
```

**Key Components:**

| Component | Role |
|-----------|------|
| `URIRegistrar` | Registers BOS-URI routes with the central router |
| `APIGateway` | HTTP/WebSocket server for external clients |
| `P2PDiscovery` | Peer-to-peer fact sharing and discovery |
| `FederationRouter` | Cross-node communication and state sync |
| `MemoryInjector` | Injects context into incoming requests |
| `HolMemoryInjector` | Injects WM/LTM context |
| `KnowledgeInjector` | Injects extracted knowledge context |

**Memory Sync Pattern (Event-Driven):**
```python
# D-Gateway publishes events instead of direct D-Memory calls:
event = BosEvent(
    event_type=EventType.MEMORY_SYNC_REQUESTED,
    source="gateway",
    target="memory",
    payload={"action": "sync", "node_id": node_id}
)
await event_bus.publish(event)
```

---

### 6. Evolution (D-Genesis)

D-Genesis drives continuous improvement by extracting evolution candidates from harvested knowledge and applying refinements.

**EvolutionLoop Pipeline:**
```
HarvestEvolutionBridge.get_pending_proposals()
        ↓
EvolutionLoop.extract_candidates(target_module)
        ↓
EvolutionLoop.evaluate_candidate(candidate)  → fitness_score (0.0-1.0)
        ↓
EvolutionLoop.audit_candidate(candidate)      → {passed, checks, warnings, errors}
        ↓
EvolutionLoop.apply_candidate(candidate, dry_run=True)  → EvolutionResult
        ↓
ArchetypeStore → ToolDispatcher (new archetype registered)
```

**Key APIs:**

| Method | Signature | Description |
|--------|-----------|-------------|
| `extract_candidates` | `(target_module) -> list[EvolutionCandidate]` | Find improvement candidates |
| `evaluate_candidate` | `(candidate) -> float` | Fitness score 0.0–1.0 |
| `audit_candidate` | `(candidate) -> dict` | Security/safety checks |
| `apply_candidate` | `(candidate, dry_run=True) -> EvolutionResult` | Apply or simulate change |
| `run_cycle` | `(target_module, dry_run=False) -> list[EvolutionResult]` | Full cycle |
| `process_bridge_proposals` | `(bridge?, dry_run=False) -> list[EvolutionResult]` | Process D-Harvest proposals |

**Data Structures:**

```python
@dataclass
class EvolutionCandidate:
    source_file: str
    proposed_change: str
    rationale: str
    fitness_score: float = 0.0

@dataclass
class EvolutionResult:
    candidate: EvolutionCandidate
    accepted: bool
    audit_report: dict
    timestamp: float
```

---

## System-Wide Event Bus

**Path:** `nucleus/Z-Microkernel/organs/event_bus.py`

The `EventBus` singleton provides async pub-sub for loose coupling across all organs.

```python
class EventBus:
    async def publish(self, event: BosEvent) -> None
    def publish_sync(self, event: BosEvent) -> None  # Fire-and-forget
    def subscribe(event_type: EventType, handler: EventHandler) -> None
    def subscribe_async(event_type: EventType, handler: AsyncEventHandler) -> None
    def subscribe_wildcard(target_pattern: str, handler: EventHandler) -> None

@dataclass
class BosEvent:
    event_type: EventType
    source: str      # "gateway", "memory", "execution", "harvest", etc.
    target: str | None  # None = broadcast
    payload: dict
    trace_id: str | None
    timestamp: datetime
```

**Event Type Categories:**

| Category | Events |
|----------|--------|
| Memory | `MEMORY_WRITTEN`, `MEMORY_READ`, `MEMORY_EXPIRED`, `MEMORY_CONSOLIDATED`, `MEMORY_FORGOTTEN`, `MEMORY_SYNC_REQUESTED` |
| Task | `TASK_SUBMITTED`, `TASK_CREATED`, `TASK_STARTED`, `TASK_COMPLETED`, `TASK_FAILED` |
| Economy | `ENERGY_CHARGED`, `ENERGY_DEBITED`, `ENERGY_CRISIS`, `ENERGY_LOW_WARNING` |
| Evolution | `ORGAN_REGISTERED`, `ORGAN_INCUBATED`, `EVOLUTION_PROPOSED`, `EVOLUTION_APPLIED` |
| Harvest | `HARVEST_COMPLETED`, `FINDING_INGESTED` |
| System | `SYSTEM_STARTED`, `SYSTEM_SHUTDOWN`, `CONFIG_CHANGED`, `MODULE_RELOADED` |

---

## Design Patterns

| Pattern | Usage |
|---------|-------|
| **BaseMembrane** | All organs extend `BaseMembrane` for cross-organ membrane security checks |
| **BOS-URI Routing** | `bos://domain/resource/action` for all RPC across organs |
| **Singleton** | `get_instance()` for EventBus, ExecutionCoordinator, FactGraph |
| **Pub-Sub Decoupling** | `KnowledgeSyncEventBus` (D-Harvest) and `EventBus` (system) for loose coupling |
| **Ebbinghaus Forgetting** | HoloMemory uses exponential decay with per-type decay rates |
| **CRDT Vector Clocks** | FactGraph uses vector clocks for distributed sync conflict resolution |
| **Event-Driven Memory Sync** | D-Gateway publishes events rather than calling D-Memory directly |
| **Dual-Tier Storage** | HoloMemory separates Working Memory (fast, volatile) from Long-Term Memory (persistent) |
| **Archetype YAML** | Tool capabilities defined in YAML synapse files; loaded by ToolDispatcher |

---

## Complete Pipeline Cycle

```
1. D-Harvest ingests data
   → HarvestPipeline.harvest_file()
   → VectorEmbeddingPipeline.process_batch()
   → KnowledgeSyncEventBus.publish_knowledge_created()

2. D-Memory receives events
   → FactGraphSubscriber receives event
   → FactGraph.add_facts() stores triples
   → HoloMemory.extract_and_store_facts() creates memory entries
   → EventBus publishes MEMORY_WRITTEN

3. D-Execution processes requests
   → ExecutionCoordinator.call("bos://memory/read", {key})
   → UnifiedMemoryAPI.call() queries D-Memory
   → EventBus publishes MEMORY_READ

4. D-Gateway routes output
   → URIRegistrar routes via BOS-URI
   → P2P broadcast or FederationRouter to other nodes
   → EventBus publishes MEMORY_SYNC_REQUESTED

5. D-Genesis evolves the system
   → HarvestEvolutionBridge.get_pending_proposals()
   → EvolutionLoop.run_cycle() evaluates and audits
   → ArchetypeStore stores new archetypes
   → ToolDispatcher.load_archetypes() registers new tools
   → EventBus publishes EVOLUTION_APPLIED
```
