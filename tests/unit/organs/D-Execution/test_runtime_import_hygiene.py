"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from pathlib import Path

from organs.D_Execution.organs.github_api_client import GitHubAPIClient
from organs.D_Execution.organs.main_controller import ExecutionController
from organs.D_Execution.organs.metabolic_monitor import MetabolicMonitor
from organs.D_Execution.organs.npm_api_client import NPMAPIClient
from organs.D_Execution.organs.perception_manager import PerceptionManager
from organs.D_Execution.organs.pypi_api_client import PyPIAPIClient
from organs.D_Execution.organs.role_matcher import CapabilityMatcher
from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher


def test_execution_runtime_entrypoints_do_not_use_legacy_path_hacks() -> None:
    repo_root = Path(__file__).resolve().parents[4]
    targets = [
        repo_root / "organs/D-Execution/organs/main_controller.py",
        repo_root / "organs/D-Execution/organs/perception_manager.py",
        repo_root / "organs/D-Execution/organs/npm_api_client.py",
        repo_root / "organs/D-Execution/organs/pypi_api_client.py",
        repo_root / "organs/D-Execution/organs/tool_dispatcher.py",
        repo_root / "organs/D-Execution/organs/github_api_client.py",
        repo_root / "organs/D-Execution/organs/role_matcher.py",
        repo_root / "organs/D-Execution/organs/metabolic_monitor.py",
    ]
    forbidden = (
        "sys.path.insert",
        "sys.path.append",
        "from base_membrane import",
        "from env_resolver import",
        "from intent_particle import",
    )

    for path in targets:
        content = path.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in content, f"{path.name} still contains legacy import hack: {needle}"


def test_execution_runtime_entrypoints_initialize_with_canonical_imports(tmp_path: Path) -> None:
    db_path = tmp_path / "execution.db"

    controller = ExecutionController()
    perception = PerceptionManager(db_path=str(db_path))
    npm_client = NPMAPIClient()
    pypi_client = PyPIAPIClient()
    github_client = GitHubAPIClient()
    matcher = CapabilityMatcher(role_manager=None)
    monitor = MetabolicMonitor(energy_ledger=object())

    assert controller.validate_internal_state() is True
    assert perception.db_path == str(db_path)
    assert db_path.exists()
    assert npm_client.base_url == "https://registry.npmjs.org"
    assert pypi_client.base_url == "https://pypi.org/pypi"
    assert github_client.base_url == "https://api.github.com"
    assert matcher.validate_internal_state() is False
    assert monitor.validate_internal_state() is True

    archetype_dir = tmp_path / "synapses"
    archetype_dir.mkdir()
    dispatcher = ToolDispatcher(archetype_dir=str(archetype_dir))
    assert dispatcher.archetype_dir == archetype_dir
