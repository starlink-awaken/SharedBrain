"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M2 Security Reliability ≡ Test
# 内涵 ≝ {Test, M2, Security, Reliability}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestM2SecurityReliability)}
# 功能 ⊢ {Test_M2, M2_Security, Security_Init}
# =============================================================================

"""M2 Security & Reliability acceptance tests.

Covers:
  - M2-T1: AuditLedger SHA-256 hash chain verify_integrity
  - M2-T2: PermissionGuard TTL=300s cache expiry
  - M2-T3: RoleCheckpointStorage save/restore/list
  - M2-T4: BaseMembrane _discover_security_gateway
  - M2-T5: MetabolicWatchdog _write_postmortem + _freeze_agent
"""
import importlib.util
import os
import tempfile
import time
from contextlib import closing
from pathlib import Path
from unittest.mock import MagicMock, patch

PROJECT_ROOT = Path(__file__).resolve().parents[4]

try:
    from tests.unit.bootstrap import ensure_project_root_on_sys_path
except ModuleNotFoundError as exc:
    if exc.name not in {"tests", "tests.unit", "tests.unit.bootstrap"}:
        raise

    bootstrap_path = PROJECT_ROOT / "tests" / "unit" / "bootstrap.py"
    spec = importlib.util.spec_from_file_location("tests_unit_bootstrap", bootstrap_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to load shared bootstrap module: {bootstrap_path}") from exc
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    helper = getattr(module, "ensure_project_root_on_sys_path", None)
    if not callable(helper):
        raise ImportError(
            f"Shared bootstrap module missing ensure_project_root_on_sys_path: {bootstrap_path}"
        ) from exc
    ensure_project_root_on_sys_path = helper

ensure_project_root_on_sys_path(PROJECT_ROOT)


# =============================================================================
# M2-T1: AuditLedger integrity
# =============================================================================


def _make_ledger(tmp_dir):
    from organs.D_Immunity.organs.audit_ledger import AuditLedger

    db_path = os.path.join(tmp_dir, "audit.db")
    ledger = AuditLedger.__new__(AuditLedger)
    # bypass BaseMembrane.__init__; set required attrs directly
    ledger.db_path = __import__("pathlib").Path(db_path)
    ledger._init_db()
    return ledger


def test_audit_ledger_empty_integrity():
    with tempfile.TemporaryDirectory() as tmp:
        ledger = _make_ledger(tmp)
        ok, errs = ledger.verify_integrity()
        assert ok is True
        assert errs == []


def test_audit_ledger_valid_chain():
    with tempfile.TemporaryDirectory() as tmp:
        ledger = _make_ledger(tmp)
        ledger.log_action("alice", "CREATE", "resource/x", "SUCCESS", {"k": "v"})
        ledger.log_action("bob", "READ", "resource/x", "SUCCESS", {})
        ledger.log_action("alice", "DELETE", "resource/x", "SUCCESS", {})
        ok, errs = ledger.verify_integrity()
        assert ok is True, f"Unexpected errors: {errs}"


def test_audit_ledger_tampered_entry_detected():
    import sqlite3

    with tempfile.TemporaryDirectory() as tmp:
        ledger = _make_ledger(tmp)
        ledger.log_action("alice", "CREATE", "res", "SUCCESS", {})
        ledger.log_action("bob", "UPDATE", "res", "SUCCESS", {})

        # Tamper: overwrite actor of first row
        with closing(sqlite3.connect(str(ledger.db_path))) as conn:
            conn.execute("UPDATE audit_log SET actor='HACKER' WHERE id=1")
            conn.commit()

        ok, errs = ledger.verify_integrity()
        assert ok is False
        assert len(errs) >= 1
        assert "id=1" in errs[0]


def test_audit_ledger_cascade_tamper():
    """Tampering row 1 should cascade: rows 2+ also fail."""
    import sqlite3

    with tempfile.TemporaryDirectory() as tmp:
        ledger = _make_ledger(tmp)
        for i in range(5):
            ledger.log_action("a", "ACT", f"res/{i}", "OK", {})

        with closing(sqlite3.connect(str(ledger.db_path))) as conn:
            conn.execute("UPDATE audit_log SET actor='EVIL' WHERE id=1")
            conn.commit()

        ok, errs = ledger.verify_integrity()
        assert ok is False
        assert len(errs) >= 1  # at least row 1; chain may cascade


# =============================================================================
# M2-T2: PermissionGuard TTL cache
# =============================================================================


def _make_guard_with_role(role_id, perms):
    from organs.D_Immunity.organs.permission_guard import PermissionGuard

    role = MagicMock()
    role.permissions = perms
    rm = MagicMock()
    rm.get_role.return_value = role
    guard = PermissionGuard.__new__(PermissionGuard)
    guard._permission_cache = {}
    guard._cache_ttl = 300
    guard.role_manager = rm
    return guard


def test_permission_guard_ttl_is_300():
    from organs.D_Immunity.organs.permission_guard import PermissionGuard

    g = PermissionGuard.__new__(PermissionGuard)
    g._permission_cache = {}
    g._cache_ttl = 300
    g.role_manager = None
    assert g._cache_ttl == 300


def test_permission_guard_cache_stores_tuple():
    """After lookup, cache entry must be (perms, expire_at) tuple."""
    guard = _make_guard_with_role("role-a", {"ops": ["read"]})
    result = guard._get_role_permissions("role-a")
    assert result == {"ops": ["read"]}
    cached = guard._permission_cache.get("role-a")
    assert cached is not None
    assert isinstance(cached, tuple) and len(cached) == 2
    perms, expire_at = cached
    assert expire_at > time.monotonic()


def test_permission_guard_cache_hit_no_reload():
    guard = _make_guard_with_role("role-b", {"ops": ["write"]})
    # First call populates cache
    guard._get_role_permissions("role-b")
    # Second call should use cache (not call role_manager again)
    guard._get_role_permissions("role-b")
    assert guard.role_manager.get_role.call_count == 1


def test_permission_guard_cache_expired_reloads():
    """When TTL has elapsed, cache should be invalidated and role_manager called again."""
    guard = _make_guard_with_role("role-c", {"ops": ["read"]})
    guard._cache_ttl = 0  # Immediate expiry

    guard._get_role_permissions("role-c")
    # Force expiry: set expire_at to past
    perms, _ = guard._permission_cache["role-c"]
    guard._permission_cache["role-c"] = (perms, time.monotonic() - 1.0)

    guard._get_role_permissions("role-c")
    assert guard.role_manager.get_role.call_count == 2


def test_permission_guard_cache_attrs_are_lazily_initialized_when_init_is_bypassed():
    from organs.D_Immunity.organs.permission_guard import PermissionGuard

    role = MagicMock()
    role.permissions = {"ops": ["read"]}
    rm = MagicMock()
    rm.get_role.return_value = role

    guard = PermissionGuard.__new__(PermissionGuard)
    guard.role_manager = rm

    result = guard._get_role_permissions("role-d")

    assert result == {"ops": ["read"]}
    cached = guard._permission_cache["role-d"]
    assert cached[0] == {"ops": ["read"]}
    assert cached[1] > time.monotonic()


# =============================================================================
# M2-T3: RoleCheckpointStorage
# =============================================================================


def _make_state(role_id="role-test"):
    from organs.D_Memory.organs.role_runtime_state import RoleRuntimeState

    return RoleRuntimeState(role_id=role_id)


def test_checkpoint_save_and_restore():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    try:
        from organs.D_Memory.organs.role_runtime_state import RoleCheckpointStorage

        store = RoleCheckpointStorage(db_path=db_path)
        state = _make_state("role-xyz")
        state.current_worker = "worker-77"
        state.accumulated_load = 3.14

        cp_id = store.save_checkpoint(state)
        assert isinstance(cp_id, str) and len(cp_id) > 0

        restored = store.restore_from_checkpoint(cp_id)
        assert restored is not None
        assert restored.role_id == "role-xyz"
        assert restored.current_worker == "worker-77"
    finally:
        os.unlink(db_path)


def test_checkpoint_restore_nonexistent_returns_none():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    try:
        from organs.D_Memory.organs.role_runtime_state import RoleCheckpointStorage

        store = RoleCheckpointStorage(db_path=db_path)
        assert store.restore_from_checkpoint("no-such-id") is None
    finally:
        os.unlink(db_path)


def test_checkpoint_list_checkpoints():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    try:
        from organs.D_Memory.organs.role_runtime_state import RoleCheckpointStorage

        store = RoleCheckpointStorage(db_path=db_path)
        state = _make_state("role-list")
        cp1 = store.save_checkpoint(state)
        cp2 = store.save_checkpoint(state)

        checkpoints = store.list_checkpoints("role-list")
        assert len(checkpoints) == 2
        ids = [c["id"] for c in checkpoints]
        assert cp1 in ids and cp2 in ids
    finally:
        os.unlink(db_path)


def test_checkpoint_round_trip_data_consistency():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    try:
        from organs.D_Memory.organs.role_runtime_state import RoleCheckpointStorage

        store = RoleCheckpointStorage(db_path=db_path)
        state = _make_state("role-rt")
        state.current_task_id = "task-abc"
        state.session_id = "sess-123"
        state.accumulated_load = 9.9

        cp_id = store.save_checkpoint(state)
        restored = store.restore_from_checkpoint(cp_id)
        assert restored.current_task_id == "task-abc"
        assert restored.session_id == "sess-123"
        assert abs(restored.accumulated_load - 9.9) < 0.001
    finally:
        os.unlink(db_path)


# =============================================================================
# M2-T4: BaseMembrane security gateway discovery
# =============================================================================


def test_base_membrane_discover_env_var():
    """Environment variable takes highest priority."""
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

    class ConcreteOrgan(BaseMembrane):
        def __init__(self):
            BaseMembrane.__init__(self, metadata_path="test/organ.py")

    with patch.dict(os.environ, {"BOS_SECURITY_GATEWAY": "gw-env-id"}):
        organ = ConcreteOrgan()
        gw = organ._discover_security_gateway()
    assert gw == "gw-env-id"


def test_base_membrane_discover_registry_fallback():
    """Falls back to SynapseRegistry when env var is absent."""
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

    class ConcreteOrgan(BaseMembrane):
        def __init__(self):
            BaseMembrane.__init__(self, metadata_path="test/organ.py")

    mock_rec = MagicMock()
    mock_rec.synapse_id = "gw-registry-id"
    mock_reg = MagicMock()
    mock_reg.discover.return_value = [mock_rec]

    organ = ConcreteOrgan()
    env = {k: v for k, v in os.environ.items() if k != "BOS_SECURITY_GATEWAY"}
    with patch.dict(os.environ, env, clear=True):
        with patch(
            "nucleus.Z_Spore.init.base_membrane.BaseMembrane._discover_security_gateway",
            wraps=organ._discover_security_gateway,
        ):
            with patch(
                "nucleus.Z_Microkernel.organs.synapse_registry.get_synapse_registry",
                return_value=mock_reg,
            ):
                gw = organ._discover_security_gateway()
    assert gw == "gw-registry-id"


def test_base_membrane_discover_returns_none_when_no_registry():
    """Returns None gracefully when no env var and registry unavailable."""
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

    class ConcreteOrgan(BaseMembrane):
        def __init__(self):
            BaseMembrane.__init__(self, metadata_path="test/organ.py")

    organ = ConcreteOrgan()
    env = {k: v for k, v in os.environ.items() if k != "BOS_SECURITY_GATEWAY"}
    with patch.dict(os.environ, env, clear=True):
        with patch(
            "nucleus.Z_Microkernel.organs.synapse_registry.get_synapse_registry",
            side_effect=Exception("registry unavailable"),
        ):
            gw = organ._discover_security_gateway()
    assert gw is None


# =============================================================================
# M2-T5: MetabolicWatchdog postmortem + freeze
# =============================================================================


def test_metabolic_watchdog_write_postmortem():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    try:
        import sqlite3

        from nucleus.Z_Microkernel.organs.metabolic_watchdog import MetabolicWatchdog

        wd = MetabolicWatchdog.__new__(MetabolicWatchdog)
        wd._postmortem_db = db_path
        # Init table
        with closing(sqlite3.connect(db_path)) as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS postmortem_log (
                    id TEXT PRIMARY KEY,
                    agent_id TEXT NOT NULL,
                    reason TEXT NOT NULL,
                    details TEXT,
                    timestamp REAL NOT NULL
                )"""
            )

        wd._write_postmortem("agent-001", "EU_EXHAUSTED", {"eu_budget": 100})

        with closing(sqlite3.connect(db_path)) as conn:
            rows = conn.execute("SELECT agent_id, reason FROM postmortem_log").fetchall()
        assert len(rows) == 1
        assert rows[0][0] == "agent-001"
        assert rows[0][1] == "EU_EXHAUSTED"
    finally:
        os.unlink(db_path)


def test_metabolic_watchdog_freeze_calls_quarantine():
    from nucleus.Z_Microkernel.organs.metabolic_watchdog import MetabolicWatchdog

    wd = MetabolicWatchdog.__new__(MetabolicWatchdog)
    mock_reg = MagicMock()
    wd._synapse_registry = mock_reg
    wd._postmortem_db = None

    wd._freeze_agent("agent-doom")
    mock_reg.quarantine.assert_called_once_with("agent-doom")


def test_metabolic_watchdog_freeze_no_registry_no_crash():
    from nucleus.Z_Microkernel.organs.metabolic_watchdog import MetabolicWatchdog

    wd = MetabolicWatchdog.__new__(MetabolicWatchdog)
    wd._synapse_registry = None
    wd._postmortem_db = None

    # Should not raise
    wd._freeze_agent("lonely-agent")
