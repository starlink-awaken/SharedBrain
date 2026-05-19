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
# Test Knowledge Linker ≡ Test
# 内涵 ≝ {Test, Knowledge, Linker}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestKnowledgeLinker)}
# 功能 ⊢ {Test_Knowledge, Knowledge_Linker, Linker_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: test
# status: active
# ---

import pytest

from organs.D_Memory.organs.knowledge_linker import (
    KnowledgeLink,
    KnowledgeLinker,
    KnowledgeNode,
)


@pytest.fixture()
def linker() -> KnowledgeLinker:
    kl = KnowledgeLinker()
    kl.add_node(KnowledgeNode(node_id="a", content="Python basics"))
    kl.add_node(KnowledgeNode(node_id="b", content="Data structures"))
    kl.add_node(KnowledgeNode(node_id="c", content="Algorithms"))
    kl.add_node(KnowledgeNode(node_id="d", content="Machine learning"))
    kl.add_node(KnowledgeNode(node_id="e", content="Neural networks"))
    kl.add_link(KnowledgeLink(source="a", target="b", relation="prerequisite"))
    kl.add_link(KnowledgeLink(source="b", target="c", relation="prerequisite"))
    kl.add_link(KnowledgeLink(source="c", target="d", relation="leads_to"))
    kl.add_link(KnowledgeLink(source="d", target="e", relation="subtopic"))
    return kl


class TestKnowledgeNode:
    def test_defaults(self) -> None:
        n = KnowledgeNode(node_id="x", content="hello")
        assert n.node_type == "fact"
        assert n.metadata == {}
        assert isinstance(n.created_at, float)


class TestKnowledgeLink:
    def test_defaults(self) -> None:
        lk = KnowledgeLink(source="a", target="b", relation="rel")
        assert lk.strength == 1.0
        assert lk.metadata == {}


class TestAddAndGetNode:
    def test_get_existing(self, linker: KnowledgeLinker) -> None:
        node = linker.get_node("a")
        assert node is not None
        assert node.content == "Python basics"

    def test_get_missing(self, linker: KnowledgeLinker) -> None:
        assert linker.get_node("zzz") is None


class TestLinks:
    def test_links_from(self, linker: KnowledgeLinker) -> None:
        links = linker.get_links_from("a")
        assert len(links) == 1
        assert links[0].target == "b"

    def test_links_to(self, linker: KnowledgeLinker) -> None:
        links = linker.get_links_to("b")
        assert len(links) == 1
        assert links[0].source == "a"

    def test_no_links(self, linker: KnowledgeLinker) -> None:
        assert linker.get_links_from("e") == []


class TestFindPath:
    def test_direct_path(self, linker: KnowledgeLinker) -> None:
        path = linker.find_path("a", "b")
        assert path == ["a", "b"]

    def test_multi_hop_path(self, linker: KnowledgeLinker) -> None:
        path = linker.find_path("a", "e")
        assert path is not None
        assert path[0] == "a"
        assert path[-1] == "e"

    def test_self_path(self, linker: KnowledgeLinker) -> None:
        assert linker.find_path("a", "a") == ["a"]

    def test_no_path_missing_node(self, linker: KnowledgeLinker) -> None:
        assert linker.find_path("a", "zzz") is None


class TestGetRelated:
    def test_depth_1(self, linker: KnowledgeLinker) -> None:
        related = linker.get_related("b", max_depth=1)
        assert "a" in related
        assert "c" in related

    def test_depth_2(self, linker: KnowledgeLinker) -> None:
        related = linker.get_related("a", max_depth=2)
        assert "b" in related
        assert "c" in related

    def test_missing_node(self, linker: KnowledgeLinker) -> None:
        assert linker.get_related("zzz") == []


class TestClusters:
    def test_single_cluster(self, linker: KnowledgeLinker) -> None:
        clusters = linker.get_clusters()
        assert len(clusters) == 1
        assert len(clusters[0]) == 5

    def test_multiple_clusters(self) -> None:
        kl = KnowledgeLinker()
        kl.add_node(KnowledgeNode(node_id="x", content="x"))
        kl.add_node(KnowledgeNode(node_id="y", content="y"))
        clusters = kl.get_clusters()
        assert len(clusters) == 2


class TestHubNodes:
    def test_hub_detection(self) -> None:
        kl = KnowledgeLinker()
        for nid in ["hub", "a", "b", "c"]:
            kl.add_node(KnowledgeNode(node_id=nid, content=nid))
        kl.add_link(KnowledgeLink(source="hub", target="a", relation="r"))
        kl.add_link(KnowledgeLink(source="hub", target="b", relation="r"))
        kl.add_link(KnowledgeLink(source="hub", target="c", relation="r"))
        assert "hub" in kl.get_hub_nodes(min_connections=3)

    def test_no_hubs(self, linker: KnowledgeLinker) -> None:
        hubs = linker.get_hub_nodes(min_connections=10)
        assert hubs == []


class TestSearchNodes:
    def test_search_substring(self, linker: KnowledgeLinker) -> None:
        results = linker.search_nodes("python")
        assert len(results) == 1
        assert results[0].node_id == "a"

    def test_search_case_insensitive(self, linker: KnowledgeLinker) -> None:
        results = linker.search_nodes("MACHINE")
        assert len(results) == 1

    def test_search_no_match(self, linker: KnowledgeLinker) -> None:
        assert linker.search_nodes("quantum") == []
