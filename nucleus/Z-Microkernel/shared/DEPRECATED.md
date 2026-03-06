# DEPRECATED: nucleus/Z-Microkernel/shared/

**Status:** Deprecated as of 2025-03  
**Removal:** 2025-Q2

## Overview

The `shared/` directory was a temporary location for components during the
Z-Microkernel reorganization. All components have been migrated to their
proper architectural locations.

## Migration Paths

| Old Location | New Location | Reason |
|--------------|--------------|--------|
| `shared/router/` | `mesh/routing/` | Routing is a mesh networking concern |

## How to Update Your Code

### Router Migration

**Before:**
```python
from nucleus.Z_Microkernel.shared.router import Router
from nucleus.Z_Microkernel.shared.router import route_message
```

**After:**
```python
from nucleus.Z_Microkernel.mesh.routing import Router
from nucleus.Z_Microkernel.mesh.routing import route_message
```

## Timeline

- **2025-Q1:** Redirects active, deprecation warnings issued
- **2025-Q2:** Redirects removed, imports must be updated

## Automated Migration

You can use the following command to automatically update imports in your code:

```bash
# Find all Python files with old imports
grep -r "from nucleus.Z_Microkernel.shared" . --include="*.py"

# Use sed to replace (backup files first!)
find . -name "*.py" -exec sed -i.bak 's/from nucleus\.Z_Microkernel\.shared\.router/from nucleus.Z_Microkernel.mesh.routing/g' {} \;
```

## Questions?

See [AGENTS.md](../../../AGENTS.md) for architecture guidelines or contact the architecture team.

## Related Documentation

- [Architecture Cleanup Summary](../../../.kiro/specs/architecture-final-cleanup/)
- [Microkernel Fractal Axioms](../REORGANIZATION_COMPLETE.md)
