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
# Test Okr Framework ≡ Test
# 内涵 ≝ {Test, Okr, Framework}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestOkrFramework)}
# 功能 ⊢ {Test_Okr, Okr_Framework, Framework_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import pytest

from organs.D_Execution.organs.engine.okr_framework import (
    KeyResult,
    Objective,
    OKRFramework,
)


@pytest.fixture
def fw() -> OKRFramework:
    return OKRFramework()


class TestCreateObjective:
    def test_create(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("Ship v2", owner="bob", period="Q1")
        assert isinstance(obj, Objective)
        assert obj.title == "Ship v2"
        assert obj.owner == "bob"
        assert obj.period == "Q1"

    def test_unique_ids(self, fw: OKRFramework) -> None:
        a = fw.create_objective("A")
        b = fw.create_objective("B")
        assert a.obj_id != b.obj_id


class TestKeyResults:
    def test_add_key_result(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        kr = fw.add_key_result(obj.obj_id, "Ship feature", 100.0, unit="count")
        assert isinstance(kr, KeyResult)
        assert kr.target == 100.0
        assert kr.current == 0.0
        assert len(obj.key_results) == 1

    def test_update_progress(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        kr = fw.add_key_result(obj.obj_id, "d", 10.0)
        fw.update_progress(obj.obj_id, kr.kr_id, 5.0)
        assert kr.current == 5.0

    def test_update_missing_kr_raises(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        with pytest.raises(KeyError):
            fw.update_progress(obj.obj_id, "nope", 1.0)


class TestProgress:
    def test_no_key_results(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        assert fw.get_objective_progress(obj.obj_id) == 0.0

    def test_partial_progress(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        kr1 = fw.add_key_result(obj.obj_id, "a", 100.0)
        kr2 = fw.add_key_result(obj.obj_id, "b", 100.0)
        fw.update_progress(obj.obj_id, kr1.kr_id, 50.0)
        fw.update_progress(obj.obj_id, kr2.kr_id, 100.0)
        assert fw.get_objective_progress(obj.obj_id) == pytest.approx(0.75)

    def test_progress_capped_at_one(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        kr = fw.add_key_result(obj.obj_id, "x", 10.0)
        fw.update_progress(obj.obj_id, kr.kr_id, 999.0)
        assert fw.get_objective_progress(obj.obj_id) == pytest.approx(1.0)


class TestListAndFilter:
    def test_list_all(self, fw: OKRFramework) -> None:
        fw.create_objective("A", owner="x")
        fw.create_objective("B", owner="y")
        assert len(fw.list_objectives()) == 2

    def test_list_by_owner(self, fw: OKRFramework) -> None:
        fw.create_objective("A", owner="x")
        fw.create_objective("B", owner="y")
        assert len(fw.list_objectives(owner="x")) == 1

    def test_get_objective(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        assert fw.get_objective(obj.obj_id) is obj

    def test_get_missing_returns_none(self, fw: OKRFramework) -> None:
        assert fw.get_objective("nope") is None


class TestAtRisk:
    def test_at_risk(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        fw.add_key_result(obj.obj_id, "d", 100.0)
        at_risk = fw.get_at_risk_objectives(threshold=0.3)
        assert len(at_risk) == 1

    def test_not_at_risk(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O")
        kr = fw.add_key_result(obj.obj_id, "d", 100.0)
        fw.update_progress(obj.obj_id, kr.kr_id, 50.0)
        assert len(fw.get_at_risk_objectives(threshold=0.3)) == 0


class TestDashboard:
    def test_dashboard_structure(self, fw: OKRFramework) -> None:
        obj = fw.create_objective("O", owner="a", period="Q1")
        fw.add_key_result(obj.obj_id, "d", 100.0)
        dash = fw.get_dashboard()
        assert dash["total_objectives"] == 1
        assert "average_progress" in dash
        assert len(dash["objectives"]) == 1
        assert dash["objectives"][0]["title"] == "O"
