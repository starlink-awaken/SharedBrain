"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Synapse ≡ Module
# 内涵 ≝ {Synapse}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Synapse)}
# 功能 ⊢ {Init_Synapse, Execute_Synapse, Validate_Synapse}
# =============================================================================

"""
---
Type: Interface
Status: ACTIVE
Layer: Z-Microkernel
Version: 1.0.0
Summary: Universal Synapse Architecture Interfaces — ISynapseWorker, MessageEnvelope, AgentCard
Authority: nucleus/Z-Microkernel/AGENTS.md
---

MessageEnvelope protocol:
- eu_budget: EU units (计算令牌数) authorized for this task (≥0, validated in __post_init__)
- context_hash: auto-generated SHA-256 of (source + target + type + payload JSON),
  truncated to 16 hex chars; computed in __post_init__ if not explicitly provided
- payload: arbitrary JSON-serializable dict
- TTL is not enforced at interface level; workers must check timestamp
"""


__all__ = [
    "ISynapseWorker",
    "AgentCard",
    "HeartbeatSnapshot",
    "MessageEnvelope",
    "Receipt",
    "VALID_TYPES",
    "parse_heartbeat_snapshot",
]

import hashlib
import json
import time
import uuid
from abc import ABC, abstractmethod
from collections.abc import Mapping
from dataclasses import dataclass, field
from typing import Any

#: Valid message type identifiers for :attr:`MessageEnvelope.type`.
#: Uppercase tokens (COMMAND, EVENT, RECEIPT, RESULT, ERROR) are the canonical
#: Z-Microkernel protocol types; lowercase tokens are convenience aliases used
#: by higher-layer organs.
VALID_TYPES: frozenset[str] = frozenset(
    {
        # Canonical Synapse protocol types
        "COMMAND",
        "EVENT",
        "RECEIPT",
        "RESULT",
        "ERROR",
        # Higher-layer convenience aliases
        "task",
        "query",
        "response",
        "broadcast",
        "heartbeat",
    }
)

HEARTBEAT_REQUIRED_KEYS: frozenset[str] = frozenset(
    {"status", "current_load", "active_tasks"}
)


@dataclass(frozen=True)
class HeartbeatSnapshot:
    """Validated worker heartbeat payload used by registry health checks."""

    status: str
    current_load: float
    active_tasks: int


def parse_heartbeat_snapshot(payload: Mapping[str, Any] | Any) -> HeartbeatSnapshot | None:
    """Validate and normalize a worker heartbeat payload.

    Returns ``None`` when the payload does not satisfy the explicit heartbeat
    contract required by :class:`ISynapseWorker`.
    """
    if not isinstance(payload, Mapping):
        return None
    if not HEARTBEAT_REQUIRED_KEYS.issubset(payload.keys()):
        return None

    status = payload.get("status")
    current_load = payload.get("current_load")
    active_tasks = payload.get("active_tasks")

    if not isinstance(status, str) or not status.strip():
        return None
    if not isinstance(current_load, (int, float)) or isinstance(current_load, bool):
        return None
    if not isinstance(active_tasks, int) or isinstance(active_tasks, bool) or active_tasks < 0:
        return None

    return HeartbeatSnapshot(
        status=status.strip().lower(),
        current_load=float(current_load),
        active_tasks=active_tasks,
    )


@dataclass
class AgentCard:
    """Agent capability card describing worker identity and capabilities.

    Attributes:
        capabilities: Non-empty list of capability identifiers this worker supports.
        cost_class: Relative cost tier — ``'low'``, ``'medium'``, or ``'high'``.
        mode: Operational mode — ``'active'`` (push-driven) or ``'passive'`` (pull-driven).
        max_eu_budget: Maximum EU units (计算令牌数) the worker will accept per envelope.
    """

    capabilities: list[str]
    cost_class: str  # e.g., 'low', 'medium', 'high'
    mode: str  # e.g., 'active', 'passive'
    max_eu_budget: float = 100.0

    def __post_init__(self) -> None:
        """Validate that capabilities is non-empty.

        Raises:
            ValueError: If ``capabilities`` is empty or not provided.
        """
        if not self.capabilities:
            raise ValueError("AgentCard.capabilities must not be empty")


