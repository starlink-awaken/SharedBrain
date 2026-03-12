"""
---
Type: Test
Status: ACTIVE
Authority: tests/AGENTS.md
Layer: L4
---
"""
from __future__ import annotations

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
