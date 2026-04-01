# ---
# domain: nucleus
# layer: microkernel
# status: active
# ---
from __future__ import annotations

"""
Durable control-plane messaging bridge backed by EventStore.

This module keeps nucleus isolated from organ runtime implementations by only
consuming contract-layer messaging records. It uses EventStore as an append-only
ledger for outbox/inbox/retry/dead-letter state and reconstructs the latest
status per message on demand.
"""

import uuid
from datetime import UTC, datetime
from typing import Any

from nucleus.Z_Microkernel.organs.event_store import EventStore
from nucleus.Z_Spore.interfaces.contracts import (
    DeadLetterRecord,
    InboxRecord,
    OutboxRecord,
    RetryRecord,
)


class DurableMessageBridge:
    """Append-only durable messaging bridge over the shared EventStore."""

    OUTBOX_TOPIC = "control_plane.outbox"
    INBOX_TOPIC = "control_plane.inbox"
    RETRY_TOPIC = "control_plane.retry"
    DEAD_LETTER_TOPIC = "control_plane.dead_letter"

    def __init__(self, event_store: EventStore | None = None) -> None:
        self._event_store = event_store or EventStore()

    @property
    def event_store(self) -> EventStore:
        return self._event_store

    def stage_delivery(
        self,
        *,
        source_id: str,
        target_id: str,
        topic: str,
        payload: dict[str, Any],
        trace_id: str = "",
        correlation_id: str = "",
    ) -> tuple[OutboxRecord, InboxRecord]:
        """Create queued outbox/inbox records for a new message delivery."""
        message_id = str(uuid.uuid4())
        created_at = self._now()
        outbox: OutboxRecord = {
            "message_id": message_id,
            "outbox_id": f"outbox:{message_id}",
            "source_id": source_id,
            "target_id": target_id,
            "topic": topic,
            "status": "queued",
            "created_at": created_at,
            "payload": payload,
        }
        inbox: InboxRecord = {
            "message_id": message_id,
            "inbox_id": f"inbox:{message_id}:{target_id}",
            "target_id": target_id,
            "topic": topic,
            "status": "queued",
            "created_at": created_at,
            "payload": payload,
        }
        self._add_optional_ids(outbox, trace_id=trace_id, correlation_id=correlation_id)
        self._add_optional_ids(inbox, trace_id=trace_id, correlation_id=correlation_id)
        self._publish(self.OUTBOX_TOPIC, outbox)
        self._publish(self.INBOX_TOPIC, inbox)
        return outbox, inbox

    def ack_delivery(self, *, message_id: str, target_id: str) -> InboxRecord:
        """Mark a queued/retrying delivery as acknowledged."""
        latest_inbox = self._get_required_inbox(message_id=message_id, target_id=target_id)
        latest_outbox = self._get_required_outbox(message_id=message_id)
        self._mark_message_processed(message_id, topics=[self.OUTBOX_TOPIC, self.INBOX_TOPIC])

        acked_outbox = dict(latest_outbox)
        acked_outbox["status"] = "acked"
        acked_outbox["created_at"] = self._now()

        acked_inbox = dict(latest_inbox)
        acked_inbox["status"] = "acked"
        acked_inbox["created_at"] = self._now()

        self._publish(self.OUTBOX_TOPIC, acked_outbox)
        self._publish(self.INBOX_TOPIC, acked_inbox)
        return acked_inbox

    def retry_delivery(
        self,
        *,
        message_id: str,
        target_id: str,
        reason: str,
        attempt_count: int,
        max_attempts: int,
        retry_after_s: float,
    ) -> RetryRecord:
        """Record retry metadata and move delivery status to retrying."""
        latest_inbox = self._get_required_inbox(message_id=message_id, target_id=target_id)
        latest_outbox = self._get_required_outbox(message_id=message_id)
        self._mark_message_processed(message_id, topics=[self.OUTBOX_TOPIC, self.INBOX_TOPIC])

        retry_record: RetryRecord = {
            "message_id": message_id,
            "attempt_count": attempt_count,
            "max_attempts": max_attempts,
            "retry_after_s": retry_after_s,
            "scheduled_at": self._now(),
            "reason": reason,
        }

        retrying_outbox = dict(latest_outbox)
        retrying_outbox["status"] = "retrying"
        retrying_outbox["created_at"] = self._now()

        retrying_inbox = dict(latest_inbox)
        retrying_inbox["status"] = "retrying"
        retrying_inbox["created_at"] = self._now()

        self._publish(self.RETRY_TOPIC, retry_record)
        self._publish(self.OUTBOX_TOPIC, retrying_outbox)
        self._publish(self.INBOX_TOPIC, retrying_inbox)
        return retry_record

    def move_to_dead_letter(
        self,
        *,
        message_id: str,
        reason: str,
        target_id: str | None = None,
    ) -> DeadLetterRecord:
        """Move a delivery into dead-letter state and append a dead-letter record."""
        latest_outbox = self._get_required_outbox(message_id=message_id)
        latest_inbox = (
            self._get_required_inbox(message_id=message_id, target_id=target_id)
            if target_id is not None
            else None
        )
        self._mark_message_processed(message_id, topics=[self.OUTBOX_TOPIC, self.INBOX_TOPIC])

        dead_letter: DeadLetterRecord = {
            "message_id": message_id,
            "topic": latest_outbox["topic"],
            "source_id": latest_outbox["source_id"],
            "failed_at": self._now(),
            "reason": reason,
            "payload": latest_outbox["payload"],
        }
        for key in ("target_id", "trace_id", "correlation_id"):
            if key in latest_outbox:
                dead_letter[key] = latest_outbox[key]

        dead_outbox = dict(latest_outbox)
        dead_outbox["status"] = "dead_letter"
        dead_outbox["created_at"] = self._now()

        self._publish(self.DEAD_LETTER_TOPIC, dead_letter)
        self._publish(self.OUTBOX_TOPIC, dead_outbox)

        if latest_inbox is not None:
            dead_inbox = dict(latest_inbox)
            dead_inbox["status"] = "dead_letter"
            dead_inbox["created_at"] = self._now()
            self._publish(self.INBOX_TOPIC, dead_inbox)

        return dead_letter

    def list_outbox(
        self,
        *,
        source_id: str | None = None,
        statuses: set[str] | None = None,
    ) -> list[OutboxRecord]:
        records = self._latest_records(self.OUTBOX_TOPIC)
        outbox_records = [record for record in records if self._matches_source(record, source_id)]
        return self._filter_status(outbox_records, statuses)

    def list_inbox(
        self,
        *,
        target_id: str | None = None,
        statuses: set[str] | None = None,
    ) -> list[InboxRecord]:
        records = self._latest_records(self.INBOX_TOPIC)
        inbox_records = [record for record in records if self._matches_target(record, target_id)]
        return self._filter_status(inbox_records, statuses)

    def list_retries(self, *, message_id: str | None = None) -> list[RetryRecord]:
        retries = self._replay_records(self.RETRY_TOPIC)
        if message_id is None:
            return retries
        return [record for record in retries if record["message_id"] == message_id]

    def list_dead_letters(
        self,
        *,
        target_id: str | None = None,
    ) -> list[DeadLetterRecord]:
        records = self._replay_records(self.DEAD_LETTER_TOPIC)
        if target_id is None:
            return records
        return [record for record in records if record.get("target_id") == target_id]

    def _get_required_outbox(self, *, message_id: str) -> OutboxRecord:
        for record in self._latest_records(self.OUTBOX_TOPIC):
            if record["message_id"] == message_id:
                return record
        raise ValueError(f"missing outbox record for message '{message_id}'")

    def _get_required_inbox(self, *, message_id: str, target_id: str | None) -> InboxRecord:
        for record in self._latest_records(self.INBOX_TOPIC):
            if record["message_id"] == message_id and (
                target_id is None or record["target_id"] == target_id
            ):
                return record
        raise ValueError(f"missing inbox record for message '{message_id}'")

    def _publish(self, topic: str, payload: dict[str, Any]) -> None:
        self._event_store.publish(
            topic,
            payload=payload,
            publisher="durable_message_bridge",
            subscribers=[],
        )

    def _latest_records(self, topic: str) -> list[dict[str, Any]]:
        latest: dict[str, dict[str, Any]] = {}
        for record in self._replay_records(topic):
            latest[record["message_id"]] = record
        return list(latest.values())

    def _replay_records(self, topic: str) -> list[dict[str, Any]]:
        return [dict(event.payload) for event in self._event_store.replay(topic)]

    def _mark_message_processed(self, message_id: str, *, topics: list[str]) -> None:
        for topic in topics:
            for event in self._event_store.list_unprocessed(topic):
                if event.payload.get("message_id") == message_id:
                    self._event_store.mark_processed(event.id)

    @staticmethod
    def _filter_status(
        records: list[dict[str, Any]],
        statuses: set[str] | None,
    ) -> list[dict[str, Any]]:
        if statuses is None:
            return records
        return [record for record in records if record["status"] in statuses]

    @staticmethod
    def _matches_source(record: dict[str, Any], source_id: str | None) -> bool:
        return source_id is None or record.get("source_id") == source_id

    @staticmethod
    def _matches_target(record: dict[str, Any], target_id: str | None) -> bool:
        return target_id is None or record.get("target_id") == target_id

    @staticmethod
    def _add_optional_ids(
        record: dict[str, Any],
        *,
        trace_id: str,
        correlation_id: str,
    ) -> None:
        if trace_id:
            record["trace_id"] = trace_id
        if correlation_id:
            record["correlation_id"] = correlation_id

    @staticmethod
    def _now() -> str:
        return datetime.now(UTC).isoformat()


__all__ = ["DurableMessageBridge"]
