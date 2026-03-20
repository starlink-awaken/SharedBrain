# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---
from __future__ import annotations

"""TTL-based session expiry using time.monotonic()."""

import threading
import time

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict


class SessionTimeoutPolicy:
    """Track session lifetimes and reject expired sessions.

    Parameters
    ----------
    default_ttl : float
        Default time-to-live in seconds.
    max_ttl : float
        Absolute maximum TTL (cannot be exceeded even if requested).
    """

    def __init__(self, default_ttl: float = 3600.0, max_ttl: float = 86400.0) -> None:
        if default_ttl <= 0 or max_ttl <= 0:
            raise ValueError("TTLs must be positive")
        self._default_ttl = default_ttl
        self._max_ttl = max_ttl
        # session_id → (created_at_monotonic, ttl_seconds)
        self._sessions: dict[str, tuple[float, float]] = {}
        self._lock = threading.Lock()

    def create_session(self, session_id: str, ttl: float | None = None) -> None:
        """Register a new session with optional custom TTL."""
        effective_ttl = min(ttl or self._default_ttl, self._max_ttl)
        with self._lock:
            self._sessions[session_id] = (time.monotonic(), effective_ttl)

    def destroy_session(self, session_id: str) -> bool:
        """Remove a session. Returns True if it existed."""
        with self._lock:
            return self._sessions.pop(session_id, None) is not None

    def evaluate(self, context: dict) -> PolicyResult:
        """Evaluate whether a session is still valid.

        context keys:
            session_id : str — identifier of the session
        """
        session_id: str = context.get("session_id", "")
        now = time.monotonic()

        with self._lock:
            entry = self._sessions.get(session_id)

        if entry is None:
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="SessionTimeoutPolicy",
                reason=f"Unknown session: {session_id!r}",
                metadata={"session_id": session_id},
            )

        created_at, ttl = entry
        elapsed = now - created_at
        remaining = ttl - elapsed

        if remaining <= 0:
            with self._lock:
                self._sessions.pop(session_id, None)
            return PolicyResult(
                verdict=PolicyVerdict.DENY,
                policy_name="SessionTimeoutPolicy",
                reason=f"Session {session_id!r} expired ({elapsed:.1f}s elapsed, TTL={ttl:.0f}s)",
                metadata={"session_id": session_id, "elapsed": elapsed, "ttl": ttl},
            )

        return PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="SessionTimeoutPolicy",
            reason=f"Session valid: {remaining:.1f}s remaining",
            metadata={"session_id": session_id, "remaining": remaining, "ttl": ttl},
        )

    def active_session_count(self) -> int:
        """Return number of tracked sessions (including possibly expired)."""
        with self._lock:
            return len(self._sessions)
