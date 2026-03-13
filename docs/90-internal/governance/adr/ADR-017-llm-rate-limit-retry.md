
## 0. 形式化摘要 ≝

```logic
Document(Name) :
    Define(Goal)    : [待补充 - 一句话描述文档目标]
    Define(Scope)   : [待补充 - 适用范围]
□ (Success_Criteria)
Constraint: "[!!]" (关键约束)
```

## 🤖 AI Semantic Context

> **AI 指引**: [待补充 - AI 应如何理解和使用此文档]
>
> **使用时机**:
> 1. [场景 1 - 待补充]
> 2. [场景 2 - 待补充]
>
> **禁止行为**:
> - [禁止事项 1 - 待补充]


# ADR-017: LLM Rate-Limit Retry and Backoff Strategy

**Status**: ACTIVE
**Date**: 2026-03-12
**Supersedes**: None
**Deciders**: SharedBrain Engineering
**Context**: Production LLM calls (OpenAI, Anthropic) regularly encounter HTTP 429
rate-limit responses under load, causing agent tasks to fail silently or propagate
exceptions to callers with no recovery path.

---

## Context

The SharedBrain cognitive loop issues LLM API calls through multiple organs
(e.g., `E_Cognitive`, orchestrator tasks). Under sustained load — or when the
shared API-key rate-limit window is exhausted — providers return:

- `HTTP 429 Too Many Requests`
- Exception class names containing `"RateLimit"` (e.g., `openai.RateLimitError`,
  `anthropic.RateLimitError`)
- `urllib.error.HTTPError` with `code == 429`

Without a consistent retry strategy, a single rate-limit burst causes cascading
failures across all concurrent agent tasks. We need a retry policy that:

1. Automatically recovers from transient 429s without operator intervention.
2. Applies exponential back-off with jitter to avoid thundering-herd re-tries.
3. Surfaces exhausted retries as a typed exception for graceful degradation.
4. Is observable: all retry attempts are logged at WARNING level.

---

## Decision

### Constants

```python
_RATE_LIMIT_MAX_RETRIES: int = 3
_RATE_LIMIT_BASE_DELAY: float = 2.0   # seconds
_RATE_LIMIT_JITTER: float = 0.5       # ± seconds added to each delay
```

### Detection predicate

A rate-limit condition is detected when **any** of the following is true:

```python
def _is_rate_limit(exc: BaseException) -> bool:
    name = type(exc).__name__
    if "RateLimit" in name:
        return True
    if getattr(exc, "status_code", None) == 429:
        return True
    import urllib.error
    if isinstance(exc, urllib.error.HTTPError) and exc.code == 429:
        return True
    return False
```

### Retry loop

```python
import asyncio, random, logging

_log = logging.getLogger(__name__)

async def call_with_retry(fn, *args, **kwargs):
    delay = _RATE_LIMIT_BASE_DELAY
    for attempt in range(1, _RATE_LIMIT_MAX_RETRIES + 1):
        try:
            return await fn(*args, **kwargs)
        except Exception as exc:
            if not _is_rate_limit(exc) or attempt == _RATE_LIMIT_MAX_RETRIES:
                raise
            jitter = random.uniform(-_RATE_LIMIT_JITTER, _RATE_LIMIT_JITTER)
            wait = delay + jitter
            _log.warning(
                "⚠️ [LLM] Rate-limit hit (attempt %d/%d). Retrying in %.1fs — %s",
                attempt, _RATE_LIMIT_MAX_RETRIES, wait, exc,
            )
            await asyncio.sleep(wait)
            delay *= 2  # exponential back-off
    raise LLMRateLimitExhausted("Exhausted retries after rate-limit responses")
```

### Typed exception

```python
class LLMRateLimitExhausted(RuntimeError):
    """Raised when all rate-limit retry attempts are exhausted."""
```

Callers that require graceful degradation (e.g., returning a cached or default
response) catch `LLMRateLimitExhausted` explicitly:

```python
try:
    result = await call_with_retry(llm_call, prompt)
except LLMRateLimitExhausted:
    result = _fallback_response()
```

---

## Environment Flag: `BOS_AUTO_APPROVE`

| Value | Strategy | Effect |
|-------|----------|--------|
| `true` (default in CI) | `PERMISSIVE` | No human confirmation gate; retry immediately. |
| `false` (production default) | `CAREFUL` | Confirmation gate before high-cost LLM calls; reduces accidental burst. |

---

## Consequences

### Positive
- Transient 429 bursts resolve automatically within `≤ 3 × (2 + 4 + 8) = 42 s` max wall time.
- Jitter (`±0.5 s`) prevents synchronised retry storms when multiple agents hit the limit simultaneously.
- `LLMRateLimitExhausted` gives callers a clean signal for graceful degradation.
- WARNING-level logging makes rate-limit frequency visible in dashboards and alerting rules.

### Negative / Trade-offs
- Maximum added latency per exhausted call chain: ~28 s (2 + 4 + 8 s back-off, no jitter).
- `_RATE_LIMIT_MAX_RETRIES = 3` is a hard cap; bursty workloads may still exhaust retries
  under extreme load. Operators should monitor `bos_llm_rate_limit_total` counter
  (Prometheus) and tune the constant if p99 exhaustion rate exceeds 1 %.
- `BOS_AUTO_APPROVE=false` in production adds confirmation latency to the first call of
  each high-cost task; this is intentional and acceptable.

---

## Observability

All retry attempts emit:

```
WARNING ⚠️ [LLM] Rate-limit hit (attempt N/3). Retrying in X.Xs — <exc>
```

Exhaustion emits at ERROR level. Integrate with the `/bos/events` SSE stream to surface
rate-limit events to live dashboards.
