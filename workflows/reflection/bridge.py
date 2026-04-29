# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""Reflection Bridge — connects autonomous_planner pipeline results to existing reflection infrastructure."""

from __future__ import annotations

import json
import logging
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DB_PATH = str(PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db")
REPORT_DIR = PROJECT_ROOT / "data" / "planning_results"
_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lazy import gates — these organs may not be installed/importable
# ---------------------------------------------------------------------------
_HAS_RETRO = False
_HAS_LESSON_CACHE = False
_HAS_PATTERN = False

try:
    from organs.D_Governance.organs.retrospective.retrospective import (
        RetrospectiveEngine,  # noqa: F401
    )
    _HAS_RETRO = True
except ImportError:
    pass

try:
    from organs.D_Excretion.organs.lesson_cache import LessonCache  # noqa: F401
    _HAS_LESSON_CACHE = True
except ImportError:
    pass

try:
    from organs.D_KnowledgeIntegration.services.pattern.pattern_extractor import (
        PatternExtractor,  # noqa: F401
    )
    _HAS_PATTERN = True
except ImportError:
    pass

__all__ = [
    "record_retrospective",
    "extract_lessons",
    "detect_patterns",
    "run_reflect",
]


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _load_last_result() -> dict[str, Any]:
    """Load the most recent pipeline result from disk."""
    path = REPORT_DIR / "last_result.json"
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {}


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def record_retrospective(pipeline_result: dict[str, Any] | None = None) -> bool:
    """Record a retrospective entry from a pipeline result.

    If *pipeline_result* is ``None`` the data is loaded from
    ``data/planning_results/last_result.json``.

    When the ``RetrospectiveEngine`` organ is available it is used for
    persistence; otherwise a JSON fallback is written to
    ``data/planning_results/retrospective_fallback.json``.
    """
    if pipeline_result is None:
        pipeline_result = _load_last_result()

    results_data: dict[str, Any] = pipeline_result.get("results", {})
    what_worked = [name for name, ok in results_data.items() if ok]
    what_failed = [name for name, ok in results_data.items() if not ok]

    if _HAS_RETRO:
        try:
            engine = RetrospectiveEngine()
            engine.record(
                iteration_id=pipeline_result.get("goal", ""),
                what_worked=what_worked,
                what_failed=what_failed,
                lessons=[],
                recommendations=[],
            )
            return True
        except (OSError, RuntimeError, ValueError, TypeError) as exc:
            _log.debug("RetrospectiveEngine failed: %s", exc)
            pass

    # Fallback: write JSON to disk
    fallback: dict[str, Any] = {
        "timestamp": datetime.now(UTC).isoformat(),
        "iteration_id": pipeline_result.get("goal", ""),
        "what_worked": what_worked,
        "what_failed": what_failed,
    }
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    (REPORT_DIR / "retrospective_fallback.json").write_text(
        json.dumps(fallback, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return True


def extract_lessons(pipeline_result: dict[str, Any]) -> list[dict[str, Any]]:
    """Extract lessons from failed pipeline steps.

    Iterates over ``pipeline_result["results"]`` and produces one lesson entry
    per failed step.  If the ``LessonCache`` organ is available each lesson is
    also stored via ``LessonCache.store_lesson()``.

    Always returns the list of lessons regardless of cache availability.
    """
    now_iso = datetime.now(UTC).isoformat()
    results_data: dict[str, Any] = pipeline_result.get("results", {})
    lessons: list[dict[str, Any]] = []

    for step_name, ok in results_data.items():
        if ok:
            continue
        lesson: dict[str, Any] = {
            "source": step_name,
            "lesson": f"Pipeline step '{step_name}' failed or returned unexpected result",
            "severity": "high",
            "timestamp": now_iso,
        }
        lessons.append(lesson)

    if _HAS_LESSON_CACHE and lessons:
        try:
            cache = LessonCache()
            for lesson in lessons:
                cache.store_lesson(lesson)
        except (OSError, RuntimeError, ValueError, TypeError) as exc:
            _log.debug("LessonCache failed: %s", exc)
            pass

    return lessons


def detect_patterns() -> list[dict[str, Any]]:
    """Detect frequent / co-occurrence patterns from the fact graph.

    When the ``PatternExtractor`` organ is available it is used for full
    extraction; otherwise a simple SQL co-occurrence query is run against
    the fact graph database.

    Returns a best-effort list of pattern dicts (may be empty).
    """
    if _HAS_PATTERN:
        try:
            import asyncio
            import inspect

            from organs.D_Memory.organs.fact_graph import FactGraph

            if inspect.iscoroutinefunction(FactGraph.federated_query):
                _log.debug("Skipping PatternExtractor: FactGraph.federated_query is async")
            else:
                fg = FactGraph(db_path=DB_PATH)
                extractor = PatternExtractor(fg, min_frequency=2)
                raw = asyncio.run(extractor.extract_patterns())
                return [
                    {
                        "pattern_type": p.pattern_type,
                        "entities": [str(f) for f in p.facts],
                        "frequency": p.frequency,
                        "confidence": p.confidence,
                    }
                    for p in raw
                ]
        except (OSError, RuntimeError, ValueError, TypeError, sqlite3.Error) as exc:
            _log.debug("PatternExtractor failed, falling back to SQL: %s", exc)
            pass

    # Fallback: simple co-occurrence query
    patterns: list[dict[str, Any]] = []
    conn: sqlite3.Connection | None = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT sub, COUNT(*) as cnt FROM fact_triples GROUP BY sub HAVING cnt > 1"
        ).fetchall()
        for row in rows:
            patterns.append(
                {
                    "pattern_type": "co_occurrence",
                    "entities": [row["sub"]],
                    "frequency": row["cnt"],
                    "confidence": 0.5,
                }
            )
    except sqlite3.Error as exc:
        _log.debug("SQL pattern fallback failed: %s", exc)
    finally:
        if conn is not None:
            conn.close()

    return patterns


def run_reflect(goal: str = "", auto: bool = True) -> bool:
    """Entry point for STEPS registry — runs the full reflection cycle.

    Steps:
        1. ``record_retrospective`` — persist what worked / what failed
        2. ``extract_lessons`` — distill lessons from failed steps
        3. ``detect_patterns`` — mine frequent patterns from the fact graph

    Returns ``True`` unconditionally (best-effort semantics).
    """
    print("  ▶ [reflection] Starting reflection cycle...")

    pipeline_result = _load_last_result()

    print("  ▶ [reflection] Step 1/3: Recording retrospective...")
    record_retrospective(pipeline_result)
    print("  ▶ [reflection] Retrospective recorded.")

    print("  ▶ [reflection] Step 2/3: Extracting lessons...")
    lessons = extract_lessons(pipeline_result)
    print(f"  ▶ [reflection] Extracted {len(lessons)} lessons.")

    print("  ▶ [reflection] Step 3/3: Detecting patterns...")
    patterns = detect_patterns()
    print(f"  ▶ [reflection] Found {len(patterns)} patterns.")

    print("  ▶ [reflection] Reflection cycle complete.")
    return True
