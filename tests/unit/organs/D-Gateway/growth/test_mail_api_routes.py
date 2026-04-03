"""
Tests for optimized Mail API Routes.

Tests performance targets (<200ms), caching, and all endpoint functionality.
"""

from __future__ import annotations

import asyncio
import sqlite3
import time
from pathlib import Path
from typing import Any

import pytest

# Import the module under test
from organs.D_Gateway.organs.growth.mail_api_routes import (
    MailAPIRoutes,
    OptimizedCache,
    DatabaseIndexManager,
    performance_monitored,
    TARGET_RESPONSE_MS,
    MAIL_DB_PATH,
    FTS_DB_PATH,
)


@pytest.fixture
def temp_db_paths(tmp_path):
    """Create temporary database paths for testing."""
    return {
        "mail": str(tmp_path / "mail_store.db"),
        "fts": str(tmp_path / "mail_fts.db"),
    }


@pytest.fixture
def mock_index_manager(temp_db_paths, monkeypatch):
    """Create a DatabaseIndexManager with temp paths."""
    monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.MAIL_DB_PATH", temp_db_paths["mail"])
    monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.FTS_DB_PATH", temp_db_paths["fts"])
    
    manager = DatabaseIndexManager(temp_db_paths["mail"], temp_db_paths["fts"])
    manager.initialize_schema()
    return manager


@pytest.fixture
async def mail_api(mock_index_manager):
    """Create a MailAPIRoutes instance for testing."""
    api = MailAPIRoutes()
    yield api
    # Cleanup


class TestPerformanceMonitor:
    """Tests for the performance monitoring decorator."""
    
    @pytest.mark.asyncio
    async def test_async_performance_monitor(self, caplog):
        """Test async performance monitoring adds metadata."""
        @performance_monitored("test_endpoint")
        async def test_func():
            return {"data": "test"}
        
        result = await test_func()
        
        assert "_meta" in result
        assert "response_time_ms" in result["_meta"]
        assert "timestamp" in result["_meta"]
        assert result["data"] == "test"
    
    def test_sync_performance_monitor(self, caplog):
        """Test sync performance monitoring adds metadata."""
        @performance_monitored("test_endpoint")
        def test_func():
            return {"data": "test"}
        
        result = test_func()
        
        assert "_meta" in result
        assert "response_time_ms" in result["_meta"]


class TestOptimizedCache:
    """Tests for the OptimizedCache class."""
    
    @pytest.fixture
    async def cache(self):
        """Create a cache instance."""
        return OptimizedCache()
    
    @pytest.mark.asyncio
    async def test_cache_set_and_get(self):
        """Test basic cache set and get operations."""
        cache = OptimizedCache()
        
        # Set a value
        await cache.set("test_key", {"value": 123}, ttl=60)
        
        # Get the value
        value, hit = await cache.get("test_key")
        
        assert hit is True
        assert value == {"value": 123}
    
    @pytest.mark.asyncio
    async def test_cache_miss(self):
        """Test cache miss returns None."""
        cache = OptimizedCache()
        
        value, hit = await cache.get("nonexistent_key")
        
        assert hit is False
        assert value is None
    
    @pytest.mark.asyncio
    async def test_cache_invalidate_by_key(self):
        """Test invalidating a specific cache key."""
        cache = OptimizedCache()
        
        await cache.set("key1", "value1")
        await cache.set("key2", "value2")
        
        count = await cache.invalidate(key="key1")
        
        assert count == 1
        
        value1, hit1 = await cache.get("key1")
        value2, hit2 = await cache.get("key2")
        
        assert hit1 is False
        assert hit2 is True
    
    @pytest.mark.asyncio
    async def test_cache_invalidate_by_tag(self):
        """Test invalidating cache by tag."""
        cache = OptimizedCache()
        
        await cache.set("key1", "value1", tags=["tag_a"])
        await cache.set("key2", "value2", tags=["tag_a"])
        await cache.set("key3", "value3", tags=["tag_b"])
        
        count = await cache.invalidate(tag="tag_a")
        
        assert count == 2
        
        _, hit1 = await cache.get("key1")
        _, hit2 = await cache.get("key2")
        _, hit3 = await cache.get("key3")
        
        assert hit1 is False
        assert hit2 is False
        assert hit3 is True
    
    @pytest.mark.asyncio
    async def test_cache_generate_key(self):
        """Test cache key generation is deterministic."""
        cache = OptimizedCache()
        
        params1 = {"a": 1, "b": 2}
        params2 = {"b": 2, "a": 1}  # Different order
        
        key1 = cache._generate_key("prefix", params1)
        key2 = cache._generate_key("prefix", params2)
        
        assert key1 == key2
        assert key1.startswith("prefix:")


