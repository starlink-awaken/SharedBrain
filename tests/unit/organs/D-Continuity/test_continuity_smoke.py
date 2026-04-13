"""Smoke tests for D-Continuity domain."""
from __future__ import annotations


class TestAtomicStateManager:
    def test_importable(self):
        from organs.D_Continuity.organs.state.atomic_state_manager import (
            AtomicStateManager,
        )

        assert AtomicStateManager is not None

    def test_transaction_status_enum(self):
        from organs.D_Continuity.organs.state.atomic_state_manager import (
            TransactionStatus,
        )

        assert len(list(TransactionStatus)) >= 2

    def test_construction(self):
        from organs.D_Continuity.organs.state.atomic_state_manager import (
            AtomicStateManager,
        )

        mgr = AtomicStateManager()
        assert mgr is not None

    def test_sqlite_variant_construction(self, tmp_path):
        from organs.D_Continuity.organs.state.atomic_state_manager import (
            _SQLiteAtomicStateManager,
        )

        mgr = _SQLiteAtomicStateManager(
            db_path=str(tmp_path / "atomic_states.db"),
        )
        assert mgr is not None


class TestHandoverLog:
    def test_importable(self):
        from organs.D_Continuity.organs.continuity.handover_log import HandoverLog

        assert HandoverLog is not None

    def test_construction(self, tmp_path):
        from organs.D_Continuity.organs.continuity.handover_log import HandoverLog

        log = HandoverLog(db_path=str(tmp_path / "handover.db"))
        assert log is not None


class TestSessionStore:
    def test_importable(self):
        from organs.D_Continuity.organs.session.session_store import SessionStore

        assert SessionStore is not None

    def test_construction(self, tmp_path):
        from organs.D_Continuity.organs.session.session_store import SessionStore

        store = SessionStore(storage_dir=str(tmp_path / "sessions"))
        assert store is not None
