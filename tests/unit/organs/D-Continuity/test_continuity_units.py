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
# Test Continuity Units ≡ Test
# 内涵 ≝ {Test, Continuity, Units}
# 外延 ≝ {e | e ∈ D-Continuity ∧ implements(e, TestContinuityUnits)}
# 功能 ⊢ {Test_Continuity, Continuity_Units, Units_Init}
# =============================================================================

# ---
# domain: D-Continuity
# layer: test
# status: active
# ---
"""Unit tests for D-Continuity session persistence and conflict resolution subsystems."""

import json
import time
from pathlib import Path

import pytest

from organs.D_Continuity.organs.continuity.conflict_resolver import (
    DeterministicConflictResolver,
)
from organs.D_Continuity.organs.session.session_store import (
    SessionState,
    SessionStore,
)
from organs.D_Continuity.organs.session.session_sync import SessionSync

# ---------------------------------------------------------------------------
# DeterministicConflictResolver (pure, no I/O)
# ---------------------------------------------------------------------------

class TestConflictResolver:
    def test_role_authority_score_known_roles(self):
        assert DeterministicConflictResolver.role_authority_score("prime") > 0
        assert DeterministicConflictResolver.role_authority_score("operator") >= 0

    def test_code_quality_score_empty_string(self):
        score = DeterministicConflictResolver.code_quality_score("")
        assert 0.0 <= score <= 1.0

    def test_code_quality_score_with_docstring(self):
        code = '"""Module docstring."""\ndef foo(x: int) -> int:\n    return x\n'
        score = DeterministicConflictResolver.code_quality_score(code)
        assert score > 0.0

    def test_recency_score_now_is_max(self):
        now = time.time()
        score = DeterministicConflictResolver.recency_score(now, reference=now)
        assert score == pytest.approx(1.0, abs=0.01)

    def test_recency_score_old_is_lower(self):
        now = time.time()
        old = now - 3600 * 24 * 30  # 30 days ago
        recent = now - 3600          # 1 hour ago
        score_old = DeterministicConflictResolver.recency_score(old, reference=now)
        score_recent = DeterministicConflictResolver.recency_score(recent, reference=now)
        assert score_recent > score_old

    def test_composite_score_returns_float(self):
        resolver = DeterministicConflictResolver()
        score = resolver.composite_score(
            role="operator",
            code_content="def foo(): pass",
            file_path="src/foo.py",
            timestamp=time.time(),
        )
        assert isinstance(score, float)
        assert score >= 0.0  # composite of positive weights * scores

    def test_deterministic_review_no_tasks(self):
        result = DeterministicConflictResolver.deterministic_review("v-001", [])
        assert result["score"] == 0.0
        assert "issues" in result

    def test_deterministic_review_all_completed(self):
        tasks = [
            {"id": "t1", "summary": "implement feature", "status": "COMPLETED"},
            {"id": "t2", "summary": "write test", "status": "COMPLETED"},
            {"id": "t3", "summary": "code review", "status": "COMPLETED"},
        ]
        result = DeterministicConflictResolver.deterministic_review("v-002", tasks)
        assert result["score"] >= 0.9
        assert result["issues"] == []

    def test_deterministic_review_partial_completion(self):
        tasks = [
            {"id": "t1", "summary": "implement", "status": "COMPLETED"},
            {"id": "t2", "summary": "incomplete task", "status": "IN_PROGRESS"},
        ]
        result = DeterministicConflictResolver.deterministic_review("v-003", tasks)
        assert result["score"] < 1.0
        assert len(result["issues"]) > 0


# ---------------------------------------------------------------------------
# SessionStore (file-based, uses tmp_path)
# ---------------------------------------------------------------------------

