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
# Knowledge Feedback Loop ≡ Module
# 内涵 ≝ {Knowledge, Feedback, Loop}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, KnowledgeFeedbackLoop)}
# 功能 ⊢ {Knowledge_Feedback, Feedback_Loop, Loop_Init}
# =============================================================================

# ---
# domain: D-Execution
# layer: organ
# status: active
# ---

from collections import defaultdict
from dataclasses import dataclass, field

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    class BaseMembrane:
        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")


@dataclass
class TaskResult:
    """Outcome of a completed task."""
    task_id: str
    success: bool
    output: dict = field(default_factory=dict)
    lessons: list[str] = field(default_factory=list)
    duration_ms: float = 0.0


class KnowledgeFeedbackLoop(BaseMembrane):
    """Captures task outcomes and distils them into reusable knowledge.

    Records results keyed by task_type (derived from task_id prefix before ':'
    or the full task_id when no prefix exists). Provides success-rate tracking,
    duration analytics, improvement suggestions, and context enrichment.
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="D-Execution/organs/engine/knowledge_feedback_loop.py")
        self._results: dict[str, list[TaskResult]] = defaultdict(list)

    @staticmethod
    def _extract_type(task_id: str) -> str:
        """Extract task type from task_id (prefix before ':' or full id)."""
        return task_id.split(":")[0] if ":" in task_id else task_id

    def record_result(self, result: TaskResult) -> None:
        """Store a task result indexed by task type."""
        task_type = self._extract_type(result.task_id)
        self._results[task_type].append(result)

    def get_lessons_for(self, task_type: str) -> list[str]:
        """Return all collected lessons for a given task type."""
        lessons: list[str] = []
        for r in self._results.get(task_type, []):
            lessons.extend(r.lessons)
        return lessons

    def get_success_rate(self, task_type: str) -> float:
        """Return the success rate (0.0–1.0) for a task type."""
        results = self._results.get(task_type, [])
        if not results:
            return 0.0
        return sum(1 for r in results if r.success) / len(results)

    def get_avg_duration(self, task_type: str) -> float:
        """Return the mean duration in ms for a task type."""
        results = self._results.get(task_type, [])
        if not results:
            return 0.0
        return sum(r.duration_ms for r in results) / len(results)

    def suggest_improvements(self, task_type: str) -> list[str]:
        """Generate improvement suggestions based on failure patterns."""
        results = self._results.get(task_type, [])
        if not results:
            return []

        suggestions: list[str] = []
        failures = [r for r in results if not r.success]
        successes = [r for r in results if r.success]

        if not failures:
            return ["No failures recorded — current approach is working well."]

        rate = len(failures) / len(results)
        if rate > 0.5:
            suggestions.append(
                f"High failure rate ({rate:.0%}): consider reviewing the task definition."
            )

        failure_lessons = []
        for f in failures:
            failure_lessons.extend(f.lessons)
        if failure_lessons:
            unique_lessons = list(dict.fromkeys(failure_lessons))
            suggestions.append(
                f"Recurring failure lessons: {'; '.join(unique_lessons[:5])}"
            )

        if successes and failures:
            avg_success = sum(s.duration_ms for s in successes) / len(successes)
            avg_fail = sum(f.duration_ms for f in failures) / len(failures)
            if avg_fail > avg_success * 2:
                suggestions.append(
                    "Failures take significantly longer — add early timeout or validation."
                )

        return suggestions

    def enrich_context(self, task_type: str, context: dict) -> dict:
        """Add historical insights to a task context dict."""
        enriched = dict(context)
        results = self._results.get(task_type, [])
        if not results:
            return enriched

        enriched["_feedback"] = {
            "success_rate": self.get_success_rate(task_type),
            "avg_duration_ms": self.get_avg_duration(task_type),
            "sample_count": len(results),
            "lessons": self.get_lessons_for(task_type)[-5:],
            "suggestions": self.suggest_improvements(task_type),
        }
        return enriched
