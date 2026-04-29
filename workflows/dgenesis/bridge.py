# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""D-Genesis bridge — orchestrates fact analysis, pattern distillation, genome commit, and evolution suggestion."""
from __future__ import annotations

import sqlite3
from datetime import UTC, datetime
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
DB_PATH = PROJECT_ROOT / "data" / "db" / "organs" / "memory" / "fact_graph.db"
GENOME_DIR = PROJECT_ROOT / "data" / "genome"
PLANNING_RESULTS = PROJECT_ROOT / "data" / "planning_results" / "last_result.json"

# Lazy import gate — D-Genesis organs are optional
_HAS_DGENESIS = False
try:
    from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor  # noqa: F401
    from organs.D_Genesis.organs.evolution_forge import EvolutionForge  # noqa: F401
    from organs.D_Genesis.organs.evolution_loop import EvolutionLoop  # noqa: F401
    _HAS_DGENESIS = True
except ImportError:
    pass


def evaluate_roi() -> dict:
    """Analyze FactGraph for pattern potential.

    Returns:
        dict with keys: total_facts, high_confidence_count, resolved_conflicts,
                        pattern_candidates, message
    """
    if not DB_PATH.exists():
        return {
            "total_facts": 0,
            "high_confidence_count": 0,
            "resolved_conflicts": 0,
            "pattern_candidates": 0,
            "message": "FactGraph DB not found at {DB_PATH}",
        }

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    # Total facts
    cursor.execute("SELECT COUNT(*) AS cnt FROM fact_triples")
    total_facts = cursor.fetchone()["cnt"]

    # High confidence: metadata JSON confidence > 0.7
    cursor.execute(
        "SELECT COUNT(*) AS cnt FROM fact_triples WHERE json_extract(metadata, '$.confidence') > 0.7"
    )
    high_confidence_count = cursor.fetchone()["cnt"]

    # Resolved conflicts: metadata has council_weight
    cursor.execute(
        "SELECT COUNT(*) AS cnt FROM fact_triples WHERE json_extract(metadata, '$.council_weight') IS NOT NULL"
    )
    resolved_conflicts = cursor.fetchone()["cnt"]

    # Pattern candidates: facts with same sub but different pred (entity with multiple preds)
    cursor.execute(
        "SELECT sub, COUNT(DISTINCT pred) AS pred_count FROM fact_triples GROUP BY sub HAVING pred_count > 1"
    )
    pattern_candidates = len(cursor.fetchall())

    conn.close()

    return {
        "total_facts": total_facts,
        "high_confidence_count": high_confidence_count,
        "resolved_conflicts": resolved_conflicts,
        "pattern_candidates": pattern_candidates,
        "message": f"FactGraph analyzed: {total_facts} facts, {high_confidence_count} high confidence, "
        f"{resolved_conflicts} resolved conflicts, {pattern_candidates} pattern candidates",
    }


def distill_pipeline_patterns() -> list[dict]:
    """Extract recurring patterns from pipeline results.

    Tries D-Genesis (EvolutionForge / EvolutionLoop) first; falls back to
    local heuristic analysis.

    Returns:
        list of dicts with keys: pattern_type, frequency, confidence, entities
    """
    if _HAS_DGENESIS:
        try:
            from organs.D_Genesis.organs.evolution_forge import EvolutionForge  # noqa: F811

            forge = EvolutionForge()
            result = forge.analyze(str(DB_PATH))
            if result and isinstance(result, list):
                return result
        except (ImportError, RuntimeError, AttributeError):
            pass

        try:
            from organs.D_Genesis.organs.evolution_loop import EvolutionLoop  # noqa: F811

            loop = EvolutionLoop()
            result = loop.analyze(str(DB_PATH))
            if result and isinstance(result, list):
                return result
        except (ImportError, RuntimeError, AttributeError):
            pass

    # Fallback: group facts by sub, return patterns where entity has > 2 facts
    if not DB_PATH.exists():
        return []

    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute(
        "SELECT sub, COUNT(*) AS cnt FROM fact_triples GROUP BY sub HAVING cnt > 2 ORDER BY cnt DESC"
    )
    patterns: list[dict] = []
    for row in cursor.fetchall():
        cursor2 = conn.cursor()
        cursor2.execute(
            "SELECT DISTINCT pred FROM fact_triples WHERE sub = ?", (row["sub"],)
        )
        preds = [r[0] for r in cursor2.fetchall()]
        patterns.append(
            {
                "pattern_type": "entity_facts",
                "frequency": row["cnt"],
                "confidence": min(0.5 + row["cnt"] * 0.1, 1.0),
                "entities": [row["sub"]],
                "predicates": preds,
            }
        )
    conn.close()

    return patterns


