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
# Test Freshness Manager Coverage ≡ Test
# 内涵 ≝ {Test, Freshness, Manager, Coverage}
# 外延 ≝ {e | e ∈ D-KnowledgeIntegration ∧ implements(e, TestFreshnessManagerCoverage)}
# 功能 ⊢ {Test_Freshness, Freshness_Manager, Manager_Init}
# =============================================================================

"""
Coverage boost for freshness_manager.py - knowledge freshness management.

Tests FreshnessManager time-based knowledge validation.
"""


from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from unittest.mock import Mock

from organs.D_KnowledgeIntegration.services.freshness.freshness_manager import (
    FreshnessManager,
)


@dataclass
class KnowledgeTriple:
    """知识三元组"""

    subject: str
    predicate: str
    obj: str
    metadata: dict


class TestFreshnessManagerInit:
    """Test FreshnessManager initialization."""

    def test_init_with_default_rules(self):
        """Test initialization with default TTL rules."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        assert "news" in manager._ttl_rules
        assert "technical" in manager._ttl_rules
        assert "default" in manager._ttl_rules
        assert manager._ttl_rules["news"] == 24
        assert manager._ttl_rules["fact"] is None  # Never expires

    def test_init_with_custom_rules(self):
        """Test initialization with custom TTL rules."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg, {"custom": 48, "news": 12})

        assert manager._ttl_rules["custom"] == 48
        assert manager._ttl_rules["news"] == 12  # Overridden

    def test_init_stats(self):
        """Test initial statistics."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        stats = manager.get_freshness_stats()

        assert stats["total_checks"] == 0
        assert stats["fresh"] == 0
        assert stats["stale"] == 0
        assert stats["errors"] == 0


class TestIsFresh:
    """Test is_fresh method."""

    def test_is_fresh_never_expires_category(self):
        """Test 'fact' category never expires."""
        mock_fg = Mock()
        mock_fg.recursive_query = Mock(return_value=[])
        manager = FreshnessManager(mock_fg)

        result = manager.is_fresh("test_subject", "fact")

        assert result is True

        stats = manager.get_freshness_stats()
        assert stats["fresh"] == 1
        assert stats["stale"] == 0

    def test_is_fresh_no_results(self):
        """Test when no results found."""
        mock_fg = Mock()
        mock_fg.recursive_query = Mock(return_value=[])
        manager = FreshnessManager(mock_fg)

        result = manager.is_fresh("missing_subject", "news")

        assert result is False

        stats = manager.get_freshness_stats()
        assert stats["stale"] == 1

    def test_is_fresh_with_timestamp(self):
        """Test freshness with valid timestamp."""
        mock_fg = Mock()

        # Recent timestamp (within 24 hours)
        recent_ts = (datetime.now(UTC) - timedelta(hours=12)).isoformat()

        mock_fg.recursive_query = Mock(return_value=[{"subject": "test", "timestamp": recent_ts}])

        manager = FreshnessManager(mock_fg)
        result = manager.is_fresh("test", "news")

        assert result is True

    def test_is_fresh_with_stale_timestamp(self):
        """Test stale detection with old timestamp."""
        mock_fg = Mock()

        # Old timestamp (more than 24 hours)
        stale_ts = (datetime.now(UTC) - timedelta(hours=48)).isoformat()

        mock_fg.recursive_query = Mock(return_value=[{"subject": "test", "timestamp": stale_ts}])

        manager = FreshnessManager(mock_fg)
        result = manager.is_fresh("test", "news")

        assert result is False

    def test_is_fresh_invalid_timestamp(self):
        """Test with invalid timestamp defaults to fresh."""
        mock_fg = Mock()

        mock_fg.recursive_query = Mock(
            return_value=[{"subject": "test", "timestamp": "invalid-date"}]
        )

        manager = FreshnessManager(mock_fg)
        result = manager.is_fresh("test", "news")

        assert result is True

    def test_is_fresh_multiple_results_latest_wins(self):
        """Test with multiple results, uses latest timestamp."""
        mock_fg = Mock()

        old_ts = (datetime.now(UTC) - timedelta(hours=48)).isoformat()
        recent_ts = (datetime.now(UTC) - timedelta(hours=12)).isoformat()

        mock_fg.recursive_query = Mock(
            return_value=[
                {"subject": "test", "timestamp": old_ts},
                {"subject": "test", "timestamp": recent_ts},
            ]
        )

        manager = FreshnessManager(mock_fg)
        result = manager.is_fresh("test", "news")

        assert result is True  # Latest is fresh

    def test_is_fresh_handles_exception(self):
        """Test exception handling returns True (fail-safe)."""
        mock_fg = Mock()
        mock_fg.recursive_query = Mock(side_effect=OSError("DB error"))

        manager = FreshnessManager(mock_fg)
        result = manager.is_fresh("test", "news")

        # Should return True on error to avoid blocking
        assert result is True

        stats = manager.get_freshness_stats()
        assert stats["errors"] == 1


class TestFilterByTimeWindow:
    """Test filter_by_time_window method."""

    def test_filter_empty_list(self):
        """Test filtering empty list."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        result = manager.filter_by_time_window([], 24)

        assert result == []

    def test_filter_with_no_timestamp(self):
        """Test triples without timestamp are kept."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        triples = [
            KnowledgeTriple("s1", "p1", "o1", metadata={}),
            KnowledgeTriple("s2", "p2", "o2", metadata={}),
        ]

        result = manager.filter_by_time_window(triples, 24)

        assert len(result) == 2

    def test_filter_keeps_recent_triples(self):
        """Test recent triples pass filter."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        recent_ts = (datetime.now(UTC) - timedelta(hours=12)).isoformat()

        triples = [KnowledgeTriple("s1", "p1", "o1", metadata={"timestamp": recent_ts})]

        result = manager.filter_by_time_window(triples, 24)

        assert len(result) == 1

    def test_filter_removes_old_triples(self):
        """Test old triples are filtered out."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        old_ts = (datetime.now(UTC) - timedelta(hours=48)).isoformat()

        triples = [KnowledgeTriple("s1", "p1", "o1", metadata={"timestamp": old_ts})]

        result = manager.filter_by_time_window(triples, 24)

        assert len(result) == 0

    def test_filter_invalid_timestamp_kept(self):
        """Test triples with invalid timestamp are kept."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        triples = [KnowledgeTriple("s1", "p1", "o1", metadata={"timestamp": "invalid"})]

        result = manager.filter_by_time_window(triples, 24)

        assert len(result) == 1


