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
# Test Persistence Provider ≡ Test
# 内涵 ≝ {Test, Persistence, Provider}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPersistenceProvider)}
# 功能 ⊢ {Test_Persistence, Persistence_Provider, Provider_Init}
# =============================================================================

"""
Tests for nucleus.Z_Microkernel.infrastructure.storage.persistence_provider
"""


import os
import shutil
import sqlite3
import tempfile
import threading
import time

import pytest

from nucleus.Z_Microkernel.infrastructure.storage.persistence_provider import (
    AsyncDBQueue,
    PersistenceProvider,
)


@pytest.fixture(autouse=True)
def reset_queues():
    """Reset async queues between tests."""
    PersistenceProvider.reset_queues()
    yield
    PersistenceProvider.reset_queues()


@pytest.fixture
def temp_db_path():
    """Provide temporary database path."""
    temp_dir = tempfile.mkdtemp()
    db_path = os.path.join(temp_dir, "test_persistence.db")
    yield db_path
    shutil.rmtree(temp_dir, ignore_errors=True)


class TestAsyncDBQueue:
    """Test AsyncDBQueue functionality."""

    @staticmethod
    def _wait_for_exception(
        callback, expected_exception, timeout: float = 1.0, interval: float = 0.05
    ):
        """Poll until callback raises the expected exception."""
        deadline = time.time() + timeout
        last_error = None

        while time.time() < deadline:
            try:
                callback()
            except expected_exception as exc:
                return exc
            except Exception as exc:  # noqa: BLE001
                last_error = exc
                break
            time.sleep(interval)

        if last_error is not None:
            raise last_error

        pytest.fail(f"{expected_exception.__name__} was not raised within {timeout}s")

    def test_init_creates_queue(self, temp_db_path):
        """Test queue initialization."""
        queue = AsyncDBQueue(temp_db_path)
        assert queue.db_path == temp_db_path
        assert queue.batch_size == 50
        assert queue.flush_interval == 1.0
        queue.shutdown()

    def test_init_with_custom_params(self, temp_db_path):
        """Test initialization with custom parameters."""
        queue = AsyncDBQueue(temp_db_path, batch_size=10, flush_interval=0.5)
        assert queue.batch_size == 10
        assert queue.flush_interval == 0.5
        queue.shutdown()

    def test_execute_async_adds_to_queue(self, temp_db_path):
        """Test that execute_async adds tasks to queue."""
        queue = AsyncDBQueue(temp_db_path, batch_size=5, flush_interval=0.1)

        conn = sqlite3.connect(temp_db_path)
        conn.execute("CREATE TABLE test (id INTEGER)")
        conn.close()

        # Add tasks
        for i in range(3):
            queue.execute_async("INSERT INTO test VALUES (?)", (i,))

        # Wait for processing
        time.sleep(0.3)
        queue.shutdown()

    def test_batch_processing(self, temp_db_path):
        """Test batch processing of multiple tasks."""
        queue = AsyncDBQueue(temp_db_path, batch_size=3, flush_interval=0.1)

        # Create table first
        conn = sqlite3.connect(temp_db_path)
        conn.execute("CREATE TABLE test (id INTEGER)")
        conn.close()

        # Add more tasks than batch_size
        for i in range(10):
            queue.execute_async("INSERT INTO test VALUES (?)", (i,))

        # Wait for batch processing
        time.sleep(0.5)

        # Verify data written
        conn = sqlite3.connect(temp_db_path)
        cursor = conn.execute("SELECT COUNT(*) FROM test")
        count = cursor.fetchone()[0]
        conn.close()

        assert count == 10
        queue.shutdown()

    def test_concurrent_writes(self, temp_db_path):
        """Test concurrent write operations."""
        # Create table first
        conn = sqlite3.connect(temp_db_path)
        conn.execute("CREATE TABLE test (id INTEGER)")
        conn.close()

        queue = AsyncDBQueue(temp_db_path, batch_size=20, flush_interval=0.2)
        errors = []

        def write_tasks(thread_id):
            try:
                for i in range(5):
                    queue.execute_async("INSERT INTO test VALUES (?)", (f"{thread_id}_{i}",))
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=write_tasks, args=(i,)) for i in range(3)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        time.sleep(0.5)

        assert len(errors) == 0
        queue.shutdown()

    def test_shutdown_multiple_times(self, temp_db_path):
        """Test that multiple shutdowns don't cause errors."""
        queue = AsyncDBQueue(temp_db_path)
        queue.shutdown()
        queue.shutdown()  # Should not raise

    def test_flush_failure_is_surfaced(self, temp_db_path):
        """Test flush failure is surfaced to producers and shutdown."""
        queue = AsyncDBQueue(temp_db_path, batch_size=1, flush_interval=0.05)

        queue.execute_async("INSERT INTO missing_table VALUES (?)", (1,))

        producer_error = self._wait_for_exception(
            lambda: queue.execute_async("INSERT INTO missing_table VALUES (?)", (2,)),
            RuntimeError,
        )
        assert "flush failed" in str(producer_error).lower()

        with pytest.raises(RuntimeError, match="flush failed"):
            queue.shutdown()


