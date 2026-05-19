---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# D-Memory Code Map

> Knowledge storage, RAG, and retrieval system

## Overview

D-Memory provides:
- Knowledge storage and retrieval
- Semantic search (RAG)
- Vector embeddings
- Memory persistence
- Cross-context associations

**Location:** `organs/D_Memory/`  
**Layer:** L2  
**Domain:** Memory

## Directory Structure

```
organs/D_Memory/
├── README.md
├── AGENTS.md
├── organs/
│   ├── __init__.py
│   ├── memory_manager.py         # Main memory interface
│   ├── knowledge_store.py        # Knowledge storage
│   ├── vector_index.py           # Vector embeddings
│   ├── semantic_search.py        # RAG implementation
│   ├── memory_api.py             # API endpoints
│   └── engine/
│       ├── __init__.py
│       ├── embedding_engine.py   # Embedding generation
│       ├── index_manager.py      # Index management
│       └── cache_layer.py        # Caching
├── tests/
│   ├── __init__.py
│   ├── test_memory_manager.py
│   ├── test_semantic_search.py
│   └── test_vector_index.py
└── config/
    └── memory.yaml
```

## Key Classes

### MemoryManager

Main interface for memory operations.

**File:** `organs/memory_manager.py`

```python
class MemoryManager(BaseMembrane):
    async def store(self, key: str, value: Any, ttl: int = None) -> bool
    async def retrieve(self, key: str) -> Any
    async def delete(self, key: str) -> bool
    async def exists(self, key: str) -> bool
    async def list_keys(self, prefix: str = None) -> List[str]
    async def search(self, query: str, top_k: int = 5) -> List[SearchResult]
```

### KnowledgeStore

Stores structured knowledge.

**File:** `organs/knowledge_store.py`

```python
class KnowledgeStore(BaseMembrane):
    async def store_fact(self, fact: Fact) -> FactId
    async def query_facts(self, query: Query) -> List[Fact]
    async def link_facts(self, fact1: FactId, fact2: FactId, relation: str)
    async def get_related(self, fact_id: FactId) -> List[Fact]
```

### SemanticSearch

Implements RAG (Retrieval Augmented Generation).

**File:** `organs/semantic_search.py`

```python
class SemanticSearch(BaseMembrane):
    async def index_document(self, doc: Document) -> bool
    async def search(self, query: str, filters: dict = None) -> SearchResults
    async def get_context(self, query: str, window_size: int = 3) -> Context
```

### VectorIndex

Manages vector embeddings.

**File:** `organs/vector_index.py`

```python
class VectorIndex(BaseMembrane):
    async def add_vectors(self, ids: List[str], vectors: List[Vector])
    async def search_similar(self, vector: Vector, top_k: int = 5) -> List[Match]
    async def remove_vectors(self, ids: List[str])
```

## BOS-URI Endpoints

| URI | Action | Description |
|-----|--------|-------------|
| `bos://D-Memory/store` | POST | Store key-value |
| `bos://D-Memory/retrieve` | GET | Retrieve by key |
| `bos://D-Memory/delete` | POST | Delete key |
| `bos://D-Memory/search` | POST | Semantic search |
| `bos://D-Memory/index` | POST | Index document |
| `bos://D-Memory/query` | POST | Query facts |

## Storage Backends

| Backend | Use Case | Configuration |
|---------|----------|---------------|
| SQLite | Development | `memory.db` |
| PostgreSQL | Production | `DATABASE_URL` |
| Redis | Caching | `REDIS_URL` |
| Qdrant | Vector store | `QDRANT_URL` |

## Dependencies

### Upstream (Uses)
- `bos://D-Harvest/content` - Content ingestion
- `nucleus.Z_Microkernel.facades.embedding_facade`
- `nucleus.Z_Microkernel.facades.state_facade`

### Downstream (Used By)
- `bos://D-Execution/context` - Task context
- `bos://D-Logos/retrieval` - Document retrieval
- `bos://D-Gateway/mcp/memory` - MCP resources

## Configuration

**File:** `config/memory.yaml`

```yaml
memory:
  storage:
    backend: sqlite
    path: ~/.bos/data/db/memory.db
    
  vector_store:
    backend: qdrant
    url: http://localhost:6333
    dimension: 1536
    
  embedding:
    model: text-embedding-3-small
    batch_size: 100
    
  cache:
    enabled: true
    ttl: 3600
    max_size: 10000
    
  indexing:
    auto_index: true
    index_interval: 300
```

## Testing

```bash
# Run memory tests
python3 -m pytest organs/D_Memory/tests/ -v

# Test semantic search
python3 -m pytest organs/D_Memory/tests/test_semantic_search.py -v

# Test with real embeddings (requires API key)
export OPENAI_API_KEY=xxx
python3 -m pytest organs/D_Memory/tests/test_vector_index.py -v
```

## Performance Tips

### Optimize Search

```python
# Use filters to narrow search
results = await memory.search(
    query="machine learning",
    filters={"domain": "ai", "date": ">2024-01-01"}
)
```

### Batch Operations

```python
# Batch store for better performance
await memory.store_batch([
    ("key1", value1),
    ("key2", value2),
    ("key3", value3),
])
```

### Cache Configuration

```python
# Adjust cache for your workload
memory.cache.ttl = 7200  # 2 hours
memory.cache.max_size = 50000
```

## API Documentation

- [Memory API Reference](../02-developers/03-api/67-memory-api-reference.md)

## Related Architecture

- Knowledge Harvest
- [Universal Synapse](../20-architecture/29-universal-synapse-architecture.md)

---

*Last updated: 2026-03-29*
