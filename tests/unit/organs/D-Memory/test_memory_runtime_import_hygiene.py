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
# Test Memory Runtime Import Hygiene ≡ Test
# 内涵 ≝ {Test, Memory, Runtime, Import, Hygiene}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestMemoryRuntimeImportHygiene)}
# 功能 ⊢ {Test_Memory, Memory_Runtime, Runtime_Init}
# =============================================================================



import ast
import sqlite3
from pathlib import Path

import numpy as np

from nucleus.Z_Microkernel.utilities.sqlite_utils import managed_connection
from organs.D_Memory.organs.checkpoint_manager import SQLiteCheckpointStorage
from organs.D_Memory.organs.cross_domain_analyzer import CrossDomainAnalyzer
from organs.D_Memory.organs.information_pipeline import InformationPipeline
from organs.D_Memory.organs.knowledge_graph_engine import KnowledgeGraphEngine
from organs.D_Memory.organs.main_controller import MemoryController
from organs.D_Memory.organs.smart_cache import SmartCacheManager
from organs.D_Memory.organs.sync_engine import SyncEngine
from organs.D_Memory.organs.version_control import VersionControl


def test_memory_runtime_modules_use_canonical_imports_without_path_hacks(tmp_path: Path) -> None:
    memory_db = tmp_path / "memory.db"
    microkernel_db = tmp_path / "microkernel.db"

    controller = MemoryController()
    pipeline = InformationPipeline(db_path=str(memory_db))
    cache = SmartCacheManager(db_path=str(memory_db))
    analyzer = CrossDomainAnalyzer(db_path=str(microkernel_db))

    assert controller.validate_internal_state() is True
    assert pipeline.db_path == str(memory_db)
    assert cache.db_path == str(memory_db)
    assert analyzer.db_path == str(microkernel_db)
    assert memory_db.exists()
    assert microkernel_db.exists()


def test_memory_runtime_engines_initialize_against_tmp_metadata_tree(tmp_path: Path) -> None:
    metadata_root = tmp_path / "organs" / "D-Memory" / "organs"
    data_root = metadata_root.parent / "data"
    data_root.mkdir(parents=True)

    sync_engine = SyncEngine(metadata_path=str(metadata_root / "sync_engine.py"))
    version_control = VersionControl(metadata_path=str(metadata_root / "version_control.py"))
    knowledge_graph = KnowledgeGraphEngine(
        metadata_path=str(metadata_root / "knowledge_graph_engine.py")
    )
    checkpoint_storage = SQLiteCheckpointStorage(str(tmp_path / "checkpoints.db"))

    knowledge_graph.add_entity(
        entity_id="entity-1",
        entity_type="fact",
        name="Entity",
        properties={"source": "test"},
        embedding=np.array([1.0, 2.0]),
    )

    expected_dbs = {
        data_root / "sync_engine.db",
        data_root / "version_control.db",
        data_root / "knowledge_graph_engine.db",
        tmp_path / "checkpoints.db",
    }

    assert sync_engine.node.role == "follower"
    assert version_control.db_path == str(data_root / "version_control.db")
    assert knowledge_graph.total_entities == 1
    assert checkpoint_storage.db_path == str(tmp_path / "checkpoints.db")
    for db_path in expected_dbs:
        assert db_path.exists()

    with managed_connection(sqlite3.connect(data_root / "knowledge_graph_engine.db")) as conn:
        row = conn.execute("SELECT COUNT(*) FROM kg_entities").fetchone()
    assert row == (1,)


def test_d_memory_runtime_organs_only_storage_dal_imports_sqlite3() -> None:
    organs_dir = Path(__file__).resolve().parents[4] / "organs" / "D-Memory" / "organs"
    allowed = {organs_dir / "storage_dal.py"}
    offenders: list[str] = []

    for path in sorted(organs_dir.rglob("*.py")):
        if path.name == "__init__.py" or path in allowed:
            continue

        module = ast.parse(path.read_text(encoding="utf-8"))
        imports_sqlite3 = any(
            (isinstance(node, ast.Import) and any(alias.name == "sqlite3" for alias in node.names))
            or (isinstance(node, ast.ImportFrom) and node.module == "sqlite3")
            for node in ast.walk(module)
            if isinstance(node, ast.Import | ast.ImportFrom)
        )
        if imports_sqlite3:
            offenders.append(path.relative_to(organs_dir.parent).as_posix())

    assert offenders == [], (
        "D-Memory runtime organs must use storage_dal instead of direct sqlite3 imports: "
        f"{offenders}"
    )


def test_targeted_memory_soft_imports_use_explicit_fallbacks() -> None:
    organs_dir = Path(__file__).resolve().parents[4] / "organs" / "D-Memory" / "organs"
    triple_store_source = (organs_dir / "triple_store.py").read_text(encoding="utf-8")
    planner_source = (organs_dir / "nks_task_planner.py").read_text(encoding="utf-8")

    assert "ReputationLedger unavailable" in triple_store_source
    assert "Router unavailable" in triple_store_source
    assert "except (ImportError, AttributeError):\n            pass" not in triple_store_source
    assert (
        "except (ImportError, RuntimeError, AttributeError):\n                pass"
        not in triple_store_source
    )

    assert "[NKSTaskPlanner] EventBus unavailable" in planner_source
    assert "except Exception:  # noqa: BLE001\n        pass" not in planner_source
