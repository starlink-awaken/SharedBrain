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
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
Utility modules for D-Harvest
"""
from .deduplicator import ContentDeduplicator
from .error_classifier import ErrorCategory, ErrorClassifier, ErrorStatistics
from .logging import HarvestLogger, get_logger
from .rate_limiter import RateLimiter, TokenBucket
from .retry import CircuitBreaker, RetryExecutor, RetryPolicy
from .rollback import RollbackManager
from .versioning import ContentVersion, ContentVersionTracker

__all__ = [
    # Logging
    "get_logger",
    "HarvestLogger",
    # Rollback
    "RollbackManager",
    # Retry
    "RetryExecutor",
    "RetryPolicy",
    "CircuitBreaker",
    # Rate Limiting
    "RateLimiter",
    "TokenBucket",
    # Deduplication
    "ContentDeduplicator",
    # Error Classification
    "ErrorClassifier",
    "ErrorCategory",
    "ErrorStatistics",
    # Versioning
    "ContentVersionTracker",
    "ContentVersion",
]
