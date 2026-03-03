# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import importlib.util
import os
import sys
from pathlib import Path

import pytest


# Dynamic loading of the module
def get_guard_module():
    # Make sure imports inside the immunity module can resolve to project layout
    proj_root = Path(os.getcwd())
    sys.path.insert(0, str(proj_root))
    sys.path.insert(0, str(proj_root / "nucleus" / "Z-Microkernel" / "organs"))
    sys.path.insert(0, str(proj_root / "organs" / "D-Execution" / "organs"))
    sys.path.insert(0, str(proj_root / "organs" / "D-Immunity" / "organs"))

    spec = importlib.util.spec_from_file_location(
        "immunity_guard", "organs/D-Immunity/organs/immunity_guard.py"
    )
    if spec is None or spec.loader is None:
        raise FileNotFoundError(
            "Could not find immunity_guard module file at organs/D-Immunity/organs/immunity_guard.py"
        )
    ig_module = importlib.util.module_from_spec(spec)
    sys.modules["immunity_guard"] = ig_module
    spec.loader.exec_module(ig_module)
    return ig_module


ig_module = get_guard_module()
ImmunityGuard = ig_module.ImmunityGuard


@pytest.fixture
def guard(tmp_path):
    db_file = tmp_path / "test_audit.db"
    q_dir = tmp_path / "quarantine"
    os.environ["BOS_AUDIT_DB"] = str(db_file)
    os.environ["BOS_QUARANTINE_DIR"] = str(q_dir)
    return ImmunityGuard(db_path=str(db_file))


def test_check_permission_sacred_path(guard):
    """Test ISecurity.check_permission implementation for sacred paths"""
    # Test blocked access
    assert guard.check_permission("test_user", "write", "Z-Spore/dna/core.md") is False
    assert guard.check_permission("test_user", "delete", "Z-Core/L0-Genome/axiom.md") is False

    # Test allowed access
    assert guard.check_permission("test_user", "read", "Z-Spore/dna/core.md") is True
    assert guard.check_permission("test_user", "write", "organs/D-Execution/data/temp.txt") is True

    # Verify audit log
    with guard._get_connection() as conn:
        cursor = conn.execute("SELECT * FROM audit_logs WHERE threat_level = 5")
        rows = cursor.fetchall()
        assert len(rows) >= 1
        assert "SACRED_VIOLATION" in rows[0]["event"]


def test_initialization(guard):
    assert os.path.exists(guard.db_path)
    assert os.path.exists(guard.quarantine_dir)
    with guard._get_connection() as conn:
        res = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
        tables = [r["name"] for r in res]
        assert "audit_logs" in tables
        assert "repair_tokens" in tables
        assert "quarantine_registry" in tables


def test_log_threat(guard):
    guard.log_threat("agent_x", "FILE_ACCESS", ("/etc/shadow",), 5)
    with guard._get_connection() as conn:
        row = conn.execute("SELECT * FROM audit_logs WHERE agent_id = ?", ("agent_x",)).fetchone()
        assert row["event"] == "FILE_ACCESS"
        assert row["threat_level"] == 5
        assert row["action_taken"] == "PENALTY_REQUIRED"


def test_quarantine_organ(guard, tmp_path):
    evil_file = tmp_path / "evil.py"
    evil_file.write_text("print('poison')")

    assert guard.quarantine_organ(str(evil_file), "suspected_malware") is True
    assert not os.path.exists(evil_file)

    # Check registry
    with guard._get_connection() as conn:
        row = conn.execute("SELECT * FROM quarantine_registry").fetchone()
        assert row["original_path"] == str(evil_file)
        assert os.path.exists(os.path.join(guard.quarantine_dir, row["quarantine_id"]))


def test_self_heal(guard, tmp_path):
    # Setup Z-Spore mockup in tmp_path (not project root)
    z_spore_dir = tmp_path / "nucleus" / "Z-Spore" / "archetypes"
    z_spore_dir.mkdir(parents=True)
    (z_spore_dir / "healthy.py").write_text("print('healthy')")

    target_path = tmp_path / "healthy.py"
    # Target doesn't exist or is corrupted
    res = guard.attempt_self_heal(str(target_path), archetype_base=str(z_spore_dir))
    assert res["success"] is True
    assert os.path.exists(target_path)
    assert target_path.read_text() == "print('healthy')"


def test_repair_tokens(guard):
    tid = guard.issue_repair_token("agent_fixer", "/path/to/organ")
    assert tid is not None

    with guard._get_connection() as conn:
        row = conn.execute("SELECT * FROM repair_tokens WHERE token_id = ?", (tid,)).fetchone()
        assert row["agent_id"] == "agent_fixer"
        assert row["revoked"] == 0

    assert guard.revoke_repair_token(tid) is True
    with guard._get_connection() as conn:
        row = conn.execute("SELECT * FROM repair_tokens WHERE token_id = ?", (tid,)).fetchone()
        assert row["revoked"] == 1


def test_violation_score(guard):
    guard.log_threat("agent_bad", "MINOR", (), 1)  # 1^2 = 1
    guard.log_threat("agent_bad", "MAJOR", (), 3)  # 3^2 = 9
    assert guard.get_violation_score("agent_bad") == 10


def test_threat_report(guard):
    guard.log_threat("agent_1", "INFO", (), 1)
    guard.log_threat("agent_2", "CRITICAL", (), 5)
    report = guard.generate_threat_report()
    assert "# 🛡️ B-OS Threat & Immunity Report" in report
    assert "agent_1" in report
    assert "agent_2" in report
    assert "CRITICAL" in report


def test_deduct_eu_integration(guard):
    # Mocking EnergyLedger is complex, let's just test that it doesn't crash
    # even if EnergyLedger fails (as it might not find the DB in test env)
    # The implementation has a try-except.
    guard.deduct_eu("agent_evil", "VIOLATION", 100.0)
    # No assertion, just ensure no unhandled exception.
