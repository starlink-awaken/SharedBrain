from __future__ import annotations

"""
---
Type: Interface
Status: ACTIVE
Version: 0.1.0
Owner: '@Forge'
Layer: L1 (Z-Microkernel)
Domain: State Management
Summary: 'IStateBackend Protocol — pluggable state storage interface'
Tags: [interface, protocol, state, storage]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# State Backend ≡ Module
# 内涵 ≝ {State, Backend}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StateBackend)}
# 功能 ⊢ {State_Backend, Init_State, Validate_Backend}
# =============================================================================



from abc import ABC, abstractmethod
from collections.abc import AsyncIterator
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from nucleus.Z_Microkernel.organs.state_mgmt import State


class IStateBackend(ABC):
    """Pluggable state storage backend.

    Implementations: InMemoryStateBackend, EncryptedStateBackend,
    DistributedStateBackend (DHT-based).
    """

    @abstractmethod
    async def get(self, key: str) -> State | None:
        """Get state by key.

        Args:
            key: State identifier.

        Returns:
            State object if found, None otherwise.
        """
        ...

    @abstractmethod
    async def set(self, key: str, state: State) -> None:
        """Set state for key.

        Args:
            key: State identifier.
            state: State object to persist.
        """
        ...

    @abstractmethod
    async def watch(self, keys: list[str]) -> AsyncIterator[State]:
        """Watch for changes to keys.

        Args:
            keys: List of state keys to monitor.

        Yields:
            State objects when any watched key changes.
        """
        ...

    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete state by key.

        Args:
            key: State identifier.

        Returns:
            True if deleted, False if not found.
        """
        ...

    @abstractmethod
    async def list_keys(self, prefix: str = "") -> list[str]:
        """List all keys with optional prefix filter.

        Args:
            prefix: Filter keys by prefix.

        Returns:
            List of matching key strings.
        """
        ...
