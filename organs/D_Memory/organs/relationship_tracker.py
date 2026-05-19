from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Claude-Code'
Authority: organs/D-Memory/AGENTS.md
Layer: L3
Constraint: "[!!] PERSONAL_CONTEXT_MEMORY"
Summary: 'RelationshipTracker — 人际关系图谱与互动历史追踪'
Tags:
- relationship
- social
- graph
- memory
- context
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Relationship Tracker ≡ Tracker
# 内涵 ≝ {Relationship, Tracker}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, RelationshipTracker)}
# 功能 ⊢ {Relationship_Tracker, Init_Relationship, Validate_Tracker}
# =============================================================================



import json
import logging
import os
import time
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any

from storage_dal import SQLiteError, SQLiteRelationalProvider

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane as _BaseMembrane

    BaseMembrane = _BaseMembrane  # type: ignore[misc]
except (ImportError, ModuleNotFoundError):

    class BaseMembrane:  # type: ignore[no-redef]
        def __init__(self, **kwargs: object) -> None:
            pass

        def validate_internal_state(self) -> bool:
            return True


_log = logging.getLogger(__name__)

# Predicate URIs
PRED_RELATIONSHIP = ":personRelationship"
PRED_INTERACTION = ":interactedWith"

# Relationship types
class RelationshipType(StrEnum):
    FAMILY = "family"
    FRIEND = "friend"
    COLLEAGUE = "colleague"
    CLIENT = "client"
    PARTNER = "partner"
    ACQUAINTANCE = "acquaintance"
    UNKNOWN = "unknown"


@dataclass
class InteractionRecord:
    """Single interaction with a person."""

    interaction_id: str
    person_id: str
    timestamp: float = field(default_factory=time.time)
    channel: str = "unknown"  # email | chat | meeting | call | etc.
    direction: str = "bidirectional"  # inbound | outbound | bidirectional
    sentiment: float = 0.5  # [-1.0, 1.0] negative to positive
    topics: list[str] = field(default_factory=list)
    summary: str = ""
    duration_minutes: float = 0.0
    outcome: str = ""  # positive | neutral | negative | pending
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "interaction_id": self.interaction_id,
            "person_id": self.person_id,
            "timestamp": self.timestamp,
            "channel": self.channel,
            "direction": self.direction,
            "sentiment": self.sentiment,
            "topics": self.topics,
            "summary": self.summary,
            "duration_minutes": self.duration_minutes,
            "outcome": self.outcome,
            "metadata": self.metadata,
        }


@dataclass
class PersonNode:
    """Person entity in the relationship graph."""

    person_id: str
    name: str = ""
    role: str = ""
    relationship_type: RelationshipType = RelationshipType.UNKNOWN
    affinity_score: float = 0.5  # [0.0, 1.0] — closeness/warmth
    trust_score: float = 0.5  # [0.0, 1.0]
    interaction_count: int = 0
    last_interaction: float = field(default_factory=time.time)
    created_at: float = field(default_factory=time.time)
    tags: list[str] = field(default_factory=list)
    properties: dict[str, Any] = field(default_factory=dict)

    def update_affinity(self, delta: float) -> None:
        self.affinity_score = max(0.0, min(1.0, self.affinity_score + delta))
        self.last_interaction = time.time()

    def update_trust(self, delta: float) -> None:
        self.trust_score = max(0.0, min(1.0, self.trust_score + delta))


