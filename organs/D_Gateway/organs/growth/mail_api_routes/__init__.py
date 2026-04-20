"""
---
Type: Organ
Layer: L3
Domain: D-Gateway
Status: ACTIVE
Updated: 2026-04-03
Authority: 5
Keywords: [mail, api, routes, performance, cache, redis, fts, optimization]
BOS-URI: mail/api/routes
---

Optimized Mail API Routes with <200ms response time guarantee.

Provides high-performance mail endpoints:
- GET /api/mail/today - Today's mail list with Redis caching
- GET /api/mail/search - Full-text search with FTS optimization
- GET /api/mail/thread/{id} - Thread view with preloading
"""
from __future__ import annotations

from ._infrastructure import (
    DEFAULT_PAGE_SIZE,
    FTS_DB_PATH,
    MAIL_DB_PATH,
    MAX_MEMORY_CACHE_SIZE,
    MAX_PAGE_SIZE,
    MEMORY_CACHE_TTL_SECONDS,
    REDIS_CACHE_TTL_SECONDS,
    SLOW_QUERY_THRESHOLD_MS,
    TARGET_RESPONSE_MS,
    CacheEntry,
    DatabaseIndexManager,
    OptimizedCache,
    performance_monitored,
    prune_email,
)
from ._router import create_mail_router
from ._routes import MailAPIRoutes

__all__ = [
    "CacheEntry",
    "DatabaseIndexManager",
    "DEFAULT_PAGE_SIZE",
    "FTS_DB_PATH",
    "MAIL_DB_PATH",
    "MailAPIRoutes",
    "MAX_MEMORY_CACHE_SIZE",
    "MAX_PAGE_SIZE",
    "MEMORY_CACHE_TTL_SECONDS",
    "OptimizedCache",
    "REDIS_CACHE_TTL_SECONDS",
    "SLOW_QUERY_THRESHOLD_MS",
    "TARGET_RESPONSE_MS",
    "create_mail_router",
    "performance_monitored",
    "prune_email",
]
