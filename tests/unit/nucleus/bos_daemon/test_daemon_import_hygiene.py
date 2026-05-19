from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Import hygiene guardrail for bos_daemon contract tests.
Tags:
  - tests
  - nucleus
  - bos-daemon
  - import-hygiene
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Daemon Import Hygiene ≡ Test
# 内涵 ≝ {Test, Daemon, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDaemonImportHygiene)}
# 功能 ⊢ {Test_Daemon, Daemon_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[4]


def _source(relative_path: str) -> str:
    return (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")


def test_bos_daemon_contract_tests_use_canonical_imports() -> None:
    api_routes_source = _source("tests/unit/nucleus/bos_daemon/test_api_routes.py")
    tracing_source = _source("tests/unit/nucleus/bos_daemon/test_tracing.py")
    health_contracts_source = _source("tests/unit/nucleus/test_health_contracts.py")
    daemon_api_source = _source("nucleus/Z-Microkernel/infrastructure/bos_daemon/api.py")
    swarm_source = _source("nucleus/Z-Microkernel/infrastructure/bos_daemon/swarm.py")

    for source in (api_routes_source, tracing_source, health_contracts_source):
        assert "sys.path.insert" not in source

    assert "from bos_daemon.api import app" not in api_routes_source
    assert "import bos_daemon.api as _api_mod" not in api_routes_source
    assert "import bos_daemon.api as api_module" not in api_routes_source
    assert "spec_from_file_location" not in api_routes_source
    assert (
        'importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")'
        in api_routes_source
    )

    assert "from bos_daemon.api import app" not in health_contracts_source
    assert (
        'importlib.import_module("nucleus.Z_Microkernel.infrastructure.bos_daemon.api")'
        in health_contracts_source
    )

    assert "spec_from_file_location" not in tracing_source
    assert "bos_daemon_tracing_test" not in tracing_source
    assert (
        'MODULE_NAME = "nucleus.Z_Microkernel.infrastructure.bos_daemon.tracing"' in tracing_source
    )

    assert "from uri_router import Router as router" not in daemon_api_source
    assert (
        "from nucleus.Z_Microkernel.organs.uri_router import Router as _Router" in daemon_api_source
    )

    assert "sys.path.insert(0, extra)" not in swarm_source
    assert "from bos_agent_router_bridge import" not in swarm_source
    assert "from capability_registry import" not in swarm_source
    assert "from engine.cli_avatar_worker import CliAvatarWorker" not in swarm_source
    assert (
        "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (" in swarm_source
    )
    assert "from nucleius" not in swarm_source
    assert (
        "importlib.import_module" in swarm_source
        or "organs.D_Execution.organs.engine.cli_avatar_worker" in swarm_source
    )
