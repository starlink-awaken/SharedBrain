from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Authority: bin/AGENTS.md
Layer: tests/unit
Summary: Regression fence for operator-facing NKS dashboard read seams.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Nks Dashboard Read Fence ≡ Test
# 内涵 ≝ {Test, Nks, Dashboard, Read, Fence}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestNksDashboardReadFence)}
# 功能 ⊢ {Test_Dashboard_Reads, Fence_Private_Access, Validate_Seam}
# =============================================================================

import importlib
from types import SimpleNamespace

from organs.D_Memory.organs.nks.query_engine import CentralityScore


class _ExplodingStore:
    def _get_connection(self):  # pragma: no cover - should never be reached once seam exists
        msg = "dashboard should use an injected read_model instead of private store access"
        raise AssertionError(msg)


class _ReadModelStub:
    def __init__(self) -> None:
        self.graph_stats_calls = 0
        self.search_queries: list[str] = []
        self.call_graph_queries: list[str] = []
        self.centrality_queries: list[str] = []
        self.graph_stats = {
            "entity_count": 3,
            "relation_count": 2,
            "candidate_count": 1,
            "file_count": 1,
            "avg_entities_per_file": 3.0,
            "entity_types": {"function": 2, "class": 1},
            "relation_types": {"calls": 2},
            "coverage": {"code": 75, "docs": 60},
        }
        self.search_results = [
            {
                "id": "func_001",
                "name": "process_request",
                "type": "function",
                "file": "nucleus/runtime.py",
                "score": 1.0,
            }
        ]
        self.call_graph = {
            "callees": [{"id": "func_002", "name": "validate_input", "type": "function"}],
            "callers": [{"id": "class_001", "name": "RequestHandler", "type": "class"}],
        }
        self.centrality = CentralityScore(
            entity_id="func_001",
            entity_name="process_request",
            in_degree=1,
            out_degree=1,
            total_degree=2,
            degree_centrality=0.2,
        )

    def get_graph_stats(self) -> dict:
        self.graph_stats_calls += 1
        return self.graph_stats

    def search_entities(self, query: str) -> list[dict]:
        self.search_queries.append(query)
        return self.search_results

    def get_call_graph_data(self, entity_name: str) -> dict:
        self.call_graph_queries.append(entity_name)
        return self.call_graph

    def get_centrality(self, entity_name: str) -> CentralityScore:
        self.centrality_queries.append(entity_name)
        return self.centrality


def _make_dashboard():
    module = importlib.import_module("bin.devtools.monitoring.nks_dashboard")
    module.sqlite3 = SimpleNamespace(Error=AssertionError)
    read_model = _ReadModelStub()
    dashboard = module.NKSDashboard(graph_store=_ExplodingStore(), query_engine=object())
    dashboard.read_model = read_model
    return dashboard, read_model


def test_graph_stats_can_be_loaded_via_injected_read_model() -> None:
    dashboard, read_model = _make_dashboard()

    assert dashboard._get_graph_stats() == read_model.graph_stats
    assert read_model.graph_stats_calls == 1


def test_search_results_can_be_loaded_via_injected_read_model() -> None:
    dashboard, read_model = _make_dashboard()
    dashboard.state.search_query = "process"

    assert dashboard._search_entities() == read_model.search_results
    assert read_model.search_queries == ["process"]


def test_call_graph_can_be_loaded_via_injected_read_model() -> None:
    dashboard, read_model = _make_dashboard()

    assert dashboard._get_call_graph_data("process_request") == read_model.call_graph
    assert read_model.call_graph_queries == ["process_request"]


def test_centrality_can_be_loaded_via_injected_read_model() -> None:
    dashboard, read_model = _make_dashboard()

    assert dashboard._get_centrality("process_request") == read_model.centrality
    assert read_model.centrality_queries == ["process_request"]
