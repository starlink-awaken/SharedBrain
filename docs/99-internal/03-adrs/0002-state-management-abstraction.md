---
Type: Document
Status: ACTIVE
Authority: docs/AGENTS.md
---
# ADR-0002: State Management Abstraction via Protocol Interfaces

**Status:** Accepted
**Date:** 2026-03-29

## Context

State management in SharedBrain has evolved from a monolithic `State` class to specialized implementations (basic, encrypted, distributed). The architecture needed a way to allow pluggable state backends without code duplication or inheritance chains.

## Decision

State management is abstracted behind protocol interfaces:

- **`IStateBackend` Protocol**: Defines `get()`, `set()`, `watch()` for pluggable storage backends
- **`StateManager`**: High-level API that delegates to configured backend
- **Backends**: In-memory, encrypted (age encryption), distributed (DHT-based) implementations

## Consequences

### Positive
- Clear separation between state API and storage implementation
- Easy to add new backends (e.g., Redis, SQLite)
- Testable architecture via mock backends
- Encrypted state without polluting core logic

### Negative
- Additional abstraction layer increases indirection
- Protocol interfaces require `TYPE_CHECKING` guards to avoid circular imports
- Async/sync mismatch complexity in watch() implementations

## See Also

- `nucleus/Z-Microkernel/interfaces/state_backend.py` - IStateBackend Protocol
- `nucleus/Z-Microkernel/organs/state_mgmt.py` - StateManager implementation
- `nucleus/Z-Microkernel/organs/state_mgmt_encrypted.py` - Encrypted backend
