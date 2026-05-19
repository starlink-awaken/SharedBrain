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
# Test D Memory Context Compressor ≡ Test
# 内涵 ≝ {Test, D, Memory, Context, Compressor}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestDMemoryContextCompressor)}
# 功能 ⊢ {Test_D, D_Memory, Memory_Init}
# =============================================================================

# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
"""Tests for organs.D_Memory.organs.context_compressor."""


import pytest

from organs.D_Memory.organs.context_compressor import (
    ContextCompressor,
    MemoryEntry,
    _estimate_tokens,
)

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
NOW = 1_700_000_000.0  # fixed reference timestamp


def _entry(
    content: str = "hello world",
    age: float = 0.0,
    access_count: int = 0,
    tags: list[str] | None = None,
) -> MemoryEntry:
    """Build a ``MemoryEntry`` with *age* seconds before ``NOW``."""
    return MemoryEntry(
        content=content,
        timestamp=NOW - age,
        access_count=access_count,
        tags=tags or [],
    )


@pytest.fixture
def cc() -> ContextCompressor:
    return ContextCompressor()


# ---------------------------------------------------------------------------
# _estimate_tokens
# ---------------------------------------------------------------------------
class TestEstimateTokens:
    def test_empty_string(self) -> None:
        assert _estimate_tokens("") == 0

    def test_single_word(self) -> None:
        assert _estimate_tokens("hello") == 1

    def test_multiple_words(self) -> None:
        assert _estimate_tokens("one two three") == 3


# ---------------------------------------------------------------------------
# MemoryEntry
# ---------------------------------------------------------------------------
class TestMemoryEntry:
    def test_auto_token_count(self) -> None:
        e = MemoryEntry(content="a b c d")
        assert e.token_count == 4

    def test_explicit_token_count_honoured(self) -> None:
        e = MemoryEntry(content="a b c d", token_count=99)
        assert e.token_count == 99

    def test_zero_token_count_recomputed(self) -> None:
        e = MemoryEntry(content="a b c d", token_count=0)
        assert e.token_count == 4


# ---------------------------------------------------------------------------
# classify_temperature
# ---------------------------------------------------------------------------
class TestClassifyTemperature:
    def test_recent_entry_is_hot(self, cc: ContextCompressor) -> None:
        e = _entry(age=60.0)  # 1 min old
        assert cc.classify_temperature(e, NOW) == "hot"

    def test_medium_age_is_warm(self, cc: ContextCompressor) -> None:
        e = _entry(age=600.0)  # 10 min old
        assert cc.classify_temperature(e, NOW) == "warm"

    def test_old_entry_is_cold(self, cc: ContextCompressor) -> None:
        e = _entry(age=7200.0)  # 2 h old
        assert cc.classify_temperature(e, NOW) == "cold"

    def test_high_access_promotes_to_hot(self, cc: ContextCompressor) -> None:
        e = _entry(age=7200.0, access_count=5)
        assert cc.classify_temperature(e, NOW) == "hot"

    def test_boundary_hot_warm(self, cc: ContextCompressor) -> None:
        # exactly at hot boundary → still hot
        e = _entry(age=300.0)
        assert cc.classify_temperature(e, NOW) == "hot"

    def test_boundary_warm_cold(self, cc: ContextCompressor) -> None:
        # exactly at warm boundary → still warm
        e = _entry(age=1800.0)
        assert cc.classify_temperature(e, NOW) == "warm"

    def test_just_past_warm_is_cold(self, cc: ContextCompressor) -> None:
        e = _entry(age=1800.1)
        assert cc.classify_temperature(e, NOW) == "cold"


# ---------------------------------------------------------------------------
# summarize_batch
# ---------------------------------------------------------------------------
class TestSummarizeBatch:
    def test_empty_list(self, cc: ContextCompressor) -> None:
        result = cc.summarize_batch([])
        assert result.content == ""
        assert "compressed-summary" in result.tags

    def test_single_entry_returns_same(self, cc: ContextCompressor) -> None:
        e = _entry(content="only one")
        result = cc.summarize_batch([e])
        assert result is e

    def test_merges_content(self, cc: ContextCompressor) -> None:
        entries = [_entry(content="alpha"), _entry(content="beta")]
        result = cc.summarize_batch(entries)
        assert result.content.startswith("[summary]")
        assert "alpha" in result.content
        assert "beta" in result.content

    def test_preserves_newest_timestamp(self, cc: ContextCompressor) -> None:
        entries = [_entry(content="old", age=100.0), _entry(content="new", age=10.0)]
        result = cc.summarize_batch(entries)
        assert result.timestamp == NOW - 10.0

    def test_unions_tags(self, cc: ContextCompressor) -> None:
        entries = [
            _entry(content="a", tags=["x", "y"]),
            _entry(content="b", tags=["y", "z"]),
        ]
        result = cc.summarize_batch(entries)
        assert "x" in result.tags
        assert "y" in result.tags
        assert "z" in result.tags
        assert "compressed-summary" in result.tags

    def test_sums_access_count(self, cc: ContextCompressor) -> None:
        entries = [
            _entry(content="a", access_count=2),
            _entry(content="b", access_count=3),
        ]
        result = cc.summarize_batch(entries)
        assert result.access_count == 5

    def test_token_count_recomputed(self, cc: ContextCompressor) -> None:
        entries = [_entry(content="one two"), _entry(content="three four")]
        result = cc.summarize_batch(entries)
        assert result.token_count == _estimate_tokens(result.content)


