# ---
# domain: D-Memory
# layer: test
# status: active
# ---
from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: 'Unit tests for ClosureTableIndex and FactIndex — graph/ submodule'
Authority: organs/D-Memory/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Closure Table Index ≡ Test
# 内涵 ≝ {Test, Closure, Table, Index}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestClosureTableIndex)}
# 功能 ⊢ {Test_Closure, Closure_Table, Table_Init}
# =============================================================================


# =============================================================================
# Tests: ClosureTableIndex + FactIndex (graph/ submodule)
# =============================================================================

import pytest

from organs.D_Memory.organs.graph import ClosureTableIndex, FactIndex

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture
def idx() -> ClosureTableIndex:
    """Fresh in-memory ClosureTableIndex."""
    index = ClosureTableIndex(db_path=":memory:")
    yield index
    index.close()


@pytest.fixture
def fidx() -> FactIndex:
    """Fresh in-memory FactIndex."""
    fi = FactIndex(db_path=":memory:")
    yield fi
    fi.close()


# ---------------------------------------------------------------------------
# 1. Initialisation
# ---------------------------------------------------------------------------


def test_initializes_empty(idx: ClosureTableIndex) -> None:
    assert idx.node_count() == 0
    assert idx.edge_count() == 0


# ---------------------------------------------------------------------------
# 2. add_node
# ---------------------------------------------------------------------------


def test_add_node_no_parent_creates_root(idx: ClosureTableIndex) -> None:
    idx.add_node("root")
    assert idx.node_count() == 1
    assert idx.get_ancestors("root") == []


def test_add_node_with_parent_creates_edge(idx: ClosureTableIndex) -> None:
    idx.add_node("parent")
    idx.add_node("child", parent_id="parent")
    assert idx.edge_count() == 1
    assert idx.node_count() == 2


# ---------------------------------------------------------------------------
# 3. add_edge
# ---------------------------------------------------------------------------


def test_add_edge_creates_parent_child_relationship(idx: ClosureTableIndex) -> None:
    idx.add_edge("A", "B")
    assert idx.edge_count() == 1
    assert "A" in idx.get_ancestors("B")


# ---------------------------------------------------------------------------
# 4. get_ancestors
# ---------------------------------------------------------------------------


def test_get_ancestors_direct_and_transitive(idx: ClosureTableIndex) -> None:
    idx.add_edge("grand", "parent")
    idx.add_edge("parent", "child")
    anc = idx.get_ancestors("child")
    assert "parent" in anc
    assert "grand" in anc


def test_get_ancestors_for_root_returns_empty(idx: ClosureTableIndex) -> None:
    idx.add_node("root")
    assert idx.get_ancestors("root") == []


# ---------------------------------------------------------------------------
# 5. get_descendants
# ---------------------------------------------------------------------------


def test_get_descendants_direct_and_transitive(idx: ClosureTableIndex) -> None:
    idx.add_edge("root", "mid")
    idx.add_edge("mid", "leaf")
    desc = idx.get_descendants("root")
    assert "mid" in desc
    assert "leaf" in desc


def test_get_descendants_for_leaf_returns_empty(idx: ClosureTableIndex) -> None:
    idx.add_node("leaf")
    assert idx.get_descendants("leaf") == []


# ---------------------------------------------------------------------------
# 6. is_ancestor
# ---------------------------------------------------------------------------


def test_is_ancestor_direct_parent(idx: ClosureTableIndex) -> None:
    idx.add_edge("P", "C")
    assert idx.is_ancestor("P", "C") is True


def test_is_ancestor_grandparent(idx: ClosureTableIndex) -> None:
    idx.add_edge("GP", "P")
    idx.add_edge("P", "C")
    assert idx.is_ancestor("GP", "C") is True


def test_is_ancestor_unrelated_nodes_returns_false(idx: ClosureTableIndex) -> None:
    idx.add_node("X")
    idx.add_node("Y")
    assert idx.is_ancestor("X", "Y") is False


# ---------------------------------------------------------------------------
# 7. get_path
# ---------------------------------------------------------------------------