class TestPersistenceProvider:
    """Test PersistenceProvider static API."""

    def test_get_connection(self, temp_db_path):
        """Test getting database connection."""
        conn = PersistenceProvider.get_connection(temp_db_path)
        assert conn is not None
        conn.close()

    def test_get_connection_with_timeout(self, temp_db_path):
        """Test getting connection with custom timeout."""
        conn = PersistenceProvider.get_connection(temp_db_path, timeout=5.0)
        assert conn is not None
        conn.close()

    def test_get_relational_provider(self, temp_db_path):
        """Test getting relational provider."""
        provider = PersistenceProvider.get_relational_provider(temp_db_path)
        assert provider is not None
        assert hasattr(provider, "execute")
        assert hasattr(provider, "query")

    def test_get_blob_provider(self):
        """Test getting blob provider."""
        temp_dir = tempfile.mkdtemp()
        try:
            provider = PersistenceProvider.get_blob_provider(temp_dir)
            assert provider is not None
            # Check it has blob storage capabilities
            assert hasattr(provider, "store_path") or hasattr(provider, "base_dir")
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_get_async_queue(self, temp_db_path):
        """Test getting async queue."""
        queue1 = PersistenceProvider.get_async_queue(temp_db_path)
        queue2 = PersistenceProvider.get_async_queue(temp_db_path)

        # Should return same instance for same path
        assert queue1 is queue2

        queue1.shutdown()

    def test_get_async_queue_different_paths(self, temp_db_path):
        """Test that different paths get different queues."""
        temp_dir = tempfile.mkdtemp()
        try:
            path1 = os.path.join(temp_dir, "test1.db")
            path2 = os.path.join(temp_dir, "test2.db")

            queue1 = PersistenceProvider.get_async_queue(path1)
            queue2 = PersistenceProvider.get_async_queue(path2)

            assert queue1 is not queue2
            assert queue1.db_path != queue2.db_path

            queue1.shutdown()
            queue2.shutdown()
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_initialize_db(self, temp_db_path):
        """Test database initialization with schema."""
        schema_sql = """
        CREATE TABLE test_table (
            id INTEGER PRIMARY KEY,
            name TEXT
        );
        """

        PersistenceProvider.initialize_db(temp_db_path, schema_sql)

        # Verify table exists
        conn = sqlite3.connect(temp_db_path)
        cursor = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='test_table'"
        )
        result = cursor.fetchone()
        conn.close()

        assert result is not None

    def test_reset_queues(self, temp_db_path):
        """Test resetting all async queues."""
        # Create queues
        queue1 = PersistenceProvider.get_async_queue(temp_db_path)

        # Reset
        PersistenceProvider.reset_queues()

        # Get new queue should be fresh instance
        queue2 = PersistenceProvider.get_async_queue(temp_db_path)

        assert queue1 is not queue2

        queue2.shutdown()

    def test_concurrent_queue_access(self, temp_db_path):
        """Test concurrent access to async queues."""
        errors = []

        def get_queue(thread_id):
            try:
                queue = PersistenceProvider.get_async_queue(temp_db_path)
                assert queue is not None
            except Exception as e:  # noqa: BLE001
                errors.append(e)

        threads = [threading.Thread(target=get_queue, args=(i,)) for i in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        # Clean up
        PersistenceProvider.reset_queues()

        assert len(errors) == 0
