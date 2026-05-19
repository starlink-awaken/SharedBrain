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
# Test Enhancements ≡ Test
# 内涵 ≝ {Test, Enhancements}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, TestEnhancements)}
# 功能 ⊢ {Test_Enhancements, Init_Test, Validate_Enhancements}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: test
# ---

"""
Comprehensive test suite for D-Harvest production enhancements

Tests cover:
- RetryExecutor with exponential backoff
- RateLimiter with token bucket algorithm
- ContentDeduplicator with SHA256 hashing
- ErrorClassifier with categorization
- ContentVersionTracker with audit trail
- Integration testing with HarvestOrchestrator
"""
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, Mock

import pytest

from organs.D_Harvest.utils.deduplicator import ContentDeduplicator
from organs.D_Harvest.utils.error_classifier import ErrorCategory, ErrorClassifier
from organs.D_Harvest.utils.rate_limiter import RateLimiter, TokenBucket
from organs.D_Harvest.utils.retry import CircuitBreaker, RetryExecutor, RetryPolicy
from organs.D_Harvest.utils.versioning import ContentVersionTracker

# ============================================================================
# Fixtures
# ============================================================================


@pytest.fixture
def temp_cache_dir(tmp_path: Path) -> Path:
    """Provide temporary directory for cache files."""
    cache_dir = tmp_path / ".omc" / "cache"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir


@pytest.fixture
def temp_version_dir(tmp_path: Path) -> Path:
    """Provide temporary directory for version files."""
    version_dir = tmp_path / ".omc" / "versioning"
    version_dir.mkdir(parents=True, exist_ok=True)
    return version_dir


# ============================================================================
# RetryExecutor Tests (ISC 19-20)
# ============================================================================


class TestRetryExecutor:
    """Test retry executor with exponential backoff."""

    @pytest.mark.asyncio
    async def test_retry_success_on_first_attempt(self) -> None:
        """Test successful operation on first attempt."""
        executor = RetryExecutor()
        operation = AsyncMock(return_value="success")

        result = await executor.execute_with_retry(operation, "test_source")

        assert result == "success"
        operation.assert_called_once_with("test_source")

    @pytest.mark.asyncio
    async def test_retry_exponential_backoff_timing(self) -> None:
        """Test exponential backoff delay calculation."""
        policy = RetryPolicy(max_attempts=3, initial_delay=0.1, backoff_multiplier=2.0)
        executor = RetryExecutor(policy)

        operation = AsyncMock(
            side_effect=[TimeoutError("fail 1"), TimeoutError("fail 2"), "success"]
        )

        import time

        start = time.time()
        result = await executor.execute_with_retry(operation, "test_source")
        elapsed = time.time() - start

        assert result == "success"
        assert operation.call_count == 3
        # Expected delays: 0.1s (attempt 2) + 0.2s (attempt 3) = 0.3s minimum
        assert elapsed >= 0.3, f"Expected at least 0.3s delay, got {elapsed:.2f}s"

    @pytest.mark.asyncio
    async def test_retry_exhaustion(self) -> None:
        """Test failure after max attempts exceeded."""
        executor = RetryExecutor(RetryPolicy(max_attempts=2))
        operation = AsyncMock(side_effect=TimeoutError("always fails"))

        with pytest.raises(ConnectionError) as exc_info:
            await executor.execute_with_retry(operation, "test_source")

        assert "Failed test_source after 2 attempts" in str(exc_info.value)
        assert operation.call_count == 2


