from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit/bin
Summary: Import hygiene guardrails for selected bin example scripts.
Tags:
  - tests
  - unit
  - bin
  - examples
  - import-hygiene
Authority: bin/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Examples Import Hygiene ≡ Test
# 内涵 ≝ {Test, Examples, Import, Hygiene}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExamplesImportHygiene)}
# 功能 ⊢ {Test_Examples, Examples_Import, Import_Init}
# =============================================================================



from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


def test_run_swarm_demo_uses_canonical_bridge_imports() -> None:
    source = (PROJECT_ROOT / "bin/examples/run_swarm_demo.py").read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "from nucleus.Z_Microkernel.organs.bos_agent_router_bridge import (" in source
    assert "import bos_agent_router_bridge" not in source


def test_run_active_avatar_demo_uses_canonical_runtime_imports() -> None:
    source = (PROJECT_ROOT / "bin/examples/run_active_avatar_demo.py").read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "from nucleus.Z_Microkernel.mesh.discovery import CapabilityRegistry" in source
    assert "from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator" in source
    assert 'import_module("Z-Microkernel.organs.bos_agent_router_bridge")' not in source
    assert "from agent_orchestrator import ArterialOrchestrator" not in source


def test_nks_demo_uses_canonical_nks_imports() -> None:
    source = (PROJECT_ROOT / "bin/examples/nks_demo.py").read_text(encoding="utf-8")

    assert "sys.path.insert" not in source
    assert "spec_from_file_location" not in source
    assert 'sys.modules["nks"]' not in source
    assert "from organs.D_Memory.organs.nks.graph_store import (" in source
    assert "from organs.D_Memory.organs.nks.tree_sitter_extractor import (" in source
    assert "from organs.D_Gateway.organs.nks_mcp_bridge import NKSMCPBridge" in source


def test_worker_demo_scripts_use_shared_bootstrap_and_canonical_imports() -> None:
    expected = {
        "bin/examples/run_sensor_worker_demo.py": [
            "from bin.examples.bootstrap import ensure_project_root_on_sys_path",
            "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (",
            "from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry",
            "from organs.D_Execution.organs.engine.sensor_worker import SensorWorker",
        ],
        "bin/examples/run_hitl_worker_demo.py": [
            "from bin.examples.bootstrap import ensure_project_root_on_sys_path",
            "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (",
            "from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry",
            "from organs.D_Execution.organs.engine.hitl_worker import HitlWorker",
        ],
        "bin/examples/run_internal_llm_worker_demo.py": [
            "from bin.examples.bootstrap import ensure_project_root_on_sys_path",
            "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (",
            "from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry",
            "from organs.D_Execution.organs.engine.internal_llm_worker import InternalLlmWorker",
        ],
        "bin/examples/run_metabolism_demo.py": [
            "from bin.examples.bootstrap import ensure_project_root_on_sys_path",
            "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (",
            "from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry",
            "from organs.D_Execution.organs.engine.internal_llm_worker import InternalLlmWorker",
        ],
        "bin/examples/run_e2e_synapse_swarm.py": [
            "from bin.examples.bootstrap import ensure_project_root_on_sys_path",
            "from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (",
            "from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry",
            "from organs.D_Execution.organs.engine.hitl_worker import HitlWorker",
            "from organs.D_Execution.organs.engine.internal_llm_worker import InternalLlmWorker",
            "from organs.D_Execution.organs.engine.notifier_worker import NotifierWorker",
            "from organs.D_Execution.organs.engine.web_scraper_worker import WebScraperWorker",
        ],
    }

    for relative_path, snippets in expected.items():
        source = (PROJECT_ROOT / relative_path).read_text(encoding="utf-8")
        assert "sys.path.append(" not in source, relative_path
        assert "from bos_agent_router_bridge import" not in source, relative_path
        assert "from capability_registry import" not in source, relative_path
        for snippet in snippets:
            assert snippet in source, f"{relative_path} missing {snippet!r}"


def test_run_metabolism_demo_uses_shared_bootstrap_and_canonical_imports() -> None:
    """Verify merged metabolism demo uses shared bootstrap and safe imports."""
    source = (PROJECT_ROOT / "bin/examples/run_metabolism_demo.py").read_text(encoding="utf-8")

    assert "sys.path.append(" not in source
    assert "from bin.examples.bootstrap import ensure_project_root_on_sys_path" in source
    assert "from bos_agent_router_bridge import" not in source
    # After merge, lifecycle imports use _safe_import() — verify the dotted paths
    assert "organs.D_Execution.organs.role_matcher" in source
    assert "organs.D_Execution.organs.intent_digestor" in source
    assert "organs.D_Execution.organs.intent_particle" in source
    assert "organs.D_Execution.organs.metabolic_monitor" in source
    assert "organs.D_Memory.organs.role_manager" in source
    assert "organs.D_Economy.organs.energy_ledger" in source
