---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Updated: '2026-03-14'
Layer: L3
Summary: Enhanced NKS API Reference - Complete developer documentation for Neural
  Knowledge System
Tags:
- api
- nks
- reference
- documentation
Authority: docs/AGENTS.md
---

# Enhanced NKS API Reference

> **Version**: 1.0.0  
> **Last Updated**: 2026-03-04  
> **Status**: ACTIVE  
## Overview

### What is Enhanced NKS?

**NKS (Neural Knowledge System)** is B-OS's knowledge graph infrastructure for code understanding and analysis. The Enhanced NKS extends the base system with:

- **AST-based code extraction** via Tree-sitter
- **Advanced graph queries** with path finding and centrality analysis
- **Impact analysis** for change management
- **MCP protocol bridge** for agent integration

### Key Capabilities

| Capability | Description | Component |
|------------|-------------|-----------|
| Multi-language Parsing | Extract entities from Python, JavaScript, TypeScript | TreeSitterExtractor |
| Call Graph Analysis | Generate upstream/downstream call graphs | GraphQueryEngine |
| Impact Analysis | Assess risk of code changes | ImpactAnalyzer |
| Dead Code Detection | Find orphaned/unused entities | GraphQueryEngine |
| Path Finding | Find connection paths between entities | GraphQueryEngine |
| MCP Integration | Expose NKS via Model Context Protocol | NKSMCPBridge |

### Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Enhanced NKS Architecture                 │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌──────────────┐ │
│  │TreeSitterExtractor│ │  GraphQueryEngine │ │ImpactAnalyzer│ │
│  │  (Extraction)   │  │    (Query)      │  │  (Analysis)  │ │
│  └────────┬────────┘  └────────┬────────┘  └──────┬───────┘ │
│           │                    │                   │         │
│           ▼                    ▼                   ▼         │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              GraphStore (SQLite Backend)                │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐  │ │
│  │  │ Entities │  │ Relations│  │ Candidate Entities   │  │ │
│  │  └──────────┘  └──────────┘  └──────────────────────┘  │ │
│  └────────────────────────────────────────────────────────┘ │
│                             │                                │
│                             ▼                                │
│  ┌────────────────────────────────────────────────────────┐ │
│  │              NKSMCPBridge (MCP Protocol)                │ │
│  │  • nks_query_entity                                     │ │
│  │  • nks_get_call_graph                                   │ │
│  │  • nks_analyze_change_impact                            │ │
│  └────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```
### GraphQueryEngine

Advanced graph query capabilities on relational storage. Implements graph algorithms (BFS, centrality analysis) on top of SQLite-based GraphStore.

#### Class Description

```python
class GraphQueryEngine(BaseMembrane):
    """
    GraphQueryEngine - Advanced graph query capabilities on relational storage.
    
    Implements graph algorithms (BFS, centrality analysis) on top of
    SQLite-based GraphStore. Optimized for code analysis use cases:
    - Path finding between entities
    - Call graph generation
    - Dead code detection (orphan finding)
    - Impact analysis (centrality)
    """
```

#### Constructor

```python
def __init__(self, graph_store: GraphStore) -> None
```

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `graph_store` | `GraphStore` | Yes | GraphStore instance for data access |

**Example**:
```python
from nks import GraphStore, GraphQueryEngine

store = GraphStore(db_path="/path/to/graph.db")
engine = GraphQueryEngine(graph_store=store)
```

#### Query Methods

##### `find_paths`

```python
def find_paths(
    self,
    source_id: str,
    target_id: str,
    max_depth: int = 5,
    relation_types: list[str] | None = None,
    max_paths: int = 10,
) -> list[PathResult]
```

Find paths between two entities using BFS.

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source_id` | `str` | - | Starting entity ID |
| `target_id` | `str` | - | Target entity ID |
| `max_depth` | `int` | 5 | Maximum search depth |
| `relation_types` | `list[str] \| None` | None | Optional list of relation types to follow |
| `max_paths` | `int` | 10 | Maximum number of paths to return |

**Returns**: List of `PathResult` objects, sorted by path length

**Raises**: `ValueError` if source or target entity doesn't exist

##### `find_shortest_path`

```python
def find_shortest_path(
    self,
    source_id: str,
    target_id: str,
    max_depth: int = 10,
    relation_types: list[str] | None = None,
) -> PathResult | None
```

Find the shortest path between two entities.

