# ---
# domain: workflows
# layer: tool
# status: active
# ---
"""D-Genesis bridge — connects pipeline results to evolution engine.

Functions:
    evaluate_roi                Analyze FactGraph for pattern potential
    distill_pipeline_patterns   Extract recurring patterns from pipeline results
    commit_pattern_to_genome    Persist patterns to genome
    suggest_evolution           Recommend evolution directions
    execute                     Orchestrate all 4 steps
"""

from workflows.dgenesis.bridge import (
    commit_pattern_to_genome,
    distill_pipeline_patterns,
    evaluate_roi,
    execute,
    suggest_evolution,
)

__all__ = [
    "evaluate_roi",
    "distill_pipeline_patterns",
    "commit_pattern_to_genome",
    "suggest_evolution",
    "execute",
]
