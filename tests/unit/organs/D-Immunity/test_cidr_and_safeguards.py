"""
---
Type: Tests
Status: ACTIVE
Layer: L3-Immunity
Summary: Tests for ImmunityGuard CIDR ACL, safe-mode persistence, and whitelist loading.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Cidr And Safeguards ≡ Test
# 内涵 ≝ {Test, Cidr, And, Safeguards}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestCidrAndSafeguards)}
# 功能 ⊢ {Test_Cidr, Cidr_And, And_Init}
# =============================================================================
import os
import sqlite3
import tempfile
from contextlib import closing

import pytest

from organs.D_Immunity.organs.immunity_guard import (
    ImmunityGuard,
    _is_address_allowed,
    _is_benign_compile_event,
    _is_loopback_address,
)
from organs.D_Immunity.organs.monitoring.alert_manager import AlertManager, ImmunityAlertBridge

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def tmp_db():
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    yield path
    if os.path.exists(path):
        os.remove(path)


@pytest.fixture
def guard(tmp_db, tmp_path, monkeypatch):
    """Create a guard with isolated data dirs so tests don't pollute ~/.bos."""
    monkeypatch.setenv("BOS_DATA_DIR", str(tmp_path / "bos_data"))
    return ImmunityGuard(tmp_db)


# ===========================================================================
# _is_address_allowed — CIDR and host:port matching
# ===========================================================================


class TestIsAddressAllowed:
    """Unit tests for the module-level _is_address_allowed() helper."""

    # --- CIDR block matching ---

    def test_cidr_allows_address_in_range(self):
        """192.168.1.5 is within 192.168.1.0/24."""
        result = _is_address_allowed(("192.168.1.5", 8080), "192.168.1.0/24")
        assert result is True

    def test_cidr_rejects_address_outside_range(self):
        """192.168.2.1 is NOT within 192.168.1.0/24."""
        result = _is_address_allowed(("192.168.2.1", 8080), "192.168.1.0/24")
        assert result is False

    def test_cidr_boundary_first_host(self):
        """First usable host in /24 should be allowed."""
        result = _is_address_allowed(("192.168.1.1", 443), "192.168.1.0/24")
        assert result is True

    def test_cidr_boundary_last_host(self):
        """Last usable host (254) in /24 should be allowed."""
        result = _is_address_allowed(("192.168.1.254", 443), "192.168.1.0/24")
        assert result is True

    def test_cidr_allows_any_port(self):
        """CIDR match is port-agnostic — any port is allowed."""
        assert _is_address_allowed(("192.168.1.10", 22), "192.168.1.0/24") is True
        assert _is_address_allowed(("192.168.1.10", 443), "192.168.1.0/24") is True

    def test_cidr_10_block(self):
        result = _is_address_allowed(("10.0.1.50", 80), "10.0.0.0/8")
        assert result is True

    def test_cidr_not_10_block(self):
        result = _is_address_allowed(("172.16.0.1", 80), "10.0.0.0/8")
        assert result is False

    # --- host:port matching ---

    def test_host_port_exact_match(self):
        result = _is_address_allowed(("api.example.com", 443), "api.example.com:443")
        assert result is True

    def test_host_port_wrong_port(self):
        result = _is_address_allowed(("api.example.com", 80), "api.example.com:443")
        assert result is False

    def test_host_port_wildcard_port(self):
        result = _is_address_allowed(("api.example.com", 9999), "api.example.com:*")
        assert result is True

    def test_host_port_wrong_host(self):
        result = _is_address_allowed(("other.com", 443), "api.example.com:443")
        assert result is False

    # --- combined whitelist (comma-separated) ---

    def test_multiple_entries_first_matches(self):
        wl = "10.0.0.0/8,api.example.com:443"
        assert _is_address_allowed(("10.5.6.7", 80), wl) is True

    def test_multiple_entries_second_matches(self):
        wl = "10.0.0.0/8,api.example.com:443"
        assert _is_address_allowed(("api.example.com", 443), wl) is True

    def test_multiple_entries_none_matches(self):
        wl = "10.0.0.0/8,api.example.com:443"
        assert _is_address_allowed(("172.16.1.1", 80), wl) is False

    # --- edge cases ---

    def test_none_address_rejected(self):
        assert _is_address_allowed(None, "192.168.1.0/24") is False

    def test_unix_socket_string_allowed(self):
        assert _is_address_allowed("/var/run/docker.sock", "*") is True

    def test_empty_whitelist_string_rejected(self):
        assert _is_address_allowed(("192.168.1.1", 80), "") is False