@dataclass
class Receipt:
    """Acknowledgement returned by a worker after processing a MessageEnvelope.

    Attributes:
        envelope_id: ID of the originating :class:`MessageEnvelope`.
        status: ``'ACCEPTED'`` or ``'REJECTED'``.
        timestamp: Unix epoch time when the receipt was created.
        reason: Human-readable rejection reason; empty string when accepted.
        estimated_eu: Estimated EU units the worker expects to consume.
    """

    envelope_id: str
    status: str = "ACCEPTED"
    timestamp: float = field(default_factory=time.time)
    reason: str = ""  # Rejection reason if status != ACCEPTED
    estimated_eu: float = 0.0  # Estimated EU consumption


@dataclass
class MessageEnvelope:
    """Universal Message Envelope for Synapse inter-worker communication.

    Attributes:
        id: Auto-generated UUID4 unique identifier for this envelope.
        source: Logical ID of the sending agent or organ.
        source_id: Alias for *source*; provided for caller convenience.
        target: Logical ID or capability of the target worker.
        target_capability: Alias for *target*; provided for caller convenience.
        type: Message type — must be one of :data:`VALID_TYPES`.  Canonical
            protocol values are ``COMMAND``, ``EVENT``, ``RECEIPT``, ``RESULT``,
            ``ERROR``; higher-layer aliases are ``task``, ``query``,
            ``response``, ``broadcast``, ``heartbeat``.
        payload: Arbitrary JSON-serialisable dict carrying task data.
        context_hash: Auto-generated identifier computed as the SHA-256 of
            ``source + target + type + JSON(payload)`` (payload keys sorted),
            truncated to 16 hex chars; computed in ``__post_init__`` if not
            supplied explicitly.
        eu_budget: EU units (计算令牌数) authorised for this task; must be
            ``>= 0``.  Validated in ``__post_init__``.
        ttl: Time-to-live in seconds; ``0`` means no expiry.  Must be ``>= 0``
            (enforced in ``__post_init__``).
    """

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source: str = ""
    source_id: str = ""
    target: str = ""
    target_capability: str = ""
    type: str = "COMMAND"  # See VALID_TYPES for allowed values
    payload: dict[str, Any] = field(default_factory=dict)
    context_hash: str = ""
    eu_budget: float = 0.0
    ttl: int = 0

    def __post_init__(self) -> None:
        """Validate fields and derive *context_hash* from envelope metadata.

        Raises:
            ValueError: If ``eu_budget < 0``, ``ttl < 0``, or ``type`` is not
                in :data:`VALID_TYPES`.
        """
        if self.eu_budget < 0:
            raise ValueError(f"eu_budget must be >= 0, got {self.eu_budget}")
        if self.ttl < 0:
            raise ValueError(f"ttl must be >= 0, got {self.ttl}")
        if self.type not in VALID_TYPES:
            raise ValueError(
                f"type {self.type!r} is not valid; must be one of {sorted(VALID_TYPES)}"
            )
        if not self.context_hash:
            try:
                payload_str = json.dumps(self.payload, sort_keys=True, default=str)
            except (TypeError, ValueError):
                payload_str = str(self.payload)
            hash_input = f"{self.source}{self.target}{self.type}{payload_str}"
            self.context_hash = hashlib.sha256(hash_input.encode()).hexdigest()[:16]
        # Record creation timestamp for TTL expiry checks (not a dataclass field).
        object.__setattr__(self, "_created_at", time.time())

    @property
    def is_expired(self) -> bool:
        """Return ``True`` if this envelope's TTL has elapsed since creation.

        - ``ttl <= 0`` means no expiry; always returns ``False``.
          **Intentional**: ``ttl=0`` is the default and signals "never expires".
          A caller must set a positive TTL to enable expiry enforcement.
        - If the creation timestamp is unavailable for any reason, conservatively
          returns ``False`` (never wrongly discard a message).

        Returns:
            bool: ``True`` when ``(now - created_at) > ttl``; ``False`` otherwise.
        """
        if self.ttl <= 0:
            return False
        created: float | None = getattr(self, "_created_at", None)
        if created is None:
            return False
        return (time.time() - created) > self.ttl

    def sign(self, secret_key: str) -> None:
        """Sign this envelope with HMAC-SHA256. Stores hex digest in _signature."""
        import hmac
        created = getattr(self, "_created_at", time.time())
        payload_str = json.dumps(self.payload, sort_keys=True, default=str)
        msg = f"{self.id}{created}{payload_str}".encode()
        object.__setattr__(self, "_signature", hmac.new(secret_key.encode(), msg, "sha256").hexdigest())

    def verify(self, secret_key: str) -> bool:
        """Verify HMAC-SHA256 signature. Returns True only if intact."""
        import hmac
        signature = getattr(self, "_signature", None)
        if not signature:
            return False
        created = getattr(self, "_created_at", time.time())
        payload_str = json.dumps(self.payload, sort_keys=True, default=str)
        msg = f"{self.id}{created}{payload_str}".encode()
        expected = hmac.new(secret_key.encode(), msg, "sha256").hexdigest()
        return hmac.compare_digest(signature, expected)


