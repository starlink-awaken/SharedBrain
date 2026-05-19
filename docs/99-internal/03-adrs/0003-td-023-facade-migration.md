---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# ADR-0003: Facade Migration for nucleus.interfaces (TD-023)

**Status:** Accepted
**Date:** 2026-03-28

## Context

The `nucleus.interfaces` module historically contained duplicate implementations of interfaces also defined in `nucleus.Z_Spore.interfaces`. This caused class identity conflicts where `isinstance()` checks failed across the duplicate boundaries. Layer isolation rules (L1 → L0 → SSOT) were being violated.

## Decision

Convert `nucleus.interfaces.*` files from duplicate implementations to facade re-exports:

- **Pattern**: `from nucleus.Z_Spore.interfaces.XXX import (explicit names)` with `noqa: F401`
- **Explicit exports**: Underscore-prefixed names (`_TRACE_CONTEXT`, `_parse_frontmatter`) must be explicitly listed (not caught by `from X import *`)
- **No `import *`**: All re-exports use explicit symbol lists

## Consequences

### Positive
- Eliminates class identity conflicts
- Restores layer isolation compliance
- Single source of truth in Z-Spore
- Easier maintenance (one implementation, multiple access points)

### Negative
- Facade files add indirection
- Import path changes require updating all consumers
- Circular import risks if not using `TYPE_CHECKING`

## See Also

- `nucleus/interfaces/bos_uri.py` - Facade example
- `nucleus/interfaces/possession.py` - Critical fix for isinstance failures
- `.plan/phase4_architecture_fix_strategy.md` - Migration strategy
