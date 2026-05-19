"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Connectivity State ≡ Test
# 内涵 ≝ {Test, Connectivity, State}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConnectivityState)}
# 功能 ⊢ {Test_Connectivity, Connectivity_State, State_Init}
# =============================================================================

"""
Unit tests for ConnectivityManager state machine.

Tests cover:
- State transitions validation
- Operational/federated status checks
- Time tracking functions
- Edge cases and error handling
"""

from datetime import datetime

import pytest

from nucleus.Z_Microkernel.orchestrator.connectivity_state import (
    ConnectivityManager,
    ConnectivityState,
    get_connectivity_status,
)


class TestConnectivityState:
    """Tests for ConnectivityState enum."""

    def test_state_values(self):
        """Verify all state values are lowercase strings."""
        assert ConnectivityState.OFFLINE.value == "offline"
        assert ConnectivityState.STANDALONE.value == "standalone"
        assert ConnectivityState.CONNECTING.value == "connecting"
        assert ConnectivityState.ONLINE.value == "online"
        assert ConnectivityState.DEGRADED.value == "degraded"

    def test_all_states_defined(self):
        """Verify all expected states exist."""
        states = list(ConnectivityState)
        assert len(states) == 5


class TestConnectivityManager:
    """Tests for ConnectivityManager class."""

    def test_initial_state_is_offline(self):
        """Manager starts in OFFLINE state."""
        manager = ConnectivityManager()
        assert manager.state == ConnectivityState.OFFLINE

    def test_valid_transition_offline_to_standalone(self):
        """Can transition from OFFLINE to STANDALONE."""
        manager = ConnectivityManager()
        assert manager.transition(ConnectivityState.STANDALONE)
        assert manager.state == ConnectivityState.STANDALONE

    def test_valid_transition_offline_to_connecting(self):
        """Can transition from OFFLINE to CONNECTING."""
        manager = ConnectivityManager()
        assert manager.transition(ConnectivityState.CONNECTING)
        assert manager.state == ConnectivityState.CONNECTING

    def test_invalid_transition_offline_to_online(self):
        """Cannot jump from OFFLINE directly to ONLINE."""
        manager = ConnectivityManager()
        with pytest.raises(ValueError, match="Invalid transition"):
            manager.transition(ConnectivityState.ONLINE)

    def test_full_online_path(self):
        """Test full path to ONLINE: OFFLINE -> STANDALONE -> CONNECTING -> ONLINE."""
        manager = ConnectivityManager()

        manager.transition(ConnectivityState.STANDALONE)
        assert manager.state == ConnectivityState.STANDALONE

        manager.transition(ConnectivityState.CONNECTING)
        assert manager.state == ConnectivityState.CONNECTING

        manager.transition(ConnectivityState.ONLINE)
        assert manager.state == ConnectivityState.ONLINE

    def test_online_to_degraded(self):
        """Can transition from ONLINE to DEGRADED."""
        manager = ConnectivityManager()
        manager.force_state(ConnectivityState.ONLINE)

        assert manager.transition(ConnectivityState.DEGRADED)
        assert manager.state == ConnectivityState.DEGRADED

    def test_degraded_to_online(self):
        """Can recover from DEGRADED to ONLINE."""
        manager = ConnectivityManager()
        manager.force_state(ConnectivityState.DEGRADED)

        assert manager.transition(ConnectivityState.ONLINE)
        assert manager.state == ConnectivityState.ONLINE

    def test_online_to_offline(self):
        """Can go from ONLINE directly to OFFLINE (network loss)."""
        manager = ConnectivityManager()
        manager.force_state(ConnectivityState.ONLINE)

        assert manager.transition(ConnectivityState.OFFLINE)
        assert manager.state == ConnectivityState.OFFLINE

    def test_is_operational(self):
        """Check operational status for various states."""
        manager = ConnectivityManager()

        assert not manager.is_operational  # OFFLINE

        manager.force_state(ConnectivityState.STANDALONE)
        assert manager.is_operational

        manager.force_state(ConnectivityState.CONNECTING)
        assert not manager.is_operational

        manager.force_state(ConnectivityState.ONLINE)
        assert manager.is_operational

        manager.force_state(ConnectivityState.DEGRADED)
        assert manager.is_operational

    def test_is_federated(self):
        """Check federation status for various states."""
        manager = ConnectivityManager()

        assert not manager.is_federated  # OFFLINE

        manager.force_state(ConnectivityState.STANDALONE)
        assert not manager.is_federated

        manager.force_state(ConnectivityState.ONLINE)
        assert manager.is_federated

        manager.force_state(ConnectivityState.DEGRADED)
        assert manager.is_federated

    def test_last_online_tracking(self):
        """Track last online timestamp."""
        manager = ConnectivityManager()

        assert manager.last_online is None

        manager.force_state(ConnectivityState.ONLINE)
        assert manager.last_online is not None
        assert isinstance(manager.last_online, datetime)

    def test_reconnect_attempts_tracking(self):
        """Track reconnection attempts."""
        manager = ConnectivityManager()

        assert manager.reconnect_attempts == 0

        manager.transition(ConnectivityState.CONNECTING)
        assert manager.reconnect_attempts == 1

        manager.transition(ConnectivityState.STANDALONE)
        manager.transition(ConnectivityState.CONNECTING)
        assert manager.reconnect_attempts == 2

        # Reset when online
        manager.force_state(ConnectivityState.ONLINE)
        assert manager.reconnect_attempts == 0

    def test_time_in_current_state(self):
        """Time tracking in current state."""
        manager = ConnectivityManager()

        # Should be very small initially
        time_in_state = manager.time_in_current_state()
        assert time_in_state >= 0
        assert time_in_state < 1.0  # Less than 1 second

    def test_force_state_bypasses_validation(self):
        """Force state ignores transition rules."""
        manager = ConnectivityManager()

        # This would normally raise ValueError
        manager.force_state(ConnectivityState.ONLINE)
        assert manager.state == ConnectivityState.ONLINE

    def test_can_transition_to(self):
        """Check valid transitions without executing."""
        manager = ConnectivityManager()

        assert manager.can_transition_to(ConnectivityState.STANDALONE)
        assert manager.can_transition_to(ConnectivityState.CONNECTING)
        assert not manager.can_transition_to(ConnectivityState.ONLINE)

    def test_get_status_dict(self):
        """Status dictionary contains all expected fields."""
        manager = ConnectivityManager()
        status = manager.get_status_dict()

        assert "state" in status
        assert "is_operational" in status
        assert "is_federated" in status
        assert "last_online" in status
        assert "reconnect_attempts" in status
        assert "seconds_in_state" in status
        assert "seconds_since_online" in status

        assert status["state"] == "offline"
        assert status["is_operational"] is False

    def test_repr(self):
        """String representation is informative."""
        manager = ConnectivityManager()
        repr_str = repr(manager)

        assert "ConnectivityManager" in repr_str
        assert "offline" in repr_str


class TestGetConnectivityStatus:
    """Tests for convenience function."""

    def test_returns_dict(self):
        """Function returns a dictionary."""
        status = get_connectivity_status()
        assert isinstance(status, dict)

    def test_has_required_fields(self):
        """Status has all required fields."""
        status = get_connectivity_status()

        assert "state" in status
        assert "is_operational" in status
        assert "is_federated" in status
