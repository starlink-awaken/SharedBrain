from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Runtime Import Hygiene ≡ Test
# 内涵 ≝ {Test, Runtime, Import, Hygiene}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestRuntimeImportHygiene)}
# 功能 ⊢ {Test_Runtime, Runtime_Import, Import_Init}
# =============================================================================



import pytest

pytest.skip("Multiple D-Execution modules not yet implemented (D-Extension Phase 3)", allow_module_level=True)

import inspect
import subprocess
import sys
from pathlib import Path

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.agent_orchestrator_impl import AgentOrchestrator
from organs.D_Execution.organs.arbitrator import ConflictArbitrator
from organs.D_Execution.organs.base_synapse import SynapseDriver
from organs.D_Execution.organs.engine import hitl_worker as hitl_worker_module
from organs.D_Execution.organs.engine import internal_llm_worker as internal_llm_worker_module
from organs.D_Execution.organs.engine import sensor_worker as sensor_worker_module
from organs.D_Execution.organs.engine.claude_worker import ClaudeWorker
from organs.D_Execution.organs.engine.copilot_worker import CopilotWorker
from organs.D_Execution.organs.engine.gemini_worker import GeminiWorker
from organs.D_Execution.organs.engine.github_sensor_worker import GitHubSensorWorker
from organs.D_Execution.organs.engine.hitl_worker import HitlWorker
from organs.D_Execution.organs.engine.internal_llm_worker import InternalLlmWorker
from organs.D_Execution.organs.engine.kiro_adapter import KiroCLI
from organs.D_Execution.organs.engine.notifier_worker import NotifierWorker
from organs.D_Execution.organs.engine.opencode_worker import OpenCodeWorker
from organs.D_Execution.organs.engine.role_execution_engine import (
    RoleExecutionEngine as LegacyRoleExecutionEngine,
)
from organs.D_Execution.organs.engine.sensor_worker import SensorWorker
from organs.D_Execution.organs.engine.web_scraper_worker import WebScraperWorker
from organs.D_Execution.organs.execution_coordinator import ExecutionCoordinator
from organs.D_Execution.organs.execution_scheduler import ExecutionScheduler
from organs.D_Execution.organs.github_api_client import GitHubAPIClient
from organs.D_Execution.organs.intent_digestor import IntentDigestor
from organs.D_Execution.organs.knowledge_extractor import KnowledgeExtractor
from organs.D_Execution.organs.main_controller import ExecutionController
from organs.D_Execution.organs.mapping_engine import MappingEngine
from organs.D_Execution.organs.metabolic_monitor import MetabolicMonitor
from organs.D_Execution.organs.npm_api_client import NPMAPIClient
from organs.D_Execution.organs.perception_manager import PerceptionManager
from organs.D_Execution.organs.pypi_api_client import PyPIAPIClient
from organs.D_Execution.organs.role_matcher import CapabilityMatcher
from organs.D_Execution.organs.synapse_ollama import OllamaSynapse
from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher
from organs.D_Execution.organs.transfer_orchestrator import TransferOrchestrator


def test_execution_conftest_prefers_real_base_membrane_module(
    monkeypatch,
) -> None:
    monkeypatch.delitem(sys.modules, "nucleus.Z_Microkernel.organs.base_membrane", raising=False)
    monkeypatch.delitem(sys.modules, "nucleus.Z_Microkernel.gateways.base_membrane", raising=False)
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

    assert BaseMembrane.__name__ == "BaseMembrane"
    assert BaseMembrane.__module__ == "nucleus.Z_Microkernel.organs.base_membrane"
    assert inspect.getsourcefile(BaseMembrane).endswith(
        "nucleus/Z_Microkernel/organs/base_membrane.py"
    )


def test_execution_conftest_uses_shared_bootstrap_for_project_root() -> None:
    repo_root = Path(__file__).resolve().parents[4]
    conftest_source = (repo_root / "tests/unit/organs/D-Execution/conftest.py").read_text(
        encoding="utf-8"
    )

    assert 'with_name("bootstrap.py")' in conftest_source
    assert "spec_from_file_location(" in conftest_source
    assert "ensure_project_root_on_sys_path = importlib.import_module(" in conftest_source
    assert '.bootstrap"' in conftest_source
    assert "sys.path.insert(0, root_str)" not in conftest_source


def test_legacy_role_execution_engine_shims_to_canonical_module() -> None:
    assert (
        LegacyRoleExecutionEngine.__module__
        == "nucleus.Z_Microkernel.orchestrator.role_execution_engine"
    )


