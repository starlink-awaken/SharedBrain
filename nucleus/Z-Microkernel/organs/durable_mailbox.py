from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Durable Mailbox ≡ Module
# 内涵 ≝ {Durable, Mailbox}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, DurableMailbox)}
# 功能 ⊢ {Durable_Mailbox, Init_Durable, Validate_Mailbox}
# =============================================================================

# ---
# domain: Z-Microkernel
# layer: microkernel
# status: active
# ---

import logging
import time
import uuid
from dataclasses import dataclass, field

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

logger = logging.getLogger(__name__)

_DEFAULT_TTL = 604800  # 7 days


@dataclass
class MailboxMessage:
    message_id: str
    recipient: str
    sender: str
    payload: dict
    timestamp: float = field(default_factory=time.time)
    ttl_seconds: int = _DEFAULT_TTL
    read: bool = False

    @property
    def expired(self) -> bool:
        return (time.time() - self.timestamp) > self.ttl_seconds


class DurableMailbox(BaseMembrane):
    """Per-recipient durable async mailbox with TTL-based expiry."""

    def __init__(self, metadata_path: str = "durable_mailbox"):
        super().__init__(metadata_path=metadata_path)
        self._mailboxes: dict[str, list[MailboxMessage]] = {}
        self._index: dict[str, MailboxMessage] = {}  # message_id → msg

    # ------------------------------------------------------------------
    # Write
    # ------------------------------------------------------------------

    def send(
        self,
        recipient: str,
        sender: str,
        payload: dict,
        ttl_seconds: int = _DEFAULT_TTL,
    ) -> str:
        msg = MailboxMessage(
            message_id=str(uuid.uuid4()),
            recipient=recipient,
            sender=sender,
            payload=payload,
            timestamp=time.time(),
            ttl_seconds=ttl_seconds,
        )
        self._mailboxes.setdefault(recipient, []).append(msg)
        self._index[msg.message_id] = msg
        return msg.message_id

    # ------------------------------------------------------------------
    # Read
    # ------------------------------------------------------------------

    def receive(
        self, recipient: str, limit: int = 10
    ) -> list[MailboxMessage]:
        msgs = self._mailboxes.get(recipient, [])
        unread = [m for m in msgs if not m.read and not m.expired]
        return unread[:limit]

    def mark_read(self, message_id: str) -> None:
        msg = self._index.get(message_id)
        if msg is not None:
            msg.read = True

    def get_unread_count(self, recipient: str) -> int:
        msgs = self._mailboxes.get(recipient, [])
        return sum(1 for m in msgs if not m.read and not m.expired)

    def get_all_messages(self, recipient: str) -> list[MailboxMessage]:
        return [
            m
            for m in self._mailboxes.get(recipient, [])
            if not m.expired
        ]

    def delete_message(self, message_id: str) -> None:
        msg = self._index.pop(message_id, None)
        if msg is not None:
            box = self._mailboxes.get(msg.recipient, [])
            self._mailboxes[msg.recipient] = [
                m for m in box if m.message_id != message_id
            ]

    # ------------------------------------------------------------------
    # Maintenance
    # ------------------------------------------------------------------

    def gc_expired(self) -> int:
        removed = 0
        for recipient in list(self._mailboxes):
            before = len(self._mailboxes[recipient])
            alive = [
                m for m in self._mailboxes[recipient] if not m.expired
            ]
            removed += before - len(alive)
            for m in self._mailboxes[recipient]:
                if m.expired:
                    self._index.pop(m.message_id, None)
            self._mailboxes[recipient] = alive
        return removed

    def get_mailbox_stats(self) -> dict:
        total = sum(len(v) for v in self._mailboxes.values())
        unread = sum(
            1
            for msgs in self._mailboxes.values()
            for m in msgs
            if not m.read and not m.expired
        )
        expired = sum(
            1
            for msgs in self._mailboxes.values()
            for m in msgs
            if m.expired
        )
        return {
            "total_messages": total,
            "unread": unread,
            "expired": expired,
            "recipients": len(self._mailboxes),
        }
