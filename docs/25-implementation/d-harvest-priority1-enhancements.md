# D-Harvest Priority 1 Enhancements - Implementation Plan

**Date:** 2026-03-17 23:10
**Status:** Ready for Implementation
**Priority:** CRITICAL - Required for Full Production

---

## Overview

This document outlines the implementation plan for 5 Priority 1 enhancements identified in the D-Harvest reflection phase. These enhancements are **required before full production rollout**.

---

## Enhancement 1: Retry Strategy for Transient Failures

### Problem
Harvest failures are logged but not retried. Transient failures (timeouts, connection errors) cause data loss.

### Proposed Solution

```python
# File: organs/D_Harvest/utils/retry.py
from dataclasses import dataclass
from typing import Tuple, Type, Optional
import asyncio

@dataclass
class RetryPolicy:
    """Retry configuration for harvest operations"""
    max_attempts: int = 3
    backoff_multiplier: float = 2.0
    initial_delay: float = 1.0
    retryable_errors: Tuple[Type[Exception], ...] = (
        TimeoutError,
        ConnectionError,
        asyncio.TimeoutError
    )

class RetryExecutor:
    """Execute operations with retry logic"""

    def __init__(self, policy: RetryPolicy):
        self.policy = policy

    async def execute_with_retry(self, operation, source_id: str):
        """Execute operation with exponential backoff retry"""
        last_error = None

        for attempt in range(self.policy.max_attempts):
            try:
                return await operation(source_id)
            except self.policy.retryable_errors as e:
                last_error = e
                if attempt < self.policy.max_attempts - 1:
                    delay = self.policy.initial_delay * (
                        self.policy.backoff_multiplier ** attempt
                    )
                    _log.warning(f"Retry {attempt + 1}/{self.policy.max_attempts} "
                                  f"for {source_id} after {delay}s delay")
                    await asyncio.sleep(delay)
                continue

        raise ConnectionError(
            f"Failed {source_id} after {self.policy.max_attempts} attempts"
        ) from last_error
```

### Integration Points
- `HarvestOrchestrator.execute_harvest()` - Wrap harvest cycle
- `WebSourceConnector.fetch()` - Already has retry logic, move to shared utility
- `CredentialInjector.get_credential()` - Retry on connection errors

### Success Criteria
- [ ] Transient failures automatically retried
- [ ] Exponential backoff implemented
- [ ] Max attempts enforced
- [ ] Retry metrics collected

---

## Enhancement 2: Per-Source Rate Limiting

### Problem
No per-source rate limiting. Can overwhelm external APIs and trigger IP bans.

### Proposed Solution

```python
# File: organs/D_Harvest/utils/rate_limiter.py
from collections import defaultdict
import time
from typing import Dict
import asyncio

class TokenBucket:
    """Token bucket rate limiter"""

    def __init__(self, rate: float, capacity: int):
        self.rate = rate  # tokens per second
        self.capacity = capacity
        self.tokens = capacity
        self.last_update = time.time()
        self._lock = asyncio.Lock()

    async def acquire(self, tokens: int = 1) -> bool:
        """Acquire tokens, return True if successful"""
        async with self._lock:
            now = time.time()
            elapsed = now - self.last_update
            self.tokens = min(
                self.capacity,
                self.tokens + elapsed * self.rate
            )
            self.last_update = now

            if self.tokens >= tokens:
                self.tokens -= tokens
                return True

            # Calculate wait time
            wait_time = (tokens - self.tokens) / self.rate
            await asyncio.sleep(wait_time)
            self.tokens = 0
            return True

class RateLimiter:
    """Per-source rate limiting manager"""

    def __init__(self):
        self._limiters: Dict[str, TokenBucket] = {}

    def get_limiter(self, source_id: str,
                     rate: float = 1.0,
                     capacity: int = 10) -> TokenBucket:
        """Get or create rate limiter for source"""
        if source_id not in self._limiters:
            self._limiters[source_id] = TokenBucket(rate, capacity)
        return self._limiters[source_id]

    async def check_limit(self, source_id: str) -> bool:
        """Check if request is allowed"""
        limiter = self.get_limiter(source_id)
        return await limiter.acquire()
```

### Configuration

```yaml
# sources_config.yml
sources:
  example-api:
    url: "https://api.example.com"
    rate_limit:
      requests_per_second: 2.0
      burst_capacity: 10
```

### Integration Points
- `HarvestOrchestrator.schedule_harvest()` - Check before starting
- Priority queue - Urgent jobs bypass rate limits

### Success Criteria
- [ ] Per-source rate limiting enforced
- [ ] Urgent jobs can bypass limits
- [ ] Configurable rates via YAML
- [ ] Rate limit metrics exported

---

## Enhancement 3: Content Deduplication

### Problem
Same source can be harvested multiple times, wasting resources and creating duplicates.

### Proposed Solution

