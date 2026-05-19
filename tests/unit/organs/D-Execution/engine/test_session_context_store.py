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
# Test Session Context Store ≡ Test
# 内涵 ≝ {Test, Session, Context, Store}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSessionContextStore)}
# 功能 ⊢ {Test_Session, Session_Context, Context_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: test
# status: active
# ---

import pytest

from organs.D_Execution.organs.engine.session_context_store import (
    SessionContext,
    SessionContextStore,
)


class TestSessionContext:
    def test_defaults(self):
        ctx = SessionContext(session_id="s1")
        assert ctx.session_id == "s1"
        assert ctx.data == {}
        assert ctx.parent_session is None
        assert ctx.tags == []
        assert ctx.created_at  # non-empty

    def test_custom_fields(self):
        ctx = SessionContext(session_id="s2", data={"key": "val"}, tags=["prod"])
        assert ctx.data["key"] == "val"
        assert "prod" in ctx.tags


class TestSessionContextStore:
    def _make_store(self) -> SessionContextStore:
        store = SessionContextStore()
        store.save_context(SessionContext(session_id="s1", data={"a": 1}, tags=["alpha"]))
        store.save_context(SessionContext(session_id="s2", data={"b": 2}, tags=["beta"]))
        return store

    def test_save_and_load(self):
        store = self._make_store()
        ctx = store.load_context("s1")
        assert ctx is not None
        assert ctx.data["a"] == 1

    def test_load_missing(self):
        store = SessionContextStore()
        assert store.load_context("nope") is None

    def test_list_sessions_all(self):
        store = self._make_store()
        assert set(store.list_sessions()) == {"s1", "s2"}

    def test_list_sessions_by_tag(self):
        store = self._make_store()
        assert store.list_sessions(tag="alpha") == ["s1"]
        assert store.list_sessions(tag="gamma") == []

    def test_snapshot_and_restore(self):
        store = self._make_store()
        snap = store.snapshot("s1")
        assert snap["data"]["a"] == 1
        # Mutate original
        store.load_context("s1").data["a"] = 999
        # Restore
        store.restore_snapshot("s1", snap)
        assert store.load_context("s1").data["a"] == 1

    def test_snapshot_missing(self):
        store = SessionContextStore()
        with pytest.raises(KeyError):
            store.snapshot("missing")

    def test_link_sessions(self):
        store = self._make_store()
        store.link_sessions("s1", "s2")
        assert store._sessions["s2"].parent_session == "s1"

    def test_link_sessions_missing_parent(self):
        store = self._make_store()
        with pytest.raises(KeyError):
            store.link_sessions("missing", "s1")

    def test_link_sessions_missing_child(self):
        store = self._make_store()
        with pytest.raises(KeyError):
            store.link_sessions("s1", "missing")

    def test_get_lineage(self):
        store = SessionContextStore()
        store.save_context(SessionContext(session_id="root"))
        store.save_context(SessionContext(session_id="mid"))
        store.save_context(SessionContext(session_id="leaf"))
        store.link_sessions("root", "mid")
        store.link_sessions("mid", "leaf")
        lineage = store.get_lineage("leaf")
        assert lineage == ["leaf", "mid", "root"]

    def test_get_lineage_single(self):
        store = self._make_store()
        assert store.get_lineage("s1") == ["s1"]

    def test_compress_context(self):
        store = SessionContextStore()
        data = {f"key_{i}": i for i in range(100)}
        store.save_context(SessionContext(session_id="big", data=data))
        compressed = store.compress_context("big", max_keys=10)
        assert len(compressed.data) == 10

    def test_compress_context_no_op(self):
        store = self._make_store()
        ctx = store.compress_context("s1", max_keys=50)
        assert len(ctx.data) == 1  # only "a": 1

    def test_compress_missing(self):
        store = SessionContextStore()
        with pytest.raises(KeyError):
            store.compress_context("missing")