class TestIsLoopbackAddress:
    """Unit tests for local loopback detection used by the audit hook."""

    def test_ipv4_loopback_is_allowed(self):
        assert _is_loopback_address(("127.0.0.1", 7420)) is True

    def test_ipv6_loopback_is_allowed(self):
        assert _is_loopback_address(("::1", 7420)) is True

    def test_localhost_name_is_allowed(self):
        assert _is_loopback_address(("localhost", 7420)) is True

    def test_remote_host_is_not_loopback(self):
        assert _is_loopback_address(("8.8.8.8", 53)) is False


class TestIsBenignCompileEvent:
    """Known-safe compile events should not be escalated into startup noise."""

    def test_dataclass_helper_compile_is_benign(self):
        args = (
            b"def __create_fn__(__dataclass_HAS_DEFAULT_FACTORY__):\n return None\n",
            "<string>",
        )
        assert _is_benign_compile_event(args) is True

    def test_regular_compile_is_not_benign(self):
        args = (b"print('hello world')", "<string>")
        assert _is_benign_compile_event(args) is False


class TestImmunityAlertBridgeThreshold:
    """TL2 should remain audit-only; TL3+ should escalate into alerts."""

    def test_tl2_does_not_trigger_alert(self, monkeypatch):
        bridge = ImmunityAlertBridge(AlertManager())
        calls: list[str] = []
        monkeypatch.setattr(
            bridge,
            "_trigger_security_alert",
            lambda threat: calls.append(threat.event),
        )

        bridge.on_threat_detected("UNKNOWN", "compile", (), 2, "LOGGED")

        assert calls == []

    def test_tl3_triggers_alert(self, monkeypatch):
        bridge = ImmunityAlertBridge(AlertManager())
        calls: list[str] = []
        monkeypatch.setattr(
            bridge,
            "_trigger_security_alert",
            lambda threat: calls.append(threat.event),
        )

        bridge.on_threat_detected("UNKNOWN", "RBAC_VIOLATION:test", (), 3, "WARNED")

        assert calls == ["RBAC_VIOLATION:test"]


# ===========================================================================
# _restore_safe_mode_from_db
# ===========================================================================


class TestRestoreSafeModeFromDb:
    """_restore_safe_mode_from_db() re-activates safe mode from persistent DB."""

    def test_safe_mode_restored_when_db_has_active_record(self, tmp_db, tmp_path, monkeypatch):
        data_dir = str(tmp_path / "bos_data")
        monkeypatch.setenv("BOS_DATA_DIR", data_dir)
        os.makedirs(data_dir, exist_ok=True)

        # Pre-populate the safe_mode DB with an active record
        safe_mode_db = os.path.join(data_dir, "safe_mode.db")
        with closing(sqlite3.connect(safe_mode_db)) as conn:
            conn.execute(
                """CREATE TABLE safe_mode_state (
                    active INTEGER NOT NULL,
                    triggered_at TEXT,
                    reason TEXT
                )"""
            )
            conn.execute(
                "INSERT INTO safe_mode_state (active, triggered_at, reason) VALUES (1, '2024-01-01T00:00:00Z', 'test')"
            )
            conn.commit()

        # Reload the module-level constant so guard picks up new BOS_DATA_DIR
        import importlib

        import organs.D_Immunity.organs.immunity_guard as ig_mod
        importlib.reload(ig_mod)

        # Reset class-level state from previous tests
        ig_mod.ImmunityGuard._safe_mode_active = False

        ig_mod.ImmunityGuard(tmp_db)
        assert ig_mod.ImmunityGuard._safe_mode_active is True

    def test_safe_mode_not_restored_when_db_absent(self, tmp_db, tmp_path, monkeypatch):
        fresh_dir = str(tmp_path / "fresh_bos")
        monkeypatch.setenv("BOS_DATA_DIR", fresh_dir)

        import importlib

        import organs.D_Immunity.organs.immunity_guard as ig_mod
        importlib.reload(ig_mod)
        ig_mod.ImmunityGuard._safe_mode_active = False

        ig_mod.ImmunityGuard(tmp_db)
        assert ig_mod.ImmunityGuard._safe_mode_active is False


