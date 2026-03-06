# Architecture Governance TODO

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

## Pending (Optional) 🟡

### High Priority
- [ ] Migrate other files to use shared/router module
  - `nucleus/Z-Spore/engine/uri_router.py` - still has local implementation
  - Update imports in consuming modules

### Medium Priority
- [ ] Expand `shared/` module with more utilities
  - `shared/exceptions.py` - migrate from `nucleus/Z-Microkernel/organs/exceptions/`
  - `shared/validators.py` - common validation utilities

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

### Recent Changes (2026-03-08)
- Created unified router module at `shared/router/`
- Fixed 35+ exception classes in unified exception system
- Eliminated ~120 lines of duplicate LRUCache code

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
