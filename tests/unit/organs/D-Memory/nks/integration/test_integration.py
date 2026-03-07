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
# Test Integration ≡ Test
# 内涵 ≝ {Test, Integration}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestIntegration)}
# 功能 ⊢ {Test_Integration, Init_Test, Validate_Integration}
# =============================================================================

"""
NKS Integration Test

Test script to verify NKS layers work together correctly.
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))
sys.path.insert(0, str(project_root / "organs" / "D-Memory" / "organs"))

from nks import (
    AgentFileSystem,
    AxiomExtractor,
    CodeExtractor,
    DocExtractor,
    GraphStore,
    GraphusionEngine,
    PolicyEngine,
)


def test_nks_integration():
    """Test complete NKS workflow."""
    print("=" * 60)
    print("NKS Integration Test")
    print("=" * 60)

    # Initialize Layer M: Memory Fabric
    print("\n[1/5] Initializing AgentFS (Layer M)...")
    agentfs = AgentFileSystem(root_dir="/tmp/nks_test_store")
    assert agentfs.ping(), "AgentFS health check failed"
    print("  ✓ AgentFS healthy")

    # Initialize Layer S: Structure Graph
    print("\n[2/5] Initializing GraphStore (Layer S)...")
    graph_store = GraphStore(db_path="/tmp/nks_test_store/graph.db")
    assert graph_store.ping(), "GraphStore health check failed"
    print("  ✓ GraphStore healthy")

    # Initialize GraphusionEngine
    print("\n[3/5] Initializing GraphusionEngine (Layer S)...")
    graphusion = GraphusionEngine(graph_store)
    assert graphusion.ping(), "GraphusionEngine health check failed"
    print("  ✓ GraphusionEngine healthy")

    # Initialize Layer P: Policy Engine
    print("\n[4/5] Initializing PolicyEngine (Layer P)...")
    policy = PolicyEngine()
    print(f"  ✓ PolicyEngine loaded {len(policy.rules)} rules, {len(policy.roles)} roles")

    # Test extractors
    print("\n[5/5] Testing Extractors...")
    doc_extractor = DocExtractor()
    CodeExtractor()
    AxiomExtractor()

    print("  ✓ DocExtractor initialized")
    print("  ✓ CodeExtractor initialized")
    print("  ✓ AxiomExtractor initialized")

    # Test workflow
    print("\n" + "=" * 60)
    print("Testing NKS Workflow")
    print("=" * 60)

    # Sample markdown content
    markdown_content = """
# Neural Knowledge System

## Overview
The NKS is a **3-layer architecture** for knowledge management.

## Components
- **Layer M**: Memory Fabric
- **Layer S**: Structure Graph
- **Layer P**: Policy Engine

## Implementation
See [implementation guide](../docs/implementation.md) for details.
    """

    # Extract from markdown
    print("\n[Extract] Processing markdown content...")
    doc_result = doc_extractor.extract_from_markdown(markdown_content, "test_doc.md")
    print(f"  ✓ Extracted {len(doc_result.entities)} entities")
    print(f"  ✓ Extracted {len(doc_result.relations)} relations")

    # Store candidates in GraphStore
    print("\n[Store] Adding candidates to GraphStore...")
    for entity in doc_result.entities:
        graph_store.add_candidate_entity(entity)
    for relation in doc_result.relations:
        graph_store.add_candidate_relation(relation)
    print(f"  ✓ Stored {len(doc_result.entities)} candidate entities")
    print(f"  ✓ Stored {len(doc_result.relations)} candidate relations")

    # Fuse candidates into canonical graph
    print("\n[Fuse] Running fusion...")
    fusion_result = graphusion.fuse(source_file="test_doc.md")
    print(f"  ✓ Created {fusion_result.entities_created} new entities")
    print(f"  ✓ Merged {fusion_result.entities_merged} entities")
    print(f"  ✓ Created {fusion_result.relations_created} new relations")
    print(f"  ✓ Merged {fusion_result.relations_merged} relations")

    # Query the graph
    print("\n[Query] Querying canonical graph...")
    stats = graph_store.get_graph_stats()
    print(f"  ✓ Canonical entities: {stats['canonical_entities']}")
    print(f"  ✓ Canonical relations: {stats['canonical_relations']}")

    # Search entities
    entities = graph_store.search_entities(name_pattern="%layer%", limit=10)
    print(f"  ✓ Found {len(entities)} entities matching 'layer'")
    for entity in entities[:3]:
        print(f"    - {entity.name}")

    # Test policy authorization
    print("\n[Policy] Testing authorization...")
    decision = policy.check_file_access("@Builder", "read", "bos://organs/**")
    print(f"  ✓ Access allowed: {decision.allowed}")
    print(f"  ✓ Reason: {decision.reason}")

    # Test AgentFS file operations
    print("\n[AgentFS] Testing file operations...")
    test_content = b"Test file content for NKS"
    node = agentfs.write_file("test/file.txt", test_content, "text/plain")
    print(f"  ✓ Wrote file: {node.path}")
    print(f"  ✓ Hash: {node.hash}")

    read_content = agentfs.read_file("test/file.txt")
    assert read_content == test_content, "Content mismatch"
    print("  ✓ Read content matches")

    # Create snapshot
    snapshot = agentfs.create_snapshot(description="Test snapshot")
    print(f"  ✓ Created snapshot: {snapshot.snapshot_id}")

    print("\n" + "=" * 60)
    print("✅ All NKS integration tests passed!")
    print("=" * 60)

    return True


if __name__ == "__main__":
    try:
        test_nks_integration()
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback

        traceback.print_exc()
        sys.exit(1)