# ---------------------------------------------------------------------------
# evict_cold
# ---------------------------------------------------------------------------
class TestEvictCold:
    def test_keeps_recent(self, cc: ContextCompressor) -> None:
        entries = [_entry(age=10.0)]
        kept, evicted = cc.evict_cold(entries, threshold=60.0, now=NOW)
        assert len(kept) == 1
        assert len(evicted) == 0

    def test_evicts_old(self, cc: ContextCompressor) -> None:
        entries = [_entry(age=7200.0)]
        kept, evicted = cc.evict_cold(entries, threshold=3600.0, now=NOW)
        assert len(kept) == 0
        assert len(evicted) == 1

    def test_high_access_prevents_eviction(self, cc: ContextCompressor) -> None:
        entries = [_entry(age=7200.0, access_count=5)]
        kept, evicted = cc.evict_cold(entries, threshold=3600.0, now=NOW)
        assert len(kept) == 1
        assert len(evicted) == 0

    def test_mixed_entries(self, cc: ContextCompressor) -> None:
        entries = [
            _entry(content="recent", age=10.0),
            _entry(content="old-but-popular", age=7200.0, access_count=10),
            _entry(content="old-and-stale", age=7200.0, access_count=0),
        ]
        kept, evicted = cc.evict_cold(entries, threshold=3600.0, now=NOW)
        assert len(kept) == 2
        assert len(evicted) == 1
        assert evicted[0].content == "old-and-stale"

    def test_empty_list(self, cc: ContextCompressor) -> None:
        kept, evicted = cc.evict_cold([], threshold=100.0, now=NOW)
        assert kept == []
        assert evicted == []


# ---------------------------------------------------------------------------
# compress
# ---------------------------------------------------------------------------
class TestCompress:
    def test_empty_list(self, cc: ContextCompressor) -> None:
        assert cc.compress([], token_budget=100, now=NOW) == []

    def test_single_hot_entry_fits(self, cc: ContextCompressor) -> None:
        entries = [_entry(content="short", age=10.0)]
        result = cc.compress(entries, token_budget=100, now=NOW)
        assert len(result) == 1
        assert result[0].content == "short"

    def test_cold_entries_dropped(self, cc: ContextCompressor) -> None:
        entries = [
            _entry(content="hot item", age=10.0),
            _entry(content="cold item", age=7200.0),
        ]
        result = cc.compress(entries, token_budget=100, now=NOW)
        contents = [e.content for e in result]
        assert "hot item" in contents
        assert "cold item" not in contents

    def test_warm_entries_summarised(self, cc: ContextCompressor) -> None:
        entries = [
            _entry(content="warm one", age=600.0),
            _entry(content="warm two", age=900.0),
        ]
        result = cc.compress(entries, token_budget=100, now=NOW)
        assert any("[summary]" in e.content for e in result)

    def test_budget_respected(self, cc: ContextCompressor) -> None:
        # 5 hot entries × 3 tokens each = 15 tokens; budget = 10
        entries = [_entry(content="aaa bbb ccc", age=float(i)) for i in range(5)]
        result = cc.compress(entries, token_budget=10, now=NOW)
        total = sum(e.token_count for e in result)
        assert total <= 10

    def test_all_entries_over_budget(self, cc: ContextCompressor) -> None:
        entries = [_entry(content="word " * 50, age=10.0)]  # 50 tokens
        result = cc.compress(entries, token_budget=5, now=NOW)
        total = sum(e.token_count for e in result)
        assert total <= 5  # may be empty

    def test_mixed_temperatures(self, cc: ContextCompressor) -> None:
        entries = [
            _entry(content="hot alpha", age=10.0),
            _entry(content="warm beta", age=600.0),
            _entry(content="cold gamma", age=7200.0),
        ]
        result = cc.compress(entries, token_budget=200, now=NOW)
        contents = " ".join(e.content for e in result)
        assert "hot alpha" in contents
        assert "warm beta" in contents  # summarised but present
        assert "cold gamma" not in contents

    def test_preserves_hot_order_newest_first_on_trim(self, cc: ContextCompressor) -> None:
        """When trimming over-budget hot entries, newest survive."""
        entries = [
            _entry(content="oldest " * 4, age=200.0),
            _entry(content="newest " * 4, age=1.0),
        ]
        # budget fits only one entry (4 tokens)
        result = cc.compress(entries, token_budget=4, now=NOW)
        assert len(result) == 1
        assert "newest" in result[0].content