class TestSessionStore:
    def _make_store(self, tmp_path) -> SessionStore:
        return SessionStore(
            storage_dir=str(tmp_path / "sessions"),
            signature_key=b"test-key-12345",
        )

    def _make_state(self, session_id: str = "sess-001") -> SessionState:
        return SessionState(
            session_id=session_id,
            device_id="dev-001",
            twin_id="twin-001",
            created_at="2026-01-01T00:00:00Z",
            last_active="2026-01-01T00:00:00Z",
            version=1,
            context={"key": "value"},
        )

    def test_save_and_restore(self, tmp_path):
        store = self._make_store(tmp_path)
        state = self._make_state()
        store.save(state)
        restored, err = store.restore("sess-001")
        assert restored is not None
        assert restored.session_id == "sess-001"
        assert restored.twin_id == "twin-001"

    def test_restore_nonexistent_returns_none(self, tmp_path):
        store = self._make_store(tmp_path)
        result, err = store.restore("no-such-session")
        assert result is None

    def test_exists_after_save(self, tmp_path):
        store = self._make_store(tmp_path)
        state = self._make_state("sess-exists")
        store.save(state)
        assert store.exists("sess-exists") is True
        assert store.exists("sess-missing") is False

    def test_delete_session(self, tmp_path):
        store = self._make_store(tmp_path)
        state = self._make_state("sess-del")
        store.save(state)
        assert store.exists("sess-del") is True
        deleted = store.delete("sess-del")
        assert deleted is True
        assert store.exists("sess-del") is False

    def test_list_sessions_by_twin(self, tmp_path):
        store = self._make_store(tmp_path)
        for i in range(3):
            s = SessionState(
                session_id=f"sess-{i}",
                device_id="dev-list",
                twin_id="twin-list",
                created_at="2026-01-01T00:00:00Z",
                last_active="2026-01-01T00:00:00Z",
                version=1,
                context={},
            )
            store.save(s)
        sessions = store.list_sessions(twin_id="twin-list")
        assert len(sessions) == 3

    def test_tampered_signature_raises(self, tmp_path):
        store = self._make_store(tmp_path)
        state = self._make_state("sess-tamper")
        save_result = store.save(state)
        path = Path(save_result["path"])
        data = json.loads(path.read_text())
        data["_signature"] = "invalid-signature"
        path.write_text(json.dumps(data))

        # tampered session returns (None, error_msg) instead of raising
        result, err = store.restore("sess-tamper")
        assert result is None
        assert err is not None

    def test_context_preserved(self, tmp_path):
        store = self._make_store(tmp_path)
        state = SessionState(
            session_id="sess-ctx",
            device_id="dev-002",
            twin_id="twin-002",
            created_at="2026-01-01T00:00:00Z",
            last_active="2026-01-01T00:00:00Z",
            version=1,
            context={"nested": {"a": 1, "b": [1, 2, 3]}},
        )
        store.save(state)
        restored, err = store.restore("sess-ctx")
        assert restored is not None
        assert restored.context["nested"]["b"] == [1, 2, 3]

    def test_restore_rejects_non_object_metadata(self, tmp_path):
        store = self._make_store(tmp_path)
        state = self._make_state("sess-bad-metadata")
        save_result = store.save(state)
        path = Path(save_result["path"])
        payload = json.loads(path.read_text(encoding="utf-8"))
        payload["metadata"] = "not-an-object"
        path.write_text(json.dumps(payload), encoding="utf-8")

        restored, err = store.restore("sess-bad-metadata")
        assert restored is None
        assert err is not None
        assert "metadata must be an object" in err


class TestSessionSync:
    def test_get_active_devices_skips_invalid_last_active_entries(self, tmp_path):
        sync = SessionSync(registry_path=str(tmp_path / "registry.json"), persist=False)
        sync.register_device("device-good", "twin-1")
        sync.register_device("device-bad", "twin-1")
        sync._devices["device-bad"].last_active = "not-an-iso-time"  # noqa: SLF001

        active = sync.get_active_devices(twin_id="twin-1", within_seconds=3600)
        active_ids = {device.device_id for device in active}

        assert "device-good" in active_ids
        assert "device-bad" not in active_ids


# ---------------------------------------------------------------------------
# HandoverLog (SQLite-based, uses tmp_path)
# ---------------------------------------------------------------------------

class TestHandoverLog:
    def _make_log(self, tmp_path):
        from organs.D_Continuity.organs.continuity.handover_log import HandoverLog
        return HandoverLog(db_path=str(tmp_path / "handover.db"))

    def test_record_and_query(self, tmp_path):
        log = self._make_log(tmp_path)
        log.record_handover(
            source_node="node-A",
            target_node="node-B",
            baton_contents={"role": "prime", "task": "migration"},
        )
        history = log.query_handover_history(node_id="node-A")
        assert len(history) >= 1

    def test_get_latest_handover(self, tmp_path):
        log = self._make_log(tmp_path)
        log.record_handover("node-X", "node-Y", baton_contents={"role": "operator"})
        latest = log.get_latest_handover("node-X")
        assert latest is not None
        assert latest["source_node"] == "node-X"

    def test_get_latest_returns_none_if_absent(self, tmp_path):
        log = self._make_log(tmp_path)
        assert log.get_latest_handover("no-node") is None

    def test_repeated_same_edge_handovers_keep_distinct_audit_records(self, tmp_path, monkeypatch):
        log = self._make_log(tmp_path)
        monkeypatch.setattr("organs.D_Continuity.organs.continuity.handover_log.time.time", lambda: 42.0)

        first_id = log.record_handover("node-A", "node-B", baton_contents={"seq": 1})
        second_id = log.record_handover("node-A", "node-B", baton_contents={"seq": 2})

        history = log.query_handover_history(node_id="node-A")
        assert first_id != second_id
        assert len(history) == 2