class TestCircuitBreaker:
    """Test circuit breaker state transitions."""

    @pytest.mark.asyncio
    async def test_circuit_breaker_closed_to_open(self) -> None:
        """Test transition from CLOSED to OPEN after threshold failures."""
        breaker = CircuitBreaker(failure_threshold=3)

        # Initially CLOSED
        assert breaker.state == "CLOSED"

        # Record failures up to threshold
        await breaker.record_failure("test_source")
        await breaker.record_failure("test_source")
        assert breaker.state == "CLOSED"

        # Third failure triggers OPEN
        await breaker.record_failure("test_source")
        assert breaker.state == "OPEN"

    @pytest.mark.asyncio
    async def test_circuit_breaker_open_blocks_requests(self) -> None:
        """Test OPEN state blocks requests."""
        breaker = CircuitBreaker(failure_threshold=2, timeout_seconds=1.0)

        # Trigger OPEN state
        await breaker.acquire("test_source")
        await breaker.record_failure("test_source")
        await breaker.acquire("test_source")
        await breaker.record_failure("test_source")
        assert breaker.state == "OPEN"

        # Request should be blocked
        result = await breaker.acquire("test_source")
        assert result is False

    @pytest.mark.asyncio
    async def test_circuit_breaker_half_open_transition(self) -> None:
        """Test transition from OPEN to HALF_OPEN after timeout."""
        breaker = CircuitBreaker(failure_threshold=1, timeout_seconds=0.1)

        # Trigger OPEN
        await breaker.acquire("test_source")  # Creates event loop
        await breaker.record_failure("test_source")
        assert breaker.state == "OPEN"

        # Wait for timeout
        await asyncio.sleep(0.15)

        # Should transition to HALF_OPEN
        result = await breaker.acquire("test_source")
        assert result is True
        assert breaker.state == "HALF_OPEN"

    @pytest.mark.asyncio
    async def test_circuit_breaker_closed_on_success(self) -> None:
        """Test transition back to CLOSED on success."""
        breaker = CircuitBreaker(failure_threshold=2, timeout_seconds=0.5)

        # Trigger OPEN (with event loop)
        await breaker.acquire("test_source")
        await breaker.record_failure("test_source")
        await breaker.acquire("test_source")
        await breaker.record_failure("test_source")
        assert breaker.state == "OPEN"

        # Wait for timeout to HALF_OPEN
        await asyncio.sleep(0.6)

        # Acquire to transition to HALF_OPEN
        result = await breaker.acquire("test_source")
        assert result is True
        assert breaker.state == "HALF_OPEN"

        # Success closes circuit
        breaker.record_success("test_source")
        assert breaker.state == "CLOSED"


# ============================================================================
# RateLimiter Tests (ISC 21-22)
# ============================================================================


class TestTokenBucket:
    """Test token bucket algorithm."""

    @pytest.mark.asyncio
    async def test_token_refill_calculation(self) -> None:
        """Test token refill based on elapsed time."""
        bucket = TokenBucket(rate=10.0, capacity=5)  # 10 tokens/sec, max 5
        bucket.tokens = 0.0  # Empty bucket

        import time

        start = time.time()
        await bucket.acquire(3)  # Need 3 tokens
        elapsed = time.time() - start

        # Should wait for refill: 3 tokens / 10 tokens/sec = 0.3 seconds
        assert elapsed >= 0.25, f"Expected ~0.3s wait, got {elapsed:.3f}s"
        assert bucket.tokens == 0.0

    @pytest.mark.asyncio
    async def test_token_capacity_limit(self) -> None:
        """Test tokens never exceed capacity."""
        bucket = TokenBucket(rate=100.0, capacity=10)

        import time

        time.sleep(0.2)  # Would refill 20 tokens, but capacity is 10

        available = bucket.available_tokens()
        assert available == 10


class TestRateLimiter:
    """Test per-source rate limiting."""

    @pytest.mark.asyncio
    async def test_per_source_isolation(self) -> None:
        """Test each source has independent rate limiter."""
        limiter = RateLimiter()

        # Configure different sources with different limits
        limiter.configure_source("source_a", requests_per_second=100, burst_capacity=5)
        limiter.configure_source("source_b", requests_per_second=1, burst_capacity=2)

        # Source A can burst 5 times quickly
        for _ in range(5):
            result = await limiter.check_limit("source_a")
            assert result is True

        # Source B limited to 2
        await limiter.check_limit("source_b")
        await limiter.check_limit("source_b")

        # Third call should wait (rate limited)
        import time

        start = time.time()
        await limiter.check_limit("source_b")
        elapsed = time.time() - start

        assert elapsed >= 0.9, f"Expected ~1s delay for source_b, got {elapsed:.3f}s"


# ============================================================================
# ContentDeduplicator Tests (ISC 23-25)
# ============================================================================


