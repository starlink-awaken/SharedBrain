---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# Architecture Governance Tasks

## Completed ✅

### Phase 1: Symlink Cleanup
- [x] Nucleus symlinks already cleaned (no .py symlinks in nucleus/)
- [x] Note: `organs/D_*` symlinks are for import compatibility (D_Execution vs D-Execution)

### Phase 2: Unified Shared Modules
- [x] Create `nucleus/Z-Microkernel/shared/router/` module
  - `lru_cache.py` - LRU cache implementation
  - `uri_router.py` - Unified URIRouter (sync + async)
  - `__init__.py` - Module exports
- [x] Update `shared/__init__.py` to export router classes
- [x] Migrate `core/uri_router.py` to use shared LRUCache
- [x] Migrate `organs/uri_router.py` to use shared LRUCache

### Phase 3: Fix Duplicate Code
- [x] Fix duplicate `URIRouter` class definitions (5 files)
- [x] Fix duplicate `IURIRouter` interface definitions
- [x] Fix duplicate `LRUCache` - now only 1 source of truth
- [x] Fix scrambled imports in `exceptions/` module (5 files)
  - `__init__.py`
  - `error_handler.py`
  - `exception_factory.py`
  - `exceptions.py`
  - `error_boundary.py`

### Phase 4: YAML Metadata Fixes
- [x] Fix YAML metadata in 54+ files (added Owner, Layer, Constraint, Tags)

### Phase 5: Syntax Error Repair (2026-03-06)
- [x] Repaired 35+ files with @Sisyphus-injected Python SyntaxErrors
  - Unclosed multi-line `from X import (` blocks
  - Truncated `sys.path.insert(` calls
  - Bare Chinese markdown spec text at module level
  - Injected `import logging` inside method bodies
  - Duplicate empty function/variable definitions
  - Invalid method name `def _log.info(self)` → `def log_results(self)`
- [x] Added `asyncio_mode = "auto"` to pyproject.toml pytest config
- [x] Removed `--reruns=3` from pyproject.toml (requires missing plugin)
- [x] **Result**: pytest collection errors 110 → 0, passed 365 → 1254

### Phase 6: Architecture Debt (2026-03-06)
- [x] Migrate `nucleus/Z-Spore/engine/uri_router.py` to delegate to shared router
  - Replaced 222-line local implementation with thin delegation wrapper
  - Removed `sys.path.insert(0, "D-Execution/organs")` hack
- [x] Deduplicate `IURIRouter` in `Z-Spore/archetypes/organs/uri_router.py`
  - Now imports from canonical `organs.D_Execution.organs.uri_router`
  - Falls back to local definition only when D-Execution unavailable
- [x] Created missing `semantic_search.py` stub in `D-Memory/organs/nks/`
- [x] Created missing `tree_sitter_extractor.py` stub in `D-Memory/organs/nks/`
- [x] Fixed `RoleWorkerSession.__init__()` missing `memory_context_dump` field
- [x] Fixed `test_harness_controller.py` wrong BOS_ROOT path depth

## Pending (Optional) 🟡

### Medium Priority
- [ ] Implement full `semantic_search.py` (currently a stub with zero-vector embeddings)
  - Wire up to actual embedding model (sentence-transformers or similar)
  - `EmbeddingManager.embed()` returns `[0.0] * 384` placeholder
- [ ] Implement full `tree_sitter_extractor.py` (currently a stub)
  - Install `tree_sitter` + language grammars
  - `extract_file()` returns empty entities/relations

### Low Priority
- [ ] Clarify D-domain boundaries
  - D-Execution has 55 organs - may need sub-division
  - D-Memory has 31 organs - role-related modules could be grouped
- [ ] Unify interface locations
  - Move interfaces from `Z-Spore/archetypes/` to `nucleus/interfaces/`

## Notes

### Architecture Principles
1. **Single Source of Truth**: Each utility class should have only one definition
2. **Layered Dependencies**: nucleus/ → organs/ (not vice versa)
3. **Shared First**: Common utilities go to `shared/`

### Recent Changes (2026-03-06)
- Repaired 35+ syntax errors caused by @Sisyphus governance tool injection
- Migrated Z-Spore/engine/uri_router.py to delegate to shared/router
- Deduplicated IURIRouter interface (now imports from D-Execution canonical source)
- Created semantic_search.py and tree_sitter_extractor.py stubs for NKS
- pytest collection errors: 110 → 0, passed tests: 365 → 1254

## Usage

```python
# Use shared router
from nucleus.Z_Microkernel.shared.router import URIRouter, Router, LRUCache

# Use unified exceptions
from nucleus.Z_Microkernel.organs.exceptions import (
    SharedBrainException,
    ValidationError,
    ErrorBoundary,
)
```