**Returns**: `PathResult` with shortest path, or `None` if no path found

##### `get_call_graph`

```python
def get_call_graph(
    self,
    function_id: str,
    depth: int = 2,
    direction: str = "both",
    relation_types: list[str] | None = None,
) -> dict[str, CallGraphNode]
```

Generate a call graph centered on a function.

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `function_id` | `str` | - | Center function entity ID |
| `depth` | `int` | 2 | How many levels to traverse |
| `direction` | `str` | "both" | Direction: `incoming` (callers), `outgoing` (callees), or `both` |
| `relation_types` | `list[str] \| None` | None | Relation types to follow (default: calls, calls_async) |

**Returns**: Dictionary mapping `entity_id` -> `CallGraphNode`

#### Path Finding Examples

```python
# Find all paths between two functions
paths = engine.find_paths("func_a_id", "func_z_id", max_depth=5)

for path in paths:
    names = path.to_names()
    print(f"Path: {' -> '.join(names)}")
    print(f"Length: {path.path_length}, Weight: {path.total_weight}")

# Find shortest path only
shortest = engine.find_shortest_path("func_a_id", "func_z_id")
if shortest:
    print(f"Shortest: {' -> '.join(shortest.to_names())}")
```

#### Call Graph Examples

```python
# Get downstream call graph (callees)
downstream = engine.get_call_graph(
    function_id="main_func_id",
    depth=3,
    direction="outgoing"
)

for entity_id, node in downstream.items():
    print(f"{node.entity.name} calls: {[node.callees]}")

# Get upstream call graph (callers)
upstream = engine.get_call_graph(
    function_id="target_func_id",
    depth=2,
    direction="incoming"
)

for entity_id, node in upstream.items():
    print(f"{node.entity.name} is called by: {[node.callers]}")
```

#### Dead Code Detection

```python
# Find orphaned entities (no relations)
orphans = engine.find_orphans(entity_types=["function", "class"])

# Find leaf functions (call nothing)
leaves = engine.find_leaf_functions()

# Find entry points (called by nothing)
entries = engine.find_entry_points()
```

#### Centrality Analysis

```python
# Get centrality scores for impact analysis
scores = engine.get_centrality_scores(top_n=50)

for score in scores:
    print(f"{score.entity_name}: degree={score.total_degree}, "
          f"in={score.in_degree}, out={score.out_degree}")

# Get most connected entities
most_connected = engine.get_most_connected(top_n=10)
```

#### Data Types

##### `PathResult`

```python
@dataclass
class PathResult:
    nodes: list[PathNode]      # Nodes in the path
    total_weight: float        # Sum of edge confidences
    path_length: int           # Number of edges

    def to_entity_ids(self) -> list[str]: ...
    def to_names(self) -> list[str]: ...
```

##### `CallGraphNode`

```python
@dataclass
class CallGraphNode:
    entity: Entity             # The entity
    callers: list[str]         # IDs of entities calling this
    callees: list[str]         # IDs of entities called by this
    depth: int                 # Depth from center
```

##### `CentralityScore`

```python
@dataclass
class CentralityScore:
    entity_id: str
    entity_name: str
    degree_centrality: float   # Normalized by max possible degree
    in_degree: int
    out_degree: int
    total_degree: int
```
### NKSMCPBridge

MCP Protocol Bridge for NKS. Exposes NKS capabilities via Model Context Protocol (MCP) for Agent integration.

#### Class Description

```python
class NKSMCPBridge(BaseMembrane):
    """
    NKSMCPBridge - MCP Protocol Bridge for NKS (Neural Knowledge System)
    
    Exposes NKS capabilities via Model Context Protocol (MCP) for Agent integration.
    Provides 5 core tools for knowledge graph exploration:
    - nks_query_entity: Search for entities by name pattern
    - nks_get_call_graph: Get call graph for functions
    - nks_analyze_change_impact: Analyze impact of code changes
    - nks_get_file_architecture: Get file architecture summary
    - nks_find_related_entities: Find related entities
    """
```

#### Constructor

```python
def __init__(
    self,
    graph_store: GraphStore | None = None,
    query_engine: GraphQueryEngine | None = None,
    impact_analyzer: ImpactAnalyzer | None = None,
) -> None
```

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `graph_store` | `GraphStore \| None` | No | GraphStore instance |
| `query_engine` | `GraphQueryEngine \| None` | No | QueryEngine instance |
| `impact_analyzer` | `ImpactAnalyzer \| None` | No | ImpactAnalyzer instance |

