# SharedBrain B-OS Dependencies Documentation

This document provides detailed documentation for key dependencies in the SharedBrain B-OS system.

## Vector Database

### LanceDB

**Purpose**: LanceDB is a vector database used for semantic search and memory operations in the B-OS memory system. It enables efficient similarity search over embedded vectors.

**Version Requirements**:
- Minimum: `lancedb>=0.5.0`
- Python: `>=3.13`

**Installation**:

```bash
# From pyproject.toml (core dependencies)
pip install -e .

# From requirements file
pip install -r requirements/memory.txt

# Direct installation
pip install lancedb>=0.5.0
```

**Basic Usage**:

```python
import lancedb

# Connect to database (creates if not exists)
db = lancedb.connect("/path/to/vectordb")

# Create a table with embeddings
table = db.create_table(
    "my_vectors",
    data=[
        {"vector": [0.1, 0.2, 0.3], "id": 1, "text": "example"},
        {"vector": [0.4, 0.5, 0.6], "id": 2, "text": "sample"},
    ]
)

# Perform semantic search
result = table.search([0.1, 0.2, 0.3]).limit(10).to_pandas()
```

**Configuration Notes**:

1. **Database Path**: LanceDB stores data as files on disk. Default path is typically in the B-OS runtime directory.

2. **Embedding Model**: LanceDB works with sentence-transformers for embedding generation. Ensure `sentence-transformers>=2.3.0` is installed.

3. **Performance Considerations**:
   - Index size grows with vector dimensionality
   - Use appropriate vector dimensions (typically 384-768 for sentence transformers)
   - Consider batch inserts for better performance

4. **Integration with B-OS**:
   - Primary integration: `organs/D-Memory/organs/vector_memory_gateway.py`
   - Used for semantic memory retrieval and pattern matching
   - Supports approximate nearest neighbor (ANN) search for large-scale datasets

5. **Dependencies**:
   - Requires `numpy` for vector operations
   - Compatible with `sentence-transformers` for embedding generation
   - No server required - embedded database design

**Troubleshooting**:

```python
# Check if lancedb is available
try:
    import lancedb
    print(f"LanceDB version: {lancedb.__version__}")
except ImportError:
    raise RuntimeError("lancedb not installed. Run: pip install lancedb>=0.5.0")

# Test basic connection
db = lancedb.connect("/tmp/test_db")
print("LanceDB connection successful")
```

**See Also**:
- [LanceDB Official Documentation](https://lancedb.github.io/lancedb/)
- `organs/D-Memory/organs/vector_memory_gateway.py` - B-OS integration
- `requirements/memory.txt` - Memory domain dependencies
