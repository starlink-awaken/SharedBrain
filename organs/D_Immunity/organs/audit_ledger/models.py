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
# Models ≡ Module
# 内涵 ≝ {Models}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Models)}
# 功能 ⊢ {Init_Models, Execute_Models, Validate_Models}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

import os
from dataclasses import dataclass, field

# HMAC signing key for audit chain integrity (optional – falls back to plain SHA-256)
AUDIT_SIGNING_KEY = os.environ.get("BOS_AUDIT_SIGNING_KEY", "")

_AUDIT_QUEUE_FLUSH_THRESHOLD = 8_000  # flush to DB before deque starts dropping


@dataclass
class AuditRecord:
    """A single immutable entry in the :class:`AuditLedger` hash chain.

    Attributes:
        row_id: Auto-incremented SQLite row identifier.
        timestamp: Unix epoch timestamp of the event.
        chain_hash: SHA-256 of this record concatenated with the previous hash.
        actor: Identifier of the agent or system component that performed the action.
        action: Name of the operation (e.g. ``"write"``, ``"SYSTEM_UPGRADE"``).
        resource: Target resource path or identifier.
        result: Outcome string (e.g. ``"SUCCESS"``, ``"DENIED"``).
        details: Optional free-form metadata dict for the event.
        prev_hash: Hash of the immediately preceding record, or
            ``"GENESIS_BLOCK"`` for the first entry.
    """

    row_id: int  # auto-incremented SQLite primary key
    timestamp: float  # Unix epoch (seconds, fractional)
    chain_hash: str  # SHA-256 of serialised entry + prev_hash
    actor: str  # agent/component that performed the action
    action: str  # operation name (e.g. "write", "SYSTEM_UPGRADE")
    resource: str  # target resource path or identifier
    result: str  # outcome ("SUCCESS", "DENIED", etc.)
    details: dict | None = field(default=None)  # optional free-form metadata
    prev_hash: str = field(default="GENESIS_BLOCK")  # hash of the preceding record


@dataclass
class VerificationResult:
    """Result of an audit ledger hash-chain integrity verification.

    Attributes:
        valid: True when every record's chain_hash matches its recomputed SHA-256.
        chain_length: Total number of records examined.
        first_violation_id: Row id of the first hash mismatch, or None if valid.
        violations: Human-readable description of every detected mismatch.
    """

    valid: bool
    chain_length: int
    first_violation_id: str | None = field(default=None)
    violations: list[str] = field(default_factory=list)
