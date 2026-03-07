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
# Test Uri Router E2e ≡ Test
# 内涵 ≝ {Test, Uri, Router, E2e}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestUriRouterE2e)}
# 功能 ⊢ {Test_Uri, Uri_Router, Router_Init}
# =============================================================================

"""
End-to-end tests for BosURIRouter and AtomicStateManager SQLite persistence.
"""

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../../../.."))

from unittest.mock import MagicMock

from organs.D_Execution.organs.atomic_state_manager import (
    AtomicStateManager,
    create_atomic_manager,
)
from organs.D_Execution.organs.uri_router import BosURIRouter, IURIRouter

# ---------------------------------------------------------------------------
# BosURIRouter tests
# ---------------------------------------------------------------------------


def test_bos_uri_router_register_and_resolve_exact():
    router = BosURIRouter()
    router.register_route("agent/kiro-cli/start", "worker-kiro-123")
    result = router.resolve_uri("bos://agent/kiro-cli/start")
    assert result == "worker-kiro-123"


def test_bos_uri_router_fnmatch_wildcard():
    router = BosURIRouter()
    router.register_route("agent/*/start", "worker-agent-default")
    result = router.resolve_uri("bos://agent/any-agent/start")
    assert result == "worker-agent-default"


def test_bos_uri_router_no_route_returns_none():
    router = BosURIRouter()
    result = router.resolve_uri("bos://unknown/resource/action")
    assert result is None


def test_bos_uri_router_invalid_uri_returns_none():
    router = BosURIRouter()
    result = router.resolve_uri("http://not-a-bos-uri")
    assert result is None


def test_bos_uri_router_registry_fallback():
    mock_record = type("R", (), {"synapse_id": "registry-worker-99"})()
    registry = MagicMock()
    registry.discover.return_value = [mock_record]

    router = BosURIRouter(synapse_registry=registry)
    result = router.resolve_uri("bos://memory/knowledge/query")
    assert result == "registry-worker-99"


def test_bos_uri_router_implements_interface():
    assert issubclass(BosURIRouter, IURIRouter)


# ---------------------------------------------------------------------------
# AtomicStateManager SQLite persistence tests
# ---------------------------------------------------------------------------


def test_create_atomic_manager_memory():
    mgr = create_atomic_manager(use_persistent_storage=False)
    assert isinstance(mgr, AtomicStateManager)


def test_create_atomic_manager_sqlite():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        mgr = create_atomic_manager(use_persistent_storage=True, db_path=db_path)
        assert isinstance(mgr, AtomicStateManager)
        # Verify the SQLite file was created
        assert os.path.exists(db_path)
    finally:
        os.unlink(db_path)


def test_sqlite_state_manager_save_and_version():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        mgr = create_atomic_manager(use_persistent_storage=True, db_path=db_path)
        storage = mgr.role_state_storage

        # Initial version should be 0
        assert storage.get_version("role-abc") == 0

        # Save state
        ok = storage.save({"role_id": "role-abc", "version": 1, "data": "hello"})
        assert ok is True

        # Version should be updated
        assert storage.get_version("role-abc") == 1
    finally:
        os.unlink(db_path)


def test_sqlite_state_manager_atomic_save_version_conflict():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    try:
        mgr = create_atomic_manager(use_persistent_storage=True, db_path=db_path)
        storage = mgr.role_state_storage

        storage.save({"role_id": "role-xyz", "version": 5, "data": "first"})

        # atomic_save with wrong expected version should fail
        success, err = storage.atomic_save("role-xyz", {"version": 6, "data": "second"}, expected_version=3)
        assert success is False
        assert err is not None

        # atomic_save with correct expected version should succeed
        success, err = storage.atomic_save("role-xyz", {"version": 6, "data": "updated"}, expected_version=5)
        assert success is True
        assert err is None
    finally:
        os.unlink(db_path)
