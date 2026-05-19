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
# Test Retrospective Automation ≡ Test
# 内涵 ≝ {Test, Retrospective, Automation}
# 外延 ≝ {e | e ∈ D-Governance ∧ implements(e, TestRetrospectiveAutomation)}
# 功能 ⊢ {Test_Retrospective, Retrospective_Automation, Automation_Init}
# =============================================================================

# ---
# domain: D-Governance
# layer: test
# status: active
# ---

import pytest

from organs.D_Governance.organs.retrospective_automation import (
    RetroItem,
    Retrospective,
    RetrospectiveAutomation,
)


@pytest.fixture
def ra() -> RetrospectiveAutomation:
    return RetrospectiveAutomation()


class TestCreateRetro:
    def test_create(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("Sprint 1 Retro")
        assert isinstance(r, Retrospective)
        assert r.title == "Sprint 1 Retro"
        assert r.status == "open"
        assert r.created_at > 0

    def test_unique_ids(self, ra: RetrospectiveAutomation) -> None:
        a = ra.create_retro("A")
        b = ra.create_retro("B")
        assert a.retro_id != b.retro_id


class TestAddItem:
    def test_add_valid_categories(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        for cat in ("went_well", "improve", "action"):
            item = ra.add_item(r.retro_id, cat, f"desc-{cat}")
            assert isinstance(item, RetroItem)
            assert item.category == cat

    def test_invalid_category_raises(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        with pytest.raises(ValueError):
            ra.add_item(r.retro_id, "bad_cat", "x")

    def test_items_appended(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        ra.add_item(r.retro_id, "improve", "a")
        ra.add_item(r.retro_id, "went_well", "b")
        assert len(r.items) == 2


class TestVoting:
    def test_vote_increments(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        item = ra.add_item(r.retro_id, "went_well", "good stuff")
        ra.vote(r.retro_id, item.item_id)
        ra.vote(r.retro_id, item.item_id)
        assert item.votes == 2

    def test_vote_missing_raises(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        with pytest.raises(KeyError):
            ra.vote(r.retro_id, "ghost")


class TestTopItems:
    def test_top_items_ordered(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        i1 = ra.add_item(r.retro_id, "improve", "low")
        i2 = ra.add_item(r.retro_id, "went_well", "high")
        ra.vote(r.retro_id, i2.item_id)
        ra.vote(r.retro_id, i2.item_id)
        ra.vote(r.retro_id, i1.item_id)
        top = ra.get_top_items(r.retro_id, n=2)
        assert top[0].item_id == i2.item_id

    def test_top_items_limited(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        for i in range(10):
            ra.add_item(r.retro_id, "improve", f"item-{i}")
        assert len(ra.get_top_items(r.retro_id, n=3)) == 3


class TestActions:
    def test_assign_action(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        item = ra.add_item(r.retro_id, "action", "fix ci")
        ra.assign_action(r.retro_id, item.item_id, "Update pipeline")
        assert item.action_item == "Update pipeline"

    def test_get_action_items(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        i1 = ra.add_item(r.retro_id, "action", "a")
        ra.add_item(r.retro_id, "went_well", "b")
        ra.assign_action(r.retro_id, i1.item_id, "do it")
        actions = ra.get_action_items(r.retro_id)
        assert len(actions) == 1
        assert actions[0].item_id == i1.item_id


class TestCloseRetro:
    def test_close(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        ra.add_item(r.retro_id, "went_well", "a")
        ra.add_item(r.retro_id, "improve", "b")
        summary = ra.close_retro(r.retro_id)
        assert summary["status"] == "closed"
        assert summary["total_items"] == 2
        assert r.status == "closed"


class TestListRetros:
    def test_list_all(self, ra: RetrospectiveAutomation) -> None:
        ra.create_retro("A")
        ra.create_retro("B")
        assert len(ra.list_retros()) == 2

    def test_list_by_status(self, ra: RetrospectiveAutomation) -> None:
        r1 = ra.create_retro("A")
        ra.create_retro("B")
        ra.close_retro(r1.retro_id)
        assert len(ra.list_retros(status="open")) == 1
        assert len(ra.list_retros(status="closed")) == 1

    def test_get_retro(self, ra: RetrospectiveAutomation) -> None:
        r = ra.create_retro("R")
        assert ra.get_retro(r.retro_id) is r

    def test_get_missing_returns_none(self, ra: RetrospectiveAutomation) -> None:
        assert ra.get_retro("nope") is None