class ISynapseWorker(ABC):
    """Base interface for all Synapse Workers.

    Implementors must provide :meth:`describe`, :meth:`accept`, and
    :meth:`heartbeat`.  Optionally override :meth:`execute` for async
    workflows.
    """

    @abstractmethod
    def describe(self) -> AgentCard:
        """Return an :class:`AgentCard` describing this worker's identity and capabilities.

        Called by ``SynapseRegistry`` at registration time and may be queried at
        any point.  Implementations should return a stable, idempotent description
        whose fields do not change with runtime state.

        Returns:
            AgentCard: Identity card containing ``capabilities``, ``cost_class``,
                ``mode``, and ``max_eu_budget``.  The ``capabilities`` list must
                not be empty.

        Raises:
            No exceptions should be raised by this method.
        """

    @abstractmethod
    def accept(self, envelope: MessageEnvelope) -> Receipt:
        """Accept a message envelope and execute (or enqueue) the requested task.

        Implementations MUST validate ``envelope.eu_budget >= 0`` before
        processing (the value is guaranteed non-negative by
        :meth:`MessageEnvelope.__post_init__`, but downstream workers should
        re-validate against their own remaining budget before accepting work).
        Return a rejected :class:`Receipt` rather than raising exceptions when
        the budget is exceeded or the payload is malformed.

        Args:
            envelope: :class:`MessageEnvelope` containing ``id``, ``payload``,
                ``eu_budget``, ``source``, ``target``, ``type``, and
                ``context_hash``.  ``eu_budget`` is guaranteed ``>= 0`` by
                :meth:`MessageEnvelope.__post_init__`.

        Returns:
            Receipt: ``status='ACCEPTED'`` with ``envelope_id`` and
                ``estimated_eu`` on success; ``status='REJECTED'`` with a
                human-readable ``reason`` on failure.

        Raises:
            No exceptions — all error conditions are communicated via the
                returned :class:`Receipt`.  If an implementation does raise,
                callers should treat it as an unrecoverable error.
        """

    @abstractmethod
    def heartbeat(self) -> dict[str, Any]:
        """Return a snapshot of current health status and load metrics.

        Called periodically by ``SynapseRegistry`` for health monitoring and
        load-balancing decisions.  This method must be lightweight and fast
        (< 10 ms) and must not perform any I/O.

        Returns:
            dict with at least the following keys:

            - ``status`` (str): ``'healthy'`` | ``'degraded'`` | ``'overloaded'``
            - ``current_load`` (float): Normalised load factor in ``[0.0, 1.0]``.
            - ``active_tasks`` (int): Number of tasks currently being executed.

            Implementations may include additional diagnostic keys such as
            ``remaining_eu`` or ``queue_depth``, but the three keys above are
            mandatory. Compatibility aliases such as ``health`` or ``healthy``
            are not part of the contract and must not be relied on by callers.

        Raises:
            No exceptions should be raised by this method.
        """

    async def execute(self, envelope: MessageEnvelope) -> MessageEnvelope:
        """Execute a task asynchronously and return a result envelope.

        Optional async counterpart to :meth:`accept`.  The default
        implementation raises :exc:`NotImplementedError`.  Override in
        subclasses that support async execution workflows.

        Not declared ``@abstractmethod`` so that existing :class:`ISynapseWorker`
        subclasses that only implement the synchronous API are not broken.

        Args:
            envelope: :class:`MessageEnvelope` carrying the task payload and
                metadata (``eu_budget``, ``ttl``, etc.).

        Returns:
            MessageEnvelope: A new envelope with ``type='RESULT'`` (or
                ``type='ERROR'``) containing the execution outcome in
                ``payload``.

        Raises:
            NotImplementedError: Always, unless overridden by a subclass.
        """
        raise NotImplementedError(
            f"{type(self).__name__}.execute() is not implemented. "
            "Override this method to support async execution workflows."
        )