```python
# File: organs/D_Harvest/utils/deduplicator.py
from pathlib import Path
import hashlib
import json
from typing import Optional, Set

class ContentDeduplicator:
    """Prevent harvesting duplicate content"""

    def __init__(self, cache_dir: Optional[Path] = None):
        self.cache_dir = cache_dir or Path(".omc/deduplication")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self._seen_hashes: Set[str] = set()
        self._load_cache()

    def _load_cache(self):
        """Load seen content hashes from disk"""
        cache_file = self.cache_dir / "seen_hashes.json"
        if cache_file.exists():
            with open(cache_file) as f:
                self._seen_hashes = set(json.load(f))

    def _save_cache(self):
        """Persist seen hashes to disk"""
        cache_file = self.cache_dir / "seen_hashes.json"
        with open(cache_file, 'w') as f:
            json.dump(list(self._seen_hashes), f)

    def compute_content_hash(self, content: str) -> str:
        """Compute SHA256 hash of content"""
        return hashlib.sha256(content.encode()).hexdigest()

    async def is_duplicate(self, content: str,
                           source_id: str) -> bool:
        """Check if content has been harvested before"""
        content_hash = self.compute_content_hash(content)

        # Create composite key with source_id
        composite_key = f"{source_id}:{content_hash}"

        if composite_key in self._seen_hashes:
            _log.info(f"Duplicate content detected for {source_id}")
            return True

        self._seen_hashes.add(composite_key)
        self._save_cache()
        return False

    async def mark_harvested(self, content: str, source_id: str):
        """Mark content as harvested"""
        await self.is_duplicate(content, source_id)  # Adds to cache
```

### Integration Points
- `HarvestOrchestrator.execute_harvest()` - Check before extracting
- `QualityGate.validate()` - Skip validation if duplicate

### Success Criteria
- [ ] Duplicate detection based on content hash
- [ ] Per-source deduplication
- [ ] Persistent cache across runs
- [ ] Deduplication metrics collected

---

## Enhancement 4: Error Classification

### Problem
Errors logged but not categorized. No actionable error insights or alerting.

### Proposed Solution

```python
# File: organs/D_Harvest/utils/error_classifier.py
from enum import Enum
from typing import Type, Dict, Optional
import traceback

class ErrorCategory(Enum):
    """Actionable error categories"""
    TRANSIENT = "transient"  # Retry will succeed
    PERMANENT = "permanent"  # Retry won't help
    RATE_LIMIT = "rate_limit"  # Back off required
    AUTH_FAILURE = "auth"  # Re-authenticate needed
    VALIDATION_ERROR = "validation"  # Fix content/input
    SYSTEM_ERROR = "system"  # Infrastructure issue

class ErrorClassifier:
    """Classify errors for actionable response"""

    # Error type to category mapping
    ERROR_MAPPING: Dict[Type[Exception], ErrorCategory] = {
        TimeoutError: ErrorCategory.TRANSIENT,
        ConnectionError: ErrorCategory.TRANSIENT,
        asyncio.TimeoutError: ErrorCategory.TRANSIENT,
        PermissionError: ErrorCategory.AUTH_FAILURE,
        ValueError: ErrorCategory.VALIDATION_ERROR,
        KeyError: ErrorCategory.VALIDATION_ERROR,
    }

    def classify(self, error: Exception) -> ErrorCategory:
        """Classify error into actionable category"""
        error_type = type(error)

        # Check direct mapping
        if error_type in self.ERROR_MAPPING:
            return self.ERROR_MAPPING[error_type]

        # Check HTTP errors
        if hasattr(error, 'status'):
            status = error.status
            if status == 429:
                return ErrorCategory.RATE_LIMIT
            elif 400 <= status < 500:
                return ErrorCategory.PERMANENT
            elif 500 <= status < 600:
                return ErrorCategory.TRANSIENT

        # Default to system error
        return ErrorCategory.SYSTEM_ERROR

    def get_recovery_action(self, category: ErrorCategory) -> str:
        """Get recommended action for error category"""
        actions = {
            ErrorCategory.TRANSIENT: "Retry with exponential backoff",
            ErrorCategory.PERMANENT: "Log and skip - manual intervention needed",
            ErrorCategory.RATE_LIMIT: "Back off and retry later",
            ErrorCategory.AUTH_FAILURE: "Refresh credentials and retry",
            ErrorCategory.VALIDATION_ERROR: "Fix input content and retry",
            ErrorCategory.SYSTEM_ERROR: "Alert operations team"
        }
        return actions.get(category, "Unknown error category")

    def should_retry(self, category: ErrorCategory) -> bool:
        """Determine if error is retryable"""
        return category in {
            ErrorCategory.TRANSIENT,
            ErrorCategory.RATE_LIMIT,
            ErrorCategory.AUTH_FAILURE
        }
```

### Integration Points
- `RetryExecutor` - Use classification to determine retry strategy
- `HarvestLogger` - Log with error category
- `MetricsCollector` - Export error category metrics

