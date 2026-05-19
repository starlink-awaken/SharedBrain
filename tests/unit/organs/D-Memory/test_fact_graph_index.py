from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
Summary: 'Unit tests for ClosureTableIndex – O(1) FactGraph ancestor/descendant queries'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Fact Graph Index ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Index}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphIndex)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================



# =============================================================================
# Tests: ClosureTableIndex
# =============================================================================
import time

import pytest

from organs.D_Memory.organs.fact_graph_index import ClosureTableIndex

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def idx() -> ClosureTableIndex:
    """Fresh in-memory ClosureTableIndex for each test."""
    index = ClosureTableIndex(db_path=":memory:")
    yield index
    index.close()


# ---------------------------------------------------------------------------
# 1. Node insertion
# ---------------------------------------------------------------------------


def test_insert_node_creates_self_reference(idx: ClosureTableIndex) -> None:
    """insert_node must create a self-reference row with depth=0."""
    idx.insert_node("A")
    # Self-reference means (A, A, 0) exists — node_count should be 1.
    assert idx.node_count() == 1


def test_insert_node_idempotent(idx: ClosureTableIndex) -> None:
    """Inserting the same node twice must not raise and must keep count=1."""
    idx.insert_node("A")
    idx.insert_node("A")
    assert idx.node_count() == 1


# ---------------------------------------------------------------------------
# 2. Edge insertion / transitive closures
# ---------------------------------------------------------------------------


def test_insert_edge_creates_direct_closure(idx: ClosureTableIndex) -> None:
    """insert_edge(A, B) must record depth=1 closure for A→B."""
    idx.insert_edge("A", "B")
    assert idx.path_length("A", "B") == 1


def test_insert_edge_creates_transitive_closure(idx: ClosureTableIndex) -> None:
    """A→B→C must produce depth=2 closure for A→C."""
    idx.insert_edge("A", "B")
    idx.insert_edge("B", "C")
    assert idx.path_length("A", "C") == 2


def test_insert_edge_auto_creates_nodes(idx: ClosureTableIndex) -> None:
    """insert_edge must implicitly create both endpoint nodes."""
    idx.insert_edge("X", "Y")
    assert idx.node_count() == 2


# ---------------------------------------------------------------------------
# 3. get_ancestors
# ---------------------------------------------------------------------------


def test_get_ancestors_direct_parent(idx: ClosureTableIndex) -> None:
    idx.insert_edge("parent", "child")
    ancestors = idx.get_ancestors("child")
    assert ("parent", 1) in ancestors


def test_get_ancestors_grandparent(idx: ClosureTableIndex) -> None:
    idx.insert_edge("grandparent", "parent")
    idx.insert_edge("parent", "child")
    ancestors = dict(idx.get_ancestors("child"))
    assert ancestors.get("grandparent") == 2
    assert ancestors.get("parent") == 1


def test_get_ancestors_sorted_by_depth(idx: ClosureTableIndex) -> None:
    idx.insert_edge("A", "B")
    idx.insert_edge("B", "C")
    result = idx.get_ancestors("C")
    depths = [d for _, d in result]
    assert depths == sorted(depths)


def test_get_ancestors_excludes_self(idx: ClosureTableIndex) -> None:
    idx.insert_node("solo")
    ancestors = idx.get_ancestors("solo")
    assert all(a != "solo" for a, _ in ancestors)


def test_get_ancestors_max_depth_filter(idx: ClosureTableIndex) -> None:
    """max_depth=1 must only return direct parents."""
    idx.insert_edge("gp", "p")
    idx.insert_edge("p", "c")
    ancestors = idx.get_ancestors("c", max_depth=1)
    ids = [a for a, _ in ancestors]
    assert "p" in ids
    assert "gp" not in ids


# ---------------------------------------------------------------------------
# 4. get_descendants
# ---------------------------------------------------------------------------


def test_get_descendants_direct_child(idx: ClosureTableIndex) -> None:
    idx.insert_edge("parent", "child")
    descendants = idx.get_descendants("parent")
    assert ("child", 1) in descendants


def test_get_descendants_grandchild(idx: ClosureTableIndex) -> None:
    idx.insert_edge("A", "B")
    idx.insert_edge("B", "C")
    desc = dict(idx.get_descendants("A"))
    assert desc.get("B") == 1
    assert desc.get("C") == 2


