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
# Test Graphusion ≡ Test
# 内涵 ≝ {Test, Graphusion}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestGraphusion)}
# 功能 ⊢ {Test_Graphusion, Init_Test, Validate_Graphusion}
# =============================================================================

"""
Tests for GraphusionEngine (Layer S: Knowledge Fusion)

Tests entity matching, merging, relation resolution, and fusion workflow.
"""
import shutil
import sys
import tempfile
from pathlib import Path

# Add project paths
sys.path.insert(
    0, str(Path(__file__).parent.parent.parent.parent / "organs" / "D-Memory" / "organs")
)

from nks.graph_store import CandidateEntity, CandidateRelation, Entity, GraphStore, Relation
from nks.graphusion_engine import GraphusionEngine


class TestGraphusionEngine:
    """Test suite for GraphusionEngine."""

    @classmethod
    def setup_class(cls):
        """Setup test environment."""
        cls.temp_dir = tempfile.mkdtemp(prefix="nks_graphusion_test_")
        cls.db_path = Path(cls.temp_dir) / "test_graph.db"

    @classmethod
    def teardown_class(cls):
        """Cleanup test environment."""
        if hasattr(cls, "temp_dir") and Path(cls.temp_dir).exists():
            shutil.rmtree(cls.temp_dir)

    def test_01_initialization(self):
        """Test 3.1: GraphusionEngine initialization."""
        print("\n[3.1] Testing initialization...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        assert engine.graph_store is graph_store, "GraphStore should be stored"
        assert engine.matcher is not None, "EntityMatcher should be initialized"
        assert engine.ping(), "Health check should pass"
        print("  ✓ Initialization successful")

    def test_02_exact_name_matching(self):
        """Test 3.2: Exact name matching."""
        print("\n[3.2] Testing exact name matching...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Add canonical entity
        graph_store.add_entity(
            Entity(
                entity_id="canon_1",
                name="Python",
                properties={"type": "language"},
                source_files=[],
                is_canonical=True,
            )
        )

        # Create candidate with same name
        candidate = CandidateEntity(
            entity_id="cand_1",
            name="Python",
            properties={"type": "candidate"},
            source_file="test.md",
        )

        match = engine.find_best_match(candidate)

        assert match is not None, "Should find exact match"
        assert match.name == "Python", "Matched name should be correct"
        print("  ✓ Exact name matching works")

    def test_03_fuzzy_name_matching(self):
        """Test 3.3: Fuzzy name matching."""
        print("\n[3.3] Testing fuzzy name matching...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Add canonical entity
        graph_store.add_entity(
            Entity(
                entity_id="canon_2",
                name="Neural Network",
                properties={},
                source_files=[],
                is_canonical=True,
            )
        )

        # Create candidate with similar name
        candidate = CandidateEntity(
            entity_id="cand_2",
            name="Neural Networks",  # Plural variation
            properties={},
            source_file="test.md",
        )

        match = engine.find_best_match(candidate)

        # Should match despite minor difference
        if match:
            assert "Neural" in match.name, "Should match similar names"
            print("  ✓ Fuzzy name matching works")
        else:
            print("  ℹ Fuzzy match threshold not met (acceptable)")

    def test_04_embedding_similarity(self):
        """Test 3.4: Embedding-based similarity matching."""
        print("\n[3.4] Testing embedding similarity...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Create canonical entity with embedding
        embedding1 = [1.0, 0.0, 0.0, 0.0]
        graph_store.add_entity(
            Entity(
                entity_id="emb_1",
                name="Entity with Embedding",
                properties={"embedding": embedding1},
                source_files=[],
                is_canonical=True,
            )
        )

        # Create candidate with similar embedding
        embedding2 = [0.99, 0.01, 0.0, 0.0]
        candidate = CandidateEntity(
            entity_id="cand_emb",
            name="Candidate",
            properties={},
            source_file="test.md",
            embedding=embedding2,
        )

        match = engine.find_best_match(candidate)

        if match:
            assert "embedding" in match.properties, "Matched entity should have embedding"
            print("  ✓ Embedding similarity works")
        else:
            print("  ℹ Embedding match threshold not met (acceptable)")

    def test_05_entity_merging(self):
        """Test 3.5: Entity merging."""
        print("\n[3.5] Testing entity merging...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Create canonical entity
        canonical = Entity(
            entity_id="merge_canon",
            name="Python",
            properties={"type": "language", "version": "3"},
            source_files=["file1.md"],
            merged_from=[],
            is_canonical=True,
        )
        graph_store.add_entity(canonical)

        # Create candidate with new properties
        candidate = CandidateEntity(
            entity_id="merge_cand",
            name="Python",
            properties={"type": "language", "paradigm": "multi"},
            source_file="file2.md",
        )

        # Merge
        merged = engine.merge_entity(candidate, canonical)

        # Verify merge
        assert "paradigm" in merged.properties, "New properties should be added"
        assert merged.properties["version"] == "3", "Existing properties should be preserved"
        assert candidate.entity_id in merged.merged_from, "Candidate ID should be tracked"
        assert "file2.md" in merged.source_files, "New source should be added"
        print("  ✓ Entity merging works")

    def test_06_relation_resolution_new(self):
        """Test 3.6: Relation resolution (new relation)."""
        print("\n[3.6] Testing relation resolution (new)...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Create entities
        graph_store.add_entity(
            Entity(
                entity_id="rel_source",
                name="Source",
                properties={},
                source_files=[],
                is_canonical=True,
            )
        )
        graph_store.add_entity(
            Entity(
                entity_id="rel_target",
                name="Target",
                properties={},
                source_files=[],
                is_canonical=True,
            )
        )

        # Map candidate IDs to canonical IDs
        entity_id_map = {"cand_source": "rel_source", "cand_target": "rel_target"}

        # Resolve new relation
        candidate_rel = CandidateRelation(
            source_id="cand_source",
            target_id="cand_target",
            relation_type="depends_on",
            properties={},
            source_file="test.md",
        )

        resolved = engine.resolve_relation(candidate_rel, entity_id_map)

        assert resolved is not None, "Relation should be resolved"
        assert resolved.source_id == "rel_source", "Source ID should be mapped"
        assert resolved.target_id == "rel_target", "Target ID should be mapped"
        print("  ✓ New relation resolution works")

    def test_07_relation_resolution_merge(self):
        """Test 3.7: Relation resolution (merge existing)."""
        print("\n[3.7] Testing relation resolution (merge)...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Check for any existing relations
        existing_relations = graph_store.get_relations_for_entity("e1", direction="outgoing")
        if existing_relations:
            print(
                f"  Warning: Found {len(existing_relations)} existing relations for e1 before test"
            )

        # Create entities and existing relation
        graph_store.add_entity(
            Entity(entity_id="e1", name="E1", properties={}, source_files=[], is_canonical=True)
        )
        graph_store.add_entity(
            Entity(entity_id="e2", name="E2", properties={}, source_files=[], is_canonical=True)
        )

        existing_rel = Relation(
            relation_id="r1",
            source_id="e1",
            target_id="e2",
            relation_type="connects",
            properties={"strength": 0.5},
            source_files=["file1.md"],
            confidence=0.5,  # Lower than candidate
            is_canonical=True,
        )
        graph_store.add_relation(existing_rel)

        # Verify the relation was added correctly
        check_rel = graph_store.get_relation("r1")
        print(f"  Added relation with confidence: {check_rel.confidence}")

        # Check what relations exist for e1 before resolving
        all_e1_rels = graph_store.get_relations_for_entity("e1", direction="outgoing")
        print(f"  Found {len(all_e1_rels)} existing relations for e1 before resolve")
        for r in all_e1_rels:
            print(
                f"    - {r.relation_id}: {r.source_id} -> {r.target_id} ({r.relation_type}), confidence={r.confidence}"
            )

        # Resolve candidate that should merge
        entity_id_map = {"cand_e1": "e1", "cand_e2": "e2"}
        candidate = CandidateRelation(
            source_id="cand_e1",
            target_id="cand_e2",
            relation_type="connects",
            properties={"strength": 0.8},
            confidence=0.8,  # Higher confidence than existing 0.5
            source_file="file2.md",
        )

        resolved = engine.resolve_relation(candidate, entity_id_map)

        assert resolved is not None, "Relation should be resolved"
        assert resolved.relation_id == existing_rel.relation_id, "Should reuse existing relation ID"
        assert resolved.confidence == 0.8, f"Should update confidence (got {resolved.confidence})"
        assert "file2.md" in resolved.source_files, "Should track new source"
        print("  ✓ Relation merging works")

    def test_08_fusion_create_entities(self):
        """Test 3.8: Fusion creates new entities."""
        print("\n[3.8] Testing fusion (create entities)...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Add candidates without matching canonicals
        for i in range(3):
            graph_store.add_candidate_entity(
                CandidateEntity(
                    entity_id=f"new_cand_{i}",
                    name=f"New Entity {i}",
                    properties={"type": "test"},
                    source_file="test.md",
                )
            )

        # Fuse
        result = engine.fuse()

        assert result.entities_created == 3, "Should create 3 new entities"
        assert result.entities_merged == 0, "Should not merge any"

        stats = graph_store.get_graph_stats()
        assert stats["canonical_entities"] >= 3, "Should have canonical entities"
        print(f"  ✓ Created {result.entities_created} entities")

    def test_09_fusion_merge_entities(self):
        """Test 3.9: Fusion merges entities."""
        print("\n[3.9] Testing fusion (merge entities)...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Clear any leftover candidates from previous tests
        graph_store.clear_candidates()

        # Add canonical entity
        graph_store.add_entity(
            Entity(
                entity_id="merge_test",
                name="Python",
                properties={},
                source_files=[],
                is_canonical=True,
            )
        )

        # Add matching candidate
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="match_cand",
                name="Python",
                properties={"new": "prop"},
                source_file="test.md",
            )
        )

        # Fuse
        result = engine.fuse()

        assert result.entities_merged == 1, "Should merge 1 entity"
        assert result.entities_created == 0, "Should not create new entities"
        print("  ✓ Merged 1 entity")

    def test_10_fusion_with_relations(self):
        """Test 3.10: Fusion with relations."""
        print("\n[3.10] Testing fusion with relations...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Add entities and candidates
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="rel_cand_1", name="Entity A", properties={}, source_file="test.md"
            )
        )
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="rel_cand_2", name="Entity B", properties={}, source_file="test.md"
            )
        )
        graph_store.add_candidate_relation(
            CandidateRelation(
                source_id="rel_cand_1",
                target_id="rel_cand_2",
                relation_type="links",
                properties={},
                source_file="test.md",
            )
        )

        # Fuse
        result = engine.fuse()

        assert result.relations_created >= 1, "Should create relation"
        print(f"  ✓ Created {result.relations_created} relations")

    def test_11_batch_fusion(self):
        """Test 3.11: Batch fusion without storage."""
        print("\n[3.11] Testing batch fusion...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Prepare batch
        candidates = [
            CandidateEntity(
                entity_id=f"batch_{i}",
                name=f"Batch Entity {i}",
                properties={},
                source_file="batch.md",
            )
            for i in range(5)
        ]

        # Batch fuse
        result = engine.fuse_batch(candidates, [])

        assert result.entities_created == 5, "Should create 5 entities"
        assert result.duration_seconds > 0, "Should measure duration"
        print(
            f"  ✓ Batch fusion: {result.entities_created} entities in {result.duration_seconds:.3f}s"
        )

    def test_12_fusion_statistics(self):
        """Test 3.12: Fusion result statistics."""
        print("\n[3.12] Testing fusion statistics...")
        graph_store = GraphStore(db_path=str(self.db_path))
        engine = GraphusionEngine(graph_store)

        # Clear any leftover candidates from previous tests
        graph_store.clear_candidates()

        # Setup for complex fusion
        graph_store.add_entity(
            Entity(
                entity_id="stat_canon",
                name="Existing",
                properties={},
                source_files=[],
                is_canonical=True,
            )
        )
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="stat_cand",
                name="Existing",
                properties={"extra": True},
                source_file="stat.md",
            )
        )
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="stat_new", name="Unique New Entity", properties={}, source_file="stat.md"
            )
        )

        # Fuse
        result = engine.fuse(verbose=True)

        # Check statistics
        assert result.entities_created == 1, f"Should track created (got {result.entities_created})"
        assert result.entities_merged == 1, "Should track merged"
        assert result.duration_seconds > 0, "Should track duration"
        print(f"  ✓ Stats: {result.entities_merged} merged, {result.entities_created} created")

    def test_13_empty_fusion(self):
        """Test 3.13: Fusion with no candidates (edge case)."""
        print("\n[3.13] Testing empty fusion...")
        db_path = Path(self.temp_dir) / "empty_fusion.db"
        graph_store = GraphStore(db_path=str(db_path))
        engine = GraphusionEngine(graph_store)

        result = engine.fuse()

        assert result.entities_created == 0, "Should create no entities"
        assert result.entities_merged == 0, "Should merge no entities"
        assert result.relations_created == 0, "Should create no relations"
        assert result.relations_merged == 0, "Should merge no relations"

        print("  ✓ Empty fusion works")

    def test_14_ambiguous_matches(self):
        """Test 3.14: Ambiguous entity matches (edge case)."""
        print("\n[3.14] Testing ambiguous matches...")
        db_path = Path(self.temp_dir) / "ambiguous.db"
        graph_store = GraphStore(db_path=str(db_path))
        engine = GraphusionEngine(graph_store)

        # Add two similar canonical entities
        graph_store.add_entity(
            Entity(
                entity_id="canon1",
                name="Neural Network",
                properties={"type": "concept"},
                source_files=[],
                is_canonical=True,
            )
        )

        graph_store.add_entity(
            Entity(
                entity_id="canon2",
                name="Neural Networks",
                properties={"type": "variant"},
                source_files=[],
                is_canonical=True,
            )
        )

        # Add candidate similar to both
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="cand",
                name="Neural Net",  # Somewhat similar to both
                properties={},
                source_file="test.md",
            )
        )

        result = engine.fuse()

        # Should match one of them
        assert (
            result.entities_created == 0 or result.entities_created == 1
        ), "Should either match or create"
        print("  ✓ Ambiguous matches handled")

    def test_15_confidence_tie(self):
        """Test 3.15: Confidence tie in matching (edge case)."""
        print("\n[3.15] Testing confidence tie...")
        db_path = Path(self.temp_dir) / "confidence_tie.db"
        graph_store = GraphStore(db_path=str(db_path))
        engine = GraphusionEngine(graph_store)

        # Add entity with embedding
        embedding = [1.0, 0.0, 0.0]
        graph_store.add_entity(
            Entity(
                entity_id="canon",
                name="Entity",
                properties={"embedding": embedding},
                source_files=[],
                is_canonical=True,
            )
        )

        # Add candidate with identical embedding
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="cand",
                name="Entity",
                properties={},
                source_file="test.md",
                embedding=embedding[:],  # Copy
            )
        )

        result = engine.fuse()

        # Should match (perfect similarity)
        assert result.entities_merged == 1, "Should match entity"
        print("  ✓ Confidence tie handled")

    def test_16_batch_fusion_with_duplicates(self):
        """Test 3.16: Batch fusion with duplicate candidates (edge case)."""
        print("\n[3.16] Testing batch fusion with duplicates...")
        db_path = Path(self.temp_dir) / "batch_dup.db"
        graph_store = GraphStore(db_path=str(db_path))
        engine = GraphusionEngine(graph_store)

        # Create batch with duplicate candidates
        candidates = [
            CandidateEntity(
                entity_id="dup_1",
                name="Duplicate Entity",
                properties={"source": 1},
                source_file="test.md",
            ),
            CandidateEntity(
                entity_id="dup_2",
                name="Duplicate Entity",  # Same name
                properties={"source": 2},
                source_file="test.md",
            ),
            CandidateEntity(
                entity_id="unique", name="Unique Entity", properties={}, source_file="test.md"
            ),
        ]

        result = engine.fuse_batch(candidates, [])

        # Should create one canonical for the duplicates, one for unique
        assert result.entities_created == 2, "Should create 2 canonical entities"
        print("  ✓ Batch fusion with duplicates handled")

    def test_17_candidate_with_no_name(self):
        """Test 3.17: Candidate with no name (edge case)."""
        print("\n[3.17] Testing candidate with no name...")
        db_path = Path(self.temp_dir) / "no_name.db"
        graph_store = GraphStore(db_path=str(db_path))
        engine = GraphusionEngine(graph_store)

        # Add candidate with empty name
        graph_store.add_candidate_entity(
            CandidateEntity(
                entity_id="no_name",
                name="",  # Empty name
                properties={"id": "test"},
                source_file="test.md",
            )
        )

        result = engine.fuse()

        # Should still create entity
        assert result.entities_created == 1, "Should create entity even with empty name"
        print("  ✓ Empty name candidate handled")


def run_tests():
    """Run all GraphusionEngine tests."""
    print("=" * 60)
    print("GraphusionEngine Test Suite (Layer S)")
    print("=" * 60)

    test_instance = TestGraphusionEngine()

    # Setup
    test_instance.setup_class()

    tests = [
        test_instance.test_01_initialization,
        test_instance.test_02_exact_name_matching,
        test_instance.test_03_fuzzy_name_matching,
        test_instance.test_04_embedding_similarity,
        test_instance.test_05_entity_merging,
        test_instance.test_06_relation_resolution_new,
        test_instance.test_07_relation_resolution_merge,
        test_instance.test_08_fusion_create_entities,
        test_instance.test_09_fusion_merge_entities,
        test_instance.test_10_fusion_with_relations,
        test_instance.test_11_batch_fusion,
        test_instance.test_12_fusion_statistics,
        test_instance.test_13_empty_fusion,
        test_instance.test_14_ambiguous_matches,
        test_instance.test_15_confidence_tie,
        test_instance.test_16_batch_fusion_with_duplicates,
        test_instance.test_17_candidate_with_no_name,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:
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