class RelationshipTracker(BaseMembrane):
    """人际关系图谱 — 基于 FactGraph 的关系三元组 + 互动历史记录。

    架构:
    - PersonNode: 内存索引 (person_id -> PersonNode)
    - InteractionRecord: SQLite表 + LTM备份
    - FactGraph: 关系三元组持久化

    图谱查询能力:
    - 关系类型过滤
    - 时近排序
    - 亲密度加权
    - 上下文注入到 cognition
    """

    DEFAULT_AFFINITY_DECAY_DAYS = 30  # 无互动时亲和度衰减半衰期
    TRUST_GAIN_PER_INTERACTION = 0.02
    TRUST_LOSS_PER_WEEK = 0.01
    MAX_INTERACTIONS_PER_PERSON = 500

    def __init__(
        self,
        db_path: str | None = None,
        fact_graph: object | None = None,
        holo_memory: object | None = None,
        metadata_path: str = "organs/D-Memory/organs/relationship_tracker.py",
    ) -> None:
        super().__init__(metadata_path=metadata_path)
        self._people: dict[str, PersonNode] = {}
        self._interactions: dict[str, InteractionRecord] = {}
        self._interactions_by_person: dict[str, list[str]] = {}  # person_id -> [interaction_ids]
        self._fact_graph = fact_graph
        self._holo_memory = holo_memory
        self._db_path = db_path
        self._db: SQLiteRelationalProvider | None = (
            SQLiteRelationalProvider(db_path) if db_path else None
        )
        self._db_initialized = False

    # ------------------------------------------------------------------
    # Person Management
    # ------------------------------------------------------------------

    def add_person(
        self,
        person_id: str,
        name: str = "",
        role: str = "",
        relationship_type: RelationshipType | str = RelationshipType.UNKNOWN,
        tags: list[str] | None = None,
        properties: dict[str, Any] | None = None,
    ) -> PersonNode:
        """Register a person in the relationship graph."""
        if isinstance(relationship_type, str):
            try:
                relationship_type = RelationshipType(relationship_type)
            except ValueError:
                relationship_type = RelationshipType.UNKNOWN

        node = PersonNode(
            person_id=person_id,
            name=name,
            role=role,
            relationship_type=relationship_type,
            tags=tags or [],
            properties=properties or {},
        )
        self._people[person_id] = node
        self._persist_person(node)
        self._persist_to_fact_graph(node)
        self._log(f"Person added: {person_id} ({name}, type={relationship_type.value})")
        return node

    def get_person(self, person_id: str) -> PersonNode | None:
        return self._people.get(person_id)

    def update_person(
        self,
        person_id: str,
        name: str | None = None,
        role: str | None = None,
        relationship_type: RelationshipType | str | None = None,
        affinity_delta: float | None = None,
        trust_delta: float | None = None,
    ) -> PersonNode | None:
        """Update person metadata or scores."""
        node = self._people.get(person_id)
        if node is None:
            return None
        if name is not None:
            node.name = name
        if role is not None:
            node.role = role
        if relationship_type is not None:
            if isinstance(relationship_type, str):
                try:
                    relationship_type = RelationshipType(relationship_type)
                except ValueError:
                    relationship_type = RelationshipType.UNKNOWN
            node.relationship_type = relationship_type
        if affinity_delta is not None:
            node.update_affinity(affinity_delta)
        if trust_delta is not None:
            node.update_trust(trust_delta)
        self._persist_person(node)
        self._persist_to_fact_graph(node)
        return node

    def get_all_people(self) -> list[PersonNode]:
        """Get all registered persons."""
        return list(self._people.values())

    def get_people_by_type(self, rel_type: RelationshipType | str) -> list[PersonNode]:
        """Filter people by relationship type."""
        if isinstance(rel_type, str):
            try:
                rel_type = RelationshipType(rel_type)
            except ValueError:
                return []
        return [p for p in self._people.values() if p.relationship_type == rel_type]

    def get_top_contacts(self, limit: int = 10) -> list[PersonNode]:
        """Return most interacted contacts sorted by affinity."""
        people = sorted(
            self._people.values(),
            key=lambda p: (p.affinity_score, p.interaction_count, p.last_interaction),
            reverse=True,
        )
        return people[:limit]

    # ------------------------------------------------------------------
    # Interaction Recording
    # ------------------------------------------------------------------

    def record_interaction(
        self,
        person_id: str,
        channel: str = "unknown",
        direction: str = "bidirectional",
        sentiment: float = 0.5,
        topics: list[str] | None = None,
        summary: str = "",
        duration_minutes: float = 0.0,
        outcome: str = "neutral",
        metadata: dict[str, Any] | None = None,
    ) -> InteractionRecord:
        """Record a new interaction with a person."""
        import uuid

        interaction_id = f"ixn_{uuid.uuid4().hex[:12]}"

        record = InteractionRecord(
            interaction_id=interaction_id,
            person_id=person_id,
            timestamp=time.time(),
            channel=channel,
            direction=direction,
            sentiment=sentiment,
            topics=topics or [],
            summary=summary,
            duration_minutes=duration_minutes,
            outcome=outcome,
            metadata=metadata or {},
        )
        self._interactions[interaction_id] = record

        if person_id not in self._interactions_by_person:
            self._interactions_by_person[person_id] = []
        self._interactions_by_person[person_id].append(interaction_id)

        # Trim oldest if exceeding limit
        if len(self._interactions_by_person[person_id]) > self.MAX_INTERACTIONS_PER_PERSON:
            oldest_id = self._interactions_by_person[person_id].pop(0)
            self._interactions.pop(oldest_id, None)

        # Update person stats
        person = self._people.get(person_id)
        if person:
            person.interaction_count += 1
            person.last_interaction = record.timestamp
            # Sentiment-weighted affinity update
            sentiment_delta = (record.sentiment - 0.5) * 0.05
            person.update_affinity(sentiment_delta)
            # Trust gain
            person.update_trust(self.TRUST_GAIN_PER_INTERACTION)
            self._persist_person(person)
            self._persist_to_fact_graph(person)

        self._persist_interaction(record)
        return record

    def get_interactions(
        self, person_id: str, limit: int = 50, since: float | None = None
    ) -> list[InteractionRecord]:
        """Get interactions with a person."""
        ids = self._interactions_by_person.get(person_id, [])
        records = [self._interactions[i] for i in ids if i in self._interactions]
        if since is not None:
            records = [r for r in records if r.timestamp >= since]
        records.sort(key=lambda r: r.timestamp, reverse=True)
        return records[:limit]

    def get_interaction_count(self, person_id: str) -> int:
        return len(self._interactions_by_person.get(person_id, []))

    # ------------------------------------------------------------------
    # Context Injection
    # ------------------------------------------------------------------

    def inject_context(
        self, context: dict[str, Any], person_ids: list[str] | None = None, limit: int = 10
    ) -> dict[str, Any]:
        """Inject relationship context into cognition context.

        Args:
            context: The context dict to inject into
            person_ids: Specific persons to include (None = all)
            limit: Max persons to include

        Returns:
            Modified context dict with "_relationships" key
        """
        people = (
            [self._people[pid] for pid in person_ids if pid in self._people]
            if person_ids
            else self.get_top_contacts(limit=limit)
        )

        rel_data = {}
        for person in people:
            recent_interactions = self.get_interactions(person.person_id, limit=3)
            rel_data[person.person_id] = {
                "name": person.name,
                "role": person.role,
                "type": person.relationship_type.value,
                "affinity": round(person.affinity_score, 3),
                "trust": round(person.trust_score, 3),
                "interaction_count": person.interaction_count,
                "last_interaction": datetime.fromtimestamp(
                    person.last_interaction, tz=UTC
                ).isoformat(),
                "recent_interactions": [r.to_dict() for r in recent_interactions],
                "topics": list(
                    {
                        t
                        for r in recent_interactions
                        for t in r.topics
                    }
                ),
            }

        context["_relationships"] = rel_data
        return context

    # ------------------------------------------------------------------
    # Trust & Affinity Decay
    # ------------------------------------------------------------------

    def apply_decay(self) -> int:
        """Apply time-based trust decay to all people with no recent interactions."""
        now = time.time()
        decayed = 0
        for person in self._people.values():
            days_since = (now - person.last_interaction) / 86400.0
            if days_since > 7:  # No significant decay before 1 week
                weeks = int(days_since // 7)
                decay = weeks * self.TRUST_LOSS_PER_WEEK
                if decay > 0:
                    person.update_trust(-decay)
                    decayed += 1
                    self._persist_person(person)
        return decayed

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------

    def _init_db(self) -> None:
        """Initialize SQLite tables."""
        if self._db_initialized or self._db is None:
            return
        try:
            os.makedirs(os.path.dirname(self._db.db_path), exist_ok=True)
            with self._db:
                self._db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS people (
                        person_id TEXT PRIMARY KEY,
                        name TEXT NOT NULL DEFAULT '',
                        role TEXT NOT NULL DEFAULT '',
                        relationship_type TEXT NOT NULL DEFAULT 'unknown',
                        affinity_score REAL NOT NULL DEFAULT 0.5,
                        trust_score REAL NOT NULL DEFAULT 0.5,
                        interaction_count INTEGER NOT NULL DEFAULT 0,
                        last_interaction REAL NOT NULL,
                        created_at REAL NOT NULL,
                        tags TEXT NOT NULL DEFAULT '[]',
                        properties TEXT NOT NULL DEFAULT '{}'
                    )
                """
                )
                self._db.execute(
                    """
                    CREATE TABLE IF NOT EXISTS interactions (
                        interaction_id TEXT PRIMARY KEY,
                        person_id TEXT NOT NULL,
                        timestamp REAL NOT NULL,
                        channel TEXT NOT NULL DEFAULT 'unknown',
                        direction TEXT NOT NULL DEFAULT 'bidirectional',
                        sentiment REAL NOT NULL DEFAULT 0.5,
                        topics TEXT NOT NULL DEFAULT '[]',
                        summary TEXT NOT NULL DEFAULT '',
                        duration_minutes REAL NOT NULL DEFAULT 0.0,
                        outcome TEXT NOT NULL DEFAULT 'neutral',
                        metadata TEXT NOT NULL DEFAULT '{}'
                    )
                """
                )
                self._db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_interactions_person ON interactions(person_id)"
                )
                self._db.execute(
                    "CREATE INDEX IF NOT EXISTS idx_interactions_timestamp ON interactions(timestamp DESC)"
                )
            self._db_initialized = True
        except (ImportError, OSError) as e:
            _log.warning("[RelationshipTracker] DB init failed (non-fatal): %s", e)

    def _persist_person(self, person: PersonNode) -> None:
        self._init_db()
        if self._db is not None:
            try:
                with self._db:
                    self._db.execute(
                        """
                        INSERT OR REPLACE INTO people
                        (person_id, name, role, relationship_type, affinity_score, trust_score,
                         interaction_count, last_interaction, created_at, tags, properties)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            person.person_id,
                            person.name,
                            person.role,
                            person.relationship_type.value,
                            person.affinity_score,
                            person.trust_score,
                            person.interaction_count,
                            person.last_interaction,
                            person.created_at,
                            json.dumps(person.tags),
                            json.dumps(person.properties),
                        ),
                    )
            except (ImportError, OSError) as e:
                _log.debug("[RelationshipTracker] Person persist failed: %s", e)

    def _persist_interaction(self, record: InteractionRecord) -> None:
        self._init_db()
        if self._db is not None:
            try:
                with self._db:
                    self._db.execute(
                        """
                        INSERT OR REPLACE INTO interactions
                        (interaction_id, person_id, timestamp, channel, direction, sentiment,
                         topics, summary, duration_minutes, outcome, metadata)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            record.interaction_id,
                            record.person_id,
                            record.timestamp,
                            record.channel,
                            record.direction,
                            record.sentiment,
                            json.dumps(record.topics),
                            record.summary,
                            record.duration_minutes,
                            record.outcome,
                            json.dumps(record.metadata),
                        ),
                    )
            except (ImportError, OSError) as e:
                _log.debug("[RelationshipTracker] Interaction persist failed: %s", e)

    def _persist_to_fact_graph(self, person: PersonNode) -> None:
        if self._fact_graph is None:
            return
        try:
            obj_data = {
                "person_id": person.person_id,
                "name": person.name,
                "role": person.role,
                "type": person.relationship_type.value,
                "affinity": person.affinity_score,
                "trust": person.trust_score,
            }
            self._fact_graph.add_fact("user", PRED_RELATIONSHIP, person.person_id, obj_data)
        except (AttributeError, TypeError) as e:
            _log.debug("[RelationshipTracker] FactGraph persist failed: %s", e)

    def load_from_db(self) -> int:
        """Load people and interactions from SQLite on startup."""
        self._init_db()
        loaded = 0
        if self._db is not None:
            try:
                if not os.path.exists(self._db.db_path):
                    return 0

                # Load people
                rows = self._db.fetch_all("SELECT * FROM people")
                for row in rows:
                    node = PersonNode(
                        person_id=row["person_id"],
                        name=row["name"],
                        role=row["role"],
                        relationship_type=RelationshipType(row["relationship_type"]),
                        affinity_score=row["affinity_score"],
                        trust_score=row["trust_score"],
                        interaction_count=row["interaction_count"],
                        last_interaction=row["last_interaction"],
                        created_at=row["created_at"],
                        tags=json.loads(row["tags"]),
                        properties=json.loads(row["properties"]),
                    )
                    self._people[row["person_id"]] = node
                    loaded += 1

                # Load interactions
                ixn_rows = self._db.fetch_all(
                    "SELECT * FROM interactions ORDER BY timestamp DESC"
                )
                for row in ixn_rows:
                    record = InteractionRecord(
                        interaction_id=row["interaction_id"],
                        person_id=row["person_id"],
                        timestamp=row["timestamp"],
                        channel=row["channel"],
                        direction=row["direction"],
                        sentiment=row["sentiment"],
                        topics=json.loads(row["topics"]),
                        summary=row["summary"],
                        duration_minutes=row["duration_minutes"],
                        outcome=row["outcome"],
                        metadata=json.loads(row["metadata"]),
                    )
                    self._interactions[record.interaction_id] = record
                    if record.person_id not in self._interactions_by_person:
                        self._interactions_by_person[record.person_id] = []
                    self._interactions_by_person[record.person_id].append(record.interaction_id)

                self._log(f"Loaded {loaded} people and {len(self._interactions)} interactions")
            except (ImportError, OSError, SQLiteError, json.JSONDecodeError) as e:
                _log.warning("[RelationshipTracker] Load from DB failed: %s", e)
        return loaded

    def get_stats(self) -> dict[str, Any]:
        """Return relationship tracker statistics."""
        return {
            "total_people": len(self._people),
            "total_interactions": len(self._interactions),
            "by_type": {
                rt.value: len([p for p in self._people.values() if p.relationship_type == rt])
                for rt in RelationshipType
            },
            "avg_affinity": round(sum(p.affinity_score for p in self._people.values()) / max(1, len(self._people)), 3),
            "avg_trust": round(sum(p.trust_score for p in self._people.values()) / max(1, len(self._people)), 3),
        }

    def _log(self, message: str) -> None:
        _log.info("[RelationshipTracker] %s", message)

    def validate_internal_state(self) -> bool:
        for interaction_id, record in self._interactions.items():
            if record.person_id not in self._people:
                _log.warning("[RelationshipTracker] Interaction %s references unknown person %s",
                             interaction_id, record.person_id)
                return False
        return True


# ── Convenience singleton ──────────────────────────────────────────────
_relationship_tracker_singleton: RelationshipTracker | None = None


def get_relationship_tracker(
    db_path: str | None = None,
    fact_graph: object | None = None,
    holo_memory: object | None = None,
) -> RelationshipTracker:
    """Get the global RelationshipTracker singleton."""
    global _relationship_tracker_singleton
    if _relationship_tracker_singleton is None:
        _relationship_tracker_singleton = RelationshipTracker(
            db_path=db_path, fact_graph=fact_graph, holo_memory=holo_memory
        )
        _relationship_tracker_singleton.load_from_db()
    return _relationship_tracker_singleton
