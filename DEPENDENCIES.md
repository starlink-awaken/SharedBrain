# SharedBrain B-OS Dependencies Documentation

This document provides detailed documentation for key dependencies in the SharedBrain B-OS system.

## Vector Storage Backends

### Overview

D-Memory supports **two** vector storage backends with automatic fallback:

1. **NumPy Backend** (DEFAULT - Zero Dependencies)
   - Pure NumPy + SQLite implementation
   - Deterministic hash-based embeddings
   - No external ML models required
   - Always available

2. **LanceDB Backend** (OPTIONAL - High Performance)
   - Semantic embeddings with sentence-transformers
   - IVF-PQ indexing for large-scale datasets
   - Requires optional dependencies
   - Enhanced search quality

### Installation Modes

#### Quick Start (Zero Dependencies)

```bash
# Install core dependencies only
pip install -e .

# Or install from requirements
pip install -r requirements/memory.txt
```

This installs the NumPy backend by default - no LanceDB or sentence-transformers needed.

#### Enhanced Semantic Search (Optional)

```bash
# Install with vector semantics support
pip install -e ".[vector-semantics]"

# Or install extended requirements
pip install -r requirements/memory-extended.txt
```

This adds LanceDB + sentence-transformers for enhanced semantic search.

### NumPy Backend (Default)

**Purpose**: Zero-dependence vector storage using NumPy and SQLite WAL mode.

**Features**:
- ✅ Zero external dependencies (NumPy is core)
- ✅ Deterministic hash-based embeddings (no ML model)
- ✅ SQLite WAL mode for persistence
- ✅ Thread-safe operations
- ✅ Cosine similarity search

**How it Works**:

```python
from organs.D_Memory.organs.vector_backends import factory

# Auto-selects NumPy backend when LanceDB unavailable
backend = factory.create_vector_backend()

# Generate vector (deterministic hash)
vector = backend.text_to_vector("example text")

# Add to store
backend.add("id1", vector, "example text")

# Search similar vectors
results = backend.search(vector, limit=5)
```

**Embedding Method**: SHA-256 hash expansion → unit vector normalization

**When to Use**:
- Quick deployment without complex dependencies
- Deterministic behavior required
- Small to medium datasets (<10k vectors)
- Limited memory/CPU resources

### LanceDB Backend (Optional)

**Purpose**: High-performance semantic search with sentence-transformers.

**Version Requirements**:
- `lancedb>=0.5.0`
- `sentence-transformers>=2.3.0`
- Python: `>=3.13`

**Installation**:

```bash
# Install optional dependencies
pip install -e ".[vector-semantics]"

# Or install separately
pip install lancedb>=0.5.0 sentence-transformers>=2.3.0
```

**Features**:
- 🚀 Semantic embeddings (all-MiniLM-L6-v2)
- 🚀 IVF-PQ indexing for large datasets
- 🚀 Better search quality for semantic similarity
- 🚀 Disk-based persistence

**Basic Usage**:

```python
from organs.D_Memory.organs.vector_backends import factory

# Force LanceDB backend
backend = factory.create_vector_backend(backend_preference="lancedb")

# Generate semantic embedding
vector = backend.text_to_vector("example text")

# Add to store
backend.add("id1", vector, "example text")

# Search with semantic similarity
results = backend.search(vector, limit=5)
```

**Embedding Method**: sentence-transformers all-MiniLM-L6-v2 (384 dimensions)

**When to Use**:
- Semantic search quality is critical
- Large datasets (>10k vectors)
- Can afford additional dependencies
- Enhanced performance needed

### Backend Selection

The system automatically selects the best available backend:

```python
import os
from organs.D_Memory.organs.vector_backends import factory

# Option 1: Auto-selection (recommended)
backend = factory.create_vector_backend()  # Tries LanceDB, falls back to NumPy

# Option 2: Force specific backend
backend = factory.create_vector_backend(backend_preference="numpy")
backend = factory.create_vector_backend(backend_preference="lancedb")

# Option 3: Environment variable
os.environ["BOS_VECTOR_BACKEND"] = "numpy"  # or "lancedb" or "auto"
backend = factory.create_vector_backend()
```

**Selection Logic**:
1. If `BOS_VECTOR_BACKEND=lancedb` and LanceDB available → use LanceDB
2. If `BOS_VECTOR_BACKEND=numpy` → use NumPy
3. If `BOS_VECTOR_BACKEND=auto` (default) → try LanceDB first, fall back to NumPy
4. If LanceDB requested but unavailable → RuntimeError with install instructions

### Configuration

#### Environment Variables

```bash
# Force specific backend
export BOS_VECTOR_BACKEND=numpy    # Zero-dependency mode
export BOS_VECTOR_BACKEND=lancedb  # High-performance mode
export BOS_VECTOR_BACKEND=auto     # Auto-select (default)

# Memory secret for token authentication
export BOS_MEMORY_SECRET=your-secret-key

# Base directory for vector storage
export BOS_ROOT=/path/to/workspace
```

#### Database Paths

- **NumPy Backend**: `$BOS_ROOT/organs/D-Memory/data/vector_memories_v2/{role}.db`
- **LanceDB Backend**: `$BOS_ROOT/organs/D-Memory/data/vector_memories_v2/{role}/`

### Performance Comparison

| Backend | Embedding Time | Search Time (1k) | Search Time (10k) | Quality | Dependencies |
|---------|---------------|-----------------|------------------|---------|--------------|
| NumPy   | <1ms          | ~10ms           | ~100ms           | Good    | NumPy only  |
| LanceDB | ~50ms         | ~5ms            | ~20ms            | Better  | +LanceDB+ST |

**Note**: NumPy uses deterministic hashing (fast, consistent), LanceDB uses ML embeddings (slower, semantic).

### Troubleshooting

#### Check Backend Availability

```python
from organs.D_Memory.organs.vector_backends.factory import get_backend_info

info = get_backend_info()
print(f"NumPy available: {info['numpy_available']}")
print(f"LanceDB available: {info['lancedb_available']}")
print(f"Recommended: {info['recommended_backend']}")
```

#### Test Backend Health

```python
from organs.D_Memory.organs.vector_backends import factory

backend = factory.create_vector_backend()
health = backend.health_check()
print(f"Status: {health['status']}")
print(f"Count: {health['count']}")
print(f"Backend: {health['backend']}")
```

#### LanceDB Import Errors

```python
# If you see: "RuntimeError: LanceDB backend requested but dependencies not installed"
# Solution: Install optional dependencies

pip install -e ".[vector-semantics]"
# OR
pip install -r requirements/memory-extended.txt
```

#### Migration from Old VectorMemoryGateway

The old `VectorMemoryGateway` (direct LanceDB) is still available for backward compatibility. New code should use:

```python
# Old (still works, requires LanceDB)
from organs.D_Memory.organs.vector_memory_gateway import global_vector_gateway

# New (recommended, zero-dependency)
from organs.D_Memory.organs.vector_memory_gateway_v2 import global_vector_gateway_v2
```

### See Also

- `organs/D-Memory/organs/vector_backends/` - Backend implementations
- `organs/D-Memory/organs/vector_backends/factory.py` - Backend selection logic
- `requirements/memory.txt` - Core dependencies
- `requirements/memory-extended.txt` - Optional dependencies
- [LanceDB Official Documentation](https://lancedb.github.io/lancedb/)