def commit_pattern_to_genome(patterns: list[dict]) -> str:
    """Persist patterns to genome as a timestamped Python module.

    Args:
        patterns: list of pattern dicts from distill_pipeline_patterns

    Returns:
        path of the written genome file
    """
    GENOME_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S")
    filename = f"knowledge_distilled_{timestamp}.py"
    filepath = GENOME_DIR / filename

    lines = [
        f'"""D-Genesis knowledge distillation — {timestamp}."""',
        "",
        "PATTERNS = [",
    ]
    for p in patterns:
        lines.append("    {")
        for k, v in p.items():
            lines.append(f"        {k!r}: {v!r},")
        lines.append("    },")
    lines.append("]")
    lines.append("")

    filepath.write_text("\n".join(lines), encoding="utf-8")

    # Try ArchetypeExtractor commit
    if _HAS_DGENESIS and patterns:
        try:
            from organs.D_Genesis.organs.archetype_extractor import ArchetypeExtractor  # noqa: F811

            extractor = ArchetypeExtractor()
            extractor.commit_archetype(patterns)
        except (ImportError, RuntimeError, AttributeError, TypeError):
            pass

    return str(filepath)


def suggest_evolution() -> dict:
    """Analyze patterns and recommend evolution directions.

    Returns:
        dict with keys: suggestions, priority, reasoning, method
    """
    roi = evaluate_roi()

    suggestions: list[str] = []
    priority: str = "low"
    reasoning_parts: list[str] = []

    if roi["total_facts"] == 0:
        suggestions.append("Ingest more facts before evolution")
        reasoning_parts.append("FactGraph is empty — no basis for evolution")
    else:
        suggestions.append(f"Explore top-{min(roi['pattern_candidates'], 5)} pattern candidates")
        reasoning_parts.append(f"{roi['pattern_candidates']} entities with multi-predicate patterns detected")

    if roi["high_confidence_count"] > roi["total_facts"] * 0.5:
        suggestions.append("Promote high-confidence facts to genome anchors")
        reasoning_parts.append("Majority of facts have confidence > 0.7 — stable foundation for anchoring")

    if roi["resolved_conflicts"] > 0:
        suggestions.append("Review resolved conflict weights for bias")
        reasoning_parts.append(f"{roi['resolved_conflicts']} conflicts resolved via council — worth auditing weight distribution")

    # Determine priority
    if roi["total_facts"] > 100 and roi["pattern_candidates"] > 10:
        priority = "high"
    elif roi["total_facts"] > 20:
        priority = "medium"

    method = "dgenesis_organs" if _HAS_DGENESIS else "local_fallback"

    return {
        "suggestions": suggestions,
        "priority": priority,
        "reasoning": "; ".join(reasoning_parts) or "Insufficient data for meaningful suggestions",
        "method": method,
    }


def execute(goal: str = "", auto: bool = True) -> bool:
    """Orchestrate all 4 D-Genesis bridge steps.

    Args:
        goal: optional description of the evolution goal
        auto: if True, proceeds without confirmation prompts

    Returns:
        True on successful completion
    """
    print("  ▶ evaluate_roi")
    roi = evaluate_roi()
    print(f"     {roi['message']}")

    print("  ▶ distill_pipeline_patterns")
    patterns = distill_pipeline_patterns()
    print(f"     Found {len(patterns)} patterns")

    print("  ▶ commit_pattern_to_genome")
    genome_path = commit_pattern_to_genome(patterns)
    print(f"     Written to {genome_path}")

    print("  ▶ suggest_evolution")
    suggestion = suggest_evolution()
    print(f"     Priority: {suggestion['priority']}, Method: {suggestion['method']}")
    for s in suggestion["suggestions"]:
        print(f"       - {s}")

    return True
