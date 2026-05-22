# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Shared access seam for FactGraph consumer scripts and workflows."""

import logging
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from nucleus.Z_Microkernel.facades import get_path_resolver

from .fact_graph import FactGraph, get_fact_graph
from .storage_dal import SQLiteError, SQLiteRelationalProvider

_log = logging.getLogger(__name__)


@dataclass(frozen=True, slots=True)
class FactRecord:
    """A single fact triple to write through the shared access seam."""

    subject: str
    predicate: str
    object: str
    metadata: Mapping[str, object] | None = None


@dataclass(frozen=True, slots=True)
class FactWriteSummary:
    """Structured write result for batch-oriented consumers."""

    total: int
    injected: int
    skipped: int
    ids: tuple[str, ...]


def resolve_fact_graph_db_path() -> Path:
    """Return the canonical FactGraph database path for tooling consumers."""
    resolver = get_path_resolver()
    return Path(resolver.resolve_db("memory", "fact_graph.db"))


def load_fact_graph(*, db_path: str | None = None) -> FactGraph:
    """Load an explicit FactGraph instance or the default singleton."""
    if db_path is not None:
        return FactGraph(db_path=db_path)
    return get_fact_graph()


def write_fact_records(
    records: Sequence[FactRecord],
    *,
    db_path: str | None = None,
    skip_existing: bool = False,
) -> FactWriteSummary:
    """Write fact records through FactGraph with optional duplicate skipping."""
    graph = load_fact_graph(db_path=db_path)
    injected_ids: list[str] = []
    skipped = 0

    for record in records:
        if skip_existing and graph.query(
            sub=record.subject,
            pred=record.predicate,
            obj=record.object,
        ):
            skipped += 1
            continue

        fact_id = graph.add_fact(
            record.subject,
            record.predicate,
            record.object,
            metadata=dict(record.metadata) if record.metadata else None,
        )
        injected_ids.append(fact_id)

    return FactWriteSummary(
        total=len(records),
        injected=len(injected_ids),
        skipped=skipped,
        ids=tuple(injected_ids),
    )


def find_co_occurrence_patterns(
    *,
    db_path: str | None = None,
    min_frequency: int = 2,
) -> list[dict[str, object]]:
    """Return simple subject co-occurrence summaries through the shared access seam."""
    target_path = str(resolve_fact_graph_db_path()) if db_path is None else db_path
    provider = SQLiteRelationalProvider(target_path)
    try:
        rows = provider.fetch_all(
            "SELECT sub, COUNT(*) as cnt FROM fact_triples GROUP BY sub HAVING cnt >= ?",
            (min_frequency,),
        )
    finally:
        provider.disconnect()

    return [
        {
            "pattern_type": "co_occurrence",
            "entities": [row["sub"]],
            "frequency": row["cnt"],
            "confidence": 0.5,
        }
        for row in rows
    ]


def find_patterns_with_fallback(
    *,
    db_path: str | None = None,
    min_frequency: int = 2,
    primary_lookup: Callable[[str], list[dict[str, object]]] | None = None,
) -> list[dict[str, object]]:
    """Run a preferred pattern lookup and fall back to the shared SQL summary."""
    target_path = str(resolve_fact_graph_db_path()) if db_path is None else db_path

    if primary_lookup is not None:
        try:
            primary_patterns = primary_lookup(target_path)
            if primary_patterns:
                return primary_patterns
        except (OSError, RuntimeError, ValueError, TypeError, SQLiteError) as exc:
            _log.debug("Primary pattern lookup failed, using SQL fallback: %s", exc)

    return find_co_occurrence_patterns(
        db_path=target_path,
        min_frequency=min_frequency,
    )


__all__ = [
    "FactRecord",
    "FactWriteSummary",
    "find_co_occurrence_patterns",
    "find_patterns_with_fallback",
    "load_fact_graph",
    "resolve_fact_graph_db_path",
    "write_fact_records",
]
