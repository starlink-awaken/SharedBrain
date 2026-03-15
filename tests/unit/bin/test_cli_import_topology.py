"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: L3
Summary: Guard the Wave 3 CLI import-topology convergence slice.
---
"""

from __future__ import annotations

from importlib import import_module
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[3]
_CLI_ROOT = _PROJECT_ROOT / "bin" / "bos_cli"
_TARGET_MODULES = (
    "avatar.py",
    "committee.py",
    "conductor_cmd.py",
    "harness.py",
    "roles.py",
    "status.py",
    "tenant.py",
    "workflow_cmd.py",
)


def test_cli_bootstrap_module_exposes_shared_project_root_helper() -> None:
    bootstrap = import_module("bin.bos_cli.bootstrap")

    assert getattr(bootstrap, "PROJECT_ROOT", None) == _PROJECT_ROOT
    assert callable(getattr(bootstrap, "ensure_project_root_on_sys_path", None))


def test_cli_modules_use_shared_bootstrap_instead_of_inline_sys_path_mutation() -> None:
    for module_name in _TARGET_MODULES:
        source = (_CLI_ROOT / module_name).read_text(encoding="utf-8")
        assert "_project_root = Path(__file__).resolve().parents[2]" not in source
        assert "sys.path.insert(0, str(_project_root))" not in source
        assert "from .bootstrap import" in source
        assert "ensure_project_root_on_sys_path()" in source


def test_cli_main_prefers_canonical_runtime_imports_for_optional_organs() -> None:
    source = (_CLI_ROOT / "main.py").read_text(encoding="utf-8")

    assert 'from organs.D_Monitoring.slo_dashboard import (' in source
    assert 'from organs.D_Execution.organs.intent_classifier import IntentClassifier' in source
    assert 'from organs.D_Economy.organs.eu_visualizer import (' in source
    assert 'from organs.D_Execution.organs.result_aggregator import ResultAggregator' in source
    assert "_bos_root_slo not in _sys.path" not in source
    assert "_organ_path not in _sys.path" not in source
    assert "_organ_root not in _sys.path" not in source
    assert '"-m",' in source
    assert '"organs.D_Gateway.organs.mcp_server"' in source
    assert "sys.path.insert(0, {repr(bos_root)})" not in source


def test_ops_start_passive_workers_prefers_canonical_runtime_imports() -> None:
    source = (_PROJECT_ROOT / "bin/ops/start_passive_workers.py").read_text(encoding="utf-8")

    assert "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (" in source
    assert "from nucleus.Z_Microkernel.organs.capability_registry import AgentCard, CapabilityRegistry" in source
    assert "from bos_agent_router_bridge import" not in source
    assert "from capability_registry import" not in source


def test_ops_run_bos_prefers_canonical_runtime_imports() -> None:
    source = (_PROJECT_ROOT / "bin/ops/run_bos.py").read_text(encoding="utf-8")

    assert "from bin.ops.bootstrap import ensure_project_root_on_sys_path" in source
    assert "from organs.D_Economy.organs.energy_ledger import EnergyLedger" in source
    assert "from nucleus.Z_Microkernel.organs.capability_registry import AgentCard, CapabilityRegistry" in source
    assert "from organs.D_Execution.organs.engine.synapse_hub import Hub" in source
    assert "from energy_ledger import EnergyLedger" not in source
    assert "from capability_registry import AgentCard, CapabilityRegistry" not in source
    assert "from synapse_hub import Hub" not in source
    assert "sys.path.extend(" not in source
