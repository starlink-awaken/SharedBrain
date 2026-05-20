from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Layer: L3
Summary: "QuotaRouter — CodexBar-aware LLM provider selection"
---
"""

import json
import logging
import os
import subprocess
import threading
import time

_log = logging.getLogger(__name__)

# Cache TTL: refresh CodexBar data every N seconds
_CODEXBAR_CACHE_TTL = 300  # 5 minutes
_CODEXBAR_TIMEOUT = 30  # max wait for codexbar CLI


class CodexBarCache:
    """Thread-safe cache for CodexBar quota data.

    Refreshes on demand when stale. Returns empty dict if codexbar
    is not installed or times out.
    """

    def __init__(self) -> None:
        self._data: dict[str, dict] = {}
        self._last_fetch: float = 0.0
        self._lock = threading.Lock()
        self._codexbar_path = self._find_codexbar()

    @staticmethod
    def _find_codexbar() -> str | None:
        """Locate the codexbar binary."""
        for path in os.environ.get("PATH", "").split(":"):
            candidate = os.path.join(path, "codexbar")
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
        return None

    @property
    def available(self) -> bool:
        return self._codexbar_path is not None

    def get_quota(self, provider: str | None = None) -> dict:
        """Return quota data for *provider* (or all)."""
        now = time.time()
        with self._lock:
            if now - self._last_fetch > _CODEXBAR_CACHE_TTL or not self._data:
                self._fetch_unlocked()
            if provider:
                return self._data.get(provider, {})
            return dict(self._data)

    def _fetch_unlocked(self) -> None:
        """Fetch quota data from codexbar CLI."""
        self._data = {}  # reset on failure
        if not self._codexbar_path:
            return

        try:
            result = subprocess.run(
                [self._codexbar_path, "usage", "--format", "json", "--provider", "all"],
                capture_output=True,
                text=True,
                timeout=_CODEXBAR_TIMEOUT,
            )
            if result.returncode != 0:
                _log.warning("codexbar exited with code %d: %s", result.returncode, result.stderr[:200])
                return

            parsed = json.loads(result.stdout)
            if isinstance(parsed, dict):
                self._data = parsed
                self._last_fetch = time.time()
                _log.info("CodexBar quota refreshed: %d providers", len(parsed))
            else:
                _log.warning("codexbar returned non-dict: %s", type(parsed).__name__)

        except (subprocess.TimeoutExpired, json.JSONDecodeError, OSError) as exc:
            _log.debug("codexbar fetch failed: %s (will retry on next TTL)", exc)


# Module-level singleton
_cache = CodexBarCache()


def get_quota_aware_priority() -> list[str]:
    """Return provider priority list adjusted by CodexBar quota data.

    Default: ['ollama', 'deepseek', 'anthropic', 'openai', 'gemini', 'mock']

    If deepseek quota ≤ 0, bump it below anthropic/openai.
    If no remote provider has quota, prefer ollama + mock.
    """
    base_priority = ["ollama", "deepseek", "anthropic", "openai", "gemini", "mock"]
    if not _cache.available:
        return base_priority

    quota = _cache.get_quota()
    if not quota:
        return base_priority  # cache miss or still loading

    # Try to find deepseek quota
    ds_remaining: float | None = None
    for provider_key, info in quota.items():
        pname = provider_key.lower().replace(" ", "_")
        if "deepseek" in pname:
            remaining = info.get("remaining")
            if remaining is not None:
                try:
                    ds_remaining = float(remaining)
                except (ValueError, TypeError):
                    pass

    if ds_remaining is not None and ds_remaining <= 0:
        # DeepSeek exhausted — degrade to anthropic
        _log.info("DeepSeek quota exhausted (remaining=%s), degrading priority", ds_remaining)
        return ["ollama", "anthropic", "openai", "deepseek", "gemini", "mock"]

    return base_priority