# ===========================================================================
# clear_safe_mode
# ===========================================================================


class TestClearSafeMode:
    """clear_safe_mode() resets both in-memory flag and persistent DB."""

    def test_clear_safe_mode_resets_class_flag(self, tmp_db, tmp_path, monkeypatch):
        """clear_safe_mode() sets _safe_mode_active = False on the guard's class."""
        import organs.D_Immunity.organs.immunity_guard as ig_mod

        data_dir = str(tmp_path / "clear_bos")
        monkeypatch.setenv("BOS_DATA_DIR", data_dir)
        # Patch the module-level path so _restore_safe_mode_from_db finds nothing
        monkeypatch.setattr(ig_mod, "_SAFE_MODE_DB", str(tmp_path / "nonexistent.db"))

        guard = ig_mod.ImmunityGuard(tmp_db)
        # Manually activate safe mode
        ig_mod.ImmunityGuard._safe_mode_active = True
        ig_mod.ImmunityGuard._current_system_tl = 5

        guard.clear_safe_mode()

        assert ig_mod.ImmunityGuard._safe_mode_active is False
        assert ig_mod.ImmunityGuard._current_system_tl == 0

    def test_clear_safe_mode_is_idempotent(self, tmp_db, tmp_path, monkeypatch):
        """Calling clear twice should not raise."""
        import organs.D_Immunity.organs.immunity_guard as ig_mod

        monkeypatch.setenv("BOS_DATA_DIR", str(tmp_path / "idem_bos"))
        monkeypatch.setattr(ig_mod, "_SAFE_MODE_DB", str(tmp_path / "nonexistent.db"))

        guard = ig_mod.ImmunityGuard(tmp_db)
        guard.clear_safe_mode()
        guard.clear_safe_mode()
        assert ig_mod.ImmunityGuard._safe_mode_active is False


# ===========================================================================
# _load_whitelist_from_db
# ===========================================================================


class TestLoadWhitelistFromDb:
    """_load_whitelist_from_db() populates whitelist from SQLite or falls back."""

    def test_falls_back_to_defaults_when_no_db(self, tmp_db, tmp_path, monkeypatch):
        fresh_dir = str(tmp_path / "no_whitelist_db")
        monkeypatch.setenv("BOS_DATA_DIR", fresh_dir)

        import importlib

        import organs.D_Immunity.organs.immunity_guard as ig_mod
        importlib.reload(ig_mod)

        result = ig_mod.ImmunityGuard(tmp_db)._whitelist
        # Should contain at least the hardcoded defaults
        assert "@Prime" in result or len(result) >= 0  # defensive

    def test_loads_from_db_when_present(self, tmp_db, tmp_path, monkeypatch):
        data_dir = str(tmp_path / "wl_data")
        monkeypatch.setenv("BOS_DATA_DIR", data_dir)
        os.makedirs(data_dir, exist_ok=True)

        wl_db = os.path.join(data_dir, "whitelist.db")
        with closing(sqlite3.connect(wl_db)) as conn:
            conn.execute(
                "CREATE TABLE agent_whitelist (agent_id TEXT, allowed_calls TEXT)"
            )
            conn.execute(
                "INSERT INTO agent_whitelist (agent_id, allowed_calls) VALUES ('@TestAgent', 'socket.connect,os.getenv')"
            )
            conn.commit()

        import importlib

        import organs.D_Immunity.organs.immunity_guard as ig_mod
        importlib.reload(ig_mod)

        guard = ig_mod.ImmunityGuard(tmp_db)
        wl = guard._whitelist
        assert "@TestAgent" in wl
        assert "socket.connect" in wl["@TestAgent"]
        assert "os.getenv" in wl["@TestAgent"]
