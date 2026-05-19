# ---
# domain: D-Memory
# layer: organ
# status: active
# ---
from __future__ import annotations

"""Shared access seam for FactGraph consumer scripts and workflows."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from nucleus.Z_Microkernel.facades import get_path_resolver

from .fact_graph import FactGraph, get_fact_graph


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


__all__ = [
    "FactRecord",
    "FactWriteSummary",
    "load_fact_graph",
    "resolve_fact_graph_db_path",
    "write_fact_records",
]
