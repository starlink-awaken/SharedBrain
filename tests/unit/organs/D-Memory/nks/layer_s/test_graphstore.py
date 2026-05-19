from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Graphstore ≡ Test
# 内涵 ≝ {Test, Graphstore}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestGraphstore)}
# 功能 ⊢ {Test_Graphstore, Init_Test, Validate_Graphstore}
# =============================================================================

"""
Tests for GraphStore (Layer S: Knowledge Graph Storage)

Tests entity CRUD, relation CRUD, candidate management, and queries.
"""
import shutil
import tempfile
from pathlib import Path

from organs.D_Memory.organs.nks.graph_store import (
    CandidateEntity,
    CandidateRelation,
    Entity,
    GraphStore,
    Relation,
)
from organs.D_Memory.organs.storage_dal import SQLiteRelationalProvider


class TestGraphStore:
    """Test suite for GraphStore."""

    @classmethod
    def setup_class(cls):
        """Setup test environment."""
        cls.temp_dir = tempfile.mkdtemp(prefix="nks_graphstore_test_")
        cls.db_path = Path(cls.temp_dir) / "test_graph.db"

    @classmethod
    def teardown_class(cls):
        """Cleanup test environment."""
        if hasattr(cls, "temp_dir") and Path(cls.temp_dir).exists():
            shutil.rmtree(cls.temp_dir)

    def test_01_initialization(self):
        """Test 2.1: GraphStore initialization."""
        print("\n[2.1] Testing initialization...")
        graph_store = GraphStore(db_path=str(self.db_path))

        assert self.db_path.exists(), "Database should exist"
        stats = graph_store.get_graph_stats()
        assert stats["canonical_entities"] == 0, "Should start with 0 entities"
        assert stats["canonical_relations"] == 0, "Should start with 0 relations"
        assert graph_store.ping(), "Health check should pass"
        print("  ✓ Initialization successful")

    def test_graphstore_connections_keep_storage_dal_provider_defaults(self):
        """GraphStore should inherit WAL + foreign-key defaults from storage_dal."""
        graph_store = GraphStore(db_path=str(self.db_path))

        provider, conn = graph_store._open_connection()
        try:
            assert conn.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
            assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        finally:
            provider.disconnect()

    def test_graphstore_uses_explicit_provider_factory(self):
        """GraphStore should keep its DAL ownership behind an explicit provider seam."""
        graph_store = GraphStore(db_path=str(self.db_path))

        assert graph_store._provider_factory is SQLiteRelationalProvider

    def test_graphstore_open_connection_does_not_add_local_sqlite_policy(self, monkeypatch):
        """GraphStore should rely on storage_dal connect policy instead of issuing its own PRAGMAs."""

        class _FakeConnection:
            def __init__(self) -> None:
                self.execute_calls: list[str] = []

            def execute(self, sql: str, *_args, **_kwargs):
                self.execute_calls.append(sql)
                return self

        class _FakeProvider:
            instances: list[_FakeProvider] = []

            def __init__(self, db_path: str) -> None:
                self.db_path = db_path
                self._conn = None
                self.connect_calls = 0
                _FakeProvider.instances.append(self)

            def connect(self) -> None:
                self.connect_calls += 1
                self._conn = fake_conn

            def disconnect(self) -> None:
                return None

        fake_conn = _FakeConnection()
        monkeypatch.setattr(
            "organs.D_Memory.organs.nks.graph_store.SQLiteRelationalProvider",
            _FakeProvider,
        )

        graph_store = object.__new__(GraphStore)
        graph_store.db_path = self.db_path

        provider, conn = GraphStore._open_connection(graph_store)

        assert provider is _FakeProvider.instances[0]
        assert conn is fake_conn
        assert provider.connect_calls == 1
        assert fake_conn.execute_calls == []

    def test_02_entity_crud(self):
        """Test 2.2: Entity CRUD operations."""
        print("\n[2.2] Testing entity CRUD...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Create
        entity = Entity(
            entity_id="test_entity_1",
            name="Test Entity",
            properties={"type": "test", "value": 42},
            source_files=["test.md"],
            is_canonical=True,
        )
        result = graph_store.add_entity(entity)
        assert result is True, "Add entity should succeed"

        # Read
        retrieved = graph_store.get_entity("test_entity_1")
        assert retrieved is not None, "Entity should be retrievable"
        assert retrieved.name == "Test Entity", "Name should match"
        assert retrieved.properties == entity.properties, "Properties should match"
        print("  ✓ Entity create/read works")

        # Update
        entity.properties["updated"] = True
        graph_store.add_entity(entity)
        updated = graph_store.get_entity("test_entity_1")
        assert updated.properties["updated"] is True, "Update should succeed"
        print("  ✓ Entity update works")

    def test_03_entity_search_by_name(self):
        """Test 2.3: Entity search by name."""
        print("\n[2.3] Testing entity search...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Create entities
        graph_store.add_entity(
            Entity(
                entity_id="e1",
                name="Python",
                properties={"type": "language"},
                source_files=["code.py"],
            )
        )
        graph_store.add_entity(
            Entity(
                entity_id="e2",
                name="Python Programming",
                properties={"type": "topic"},
                source_files=["doc.md"],
            )
        )

        # Search
        results = graph_store.search_entities(name_pattern="%python%")
        assert len(results) >= 2, f"Should find at least 2 entities, got {len(results)}"
        print(f"  ✓ Found {len(results)} entities matching pattern")

    def test_04_entity_search_by_properties(self):
        """Test 2.4: Entity search by properties."""
        print("\n[2.4] Testing property search...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Create entities with different types
        graph_store.add_entity(
            Entity(
                entity_id="type_a",
                name="Entity A",
                properties={"type": "class", "language": "python"},
                source_files=["a.py"],
            )
        )
        graph_store.add_entity(
            Entity(
                entity_id="type_b",
                name="Entity B",
                properties={"type": "function", "language": "python"},
                source_files=["b.py"],
            )
        )

        # Search by property
        results = graph_store.search_entities(property_filter={"type": "class"})
        assert len(results) >= 1, "Should find class entities"
        print(f"  ✓ Found {len(results)} entities with type=class")

    def test_05_relation_crud(self):
        """Test 2.5: Relation CRUD operations."""
        print("\n[2.5] Testing relation CRUD...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Create entities first
        graph_store.add_entity(
            Entity(entity_id="r_source", name="Source", properties={}, source_files=[])
        )
        graph_store.add_entity(
            Entity(entity_id="r_target", name="Target", properties={}, source_files=[])
        )

        # Create relation
        relation = Relation(
            relation_id="rel_1",
            source_id="r_source",
            target_id="r_target",
            relation_type="depends_on",
            properties={"strength": 0.8},
            source_files=["test.md"],
        )
        result = graph_store.add_relation(relation)
        assert result is True, "Add relation should succeed"

        # Read
        retrieved = graph_store.get_relation("rel_1")
        assert retrieved is not None, "Relation should be retrievable"
        assert retrieved.relation_type == "depends_on", "Type should match"
        print("  ✓ Relation create/read works")

    def test_06_relation_query_by_entity(self):
        """Test 2.6: Query relations by entity."""
        print("\n[2.6] Testing relation query...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Create entity chain
        graph_store.add_entity(Entity(entity_id="a", name="A", properties={}, source_files=[]))
        graph_store.add_entity(Entity(entity_id="b", name="B", properties={}, source_files=[]))
        graph_store.add_entity(Entity(entity_id="c", name="C", properties={}, source_files=[]))

        # Create relations: A -> B -> C
        graph_store.add_relation(
            Relation(
                relation_id="ab",
                source_id="a",
                target_id="b",
                relation_type="links_to",
                properties={},
                source_files=[],
            )
        )
        graph_store.add_relation(
            Relation(
                relation_id="bc",
                source_id="b",
                target_id="c",
                relation_type="links_to",
                properties={},
                source_files=[],
            )
        )

        # Query B's relations (both directions)
        relations = graph_store.get_relations_for_entity("b", direction="both")
        assert len(relations) == 2, "B should have 2 relations (in + out)"

        # Query B's outgoing only
        outgoing = graph_store.get_relations_for_entity("b", direction="outgoing")
        assert len(outgoing) == 1, "B should have 1 outgoing relation"
        print("  ✓ Relation query by entity works")

    def test_07_candidate_entity_management(self):
        """Test 2.7: Candidate entity management."""
        print("\n[2.7] Testing candidate entities...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Add candidate
        candidate = CandidateEntity(
            entity_id="cand_1",
            name="Candidate Entity",
            properties={"type": "candidate"},
            source_file="test.md",
        )
        result = graph_store.add_candidate_entity(candidate)
        assert result is True, "Add candidate should succeed"

        # Retrieve
        candidates = graph_store.get_candidate_entities()
        assert len(candidates) >= 1, "Should retrieve candidates"
        assert candidates[0].name == "Candidate Entity", "Name should match"
        print("  ✓ Candidate entity management works")

    def test_08_candidate_relation_management(self):
        """Test 2.8: Candidate relation management."""
        print("\n[2.8] Testing candidate relations...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Add candidate relation
        relation = CandidateRelation(
            source_id="cand_1",
            target_id="cand_2",
            relation_type="cand_relates",
            properties={},
            source_file="test.md",
        )
        result = graph_store.add_candidate_relation(relation)
        assert result is True, "Add candidate relation should succeed"

        # Retrieve
        candidates = graph_store.get_candidate_relations()
        assert len(candidates) >= 1, "Should retrieve candidate relations"
        print("  ✓ Candidate relation management works")

    def test_09_candidate_filtering(self):
        """Test 2.9: Filter candidates by source file."""
        print("\n[2.9] Testing candidate filtering...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Add candidates from different sources
        graph_store.add_candidate_entity(
            CandidateEntity(entity_id="c1", name="C1", properties={}, source_file="file1.md")
        )
        graph_store.add_candidate_entity(
            CandidateEntity(entity_id="c2", name="C2", properties={}, source_file="file2.md")
        )

        # Filter
        candidates = graph_store.get_candidate_entities(source_file="file1.md")
        assert len(candidates) == 1, "Should find 1 candidate from file1.md"
        print("  ✓ Candidate filtering by source file works")

    def test_10_clear_candidates(self):
        """Test 2.10: Clear candidates."""
        print("\n[2.10] Testing candidate cleanup...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Add candidates
        graph_store.add_candidate_entity(
            CandidateEntity(entity_id="c1", name="C1", properties={}, source_file="test.md")
        )

        # Clear all
        graph_store.clear_candidates()

        stats = graph_store.get_graph_stats()
        assert stats["candidate_entities"] == 0, "All candidates should be cleared"
        print("  ✓ Candidate cleanup works")

    def test_11_relation_validation(self):
        """Test 2.11: Relation validation (entities must exist)."""
        print("\n[2.11] Testing relation validation...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Try to create relation with non-existent entities
        try:
            graph_store.add_relation(
                Relation(
                    relation_id="invalid_rel",
                    source_id="nonexistent",
                    target_id="also_nonexistent",
                    relation_type="test",
                    properties={},
                    source_files=[],
                )
            )
            raise AssertionError("Should raise ValueError for invalid relation")
        except ValueError as e:
            assert "not found" in str(e).lower(), "Error should mention missing entity"
            print("  ✓ Relation validation works")

    def test_12_graph_statistics(self):
        """Test 2.12: Graph statistics."""
        print("\n[2.12] Testing graph statistics...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Create test data
        for i in range(5):
            graph_store.add_entity(
                Entity(entity_id=f"stat_e{i}", name=f"Entity {i}", properties={}, source_files=[])
            )

        for i in range(3):
            graph_store.add_relation(
                Relation(
                    relation_id=f"stat_r{i}",
                    source_id="stat_e0",
                    target_id=f"stat_e{i + 1}",
                    relation_type="test",
                    properties={},
                    source_files=[],
                )
            )

        stats = graph_store.get_graph_stats()
        assert stats["canonical_entities"] >= 5, "Should have at least 5 entities"
        assert stats["canonical_relations"] >= 3, "Should have at least 3 relations"
        print(
            f"  ✓ Statistics: {stats['canonical_entities']} entities, {stats['canonical_relations']} relations"
        )

    def test_13_entity_source_tracking(self):
        """Test 2.13: Source file tracking for entities."""
        print("\n[2.13] Testing source file tracking...")
        graph_store = GraphStore(db_path=str(self.db_path))

        # Create entity with multiple sources
        entity = Entity(
            entity_id="multi_source",
            name="Multi Source",
            properties={},
            source_files=["file1.md", "file2.md", "file3.py"],
        )
        graph_store.add_entity(entity)

        retrieved = graph_store.get_entity("multi_source")
        assert len(retrieved.source_files) == 3, "Should track 3 source files"
        assert "file1.md" in retrieved.source_files, "Source files should be preserved"
        print("  ✓ Source file tracking works")

    def test_14_duplicate_entities(self):
        """Test 2.14: Duplicate entities (edge case)."""
        print("\n[2.14] Testing duplicate entities...")
        db_path = Path(self.temp_dir) / "duplicates.db"
        graph_store = GraphStore(db_path=str(db_path))

        # Add entity with same ID (should update)
        graph_store.add_entity(
            Entity(
                entity_id="dup",
                name="Entity 1",
                properties={"v": 1},
                source_files=[],
                is_canonical=True,
            )
        )

        graph_store.add_entity(
            Entity(
                entity_id="dup",
                name="Entity 2",  # Different name
                properties={"v": 2},
                source_files=[],
                is_canonical=True,
            )
        )

        # Should have updated
        entity = graph_store.get_entity("dup")
        assert entity.name == "Entity 2", "Should update entity"
        assert entity.properties["v"] == 2, "Should update properties"

        print("  ✓ Duplicate entities handled")

    def test_15_self_relation(self):
        """Test 2.15: Self-relation (edge case)."""
        print("\n[2.15] Testing self-relation...")
        db_path = Path(self.temp_dir) / "self_rel.db"
        graph_store = GraphStore(db_path=str(db_path))

        # Add entity
        graph_store.add_entity(
            Entity(
                entity_id="self",
                name="Self Entity",
                properties={},
                source_files=[],
                is_canonical=True,
            )
        )

        # Add self-relation
        graph_store.add_relation(
            Relation(
                relation_id="self_ref",
                source_id="self",
                target_id="self",
                relation_type="refers_to",
                properties={},
                source_files=[],
                confidence=1.0,
                is_canonical=True,
            )
        )

        # Verify
        rels = graph_store.get_relations_for_entity("self")
        assert len(rels) == 1, "Should have self-relation"
        assert rels[0].target_id == "self", "Should point to self"

        print("  ✓ Self-relation works")

    def test_16_circular_dependencies(self):
        """Test 2.16: Circular dependencies (edge case)."""
        print("\n[2.16] Testing circular dependencies...")
        db_path = Path(self.temp_dir) / "circular.db"
        graph_store = GraphStore(db_path=str(db_path))

        # Create A -> B -> C -> A
        for _i, name in enumerate(["A", "B", "C"]):
            graph_store.add_entity(
                Entity(
                    entity_id=name,
                    name=f"Entity {name}",
                    properties={},
                    source_files=[],
                    is_canonical=True,
                )
            )

        graph_store.add_relation(
            Relation(
                relation_id="r1",
                source_id="A",
                target_id="B",
                relation_type="points_to",
                properties={},
                source_files=[],
                confidence=1.0,
                is_canonical=True,
            )
        )

        graph_store.add_relation(
            Relation(
                relation_id="r2",
                source_id="B",
                target_id="C",
                relation_type="points_to",
                properties={},
                source_files=[],
                confidence=1.0,
                is_canonical=True,
            )
        )

        graph_store.add_relation(
            Relation(
                relation_id="r3",
                source_id="C",
                target_id="A",
                relation_type="points_to",
                properties={},
                source_files=[],
                confidence=1.0,
                is_canonical=True,
            )
        )

        # Verify all relations exist
        assert len(graph_store.get_relations_for_entity("A")) == 2, "A should have 2 relations"
        assert len(graph_store.get_relations_for_entity("B")) == 2, "B should have 2 relations"
        assert len(graph_store.get_relations_for_entity("C")) == 2, "C should have 2 relations"

        print("  ✓ Circular dependencies work")

    def test_17_large_graph_performance(self):
        """Test 2.17: Large graph performance (edge case)."""
        print("\n[2.17] Testing large graph performance...")
        db_path = Path(self.temp_dir) / "large_graph.db"
        graph_store = GraphStore(db_path=str(db_path))
        import time

        # Create 1000 entities
        start = time.time()
        for i in range(1000):
            graph_store.add_entity(
                Entity(
                    entity_id=f"entity_{i}",
                    name=f"Entity {i}",
                    properties={"index": i},
                    source_files=[],
                    is_canonical=True,
                )
            )

        entity_time = time.time() - start

        # Create 500 relations
        start = time.time()
        for i in range(500):
            graph_store.add_relation(
                Relation(
                    relation_id=f"rel_{i}",
                    source_id=f"entity_{i}",
                    target_id=f"entity_{(i + 1) % 1000}",
                    relation_type="connected",
                    properties={},
                    source_files=[],
                    confidence=0.8,
                    is_canonical=True,
                )
            )

        rel_time = time.time() - start

        # Query performance
        start = time.time()
        entity = graph_store.get_entity("entity_500")
        query_time = time.time() - start

        assert entity is not None, "Should retrieve entity"
        assert entity_time < 5.0, "Should insert 1000 entities in < 5s"
        assert rel_time < 5.0, "Should insert 500 relations in < 5s"
        assert query_time < 1.0, "Should query entity in < 1s"

        print(
            f"  ✓ Large graph: 1000 entities in {entity_time:.2f}s, "
            f"500 relations in {rel_time:.2f}s, query in {query_time:.3f}s"
        )

    def test_18_relation_with_no_target(self):
        """Test 2.18: Relation to non-existent target (edge case)."""
        print("\n[2.18] Testing relation to non-existent target...")
        db_path = Path(self.temp_dir) / "orphan_rel.db"
        graph_store = GraphStore(db_path=str(db_path))

        # Add entity
        graph_store.add_entity(
            Entity(
                entity_id="source", name="Source", properties={}, source_files=[], is_canonical=True
            )
        )

        # Try to add relation to non-existent target
        # This should fail and raise an error
        try:
            graph_store.add_relation(
                Relation(
                    relation_id="orphan",
                    source_id="source",
                    target_id="nonexistent",  # Doesn't exist
                    relation_type="points_to",
                    properties={},
                    source_files=[],
                    confidence=0.9,
                    is_canonical=True,
                )
            )
            raise AssertionError("Should raise exception for non-existent target")
        except ValueError as e:
            assert "not found" in str(e).lower(), "Error should mention entity not found"

        print("  ✓ Orphaned relation rejected")


def run_tests():
    """Run all GraphStore tests."""
    print("=" * 60)
    print("GraphStore Test Suite (Layer S)")
    print("=" * 60)

    test_instance = TestGraphStore()

    # Setup
    test_instance.setup_class()

    tests = [
        test_instance.test_01_initialization,
        test_instance.test_02_entity_crud,
        test_instance.test_03_entity_search_by_name,
        test_instance.test_04_entity_search_by_properties,
        test_instance.test_05_relation_crud,
        test_instance.test_06_relation_query_by_entity,
        test_instance.test_07_candidate_entity_management,
        test_instance.test_08_candidate_relation_management,
        test_instance.test_09_candidate_filtering,
        test_instance.test_10_clear_candidates,
        test_instance.test_11_relation_validation,
        test_instance.test_12_graph_statistics,
        test_instance.test_13_entity_source_tracking,
        test_instance.test_14_duplicate_entities,
        test_instance.test_15_self_relation,
        test_instance.test_16_circular_dependencies,
        test_instance.test_17_large_graph_performance,
        test_instance.test_18_relation_with_no_target,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"  ✗ Failed: {e}")
            import traceback

            traceback.print_exc()

    # Teardown
    test_instance.teardown_class()

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
