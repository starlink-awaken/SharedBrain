from __future__ import annotations

"""
---
Type: Organ
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Summary: 'StateMgmt — Centralized state management for Z-Microkernel components.'
Authority: nucleus/Z-Core/L1-Intent/
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# State Mgmt ≡ Module
# 内涵 ≝ {State, Mgmt}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, StateMgmt)}
# 功能 ⊢ {State_Mgmt, Init_State, Validate_Mgmt}
# =============================================================================



import json
import logging
import sqlite3
import time
from collections.abc import Callable
from dataclasses import dataclass
from enum import Enum, auto
from pathlib import Path
from typing import Any

from nucleus.Z_Microkernel.constants import (
    DatabaseConfig,
    SQLiteConfig,
    StateMgmtDefaults,
)

_log = logging.getLogger(__name__)


class StateType(Enum):
    """Types of state managed by StateMgmt."""

    ORGAN = auto()  # Organ lifecycle state
    SYSTEM = auto()  # System-wide state
    DOMAIN = auto()  # Domain-specific state
    SESSION = auto()  # User session state


class TransitionStatus(Enum):
    """Status of a state transition."""

    PENDING = auto()
    SUCCESS = auto()
    FAILED = auto()
    ROLLED_BACK = auto()


@dataclass(frozen=True)
class StateTransition:
    """Immutable record of a state transition.

    Attributes:
        entity_id: Unique identifier of the entity (organ, session, etc.).
        from_state: Previous state value.
        to_state: New state value.
        state_type: Type of state being managed.
        timestamp: Unix timestamp of the transition.
        metadata: Additional context about the transition.
        status: Outcome of the transition.
    """

    entity_id: str
    from_state: str
    to_state: str
    state_type: StateType
    timestamp: float
    metadata: dict[str, Any]
    status: TransitionStatus

    def to_dict(self) -> dict[str, Any]:
        return {
            "entity_id": self.entity_id,
            "from_state": self.from_state,
            "to_state": self.to_state,
            "state_type": self.state_type.name,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
            "status": self.status.name,
        }


class StateMgmt:
    """Centralized state management for Z-Microkernel.

    StateMgmt provides:
    1. Atomic state transitions with persistence
    2. State history tracking
    3. Transition hooks for reactive behavior
    4. SQLite-backed durability

    This component was originally planned in ARCHITECTURE.md but never
    implemented. It bridges the gap between OrganIncubator (L3) and
    low-level state management needs.

    Attributes:
        _db_path: Path to SQLite database for state persistence.
        _transitions: In-memory list of recent transitions (circular buffer).
        _hooks: Registered transition hooks.
    """

    def __init__(self, db_path: str | None = None) -> None:
        """Initialize StateMgmt with optional custom database path.

        Args:
            db_path: Path to SQLite database. Defaults to DatabaseConfig.get_state_mgmt_db()
        """
        # Use unified database configuration
        if db_path is None:
            db_path = DatabaseConfig.get_state_mgmt_db()

        self._db_path = db_path
        self._transitions: list[StateTransition] = []
        self._hooks: dict[str, list[Callable[[StateTransition], None]]] = {}

        # Ensure directory exists (if not in-memory)
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)

        # Create persistent connection for better performance
        self._connection = sqlite3.connect(
            db_path,
            check_same_thread=SQLiteConfig.DEFAULT_CHECK_SAME_THREAD,
            timeout=SQLiteConfig.DEFAULT_TIMEOUT
        )

        # Apply SQLite optimizations
        SQLiteConfig.apply_optimizations(self._connection)

        # Initialize schema
        self._init_schema()

        _log.info(f"[StateMgmt] Initialized with db={db_path} (persistent connection)")

    def _init_schema(self) -> None:
        """Initialize SQLite schema for state management."""
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS states (
                entity_id TEXT PRIMARY KEY,
                state TEXT NOT NULL,
                state_type TEXT NOT NULL,
                updated_at REAL NOT NULL,
                metadata TEXT
            )
        """)
        self._connection.execute("""
            CREATE TABLE IF NOT EXISTS transitions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                entity_id TEXT NOT NULL,
                from_state TEXT NOT NULL,
                to_state TEXT NOT NULL,
                state_type TEXT NOT NULL,
                timestamp REAL NOT NULL,
                metadata TEXT,
                status TEXT NOT NULL
            )
        """)
        self._connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_transitions_entity
            ON transitions(entity_id, timestamp DESC)
        """)
        self._connection.commit()

    async def transition(
        self,
        entity_id: str,
        to_state: str,
        state_type: StateType = StateType.ORGAN,
        metadata: dict[str, Any] | None = None,
    ) -> StateTransition:
        """Execute an atomic state transition.

        Args:
            entity_id: Unique identifier of the entity.
            to_state: Target state value.
            state_type: Type of state being managed.
            metadata: Optional context for the transition.

        Returns:
            Record of the state transition.

        Raises:
            ValueError: If transition is invalid.
        """
        # Input validation
        if not entity_id or not isinstance(entity_id, str):
            raise ValueError(f"Invalid entity_id: must be non-empty string, got {type(entity_id).__name__}")
        if len(entity_id) > StateMgmtDefaults.MAX_ENTITY_ID_LENGTH:
            raise ValueError(f"Invalid entity_id: exceeds max length {StateMgmtDefaults.MAX_ENTITY_ID_LENGTH}, got {len(entity_id)}")
        if not to_state or not isinstance(to_state, str):
            raise ValueError(f"Invalid to_state: must be non-empty string, got {type(to_state).__name__}")
        if len(to_state) > StateMgmtDefaults.MAX_STATE_LENGTH:
            raise ValueError(f"Invalid to_state: exceeds max length {StateMgmtDefaults.MAX_STATE_LENGTH}, got {len(to_state)}")
        if not isinstance(state_type, StateType):
            raise ValueError(f"Invalid state_type: must be StateType enum, got {type(state_type).__name__}")

        metadata = metadata or {}

        # Get current state
        from_state = self.get_state(entity_id) or "UNKNOWN"

        # Create transition record
        transition = StateTransition(
            entity_id=entity_id,
            from_state=from_state,
            to_state=to_state,
            state_type=state_type,
            timestamp=time.time(),
            metadata=metadata,
            status=TransitionStatus.PENDING,
        )

        try:
            # Persist transition
            self._persist_transition(transition)

            # Update current state
            self._update_state(entity_id, to_state, state_type, metadata)

            # Mark success
            transition = StateTransition(
                entity_id=entity_id,
                from_state=from_state,
                to_state=to_state,
                state_type=state_type,
                timestamp=transition.timestamp,
                metadata=metadata,
                status=TransitionStatus.SUCCESS,
            )
            self._persist_transition(transition)

            # Add to in-memory history
            self._transitions.append(transition)
            if len(self._transitions) > StateMgmtDefaults.MAX_IN_MEMORY_TRANSITIONS:
                self._transitions.pop(0)

            # Trigger hooks
            self._trigger_hooks(transition)

            _log.info(
                f"[StateMgmt] Transition: {entity_id} {from_state} -> {to_state}"
            )

            return transition

        except (sqlite3.Error, OSError, RuntimeError) as e:
            _log.error(f"[StateMgmt] Transition failed: {e}")
            # Mark failed
            failed_transition = StateTransition(
                entity_id=entity_id,
                from_state=from_state,
                to_state=to_state,
                state_type=state_type,
                timestamp=transition.timestamp,
                metadata={**metadata, "error": str(e)},
                status=TransitionStatus.FAILED,
            )
            self._persist_transition(failed_transition)
            raise

    def get_state(self, entity_id: str) -> str | None:
        """Get current state of an entity.

        Args:
            entity_id: Unique identifier of the entity.

        Returns:
            Current state value or None if not found.
        """
        row = self._connection.execute(
            "SELECT state FROM states WHERE entity_id = ?",
            (entity_id,),
        ).fetchone()
        return row[0] if row else None

    def get_history(
        self,
        entity_id: str,
        limit: int = StateMgmtDefaults.DEFAULT_HISTORY_LIMIT,
    ) -> list[StateTransition]:
        """Get transition history for an entity.

        Args:
            entity_id: Entity to query.
            limit: Maximum number of transitions to return.

        Returns:
            List of state transitions, most recent first.
        """
        transitions = []
        rows = self._connection.execute(
            """
            SELECT entity_id, from_state, to_state, state_type,
                   timestamp, metadata, status
            FROM transitions
            WHERE entity_id = ?
            ORDER BY timestamp DESC
            LIMIT ?
            """,
            (entity_id, limit),
        ).fetchall()

        for row in rows:
            transitions.append(
                StateTransition(
                    entity_id=row[0],
                    from_state=row[1],
                    to_state=row[2],
                    state_type=StateType[row[3]],
                    timestamp=row[4],
                    metadata=json.loads(row[5]) if row[5] else {},
                    status=TransitionStatus[row[6]],
                )
            )

        return transitions

    def register_hook(
        self,
        state_type: StateType,
        callback: Callable[[StateTransition], None],
    ) -> None:
        """Register a callback for state transitions.

        Args:
            state_type: Type of transitions to listen for.
            callback: Function to call on transition.
        """
        key = state_type.name
        if key not in self._hooks:
            self._hooks[key] = []
        self._hooks[key].append(callback)
        _log.debug(f"[StateMgmt] Registered hook for {key}")

    def _persist_transition(self, transition: StateTransition) -> None:
        """Persist transition to database."""
        self._connection.execute(
            """
            INSERT INTO transitions
            (entity_id, from_state, to_state, state_type, timestamp, metadata, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                transition.entity_id,
                transition.from_state,
                transition.to_state,
                transition.state_type.name,
                transition.timestamp,
                json.dumps(transition.metadata),
                transition.status.name,
            ),
        )
        self._connection.commit()

    def _update_state(
        self,
        entity_id: str,
        state: str,
        state_type: StateType,
        metadata: dict[str, Any],
    ) -> None:
        """Update current state in database."""
        self._connection.execute(
            """
            INSERT OR REPLACE INTO states
            (entity_id, state, state_type, updated_at, metadata)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                entity_id,
                state,
                state_type.name,
                time.time(),
                json.dumps(metadata),
            ),
        )
        self._connection.commit()

    def close(self) -> None:
        """Close database connection.

        Should be called when StateMgmt is no longer needed.
        """
        if hasattr(self, '_connection'):
            self._connection.close()
            _log.info(f"[StateMgmt] Closed connection to {self._db_path}")

    def __del__(self) -> None:
        """Destructor to ensure connection is closed."""
        self.close()

    def _trigger_hooks(self, transition: StateTransition) -> None:
        """Execute registered hooks for a transition."""
        key = transition.state_type.name
        for hook in self._hooks.get(key, []):
            try:
                hook(transition)
            except (RuntimeError, TypeError, ValueError) as e:
                _log.error(f"[StateMgmt] Hook error: {e}")


# Global instance for Z-Microkernel use
_state_mgmt_instance: StateMgmt | None = None


def get_state_mgmt() -> StateMgmt:
    """Get global StateMgmt instance."""
    global _state_mgmt_instance
    if _state_mgmt_instance is None:
        _state_mgmt_instance = StateMgmt()
    return _state_mgmt_instance