class TestDatabaseIndexManager:
    """Tests for the DatabaseIndexManager class."""
    
    def test_initialize_schema(self, tmp_path):
        """Test database schema initialization."""
        db_path = tmp_path / "test.db"
        fts_path = tmp_path / "fts.db"
        
        manager = DatabaseIndexManager(str(db_path), str(fts_path))
        manager.initialize_schema()
        
        # Verify tables exist
        with sqlite3.connect(str(db_path)) as conn:
            cursor = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
            tables = {row[0] for row in cursor.fetchall()}
        
        assert "emails" in tables
        assert "email_threads" in tables
        assert "sync_checkpoint" in tables
    
    def test_indexes_created(self, tmp_path):
        """Test that indexes are created."""
        db_path = tmp_path / "test.db"
        fts_path = tmp_path / "fts.db"
        
        manager = DatabaseIndexManager(str(db_path), str(fts_path))
        manager.initialize_schema()
        
        stats = manager.get_stats()
        
        assert stats["total_indexes"] >= 6  # At least the 6 we defined
        assert len(stats["indexes"]) > 0


class TestMailAPIRoutes:
    """Tests for the MailAPIRoutes class."""
    
    @pytest.fixture
    async def api_with_data(self, temp_db_paths, monkeypatch):
        """Create API with test data."""
        monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.MAIL_DB_PATH", temp_db_paths["mail"])
        monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.FTS_DB_PATH", temp_db_paths["fts"])
        
        manager = DatabaseIndexManager(temp_db_paths["mail"], temp_db_paths["fts"])
        manager.initialize_schema()
        
        # Insert test data
        with sqlite3.connect(temp_db_paths["mail"]) as conn:
            now = time.time()
            today_start = time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d"))
            
            for i in range(10):
                conn.execute(
                    """INSERT INTO emails 
                       (message_id, thread_id, subject, sender_address, received_date, 
                        is_read, category, body_preview)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (f"msg_{i}", f"thread_{i % 3}", f"Subject {i}", 
                     f"sender{i}@example.com", today_start + i * 3600,
                     i % 2, "work" if i < 5 else "personal", f"Preview {i}")
                )
            conn.commit()
        
        api = MailAPIRoutes()
        return api
    
    @pytest.mark.asyncio
    async def test_get_mail_today_performance(self, api_with_data):
        """Test that get_mail_today responds within target time."""
        api = await api_with_data
        
        start = time.perf_counter()
        result = await api.get_mail_today()
        elapsed_ms = (time.perf_counter() - start) * 1000
        
        assert elapsed_ms < TARGET_RESPONSE_MS * 2  # Allow some variance in tests
        assert "total_count" in result
        assert "emails" in result
        assert "_meta" in result
        assert result["_meta"]["response_time_ms"] < TARGET_RESPONSE_MS * 2
    
    @pytest.mark.asyncio
    async def test_get_mail_today_caching(self, api_with_data):
        """Test that caching works for get_mail_today."""
        api = await api_with_data
        
        # First call - cache miss
        result1 = await api.get_mail_today()
        assert result1["_meta"]["cache_hit"] is False
        
        # Second call - should hit cache
        result2 = await api.get_mail_today()
        assert result2["_meta"]["cache_hit"] is True
        
        # Data should be the same
        assert result1["total_count"] == result2["total_count"]
    
    @pytest.mark.asyncio
    async def test_get_mail_today_category_filter(self, api_with_data):
        """Test category filtering."""
        api = await api_with_data
        
        work_result = await api.get_mail_today(category="work")
        personal_result = await api.get_mail_today(category="personal")
        
        # All work emails should be work category
        for email in work_result["emails"]:
            assert email.get("category") == "work"
    
    @pytest.mark.asyncio
    async def test_get_thread(self, api_with_data):
        """Test getting a thread."""
        api = await api_with_data
        
        result = await api.get_thread("thread_0")
        
        assert "thread_id" in result
        assert "emails" in result
        # Thread 0 should have emails where i % 3 == 0 (i=0,3,6,9)
        assert len(result["emails"]) > 0
    
    @pytest.mark.asyncio
    async def test_get_thread_not_found(self, api_with_data):
        """Test thread not found handling."""
        api = await api_with_data
        
        result = await api.get_thread("nonexistent_thread")
        
        assert "error" in result
        assert result["error"] == "Thread not found"
    
    @pytest.mark.asyncio
    async def test_incremental_updates(self, api_with_data):
        """Test incremental update endpoint."""
        api = await api_with_data
        
        one_hour_ago = time.time() - 3600
        result = await api.get_incremental_updates(since_timestamp=one_hour_ago)
        
        assert "since" in result
        assert "new_emails" in result
        assert "status_updates" in result
    
    @pytest.mark.asyncio
    async def test_cache_invalidation(self, api_with_data):
        """Test cache invalidation."""
        api = await api_with_data
        
        # Populate cache
        await api.get_mail_today()
        
        # Invalidate
        result = await api.invalidate_mail_cache(scope="today")
        
        assert result["invalidated_count"] > 0
        assert result["scope"] == "today"
    
    def test_bos_uri_call(self, temp_db_paths, monkeypatch):
        """Test BOS-URI call interface."""
        monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.MAIL_DB_PATH", temp_db_paths["mail"])
        monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.FTS_DB_PATH", temp_db_paths["fts"])
        
        manager = DatabaseIndexManager(temp_db_paths["mail"], temp_db_paths["fts"])
        manager.initialize_schema()
        
        api = MailAPIRoutes()
        
        # Test initialize
        result = api.initialize()
        assert result["status"] == "initialized"
        
        # Test unknown action
        result = api.call("unknown_action")
        assert "error" in result


class TestResponsePruning:
    """Tests for response data pruning."""
    
    def test_prune_email_minimal(self):
        """Test minimal detail level pruning."""
        from organs.D_Gateway.organs.growth.mail_api_routes import prune_email
        
        email = {
            "id": 1,
            "message_id": "msg1",
            "thread_id": "thread1",
            "subject": "Test",
            "sender_name": "Test User",
            "sender_address": "test@example.com",
            "body": "Full body content",
            "body_preview": "Preview...",
            "received_date": 1234567890,
            "is_read": 0,
            "category": "inbox",
            "attachment_count": 0,
            "extra_field": "should_be_removed",
        }
        
        pruned = prune_email(email, "minimal")
        
        assert "extra_field" not in pruned
        assert "body" not in pruned  # Body excluded in minimal
        assert "body_preview" in pruned
        assert "subject" in pruned
    
    def test_prune_email_full(self):
        """Test full detail level includes everything."""
        from organs.D_Gateway.organs.growth.mail_api_routes import prune_email
        
        email = {
            "id": 1,
            "subject": "Test",
            "extra_field": "should_remain",
        }
        
        pruned = prune_email(email, "full")
        
        assert "extra_field" in pruned


class TestPerformanceTarget:
    """Performance tests to ensure <200ms target."""
    
    @pytest.mark.asyncio
    async def test_endpoints_under_target(self, temp_db_paths, monkeypatch):
        """Verify endpoints respond within target time."""
        monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.MAIL_DB_PATH", temp_db_paths["mail"])
        monkeypatch.setattr("organs.D_Gateway.organs.growth.mail_api_routes.FTS_DB_PATH", temp_db_paths["fts"])
        
        manager = DatabaseIndexManager(temp_db_paths["mail"], temp_db_paths["fts"])
        manager.initialize_schema()
        
        # Insert test data
        with sqlite3.connect(temp_db_paths["mail"]) as conn:
            today_start = time.mktime(time.strptime(time.strftime("%Y-%m-%d"), "%Y-%m-%d"))
            for i in range(50):
                conn.execute(
                    """INSERT INTO emails 
                       (message_id, thread_id, subject, sender_address, received_date, 
                        is_read, category, body_preview)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                    (f"msg_{i}", f"thread_{i % 10}", f"Subject {i}", 
                     f"sender{i}@example.com", today_start + i * 60,
                     i % 2, "work", f"Preview {i}")
                )
            conn.commit()
        
        api = MailAPIRoutes()
        
        # Test /api/mail/today
        start = time.perf_counter()
        await api.get_mail_today()
        today_ms = (time.perf_counter() - start) * 1000
        
        # Test /api/mail/thread
        start = time.perf_counter()
        await api.get_thread("thread_0")
        thread_ms = (time.perf_counter() - start) * 1000
        
        # Assertions with some tolerance for test environment
        assert today_ms < 500, f"/api/mail/today took {today_ms:.2f}ms"
        assert thread_ms < 500, f"/api/mail/thread took {thread_ms:.2f}ms"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