def test_get_descendants_sorted_by_depth(idx: ClosureTableIndex) -> None:
    idx.insert_edge("A", "B")
    idx.insert_edge("B", "C")
    result = idx.get_descendants("A")
    depths = [d for _, d in result]
    assert depths == sorted(depths)


def test_get_descendants_max_depth_filter(idx: ClosureTableIndex) -> None:
    """max_depth=1 must only return direct children."""
    idx.insert_edge("A", "B")
    idx.insert_edge("B", "C")
    descendants = idx.get_descendants("A", max_depth=1)
    ids = [d for d, _ in descendants]
    assert "B" in ids
    assert "C" not in ids


# ---------------------------------------------------------------------------
# 5. is_ancestor
# ---------------------------------------------------------------------------


def test_is_ancestor_true_for_direct_parent(idx: ClosureTableIndex) -> None:
    idx.insert_edge("parent", "child")
    assert idx.is_ancestor("parent", "child") is True


def test_is_ancestor_true_for_grandparent(idx: ClosureTableIndex) -> None:
    idx.insert_edge("gp", "p")
    idx.insert_edge("p", "c")
    assert idx.is_ancestor("gp", "c") is True


def test_is_ancestor_false_for_non_ancestor(idx: ClosureTableIndex) -> None:
    idx.insert_node("A")
    idx.insert_node("B")
    assert idx.is_ancestor("A", "B") is False


def test_is_ancestor_false_for_self(idx: ClosureTableIndex) -> None:
    """Depth-0 self-reference must not be reported as an ancestor."""
    idx.insert_node("A")
    assert idx.is_ancestor("A", "A") is False


# ---------------------------------------------------------------------------
# 6. path_length
# ---------------------------------------------------------------------------


def test_path_length_direct_edge(idx: ClosureTableIndex) -> None:
    idx.insert_edge("A", "B")
    assert idx.path_length("A", "B") == 1


def test_path_length_grandparent(idx: ClosureTableIndex) -> None:
    idx.insert_edge("A", "B")
    idx.insert_edge("B", "C")
    assert idx.path_length("A", "C") == 2


def test_path_length_none_for_disconnected(idx: ClosureTableIndex) -> None:
    idx.insert_node("X")
    idx.insert_node("Y")
    assert idx.path_length("X", "Y") is None


# ---------------------------------------------------------------------------
# 7. node_count / edge_count
# ---------------------------------------------------------------------------


def test_node_count_after_inserts(idx: ClosureTableIndex) -> None:
    idx.insert_node("A")
    idx.insert_node("B")
    idx.insert_node("C")
    assert idx.node_count() == 3


def test_edge_count_after_inserts(idx: ClosureTableIndex) -> None:
    idx.insert_edge("A", "B")
    idx.insert_edge("B", "C")
    # Two direct edges: A→B, B→C
    assert idx.edge_count() == 2


# ---------------------------------------------------------------------------
# 8. Performance benchmark – 1 000-node chain
# ---------------------------------------------------------------------------


def test_performance_1000_node_chain(idx: ClosureTableIndex) -> None:
    """
    Build a 1 000-node linear chain and verify that get_ancestors on the
    leaf completes in under 50 ms (O(1) index scan, not O(n) recursion).
    """
    n = 1000
    for i in range(n - 1):
        idx.insert_edge(f"n{i}", f"n{i + 1}")

    leaf = f"n{n - 1}"
    idx.get_ancestors(leaf)  # warm-up to avoid one-off cache and scheduler noise

    elapsed_samples = []
    ancestors = []
    for _ in range(5):
        start = time.perf_counter()
        ancestors = idx.get_ancestors(leaf)
        elapsed_samples.append((time.perf_counter() - start) * 1000)

    elapsed_ms = sorted(elapsed_samples)[len(elapsed_samples) // 2]

    # Correctness: all ancestors must be present
    assert len(ancestors) == n - 1

    # Performance: median query must finish well under 50 ms
    assert elapsed_ms < 50, (
        f"median get_ancestors took {elapsed_ms:.1f} ms "
        f"(samples={', '.join(f'{sample:.1f}' for sample in elapsed_samples)})"
    )