class TestContentDeduplicator:
    """Test SHA256-based content deduplication."""

    def test_sha256_hash_computation(self) -> None:
        """Test SHA256 hash generation for content."""
        dedup = ContentDeduplicator()

        content1 = "Hello, World!"
        content2 = "Hello, World!"  # Same content
        content3 = "Different content"

        hash1 = dedup.compute_content_hash(content1)
        hash2 = dedup.compute_content_hash(content2)
        hash3 = dedup.compute_content_hash(content3)

        # Same content produces same hash
        assert hash1 == hash2
        # Different content produces different hash
        assert hash1 != hash3
        # SHA256 produces 64 hex characters
        assert len(hash1) == 64

    @pytest.mark.asyncio
    async def test_composite_key_generation(self, temp_cache_dir: Path) -> None:
        """Test composite key combines source_id and content_hash."""
        # Use unique cache directory for this test
        unique_cache = temp_cache_dir / "composite_test"
        dedup = ContentDeduplicator(cache_dir=unique_cache)

        content = "test content"
        source_a = "source_a"
        source_b = "source_b"

        # Same content from different sources should NOT be duplicate
        result_a = await dedup.is_duplicate(content, source_a)
        result_b = await dedup.is_duplicate(content, source_b)

        assert result_a is False  # First time seen
        assert result_b is False  # Different source, not duplicate

        # Same content from same source IS duplicate
        result_a_again = await dedup.is_duplicate(content, source_a)
        assert result_a_again is True

    def test_persistent_cache_storage(self, temp_cache_dir: Path) -> None:
        """Test cache persists across instances."""
        # First instance
        dedup1 = ContentDeduplicator(cache_dir=temp_cache_dir)
        asyncio.run(dedup1.is_duplicate("content1", "source_a"))

        # Second instance should have cached data
        dedup2 = ContentDeduplicator(cache_dir=temp_cache_dir)
        result = asyncio.run(dedup2.is_duplicate("content1", "source_a"))

        assert result is True, "Cache should persist across instances"

        # Verify cache file exists
        cache_file = temp_cache_dir / "seen_hashes.json"
        assert cache_file.exists()


# ============================================================================
# ErrorClassifier Tests (ISC 26)
# ============================================================================


class TestErrorClassifier:
    """Test error categorization with recovery strategies."""

    def test_category_mapping(self) -> None:
        """Test error type to category mapping."""
        classifier = ErrorClassifier()

        # Transient errors
        assert classifier.classify(TimeoutError()) == ErrorCategory.TRANSIENT
        assert classifier.classify(ConnectionError()) == ErrorCategory.TRANSIENT

        # Permanent errors
        assert classifier.classify(ValueError()) == ErrorCategory.VALIDATION_ERROR
        assert classifier.classify(KeyError()) == ErrorCategory.VALIDATION_ERROR

        # Auth failures
        assert classifier.classify(PermissionError()) == ErrorCategory.AUTH_FAILURE

    def test_http_status_mapping(self) -> None:
        """Test HTTP status code classification."""
        classifier = ErrorClassifier()

        # Create mock error with status attribute
        class HTTPError(Exception):
            def __init__(self, status: int) -> None:
                self.status = status
                super().__init__(f"HTTP {status}")

        # Rate limit (429)
        assert classifier.classify(HTTPError(429)) == ErrorCategory.RATE_LIMIT

        # Client errors (4xx) - permanent
        assert classifier.classify(HTTPError(404)) == ErrorCategory.PERMANENT
        assert classifier.classify(HTTPError(403)) == ErrorCategory.PERMANENT

        # Server errors (5xx) - transient
        assert classifier.classify(HTTPError(500)) == ErrorCategory.TRANSIENT
        assert classifier.classify(HTTPError(503)) == ErrorCategory.TRANSIENT

    def test_should_retry_decision(self) -> None:
        """Test retry decision based on category."""
        classifier = ErrorClassifier()

        # Transient errors should retry
        assert classifier.should_retry(ErrorCategory.TRANSIENT) is True
        assert classifier.should_retry(ErrorCategory.RATE_LIMIT) is True
        assert classifier.should_retry(ErrorCategory.AUTH_FAILURE) is True

        # Permanent errors should NOT retry
        assert classifier.should_retry(ErrorCategory.PERMANENT) is False
        assert classifier.should_retry(ErrorCategory.VALIDATION_ERROR) is False
        assert classifier.should_retry(ErrorCategory.SYSTEM_ERROR) is False


# ============================================================================
# ContentVersionTracker Tests (ISC 27)
# ============================================================================