def test_get_path_returns_shortest_path(idx: ClosureTableIndex) -> None:
    idx.add_edge("A", "B")
    idx.add_edge("B", "C")
    path = idx.get_path("A", "C")
    assert path == ["A", "B", "C"]


def test_get_path_returns_none_for_disconnected(idx: ClosureTableIndex) -> None:
    idx.add_node("X")
    idx.add_node("Y")
    assert idx.get_path("X", "Y") is None


def test_get_path_same_node(idx: ClosureTableIndex) -> None:
    idx.add_node("X")
    assert idx.get_path("X", "X") == ["X"]


# ---------------------------------------------------------------------------
# 8. node_count / edge_count
# ---------------------------------------------------------------------------


def test_node_count_correct(idx: ClosureTableIndex) -> None:
    for i in range(5):
        idx.add_node(f"n{i}")
    assert idx.node_count() == 5


def test_edge_count_correct(idx: ClosureTableIndex) -> None:
    idx.add_edge("A", "B")
    idx.add_edge("B", "C")
    idx.add_edge("A", "C")
    assert idx.edge_count() == 3


# ---------------------------------------------------------------------------
# 9. rebuild_index
# ---------------------------------------------------------------------------


def test_rebuild_index_preserves_all_relationships(idx: ClosureTableIndex) -> None:
    idx.add_edge("R", "M")
    idx.add_edge("M", "L")
    idx.rebuild_index()
    assert idx.is_ancestor("R", "L") is True
    assert idx.get_ancestors("L") == ["M", "R"]


# ---------------------------------------------------------------------------
# 10. FactIndex
# ---------------------------------------------------------------------------


def test_fact_index_store_and_retrieve_round_trip(fidx: FactIndex) -> None:
    fidx.store_fact("f1", "The sky is blue", metadata={"source": "observation"})
    result = fidx.retrieve_fact("f1")
    assert result is not None
    assert result["fact_id"] == "f1"
    assert result["content"] == "The sky is blue"
    assert result["metadata"] == {"source": "observation"}
    assert result["ancestors"] == []


def test_fact_index_retrieve_includes_ancestors(fidx: FactIndex) -> None:
    fidx.store_fact("parent_fact", "Parent content")
    fidx.store_fact("child_fact", "Child content", parent_fact_id="parent_fact")
    result = fidx.retrieve_fact("child_fact")
    assert result is not None
    assert "parent_fact" in result["ancestors"]


def test_fact_index_get_related_facts_depth(fidx: FactIndex) -> None:
    fidx.store_fact("f_root", "root")
    fidx.store_fact("f_mid", "mid", parent_fact_id="f_root")
    fidx.store_fact("f_leaf", "leaf", parent_fact_id="f_mid")
    # From root, depth=1 should return mid but not leaf
    related = fidx.get_related_facts("f_root", depth=1)
    ids = {r["fact_id"] for r in related}
    assert "f_mid" in ids
    assert "f_leaf" not in ids


def test_fact_index_get_related_facts_depth2(fidx: FactIndex) -> None:
    fidx.store_fact("f_root", "root")
    fidx.store_fact("f_mid", "mid", parent_fact_id="f_root")
    fidx.store_fact("f_leaf", "leaf", parent_fact_id="f_mid")
    related = fidx.get_related_facts("f_root", depth=2)
    ids = {r["fact_id"] for r in related}
    assert "f_mid" in ids
    assert "f_leaf" in ids


def test_fact_index_search_facts(fidx: FactIndex) -> None:
    fidx.store_fact("f1", "Python is great")
    fidx.store_fact("f2", "TypeScript is also great")
    fidx.store_fact("f3", "Rust is fast")
    results = fidx.search_facts("great")
    ids = {r["fact_id"] for r in results}
    assert "f1" in ids
    assert "f2" in ids
    assert "f3" not in ids


def test_fact_index_fact_count(fidx: FactIndex) -> None:
    for i in range(6):
        fidx.store_fact(f"fact_{i}", f"content {i}")
    assert fidx.fact_count() == 6


def test_fact_index_retrieve_nonexistent_returns_none(fidx: FactIndex) -> None:
    assert fidx.retrieve_fact("does_not_exist") is None
