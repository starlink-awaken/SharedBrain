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
# Test Message Janitor Coverage ≡ Test
# 内涵 ≝ {Test, Message, Janitor, Coverage}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestMessageJanitorCoverage)}
# 功能 ⊢ {Test_Message, Message_Janitor, Janitor_Init}
# =============================================================================

"""
Coverage boost tests for organs/D-Execution/organs/message_janitor.py

Tests MessageJanitor init, start/stop lifecycle, cleanup on a real DB,
and graceful degradation when DB is unavailable.
"""


import os
import sqlite3
import tempfile
import time
import unittest
from pathlib import Path

from tests.unit.organs._compat_loader import resolve_local_bootstrap_helper

ensure_project_root_on_sys_path = resolve_local_bootstrap_helper(__file__, __package__)
_ROOT = Path(__file__).resolve().parents[4]

import organs.D_Execution.organs.message_janitor as mj_module
from organs.D_Execution.organs.message_janitor import MessageJanitor


def _make_messages_db(path: str) -> None:
    """Create a minimal messages table at path."""
    conn = sqlite3.connect(path)
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            created_at REAL NOT NULL,
            ttl      REAL DEFAULT 0,
            status   TEXT DEFAULT 'pending',
            payload  TEXT
        )
        """
    )
    conn.commit()
    conn.close()


class TestMessageJanitorInit(unittest.TestCase):
    def test_default_interval(self):
        jn = MessageJanitor()
        self.assertEqual(jn.interval, 60)
        self.assertFalse(jn.running)
        self.assertIsNone(jn._thread)

    def test_custom_interval(self):
        jn = MessageJanitor(interval_seconds=5)
        self.assertEqual(jn.interval, 5)

    def test_metadata_path(self):
        jn = MessageJanitor()
        self.assertIn("message_janitor", jn.metadata_path)


class TestMessageJanitorStartStop(unittest.TestCase):
    def test_start_sets_running(self):
        jn = MessageJanitor(interval_seconds=100)
        jn.start()
        try:
            self.assertTrue(jn.running)
            self.assertIsNotNone(jn._thread)
            self.assertTrue(jn._thread.is_alive())
        finally:
            jn.stop()

    def test_stop_clears_running(self):
        jn = MessageJanitor(interval_seconds=100)
        jn.start()
        jn.stop()
        self.assertFalse(jn.running)

    def test_start_idempotent(self):
        """Calling start() twice should not create two threads."""
        jn = MessageJanitor(interval_seconds=100)
        jn.start()
        first_thread = jn._thread
        jn.start()  # second call — should return early
        try:
            self.assertIs(jn._thread, first_thread)
        finally:
            jn.stop()

    def test_stop_without_start(self):
        """stop() when never started should not raise."""
        jn = MessageJanitor()
        jn.stop()  # _thread is None — should be safe


class TestMessageJanitorCleanup(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.db_path = os.path.join(self.tmp, "messages.db")
        _make_messages_db(self.db_path)
        # Override the module-level DB_PATH
        self._original_db = mj_module.DB_PATH
        mj_module.DB_PATH = self.db_path

    def tearDown(self):
        mj_module.DB_PATH = self._original_db

    def _insert(self, created_at, ttl=0, status="pending"):
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO messages (created_at, ttl, status) VALUES (?, ?, ?)",
            (created_at, ttl, status),
        )
        conn.commit()
        conn.close()

    def _count(self):
        conn = sqlite3.connect(self.db_path)
        n = conn.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
        conn.close()
        return n

    def test_cleanup_empty_db(self):
        jn = MessageJanitor()
        jn.cleanup()  # should not raise
        self.assertEqual(self._count(), 0)

    def test_cleanup_removes_expired_ttl(self):
        old = time.time() - 3600  # 1 hour ago
        self._insert(created_at=old, ttl=60, status="pending")  # expired
        self._insert(created_at=time.time(), ttl=60, status="pending")  # not expired
        jn = MessageJanitor()
        jn.cleanup()
        # The expired one should be gone
        remaining = self._count()
        self.assertEqual(remaining, 1)

    def test_cleanup_removes_dead_letters(self):
        old = time.time() - 25 * 3600  # 25 hours ago → dead letter
        self._insert(created_at=old, ttl=0, status="processed")
        jn = MessageJanitor()
        jn.cleanup()
        self.assertEqual(self._count(), 0)

    def test_cleanup_keeps_fresh_messages(self):
        now = time.time()
        self._insert(created_at=now, ttl=0, status="pending")
        jn = MessageJanitor()
        jn.cleanup()
        self.assertEqual(self._count(), 1)

    def test_cleanup_graceful_on_missing_db(self):
        mj_module.DB_PATH = os.path.join(self.tmp, "nonexistent_dir", "messages.db")
        jn = MessageJanitor()
        # Should not raise — handles OperationalError gracefully
        jn.cleanup()


class TestMessageJanitorMissingDB(unittest.TestCase):
    """When DB_PATH does not exist, cleanup must degrade gracefully."""

    def setUp(self):
        self._original_db = mj_module.DB_PATH
        mj_module.DB_PATH = "/nonexistent_path/messages.db"

    def tearDown(self):
        mj_module.DB_PATH = self._original_db

    def test_cleanup_no_raise(self):
        jn = MessageJanitor()
        jn.cleanup()  # must not raise


if __name__ == "__main__":
    unittest.main()
