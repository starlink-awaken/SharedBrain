"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from __future__ import annotations

from pathlib import Path


def test_dexecution_cleaned_test_modules_do_not_reintroduce_legacy_import_hacks() -> None:
    repo_root = Path(__file__).resolve().parents[4]
    targets = [
        repo_root / "tests/unit/organs/D-Execution/test_async_bridges.py",
        repo_root / "tests/unit/organs/D-Execution/test_consensus_monitor.py",
        repo_root / "tests/unit/organs/D-Execution/test_dispatch_bridge.py",
        repo_root / "tests/unit/organs/D-Execution/test_execution_scheduler.py",
        repo_root / "tests/unit/organs/D-Execution/test_hatcher.py",
        repo_root / "tests/unit/organs/D-Execution/test_hatcher_agent_cli.py",
        repo_root / "tests/unit/organs/D-Execution/test_internal_thread_handler.py",
        repo_root / "tests/unit/organs/D-Execution/test_parallel_orchestration.py",
        repo_root / "tests/unit/organs/D-Execution/test_possession_swarm_e2e.py",
        repo_root / "tests/unit/organs/D-Execution/test_result_aggregator.py",
        repo_root / "tests/unit/organs/D-Execution/test_soul_injection.py",
        repo_root / "tests/unit/organs/D-Execution/test_spore_registry.py",
        repo_root / "tests/unit/organs/D-Execution/test_swarm_result_collector.py",
        repo_root / "tests/integration/test_ondemand.py",
        repo_root / "tests/integration/test_avatar.py",
        repo_root / "tests/integration/test_symphony_protocol_e2e.py",
    ]
    forbidden = (
        "sys.path.insert",
        "sys.path.append",
        "from agent_orchestrator import",
        "from execution_scheduler import",
        "from result_aggregator import",
        "from hatcher import",
        "from spore_registry import",
        "from swarm_result_collector import",
        "from consensus_monitor import",
        "from engine.cli_avatar_worker import",
        "from cli_avatar_worker import",
        "from base_membrane import",
    )

    for path in targets:
        content = path.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in content, f"{path.name} regressed to legacy import hack: {needle}"


def test_output_reshaper_shim_avoids_file_loader_hacks() -> None:
    repo_root = Path(__file__).resolve().parents[4]
    source = (repo_root / "organs/D-Execution/organs/output_reshaper.py").read_text(
        encoding="utf-8"
    )

    assert "spec_from_file_location" not in source
    assert "_output_reshaper_core" not in source
    assert "from nucleus.Z_Microkernel.utilities.output_reshaper import (" in source
