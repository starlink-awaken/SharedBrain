"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""

from pathlib import Path

from organs.D_Execution.organs.agent_orchestrator import ArterialOrchestrator
from organs.D_Execution.organs.agent_orchestrator_impl import AgentOrchestrator
from organs.D_Execution.organs.arbitrator import ConflictArbitrator
from organs.D_Execution.organs.base_synapse import SynapseDriver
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
        repo_root / "organs/D-Execution/organs/base_synapse.py",
        repo_root / "organs/D-Execution/organs/intent_digestor.py",
        repo_root / "organs/D-Execution/organs/mapping_engine.py",
        repo_root / "organs/D-Execution/organs/arbitrator.py",
        repo_root / "organs/D-Execution/organs/execution_coordinator.py",
        repo_root / "organs/D-Execution/organs/agent_orchestrator.py",
        repo_root / "organs/D-Execution/organs/agent_orchestrator_impl.py",
        repo_root / "organs/D-Execution/organs/execution_scheduler.py",
        repo_root / "organs/D-Execution/organs/synapse_ollama.py",
    ]
    forbidden = (
        "sys.path.insert",
        "sys.path.append",
        "from base_membrane import",
        "from env_resolver import",
        "from intent_particle import",
        "from cognitive_gateway import",
        "from metabolic_lock import",
        "from energy_distributor import",
        "from energy_ledger import",
        "from meta_evolve import",
    )

    for path in targets:
        content = path.read_text(encoding="utf-8")
        for needle in forbidden:
            assert needle not in content, f"{path.name} still contains legacy import hack: {needle}"


def test_execution_runtime_entrypoints_initialize_with_canonical_imports(tmp_path: Path) -> None:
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

    archetype_dir = tmp_path / "synapses"
    archetype_dir.mkdir()
    dispatcher = ToolDispatcher(archetype_dir=str(archetype_dir))
    assert dispatcher.archetype_dir == archetype_dir
