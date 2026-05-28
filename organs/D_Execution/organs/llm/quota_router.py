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

    # Providers to query individually (some hang on 'all')
    # Active providers only — pruned from 11 to 5 (we only use these)
    _KNOWN_PROVIDERS = [
        "deepseek", "openai", "anthropic", "gemini",
        "openrouter",
    ]

    def _fetch_unlocked(self) -> None:
        """Fetch quota data from codexbar CLI by querying known providers individually.

        Queries each known provider with a short timeout so a single slow
        provider (e.g. Anthropic, Codex) doesn't block the entire refresh.
        Merges results from all responsive providers.
        """
        self._data = {}  # reset on failure
        if not self._codexbar_path:
            return

        merged: dict[str, dict] = {}
        per_provider_timeout = 5  # seconds each (reduced from 8s — 5 providers × 5s = 25s max)
        failures: list[str] = []

        for prov in self._KNOWN_PROVIDERS:
            try:
                result = subprocess.run(
                    [self._codexbar_path, "usage", "--format", "json", "--provider", prov],
                    capture_output=True,
                    text=True,
                    timeout=per_provider_timeout,
                )
                if result.returncode != 0:
                    if result.stderr and result.stderr.strip():
                        _log.debug("codexbar %s: exit=%d %s", prov, result.returncode, result.stderr.strip()[:100])
                    continue

                if not result.stdout.strip():
                    continue

                parsed = json.loads(result.stdout)
                if isinstance(parsed, list):
                    for item in parsed:
                        pname = item.get("provider", prov)
                        usage = item.get("usage", {})
                        if usage:
                            merged[pname] = usage
                elif isinstance(parsed, dict):
                    # Some providers return a dict keyed by provider name
                    # Strip None values so .get("primary", {}) works safely
                    merged[prov] = {k: v for k, v in parsed.items() if v is not None}

            except subprocess.TimeoutExpired:
                _log.debug("codexbar %s: timed out after %ds", prov, per_provider_timeout)
                failures.append(prov)
            except (json.JSONDecodeError, OSError) as exc:
                _log.debug("codexbar %s: %s", prov, exc)
                failures.append(prov)

        if failures:
            _log.info("CodexBar providers that failed/timed out: %s", failures)

        if merged:
            self._data = merged
            self._last_fetch = time.time()
            _log.info("CodexBar quota refreshed: %d providers (%d failed/timed out)",
                      len(merged), len(failures))
        else:
            _log.warning("No CodexBar quota data fetched from any provider")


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

    # Try to find deepseek quota — format varies by CodexBar version
    ds_remaining: float | None = None
    for provider_key, info in quota.items():
        pname = provider_key.lower().replace(" ", "_")
        if "deepseek" in pname:
            remaining = info.get("remaining")
            if remaining is None:
                # CodexBar may return primary.usedPercent instead
                primary = info.get("primary", {})
                if isinstance(primary, dict):
                    used_pct = primary.get("usedPercent")
                    if used_pct is not None:
                        try:
                            used_pct = float(used_pct)
                            # usedPercent=0 → plenty remaining; treat as available
                            # usedPercent=100 → exhausted
                            ds_remaining = max(0.0, 100.0 - used_pct)
                        except (ValueError, TypeError):
                            pass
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


class CodexBarQuotaRouter:
    """Health-controller-facing wrapper around the module-level CodexBarCache.

    Provides ``get_available_models()`` which returns provider names that have
    non‑zero remaining quota.  Falls back to an empty list when the codexbar
    CLI is not installed or no quota data has been fetched yet.
    """

    def get_available_models(self) -> list[str]:
        """Return provider names with available quota."""
        if not _cache.available:
            return []

        quota = _cache.get_quota()
        available: list[str] = []
        for provider_key, info in quota.items():
            if not isinstance(info, dict):
                continue
            remaining = info.get("remaining")
            if remaining is not None:
                try:
                    if float(remaining) > 0:
                        available.append(provider_key)
                except (ValueError, TypeError):
                    pass
            else:
                primary = info.get("primary") or {}
                if not isinstance(primary, dict):
                    continue
                used_pct = primary.get("usedPercent")
                if used_pct is not None:
                    try:
                        if float(used_pct) < 100.0:
                            available.append(provider_key)
                    except (ValueError, TypeError):
                        pass
        return available