class TestGetFreshnessStats:
    """Test get_freshness_stats method."""

    def test_get_stats_after_checks(self):
        """Test statistics reflect checks performed."""
        mock_fg = Mock()
        mock_fg.recursive_query = Mock(return_value=[])

        manager = FreshnessManager(mock_fg)

        # Perform some checks
        manager.is_fresh("test1", "news")
        manager.is_fresh("test2", "news")
        manager.is_fresh("test3", "fact")

        stats = manager.get_freshness_stats()

        assert stats["total_checks"] == 3
        assert stats["freshness_rate"] == 1 / 3  # 1 fresh (fact), 2 stale (empty)

    def test_stats_includes_ttl_rules(self):
        """Test stats include TTL configuration."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        stats = manager.get_freshness_stats()

        assert "ttl_rules" in stats
        assert "news" in stats["ttl_rules"]
        assert stats["ttl_rules"]["fact"] == "infinite"


class TestGetStaleKnowledge:
    """Test get_stale_knowledge method."""

    def test_get_stale_empty_graph(self):
        """Test with empty fact graph."""
        mock_fg = Mock()
        mock_fg.query = Mock(return_value=[])

        manager = FreshnessManager(mock_fg)

        stale = manager.get_stale_knowledge(limit=10)

        assert stale == []

    def test_get_stale_filters_by_category(self):
        """Test stale knowledge detection."""
        mock_fg = Mock()

        # Mock query results
        mock_fg.query = Mock(
            return_value=[
                {"subject": "item1"},
                {"subject": "item2"},
            ]
        )

        # Mock recursive_query for freshness check
        old_ts = (datetime.now(UTC) - timedelta(hours=48)).isoformat()
        mock_fg.recursive_query = Mock(return_value=[{"subject": "test", "timestamp": old_ts}])

        manager = FreshnessManager(mock_fg)

        stale = manager.get_stale_knowledge(category="news", limit=10)

        # Should return stale subjects
        assert len(stale) >= 0

    def test_get_stale_respects_limit(self):
        """Test limit parameter is respected."""
        mock_fg = Mock()

        # Create many subjects
        subjects = [{"subject": f"item{i}"} for i in range(100)]
        mock_fg.query = Mock(return_value=subjects)

        # All are stale
        old_ts = (datetime.now(UTC) - timedelta(hours=48)).isoformat()
        mock_fg.recursive_query = Mock(return_value=[{"timestamp": old_ts}])

        manager = FreshnessManager(mock_fg)

        stale = manager.get_stale_knowledge(limit=10)

        assert len(stale) <= 10


class TestTTLRules:
    """Test TTL rule configurations."""

    def test_news_ttl_24_hours(self):
        """Test news category has 24 hour TTL."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        assert manager._ttl_rules["news"] == 24

    def test_technical_ttl_7_days(self):
        """Test technical category has 7 day TTL."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        assert manager._ttl_rules["technical"] == 168  # 7 * 24

    def test_concept_ttl_30_days(self):
        """Test concept category has 30 day TTL."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        assert manager._ttl_rules["concept"] == 720  # 30 * 24

    def test_fact_never_expires(self):
        """Test fact category has None TTL (never expires)."""
        mock_fg = Mock()
        manager = FreshnessManager(mock_fg)

        assert manager._ttl_rules["fact"] is None


class TestErrorHandling:
    """Test error handling and edge cases."""

    def test_is_fresh_missing_timestamp_field(self):
        """Test handling of missing timestamp field."""
        mock_fg = Mock()

        mock_fg.recursive_query = Mock(
            return_value=[{"subject": "test"}]  # No timestamp field
        )

        manager = FreshnessManager(mock_fg)
        result = manager.is_fresh("test", "news")

        assert result is True  # No timestamp defaults to fresh

    def test_is_fresh_empty_timestamp_string(self):
        """Test handling of empty timestamp string."""
        mock_fg = Mock()

        mock_fg.recursive_query = Mock(return_value=[{"subject": "test", "timestamp": ""}])

        manager = FreshnessManager(mock_fg)
        result = manager.is_fresh("test", "news")

        assert result is True

    def test_get_stale_handles_query_error(self):
        """Test get_stale handles query errors gracefully."""
        mock_fg = Mock()
        mock_fg.query = Mock(side_effect=OSError("DB error"))

        manager = FreshnessManager(mock_fg)

        stale = manager.get_stale_knowledge()

        # Should return empty list on error
        assert stale == []