def test_harness_controller_imports_cleanly_via_canonical_package_path() -> None:
    repo_root = Path(__file__).resolve().parents[4]
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import importlib; importlib.import_module('organs.D_Execution.organs.harness_controller'); print('ok')",
        ],
        cwd=repo_root,
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "ok"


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
        repo_root / "organs/D-Execution/organs/transfer_orchestrator.py",
        repo_root / "organs/D-Execution/organs/knowledge_extractor.py",
        repo_root / "organs/D-Execution/organs/ils_engine.py",
        repo_root / "organs/D-Execution/organs/base_synapse.py",
        repo_root / "organs/D-Execution/organs/intent_digestor.py",
        repo_root / "organs/D-Execution/organs/mapping_engine.py",
        repo_root / "organs/D-Execution/organs/arbitrator.py",
        repo_root / "organs/D-Execution/organs/execution_coordinator.py",
        repo_root / "organs/D-Execution/organs/agent_orchestrator.py",
        repo_root / "organs/D-Execution/organs/agent_orchestrator_impl.py",
        repo_root / "organs/D-Execution/organs/execution_scheduler.py",
        repo_root / "organs/D-Execution/organs/harness_controller.py",
        repo_root / "organs/D-Execution/organs/synapse_ollama.py",
        repo_root / "organs/D-Execution/organs/engine/claude_worker.py",
        repo_root / "organs/D-Execution/organs/engine/copilot_worker.py",
        repo_root / "organs/D-Execution/organs/engine/gemini_worker.py",
        repo_root / "organs/D-Execution/organs/engine/github_sensor_worker.py",
        repo_root / "organs/D-Execution/organs/engine/hitl_worker.py",
        repo_root / "organs/D-Execution/organs/engine/internal_llm_worker.py",
        repo_root / "organs/D-Execution/organs/engine/kiro_adapter.py",
        repo_root / "organs/D-Execution/organs/engine/life_compiler.py",
        repo_root / "organs/D-Execution/organs/engine/membrane_gateway.py",
        repo_root / "organs/D-Execution/organs/engine/notifier_worker.py",
        repo_root / "organs/D-Execution/organs/engine/opencode_worker.py",
        repo_root / "organs/D-Execution/organs/engine/role_execution_engine.py",
        repo_root / "organs/D-Execution/organs/engine/sensor_worker.py",
        repo_root / "organs/D-Execution/organs/engine/vision_parser.py",
        repo_root / "organs/D-Execution/organs/engine/web_scraper_worker.py",
    ]
    forbidden = (
        "sys.path.insert",
        "sys.path.append",
        "from base_membrane import",
        "from cognitive_bus import",
        "from env_resolver import",
        "from primordial_toolkit import",
        "from intent_particle import",
        "from cognitive_gateway import",
        "from metabolic_lock import",
        "from energy_distributor import",
        "from energy_ledger import",
        "from harness_config import",
        "from harness_logger import",
        "from harness_metrics import",
        "from llm_provider import",
        "from model_validator import",
        "from snapshot_manager import",
        "from synapse_ollama import",
        "from tool_dispatcher import",
        "from meta_evolve import",
        "from role_manager import",
    )

    for path in targets:
        content = path.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in content, f"{path.name} still contains legacy import hack: {needle}"


