"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: "@Codex"
Layer: tests/unit
Summary: Guard standalone tool scripts against legacy import bootstrapping.
Authority: tests/AGENTS.md
---
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
URI_METRICS_SCRIPT = PROJECT_ROOT / "tests" / "tools" / "scripts" / "test_uri_router_metrics_simple.py"
PHASE3A_SCRIPT = PROJECT_ROOT / "tests" / "tools" / "scripts" / "test_phase3a_architecture.py"
PHASE3B_SCRIPT = PROJECT_ROOT / "tests" / "tools" / "scripts" / "test_phase3b_integration.py"
HEALTH_SMOKE_SCRIPT = PROJECT_ROOT / "tests" / "tools" / "scripts" / "test_health_check_smoke.py"


def test_uri_router_metrics_tool_script_uses_canonical_bootstrap() -> None:
    source = URI_METRICS_SCRIPT.read_text(encoding="utf-8")
    lines = source.splitlines()

    assert "ensure_project_root_on_sys_path" in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert "spec_from_file_location" not in source
    assert "from nucleus.Z_Spore.engine.metrics import MetricsRegistry" in source
    assert "from nucleus.Z_Spore.engine import uri_router as uri_router_module" in source
    assert "from tests.tools.scripts.bootstrap import ensure_project_root_on_sys_path" in source


def test_phase3_tool_scripts_use_shared_bootstrap_and_canonical_imports() -> None:
    expected_imports = {
        PHASE3A_SCRIPT: [
            "ensure_project_root_on_sys_path",
            "from organs.D_Genesis.organs.exploration_engine import ExplorationEngine",
            "from organs.D_Genesis.organs.reinforcement_learning_engine import",
            "from organs.D_Genesis.organs.meta_learning_engine import MetaLearningEngine, MetaTask",
            "from organs.D_Memory.organs.knowledge_graph_engine import KnowledgeGraphEngine",
            "from organs.D_Memory.organs.sync_engine import SyncEngine",
            "from organs.D_Memory.organs.version_control import VersionControl",
            "from organs.D_Execution.organs.transfer_orchestrator import TransferOrchestrator",
            "from organs.D_Execution.organs.knowledge_extractor import KnowledgeExtractor",
            "from organs.D_Execution.organs.mapping_engine import MappingEngine",
        ],
        PHASE3B_SCRIPT: [
            "ensure_project_root_on_sys_path",
            "from organs.D_Genesis.organs.reinforcement_learning_engine import",
            "from organs.D_Genesis.organs.meta_learning_engine import MetaLearningEngine",
            "from organs.D_Memory.organs.sync_engine import SyncEngine",
            "from organs.D_Memory.organs.version_control import VersionControl",
            "from organs.D_Execution.organs.knowledge_extractor import KnowledgeExtractor",
            "from organs.D_Execution.organs.mapping_engine import MappingEngine",
        ],
    }

    for script, snippets in expected_imports.items():
        source = script.read_text(encoding="utf-8")
        lines = source.splitlines()

        assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines), script.as_posix()
        assert "spec_from_file_location" not in source, script.as_posix()
        for snippet in snippets:
            assert snippet in source, f"{script.name} missing {snippet!r}"


def test_health_smoke_tool_script_uses_shared_bootstrap_and_canonical_imports() -> None:
    source = HEALTH_SMOKE_SCRIPT.read_text(encoding="utf-8")
    lines = source.splitlines()

    assert "ensure_project_root_on_sys_path" in source
    assert not any(line.lstrip().startswith("sys.path.insert(") for line in lines)
    assert "spec_from_file_location" not in source
    assert "from organs.D_Immunity.organs.health_check import (" in source
    assert "HealthCheck" in source
    assert "HealthStatus" in source
    assert "get_health_check" in source
    assert "from tests.tools.scripts.bootstrap import ensure_project_root_on_sys_path" in source


def test_tool_scripts_import_cleanly_via_package_paths() -> None:
    package_imports = (
        "tests.tools.scripts.test_phase3a_architecture",
        "tests.tools.scripts.test_phase3b_integration",
        "tests.tools.scripts.test_health_check_smoke",
        "tests.tools.scripts.test_uri_router_metrics_simple",
    )

    for module_name in package_imports:
        result = subprocess.run(
            [sys.executable, "-c", f"import importlib; importlib.import_module('{module_name}')"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )

        assert result.returncode == 0, (
            f"{module_name} failed package import with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )


def test_phase3_tool_scripts_still_run_cleanly_as_standalone_scripts() -> None:
    for script in (PHASE3A_SCRIPT, PHASE3B_SCRIPT):
        result = subprocess.run(
            [sys.executable, str(script)],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=60,
        )

        assert result.returncode == 0, (
            f"{script.name} failed with code {result.returncode}\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )
        assert "❌ FAILED" not in result.stdout, (
            f"{script.name} reported failed checks in stdout\n{result.stdout}"
        )
        assert "Traceback" not in result.stderr, (
            f"{script.name} emitted traceback in stderr\n{result.stderr}"
        )


def test_health_smoke_tool_script_runs_cleanly_as_standalone_script() -> None:
    result = subprocess.run(
        [sys.executable, str(HEALTH_SMOKE_SCRIPT)],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        timeout=60,
    )

    assert result.returncode == 0, (
        f"{HEALTH_SMOKE_SCRIPT.name} failed with code {result.returncode}\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )
    assert "Traceback" not in result.stderr, (
        f"{HEALTH_SMOKE_SCRIPT.name} emitted traceback in stderr\n{result.stderr}"
    )