### Success Criteria
- [ ] All errors classified into categories
- [ ] Recovery actions defined per category
- [ ] Retry logic uses classification
- [ ] Error category metrics exported

---

## Enhancement 5: Content Versioning

### Problem
No tracking of content changes. Cannot audit content evolution or detect modifications.

### Proposed Solution

```python
# File: organs/D_Harvest/utils/versioning.py
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Optional
import hashlib

@dataclass
class ContentVersion:
    """Track content version history"""
    content_hash: str
    previous_hash: Optional[str]
    version_number: int
    source_id: str
    harvested_at: str
    content_size: int
    metadata: dict

class ContentVersionTracker:
    """Track content evolution over time"""

    def __init__(self, storage_dir: Optional[Path] = None):
        self.storage_dir = storage_dir or Path(".omc/versioning")
        self.storage_dir.mkdir(parents=True, exist_ok=True)

    def _get_version_file(self, source_id: str) -> Path:
        """Get version storage file for source"""
        return self.storage_dir / f"{source_id}_versions.jsonl"

    def compute_content_hash(self, content: str) -> str:
        """Compute SHA256 hash of content"""
        return hashlib.sha256(content.encode()).hexdigest()

    async def record_version(self, source_id: str,
                            content: str,
                            metadata: dict = None) -> ContentVersion:
        """Record new version of harvested content"""
        content_hash = self.compute_content_hash(content)

        # Load previous version
        previous_version = await self.get_latest_version(source_id)
        previous_hash = previous_version.content_hash if previous_version else None
        version_number = (previous_version.version_number + 1) if previous_version else 1

        # Create version record
        version = ContentVersion(
            content_hash=content_hash,
            previous_hash=previous_hash,
            version_number=version_number,
            source_id=source_id,
            harvested_at=datetime.now(timezone.utc).isoformat(),
            content_size=len(content),
            metadata=metadata or {}
        )

        # Append to version log
        await self._append_version_log(version)

        return version

    async def get_latest_version(self, source_id: str) -> Optional[ContentVersion]:
        """Get latest version of content"""
        version_file = self._get_version_file(source_id)

        if not version_file.exists():
            return None

        # Read last line from JSONL
        with open(version_file) as f:
            lines = f.readlines()
            if lines:
                import json
                return ContentVersion(**json.loads(lines[-1]))

        return None

    async def _append_version_log(self, version: ContentVersion):
        """Append version entry to log file"""
        version_file = self._get_version_file(version.source_id)

        with open(version_file, 'a') as f:
            import json
            f.write(json.dumps(version.__dict__) + '\n')

    async def get_version_history(self, source_id: str,
                                  limit: int = 10) -> list[ContentVersion]:
        """Get version history for source"""
        version_file = self._get_version_file(source_id)

        if not version_file.exists():
            return []

        versions = []
        with open(version_file) as f:
            lines = f.readlines()
            for line in reversed(lines[-limit:]):
                import json
                versions.append(ContentVersion(**json.loads(line)))

        return versions
```

### Integration Points
- `HarvestOrchestrator.execute_harvest()` - Record version after harvest
- `ContentDeduplicator` - Use version history for comparison
- `QualityGate` - Track quality score evolution

### Success Criteria
- [ ] Content changes tracked over time
- [ ] Version history queryable
- [ ] Previous hash reference maintained
- [ ] Audit trail available

---

## Implementation Order

### Phase 1: Foundation (Week 1)
1. **Error Classification** - Enables intelligent retry decisions
2. **Retry Strategy** - Use error classification for smart retries

### Phase 2: Protection (Week 2)
3. **Rate Limiting** - Prevent API abuse
4. **Content Deduplication** - Eliminate waste

### Phase 3: Observability (Week 3)
5. **Content Versioning** - Enable audit trail

---

## Testing Strategy

### Unit Tests
- `TestRetryExecutor` - Verify backoff calculation
- `TestTokenBucket` - Verify rate limiting
- `TestContentDeduplicator` - Verify hash computation
- `TestErrorClassifier` - Verify category mapping

### Integration Tests
- End-to-end harvest with retry
- Rate limit enforcement
- Duplicate detection and skip
- Version history tracking

### Load Tests
- Sustained harvest with rate limits
- Large-scale deduplication performance

---

## Success Metrics

| Metric | Target | Current |
|--------|--------|---------|
| Transient failure recovery | >90% | 0% |
| Duplicate content reduction | >95% | 0% |
| API rate limit compliance | 100% | N/A |
| Error classification accuracy | >95% | N/A |
| Content version coverage | 100% | 0% |

---

## Risk Mitigation

| Risk | Mitigation |
|------|-----------|
| Retry storms (cascading failures) | Circuit breaker pattern |
| Rate limit too aggressive | Configurable per source |
| Deduplication cache size | LRU eviction policy |
| Version storage growth | Retention policy |
| Classification errors | Fallback to system error |

---

**Status:** Ready for Implementation
**Estimated Effort:** 3 weeks (1 week per phase)
**Priority:** CRITICAL - Required for full production