def test_execution_runtime_entrypoints_initialize_with_canonical_imports(
    tmp_path: Path, monkeypatch
) -> None:
    class DummySynapse(SynapseDriver):
        def validate_internal_state(self) -> bool:
            return True

    class DummyOrchestrator:
        db_path = ""
        _swarm_manager = None

        def get_status(self) -> dict:
            return {"agents": []}

    class DummyDispatcher:
        def list_tools(self) -> list:
            return []

    class DummyRegistry:
        def register(self, _worker):
            return "synapse-001"

        def unregister(self, _synapse_id):
            return True

    db_path = tmp_path / "execution.db"

    controller = ExecutionController()
    perception = PerceptionManager(db_path=str(db_path))
    npm_client = NPMAPIClient()
    pypi_client = PyPIAPIClient()
    github_client = GitHubAPIClient()
    matcher = CapabilityMatcher(role_manager=None)
    monitor = MetabolicMonitor(energy_ledger=object())
    transfer_metadata = tmp_path / "transfer" / "transfer_orchestrator.py"
    transfer_metadata.parent.mkdir()
    transfer_orchestrator = TransferOrchestrator(metadata_path=str(transfer_metadata))
    extractor_metadata = tmp_path / "extractor" / "knowledge_extractor.py"
    extractor_metadata.parent.mkdir()
    extractor = KnowledgeExtractor(metadata_path=str(extractor_metadata))
    digestor_db = tmp_path / "digestor" / "tasks.db"
    digestor_db.parent.mkdir()
    digestor = IntentDigestor(db_path=str(digestor_db))
    scheduler_db = tmp_path / "scheduler" / "tasks.db"
    scheduler_db.parent.mkdir()
    scheduler_root = tmp_path / "scheduler" / "sandboxes"
    scheduler = ExecutionScheduler(db_path=str(scheduler_db), sandbox_root=str(scheduler_root))
    mapping_metadata = tmp_path / "mapping" / "mapping_engine.py"
    mapping_metadata.parent.mkdir()
    mapping_engine = MappingEngine(metadata_path=str(mapping_metadata))
    ollama_synapse = OllamaSynapse()
    arbitrator = ConflictArbitrator(role_manager=None)
    coordinator = ExecutionCoordinator(DummyOrchestrator(), DummyDispatcher())
    arterial_orchestrator = ArterialOrchestrator()
    implementation_orchestrator = AgentOrchestrator()
    synapse = DummySynapse(tool_id="dummy")
    dummy_registry = DummyRegistry()
    monkeypatch.setattr(hitl_worker_module, "get_synapse_registry", lambda: dummy_registry)
    monkeypatch.setattr(internal_llm_worker_module, "get_synapse_registry", lambda: dummy_registry)
    monkeypatch.setattr(sensor_worker_module, "get_synapse_registry", lambda: dummy_registry)
    claude_worker = ClaudeWorker()
    copilot_worker = CopilotWorker()
    gemini_worker = GeminiWorker()
    github_sensor = GitHubSensorWorker(
        "github-sensor", "monitor", ["github.events"], "openai/openai"
    )
    hitl_worker = HitlWorker("hitl", "human-review", ["approval"])
    internal_llm = InternalLlmWorker("internal-llm", "reasoning", ["llm.generate"])
    kiro_worker = KiroCLI()
    notifier_worker = NotifierWorker("notifier", "notify", ["notify.send"])
    opencode_worker = OpenCodeWorker()
    sensor_worker = SensorWorker("sensor", "watch", ["fs.watch"], str(tmp_path / "watch"))
    web_scraper = WebScraperWorker("scraper", "scrape", ["web.fetch"])

    assert controller.validate_internal_state() is True
    assert perception.db_path == str(db_path)
    assert db_path.exists()
    assert npm_client.base_url == "https://registry.npmjs.org"
    assert pypi_client.base_url == "https://pypi.org/pypi"
    assert github_client.base_url == "https://api.github.com"
    assert matcher.validate_internal_state() is False
    assert monitor.validate_internal_state() is True
    assert transfer_orchestrator.total_tasks == 0
    assert extractor.total_extractions == 0
    assert digestor.db_path == str(digestor_db)
    assert scheduler.db_path == str(scheduler_db)
    assert mapping_engine.total_mappings == 0
    assert ollama_synapse.api_embeddings.endswith("/api/embeddings")
    assert arbitrator.resolve("bos://nucleus/core", ["agent-1"]) == (None, "DELEGATE_TO_PRIME")
    assert coordinator.validate_internal_state() is True
    assert arterial_orchestrator.validate_internal_state() is True
    assert implementation_orchestrator.validate_internal_state() is True
    assert synapse.tool_id == "dummy"
    assert claude_worker.agent_id == "Claude-Worker-01"
    assert copilot_worker.agent_id == "Copilot"
    assert gemini_worker.agent_id == "Gemini-Worker"
    assert github_sensor.repo == "openai/openai"
    assert hitl_worker.describe().mode == "active"
    assert internal_llm.describe().mode == "active"
    assert kiro_worker.agent_id == "kiro-cli"
    assert notifier_worker.describe().mode == "passive"
    assert opencode_worker.agent_id == "OpenCode"
    assert sensor_worker.watch_dir.endswith("watch")
    assert web_scraper.describe().mode == "active"

    archetype_dir = tmp_path / "synapses"
    archetype_dir.mkdir()
    dispatcher = ToolDispatcher(archetype_dir=str(archetype_dir))
    assert dispatcher.archetype_dir == archetype_dir
