from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Connectivity State ≡ Module
# 内涵 ≝ {Connectivity, State}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, ConnectivityState)}
# 功能 ⊢ {Connectivity_State, Init_Connectivity, Validate_State}
# =============================================================================

"""
Connectivity State Management for B-OS Distributed Core.

This module provides a state machine for managing system connectivity states
in distributed environments, enabling fail-soft and offline resilience.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: nucleus/Z-Microkernel/orchestrator/AGENTS.md
---
"""


import logging
from datetime import datetime
from enum import Enum

_log = logging.getLogger(__name__)


class ConnectivityState(Enum):
    """System connectivity states for distributed operation."""

    OFFLINE = "offline"  # No network connectivity
    STANDALONE = "standalone"  # Operating without federation
    CONNECTING = "connecting"  # Attempting to connect to federation
    ONLINE = "online"  # Connected to federation network
    DEGRADED = "degraded"  # Partially connected (some peers unavailable)


class ConnectivityManager:
    """
    Manages system connectivity state with a strict state machine.

    State transitions are validated to prevent invalid state jumps.
    This enables the system to operate in fail-soft mode when
    disconnected from the federation network.

    Example:
        manager = ConnectivityManager()
        manager.transition(ConnectivityState.STANDALONE)
        print(manager.state)  # STANDALONE
    """

    # Valid state transitions map
    _VALID_TRANSITIONS: dict[ConnectivityState, list[ConnectivityState]] = {
        ConnectivityState.OFFLINE: [
            ConnectivityState.STANDALONE,
            ConnectivityState.CONNECTING,
        ],
        ConnectivityState.STANDALONE: [
            ConnectivityState.CONNECTING,
            ConnectivityState.OFFLINE,
        ],
        ConnectivityState.CONNECTING: [
            ConnectivityState.ONLINE,
            ConnectivityState.STANDALONE,
            ConnectivityState.OFFLINE,
        ],
        ConnectivityState.ONLINE: [
            ConnectivityState.DEGRADED,
            ConnectivityState.OFFLINE,
        ],
        ConnectivityState.DEGRADED: [
            ConnectivityState.ONLINE,
            ConnectivityState.OFFLINE,
        ],
    }

    def __init__(self) -> None:
        """Initialize connectivity manager in OFFLINE state."""
        self._state = ConnectivityState.OFFLINE
        self._last_online: datetime | None = None
        self._reconnect_attempts = 0
        self._state_changed_at = datetime.now()

    @property
    def state(self) -> ConnectivityState:
        """Current connectivity state."""
        return self._state

    @property
    def last_online(self) -> datetime | None:
        """Timestamp of last ONLINE state."""
        return self._last_online

    @property
    def reconnect_attempts(self) -> int:
        """Number of reconnection attempts since last ONLINE."""
        return self._reconnect_attempts

    @property
    def is_operational(self) -> bool:
        """Check if system is operational (can process local tasks)."""
        return self._state in (
            ConnectivityState.STANDALONE,
            ConnectivityState.ONLINE,
            ConnectivityState.DEGRADED,
        )

    @property
    def is_federated(self) -> bool:
        """Check if connected to federation network."""
        return self._state in (
            ConnectivityState.ONLINE,
            ConnectivityState.DEGRADED,
        )

    def can_transition_to(self, new_state: ConnectivityState) -> bool:
        """Check if transition to new state is valid."""
        return new_state in self._VALID_TRANSITIONS.get(self._state, [])

    def transition(self, new_state: ConnectivityState) -> bool:
        """
        Transition to new connectivity state.

        Args:
            new_state: Target state to transition to.

        Returns:
            True if transition succeeded, False if invalid.

        Raises:
            ValueError: If transition is invalid.

        Example:
            >>> manager = ConnectivityManager()
            >>> manager.transition(ConnectivityState.STANDALONE)
            True
            >>> manager.transition(ConnectivityState.ONLINE)  # Invalid
            ValueError: Invalid transition...
        """
        if not self.can_transition_to(new_state):
            valid_targets = self._VALID_TRANSITIONS.get(self._state, [])
            raise ValueError(
                f"Invalid transition: {self._state.value} -> {new_state.value}. "
                f"Valid targets: {[s.value for s in valid_targets]}"
            )

        old_state = self._state
        self._state = new_state
        self._state_changed_at = datetime.now()

        # Track last online time
        if new_state == ConnectivityState.ONLINE:
            self._last_online = datetime.now()
            self._reconnect_attempts = 0

        # Track reconnection attempts
        if new_state == ConnectivityState.CONNECTING:
            self._reconnect_attempts += 1

        _log.info(f"[ConnectivityManager] State transition: {old_state.value} -> {new_state.value}")
        return True

    def force_state(self, new_state: ConnectivityState) -> None:
        """
        Force state without transition validation.

        Use only for testing or emergency recovery.
        """
        old_state = self._state
        self._state = new_state
        self._state_changed_at = datetime.now()

        if new_state == ConnectivityState.ONLINE:
            self._last_online = datetime.now()
            self._reconnect_attempts = 0

        _log.warning(
            f"[ConnectivityManager] FORCED state transition: {old_state.value} -> {new_state.value}"
        )

    def time_since_last_online(self) -> float | None:
        """
        Get seconds elapsed since last ONLINE state.

        Returns:
            Seconds since last online, or None if never online.
        """
        if self._last_online is None:
            return None
        return (datetime.now() - self._last_online).total_seconds()

    def time_in_current_state(self) -> float:
        """Get seconds elapsed since entering current state."""
        return (datetime.now() - self._state_changed_at).total_seconds()

    def get_status_dict(self) -> dict:
        """
        Get connectivity status as dictionary.

        Useful for CLI status display and monitoring.
        """
        return {
            "state": self._state.value,
            "is_operational": self.is_operational,
            "is_federated": self.is_federated,
            "last_online": self._last_online.isoformat() if self._last_online else None,
            "reconnect_attempts": self._reconnect_attempts,
            "seconds_in_state": self.time_in_current_state(),
            "seconds_since_online": self.time_since_last_online(),
        }

    def __repr__(self) -> str:
        return f"ConnectivityManager(state={self._state.value})"


# Convenience function for quick state checks
def get_connectivity_status() -> dict:
    """
    Get current connectivity status.

    This is a convenience function that creates a temporary manager
    and returns its status. For persistent state, instantiate
    ConnectivityManager directly.
    """
    manager = ConnectivityManager()
    return manager.get_status_dict()
