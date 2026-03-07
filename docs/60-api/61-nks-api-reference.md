---
Type: Documentation
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Layer: L3
Summary: "Enhanced NKS API Reference - Complete developer documentation for Neural Knowledge System"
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

---

## Table of Contents

1. [Overview](#overview)
2. [Component Reference](#component-reference)
   - [TreeSitterExtractor](#treesitterextractor)
   - [GraphQueryEngine](#graphqueryengine)
   - [ImpactAnalyzer](#impactanalyzer)
   - [NKSMCPBridge](#nksmcpbridge)
3. [BOS-URI Reference](#bos-uri-reference)
4. [Quick Start Guide](#quick-start-guide)
5. [Examples](#examples)

---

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

---

## Component Reference

### TreeSitterExtractor

AST-based code extraction with multi-language support. Extracts classes, functions, methods, imports, and their relationships from source code.

#### Class Description

```python
class TreeSitterExtractor(BaseMembrane):
    """
    TreeSitterExtractor - AST-based code extraction with multi-language support.
    
    Extracts classes, functions, methods, imports, and their relationships
    from Python, JavaScript, and TypeScript source code using Tree-sitter
    for accurate AST parsing. Falls back to regex-based extraction if
    tree-sitter is not available.
    """
```

#### Constructor

```python
def __init__(self) -> None
```

**Description**: Initialize TreeSitterExtractor with available language parsers.

**Example**:
```python
from nks import TreeSitterExtractor

extractor = TreeSitterExtractor()
```

#### Key Methods

##### `extract_from_file`

```python
def extract_from_file(
    self,
    content: str,
    source_file: str,
    language: Optional[str] = None
) -> TreeSitterExtractionResult
```

Extract entities and relations from source code.

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `content` | `str` | Yes | Source code content |
| `source_file` | `str` | Yes | Source file path (used for entity ID generation) |
| `language` | `Optional[str]` | No | Language identifier (`python`, `javascript`, `typescript`). Auto-detected from file extension if not provided. |

**Returns**: `TreeSitterExtractionResult` containing:
- `entities`: List of `CandidateEntity` objects
- `relations`: List of `CandidateRelation` objects  
- `metadata`: Dict with extraction statistics

**Example**:
```python
code = '''
class MyClass:
    def method(self):
        return helper()

def helper():
    return 42
'''

result = extractor.extract_from_file(code, "example.py", "python")

print(f"Extracted {len(result.entities)} entities")
print(f"Extracted {len(result.relations)} relations")
print(f"Method: {result.metadata['extraction_method']}")
```

##### `ping`

```python
def ping(self) -> bool
```

Health check for TreeSitterExtractor.

**Returns**: `True` if extractor is operational

#### Language Support Matrix

| Language | Extension | Tree-sitter Support | Fallback Regex |
|----------|-----------|---------------------|----------------|
| Python | `.py` | ✅ Yes | ✅ Yes |
| JavaScript | `.js` | ✅ Yes | ✅ Yes |
| TypeScript | `.ts`, `.tsx` | ✅ Yes | ✅ Yes |

**Note**: If tree-sitter libraries are not installed, the extractor automatically falls back to regex-based extraction.

#### Data Types

##### `TreeSitterExtractionResult`

```python
@dataclass
class TreeSitterExtractionResult:
    entities: list[CandidateEntity]      # Extracted entities
    relations: list[CandidateRelation]   # Extracted relationships
    metadata: dict                       # Extraction metadata
```

##### `CandidateEntity`

```python
@dataclass  
class CandidateEntity:
    entity_id: str          # Unique entity ID
    name: str               # Entity name
    properties: dict        # Entity properties (type, line_number, etc.)
    source_file: str        # Source file path
```

##### `CandidateRelation`

```python
@dataclass
class CandidateRelation:
    source_id: str          # Source entity ID
    target_id: str          # Target entity ID
    relation_type: str      # Relation type (calls, inherits_from, imports)
    properties: dict        # Additional properties
    source_file: str        # Source file path
```

---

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

---

### ImpactAnalyzer

Analyzes the impact of code changes on the knowledge graph. Provides risk assessment and suggests test files to run.

#### Class Description

```python
class ImpactAnalyzer(BaseMembrane):
    """
    ImpactAnalyzer - Layer A: Analysis Layer of NKS
    
    Analyzes the impact of code changes on the knowledge graph.
    Provides risk assessment and suggests test files to run.
    
    Features:
    - Direct impact analysis (callers/callees)
    - Transitive impact analysis (dependency chains)
    - Risk score calculation
    - Test file suggestion
    - Impact visualization via dependency chains
    """
```

#### Constructor

```python
def __init__(
    self,
    graph_store: GraphStore | None = None,
    db_path: str | None = None
) -> None
```

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `graph_store` | `GraphStore \| None` | No | Existing GraphStore instance |
| `db_path` | `str \| None` | No | Path to GraphStore database (if graph_store not provided) |

**Example**:
```python
from nks import ImpactAnalyzer

# Option 1: Provide GraphStore instance
analyzer = ImpactAnalyzer(graph_store=store)

# Option 2: Provide database path
analyzer = ImpactAnalyzer(db_path="/path/to/graph.db")

# Option 3: Use default path
analyzer = ImpactAnalyzer()
```

#### Key Methods

##### `analyze_impact`

```python
def analyze_impact(
    self,
    changed_entity_ids: list[str],
    change_type: str = "modify"
) -> ImpactReport
```

Main entry point for impact analysis.

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `changed_entity_ids` | `list[str]` | - | List of entity IDs that were changed |
| `change_type` | `str` | "modify" | Type of change: `add`, `delete`, or `modify` |

**Returns**: `ImpactReport` containing analysis results

**Raises**: `ValueError` if change_type is invalid

##### `analyze_file_change`

```python
def analyze_file_change(
    self,
    file_path: str,
    change_type: str = "modify"
) -> ImpactReport
```

Convenience method that finds all entities associated with a file and analyzes their impact.

**Parameters**:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `file_path` | `str` | - | Path to the changed file |
| `change_type` | `str` | "modify" | Type of change |

##### `get_impact_summary`

```python
def get_impact_summary(self, report: ImpactReport) -> str
```

Generate a human-readable impact summary.

**Returns**: Formatted string with impact analysis report

#### ImpactReport Structure

```python
@dataclass
class ImpactReport:
    changed_entities: list[Entity]       # Entities that were changed
    direct_impacts: list[Entity]         # Directly impacted entities
    transitive_impacts: list[Entity]     # Transitively impacted entities
    risk_score: float                    # Calculated risk score (0.0 - 1.0)
    suggested_tests: list[str]           # Test files to run
    dependency_chains: list[list[str]]   # Call chains showing impact
```

##### Methods

```python
def to_dict(self) -> dict
```

Convert report to dictionary format.

**Returns**: Dictionary with:
- `changed_entities`: List of entity IDs
- `direct_impacts`: List of entity IDs
- `transitive_impacts`: List of entity IDs
- `risk_score`: Float
- `risk_level`: String (MINIMAL/LOW/MEDIUM/HIGH/CRITICAL)
- `suggested_tests`: List of test file paths
- `dependency_chains`: List of call chains
- `summary`: Human-readable summary

#### Risk Scoring Explanation

The risk score is calculated as:

```
base_risk = CHANGE_TYPE_WEIGHTS[change_type]
risk = base_risk 
       + len(changed) * CHANGED_ENTITY_WEIGHT
       + len(direct) * DIRECT_IMPACT_WEIGHT
       + len(transitive) * TRANSITIVE_IMPACT_WEIGHT
```

**Weights**:

| Factor | Weight | Description |
|--------|--------|-------------|
| Add | 0.1 | Adding new code |
| Modify | 0.3 | Modifying existing code |
| Delete | 0.5 | Deleting code (highest risk) |
| Changed Entity | 0.1 | Per changed entity |
| Direct Impact | 0.05 | Per directly impacted entity |
| Transitive Impact | 0.02 | Per transitively impacted entity |

**Risk Levels**:

| Score Range | Level | Description |
|-------------|-------|-------------|
| 0.0 - 0.2 | MINIMAL | Safe change, minimal impact |
| 0.2 - 0.4 | LOW | Low risk, minor impact expected |
| 0.4 - 0.6 | MEDIUM | Moderate risk, review recommended |
| 0.6 - 0.8 | HIGH | High risk, thorough review required |
| 0.8 - 1.0 | CRITICAL | Critical risk, extensive testing required |

#### Usage Examples

```python
# Analyze impact of modifying a function
report = analyzer.analyze_impact(
    changed_entity_ids=["entity_id_1", "entity_id_2"],
    change_type="modify"
)

# Get detailed summary
print(analyzer.get_impact_summary(report))

# Access structured data
data = report.to_dict()
print(f"Risk: {data['risk_level']} ({data['risk_score']})")
print(f"Total impacted: {data['counts']['total_impact']}")
print(f"Suggested tests: {data['suggested_tests']}")

# Analyze file-level change
report = analyzer.analyze_file_change(
    file_path="organs/D-Memory/organs/nks/query_engine.py",
    change_type="modify"
)
```

---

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

---

## BOS-URI Reference

NKS exposes its capabilities via the BOS-URI protocol.

### URI Format

```
bos://memory/nks/<action>?<parameters>
```

### Supported URIs

#### `bos://memory/nks/query`

Search for entities in the knowledge graph.

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `name_pattern` | `string` | Yes | SQL LIKE pattern |
| `type` | `string` | No | Entity type filter |
| `limit` | `integer` | No | Max results (default: 10) |

**Example**:
```
bos://memory/nks/query?name_pattern=get_%&type=function&limit=5
```

#### `bos://memory/nks/call_graph`

Get call graph for an entity.

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `entity_id` | `string` | Yes | Entity ID |
| `depth` | `integer` | No | Traversal depth (default: 2) |
| `direction` | `string` | No | incoming/outgoing/both |

**Example**:
```
bos://memory/nks/call_graph?entity_id=abc123&depth=3&direction=both
```

#### `bos://memory/nks/impact`

Analyze impact of code changes.

**Parameters**:

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `changed_files` | `string` | Yes | Comma-separated file paths |
| `change_type` | `string` | No | add/modify/delete (default: modify) |

**Example**:
```
bos://memory/nks/impact?changed_files=api.py,models.py&change_type=modify
```

#### `bos://memory/nks/stats`

Get graph statistics.

**Parameters**: None

**Example**:
```
bos://memory/nks/stats
```

---

## Quick Start Guide

### Installation

#### Dependencies

Add to your `requirements.txt`:

```
# Core dependencies (required)
tree-sitter>=0.20.0
tree-sitter-python>=0.20.0

# Optional language support
tree-sitter-javascript>=0.20.0
tree-sitter-typescript>=0.20.0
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

---

## Examples

### Example 1: Query Function Callers

Find all functions that call a specific function:

```python
from nks import GraphStore, GraphQueryEngine

# Initialize
store = GraphStore(db_path="organs/D-Memory/data/nks_graph.db")
engine = GraphQueryEngine(graph_store=store)

# Find the target function
entities = store.search_entities(name_pattern="find_paths")
target = next((e for e in entities if e.name == "find_paths"), None)

if target:
    # Get upstream call graph (callers)
    call_graph = engine.get_call_graph(
        function_id=target.entity_id,
        depth=3,
        direction="incoming"
    )
    
    print(f"Callers of {target.name}:")
    for node_id, node in call_graph.items():
        if node.callers:
            print(f"  {node.entity.name} is called by: {node.callers}")
```

### Example 2: Analyze Change Impact

Analyze the impact of modifying multiple files:

```python
from nks import ImpactAnalyzer

analyzer = ImpactAnalyzer()

# Analyze impact of changing multiple files
changed_files = [
    "organs/D-Memory/organs/nks/query_engine.py",
    "organs/D-Memory/organs/nks/graph_store.py"
]

# Collect impact reports
for file_path in changed_files:
    report = analyzer.analyze_file_change(file_path, "modify")
    
    print(f"\n=== Impact: {file_path} ===")
    print(f"Risk: {report.risk_score:.2f} ({report.to_dict()['risk_level']})")
    print(f"Changed: {len(report.changed_entities)}")
    print(f"Direct Impact: {len(report.direct_impacts)}")
    print(f"Transitive Impact: {len(report.transitive_impacts)}")
    
    if report.suggested_tests:
        print(f"\nSuggested Tests:")
        for test in report.suggested_tests[:5]:
            print(f"  - {test}")
```

### Example 3: Generate AGENTS.md from Code Analysis

Extract code structure and generate documentation:

```python
from nks import TreeSitterExtractor, GraphStore, GraphQueryEngine
import os

def analyze_module_and_generate_docs(module_path: str, output_path: str):
    """Analyze a Python module and generate AGENTS.md-style documentation."""
    
    extractor = TreeSitterExtractor()
    
    # Read and extract
    with open(module_path, 'r') as f:
        code = f.read()
    
    result = extractor.extract_from_file(code, module_path, "python")
    
    # Generate documentation
    lines = [
        "---",
        "Type: Auto-Generated",
        f"Source: {module_path}",
        "---",
        "",
        f"# Module Analysis: {os.path.basename(module_path)}",
        "",
        "## Entities",
        "",
    ]
    
    # Group by type
    classes = [e for e in result.entities if e.properties.get("type") == "class"]
    functions = [e for e in result.entities if e.properties.get("type") == "function"]
    methods = [e for e in result.entities if e.properties.get("type") == "method"]
    
    if classes:
        lines.append("### Classes")
        lines.append("")
        for entity in classes:
            lines.append(f"- **{entity.name}** (line {entity.properties.get('line_number', '?')})")
            if "bases" in entity.properties:
                lines.append(f"  - Inherits: {', '.join(entity.properties['bases'])}")
        lines.append("")
    
    if functions:
        lines.append("### Functions")
        lines.append("")
        for entity in functions:
            params = entity.properties.get("parameters", [])
            params_str = ", ".join(params) if params else ""
            lines.append(f"- **{entity.name}({params_str})**")
        lines.append("")
    
    if methods:
        lines.append("### Methods")
        lines.append("")
        for entity in methods:
            lines.append(f"- **{entity.name}**")
        lines.append("")
    
    # Add relations section
    if result.relations:
        lines.append("## Relationships")
        lines.append("")
        
        inheritance = [r for r in result.relations if r.relation_type == "inherits_from"]
        calls = [r for r in result.relations if r.relation_type == "calls"]
        imports = [r for r in result.relations if r.relation_type == "imports"]
        
        if inheritance:
            lines.append("### Inheritance")
            for rel in inheritance:
                lines.append(f"- `{rel.source_id}` inherits from `{rel.target_id}`")
            lines.append("")
        
        if calls:
            lines.append("### Function Calls")
            for rel in calls[:10]:  # Limit output
                lines.append(f"- `{rel.source_id}` -> `{rel.target_id}`")
            if len(calls) > 10:
                lines.append(f"- ... and {len(calls) - 10} more")
            lines.append("")
    
    # Write output
    with open(output_path, 'w') as f:
        f.write("\n".join(lines))
    
    print(f"Generated: {output_path}")
    return result

# Usage
result = analyze_module_and_generate_docs(
    module_path="organs/D-Memory/organs/nks/query_engine.py",
    output_path="AGENTS.generated.md"
)
```

---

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