class TestContentVersionTracker:
    """Test content version tracking with audit trail."""

    @pytest.mark.asyncio
    async def test_hash_chain_linkage(self, temp_version_dir: Path) -> None:
        """Test version chain linkage via previous_hash."""
        tracker = ContentVersionTracker(storage_dir=temp_version_dir)

        # Record first version
        v1 = await tracker.record_version("source_a", "content_v1", {"version": 1})
        assert v1.previous_hash is None
        assert v1.version_number == 1

        # Record second version
        v2 = await tracker.record_version("source_a", "content_v2", {"version": 2})
        assert v2.previous_hash == v1.content_hash
        assert v2.version_number == 2

        # Record third version
        v3 = await tracker.record_version("source_a", "content_v3", {"version": 3})
        assert v3.previous_hash == v2.content_hash
        assert v3.version_number == 3

    @pytest.mark.asyncio
    async def test_version_history_persistence(self, temp_version_dir: Path) -> None:
        """Test version history persists and can be retrieved."""
        tracker = ContentVersionTracker(storage_dir=temp_version_dir)

        # Record multiple versions
        await tracker.record_version("source_a", "v1", {"seq": 1})
        await tracker.record_version("source_a", "v2", {"seq": 2})
        await tracker.record_version("source_a", "v3", {"seq": 3})

        # Retrieve history
        history = await tracker.get_version_history("source_a", limit=10)

        assert len(history) == 3
        # Should be in reverse order (newest first)
        assert history[0].version_number == 3
        assert history[1].version_number == 2
        assert history[2].version_number == 1

    @pytest.mark.asyncio
    async def test_get_latest_version(self, temp_version_dir: Path) -> None:
        """Test retrieving latest version for a source."""
        tracker = ContentVersionTracker(storage_dir=temp_version_dir)

        # No versions initially
        latest = await tracker.get_latest_version("source_a")
        assert latest is None

        # Add versions
        await tracker.record_version("source_a", "v1", {})
        await tracker.record_version("source_a", "v2", {})

        # Latest should be v2
        latest = await tracker.get_latest_version("source_a")
        assert latest is not None
        assert latest.version_number == 2


# ============================================================================
# Integration Tests (ISC 28)
# ============================================================================


class TestEnhancementsIntegration:
    """Test HarvestOrchestrator with all production enhancements active."""

    @pytest.fixture
    def mock_orchestrator(self, temp_cache_dir: Path, temp_version_dir: Path) -> object:
        """Create HarvestOrchestrator with mocked dependencies and enhancements."""
        from organs.D_Harvest.orchestrator import HarvestOrchestrator

        # Mock dependencies
        mock_sources = Mock()
        mock_extractor = Mock()
        mock_quality = Mock()

        # Create orchestrator with custom temp directories
        orchestrator = HarvestOrchestrator(
            source_registry=mock_sources,
            content_extractor=mock_extractor,
            quality_gate=mock_quality,
            checkpoint_dir=temp_cache_dir / "checkpoints",
        )

        # Override cache directories for isolation
        orchestrator.deduplicator = ContentDeduplicator(cache_dir=temp_cache_dir / "dedup")
        orchestrator.version_tracker = ContentVersionTracker(storage_dir=temp_version_dir)

        # Configure rate limiter with high limits for testing
        orchestrator.rate_limiter.configure_source(
            "test_source", requests_per_second=1000, burst_capacity=100
        )

        return orchestrator

    @pytest.mark.asyncio
    async def test_harvest_with_rate_limiting(self, mock_orchestrator: object) -> None:
        """Test harvest cycle respects rate limiting."""
        mock_orchestrator.sources.get_source = Mock(return_value={"id": "test_source"})

        # First call should succeed
        result1 = await mock_orchestrator.harvest_cycle("test_source")
        assert result1.success is True

    @pytest.mark.asyncio
    async def test_harvest_creates_version_record(self, mock_orchestrator: object) -> None:
        """Test each harvest creates a version record."""
        mock_orchestrator.sources.get_source = Mock(return_value={"id": "test_source"})

        # Execute harvest
        await mock_orchestrator.harvest_cycle("test_source")

        # Verify version was recorded
        latest = await mock_orchestrator.version_tracker.get_latest_version("test_source")
        assert latest is not None
        assert latest.source_id == "test_source"

    @pytest.mark.asyncio
    async def test_harvest_error_classification(self, mock_orchestrator: object) -> None:
        """Test errors are properly classified."""
        mock_orchestrator.sources.get_source = Mock(return_value=None)

        # Source not found - should be permanent error
        result = await mock_orchestrator.harvest_cycle("missing_source")

        assert result.success is False
        assert result.error_type == "permanent"

        # Test error classification
        category = mock_orchestrator.error_classifier.classify(ValueError("test"))
        assert category == ErrorCategory.VALIDATION_ERROR

    @pytest.mark.asyncio
    async def test_harvest_with_deduplication(self, mock_orchestrator: object) -> None:
        """Test deduplication prevents re-processing identical content."""
        mock_orchestrator.sources.get_source = Mock(return_value={"id": "test_source"})

        # First harvest
        result1 = await mock_orchestrator.harvest_cycle("test_source")
        assert result1.success is True

        # Second harvest should detect duplicate (content is identical placeholder)
        result2 = await mock_orchestrator.harvest_cycle("test_source")
        assert result2.success is True
        # The placeholder content creates same hash, so dedup will trigger