**Note**: If not provided, components are lazily initialized with default settings.

#### MCP Tools Exposed

##### `nks_query_entity`

Search for entities in the knowledge graph by name pattern.

**Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `name_pattern` | `string` | Yes | - | SQL LIKE pattern (e.g., `get_%`, `%user%`) |
| `entity_type` | `string` | No | None | Type filter: `function`, `class`, `module` |
| `limit` | `integer` | No | 10 | Maximum results |

**Returns**:
```json
{
  "status": "success",
  "count": 5,
  "entities": [
    {
      "entity_id": "abc123",
      "name": "get_user",
      "type": "function",
      "properties": {...},
      "source_files": ["api.py"],
      "is_canonical": true
    }
  ]
}
```

##### `nks_get_call_graph`

Get the call graph for a function entity.

**Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `function_name` | `string` | Yes | - | Function entity name |
| `depth` | `integer` | No | 3 | Traversal depth |
| `direction` | `string` | No | "both" | Direction: `upstream`, `downstream`, or `both` |

**Returns**:
```json
{
  "status": "success",
  "center_function": "main",
  "node_count": 5,
  "nodes": {
    "node_id": {
      "entity_id": "node_id",
      "name": "main",
      "type": "function",
      "depth": 0,
      "callers": ["..."],
      "callees": ["..."]
    }
  }
}
```

##### `nks_analyze_change_impact`

Analyze the impact of code changes.

**Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `changed_files` | `array[string]` | Yes | - | List of file paths |
| `change_description` | `string` | No | "" | Description of changes |

**Returns**:
```json
{
  "status": "success",
  "summary": {
    "changed_files": ["api.py"],
    "change_description": "",
    "risk_score": 0.35,
    "risk_level": "MEDIUM"
  },
  "impact": {
    "changed_entities": [...],
    "direct_impacts": [...],
    "transitive_impacts": [...]
  },
  "counts": {
    "changed": 2,
    "direct": 5,
    "transitive": 8,
    "total_impact": 13
  },
  "suggested_tests": ["tests/test_api.py"],
  "dependency_chains": [["a", "b", "c"]]
}
```

##### `nks_get_file_architecture`

Get architecture summary for a source file.

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `file_path` | `string` | Yes | Path to source file (relative to project root) |

**Returns**:
```json
{
  "status": "success",
  "file_path": "api.py",
  "entities": [...],
  "entity_count": 5,
  "relations": [...],
  "relation_count": 8,
  "metrics": {
    "incoming_relations": 3,
    "outgoing_relations": 5,
    "internal_relations": 2,
    "entry_points": ["main"],
    "entry_point_count": 1
  }
}
```

##### `nks_find_related_entities`

Find entities related to a given entity.

**Parameters**:

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `entity_name` | `string` | Yes | - | Entity name to find relations for |
| `relation_types` | `array[string]` | No | None | Filter by relation types |

**Returns**:
```json
{
  "status": "success",
  "entity": {...},
  "related_count": 5,
  "related_entities": [
    {
      "entity": {...},
      "relation": {
        "relation_id": "...",
        "relation_type": "calls",
        "confidence": 1.0,
        "direction": "outgoing"
      }
    }
  ],
  "grouped_by_relation": {
    "calls": [...],
    "imports": [...]
  }
}
```

#### Tool Schemas

Get all tool definitions:

```python
bridge = NKSMCPBridge()
tools = bridge.get_tool_definitions()
```

#### Integration Examples

```python
from nks import NKSMCPBridge

# Initialize bridge
bridge = NKSMCPBridge()

# Execute a tool
result = bridge.execute_tool("nks_query_entity", {
    "name_pattern": "%user%",
    "entity_type": "function",
    "limit": 5
})

# Execute call graph tool
result = bridge.execute_tool("nks_get_call_graph", {
    "function_name": "main",
    "depth": 3,
    "direction": "both"
})

# Execute impact analysis
result = bridge.execute_tool("nks_analyze_change_impact", {
    "changed_files": ["api.py", "models.py"],
    "change_description": "Updated user authentication"
})
```
## Quick Start Guide

### Installation

#### Dependencies

Add to your `requirements.txt`:

``` 
# Core dependencies (required)
tree-sitter>=0.21.0
tree-sitter-python>=0.21.0

# Optional language support
tree-sitter-javascript>=0.21.0
tree-sitter-typescript>=0.21.0
```

Or install directly:

```bash
pip install tree-sitter tree-sitter-python
pip install tree-sitter-javascript tree-sitter-typescript  # Optional
```

### Basic Usage

#### 1. Extract Code Entities

```python
from nks import TreeSitterExtractor

extractor = TreeSitterExtractor()

# Extract from Python code
code = '''
class UserService:
    def get_user(self, user_id):
        return db.query(user_id)

def main():
    service = UserService()
    user = service.get_user(123)
'''

result = extractor.extract_from_file(code, "service.py", "python")

for entity in result.entities:
    print(f"{entity.properties['type']}: {entity.name}")
```

#### 2. Store in GraphStore

```python
from nks import GraphStore, Entity, Relation

store = GraphStore(db_path="nks_graph.db")

# Store entities
for candidate in result.entities:
    entity = Entity(
        entity_id=candidate.entity_id,
        name=candidate.name,
        properties=candidate.properties,
        source_files=[candidate.source_file]
    )
    store.add_entity(entity)

# Store relations
for rel in result.relations:
    relation = Relation(
        relation_id=f"{rel.source_id}_{rel.target_id}",
        source_id=rel.source_id,
        target_id=rel.target_id,
        relation_type=rel.relation_type,
        properties=rel.properties,
        source_files=[rel.source_file]
    )
    store.add_relation(relation)
```

#### 3. Query the Graph

```python
from nks import GraphQueryEngine

engine = GraphQueryEngine(graph_store=store)

# Find paths
paths = engine.find_paths("user_service_id", "db_query_id")

# Get call graph
call_graph = engine.get_call_graph("main_id", depth=3)

# Find orphans
orphans = engine.find_orphans()
```

#### 4. Analyze Impact

```python
from nks import ImpactAnalyzer

analyzer = ImpactAnalyzer(graph_store=store)

# Analyze impact of changing a function
report = analyzer.analyze_impact(["user_service_id"], change_type="modify")

print(f"Risk Score: {report.risk_score}")
print(f"Risk Level: {report.to_dict()['risk_level']}")
print(f"Suggested Tests: {report.suggested_tests}")
```

### Common Patterns

#### Pattern 1: Full Pipeline

```python
# 1. Extract
extractor = TreeSitterExtractor()
result = extractor.extract_from_file(code, file_path, "python")

# 2. Store
store = GraphStore(db_path="graph.db")
for entity in result.entities:
    store.add_entity(entity.to_canonical())

# 3. Query
engine = GraphQueryEngine(store)
orphans = engine.find_orphans()

# 4. Analyze
analyzer = ImpactAnalyzer(store)
report = analyzer.analyze_impact(changed_ids)
```

#### Pattern 2: File-level Analysis

```python
analyzer = ImpactAnalyzer()

# Analyze all entities in a file
report = analyzer.analyze_file_change(
    file_path="organs/D-Memory/organs/nks/query_engine.py",
    change_type="modify"
)

print(analyzer.get_impact_summary(report))
```

#### Pattern 3: MCP Integration

```python
from nks import NKSMCPBridge

bridge = NKSMCPBridge()

# Query entities
result = bridge.execute_tool("nks_query_entity", {
    "name_pattern": "%query%",
    "limit": 10
})

# Get call graph
result = bridge.execute_tool("nks_get_call_graph", {
    "function_name": "find_paths",
    "depth": 2
})
```
## Appendix

### Error Handling

All components follow consistent error handling patterns:

```python
try:
    result = engine.find_paths("source", "target")
except ValueError as e:
    # Entity not found or invalid parameter
    print(f"Invalid request: {e}")
except Exception as e:
    # Unexpected error
    print(f"Error: {e}")
```

### Health Checks

All components provide `ping()` methods:

```python
# Check component health
assert extractor.ping()  # TreeSitterExtractor
assert engine.ping()     # GraphQueryEngine
assert analyzer.ping()   # ImpactAnalyzer
assert bridge.ping()     # NKSMCPBridge
```

### Performance Considerations

- **Large Codebases**: Use `limit` parameter in search methods
- **Deep Traversals**: Limit `max_depth` in path finding
- **Caching**: GraphStore uses SQLite with proper indexing
- **Lazy Loading**: NKSMCPBridge initializes components on first use

---

**Document End**
