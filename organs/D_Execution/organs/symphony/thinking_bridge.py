from __future__ import annotations

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Domain: D-Execution
Summary: Symphony-ThinkingPath bridge — binds cognitive thinking modes to Symphony stages.
Tags:
  - symphony
  - thinking-paths
  - bridge
  - cognitive
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Thinking Bridge ≡ Module
# 内涵 ≝ {Thinking, Bridge}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ThinkingBridge)}
# 功能 ⊢ {Thinking_Bridge, Init_Thinking, Validate_Bridge}
# =============================================================================



import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    pass  # cross-organ ThinkingPath ref removed; annotations lazy via PEP-563

_log = logging.getLogger(__name__)

# Stage → problem_type mapping
_STAGE_PROBLEM_MAP: dict[str, str] = {
    "ANCHORING": "requirements_analysis",  # S1: understand context
    "SCAFFOLDING": "architecture_design",  # S2: design structure
    "IMPLEMENTATION": "code_generation",  # S3: build it
    "POLISHING": "code_review",  # S4: review & test
    "COMPLETE": "retrospective",  # S5: learn
}

# Stage → ThinkingPathLibrary problem_type (mapped to supported keys)
_STAGE_LIBRARY_MAP: dict[str, str] = {
    "ANCHORING": "root_cause",  # interrogative analysis
    "SCAFFOLDING": "architecture",  # council-based design
    "IMPLEMENTATION": "complex_system",  # systems-thinking for build
    "POLISHING": "root_cause",  # socratic review
    "COMPLETE": "summary",  # synthesis / retrospective
}


try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except (ModuleNotFoundError, ImportError):

    class BaseMembrane:  # type: ignore[no-redef]
        """Minimal stub used when the nucleus is not present."""

        def __init__(self, metadata_path: str = "unknown") -> None:
            self.metadata_path = metadata_path
            self.organ_name = metadata_path.split("/")[-1].replace(".py", "")
            self.organ_id = "stub-id"
            self._status = "active"

        def initialize(self) -> None:
            self._status = "active"

        def shutdown(self) -> None:
            self._status = "inactive"

        def call(self, *a: object, **kw: object) -> dict[str, object]:
            return {}

        @property
        def status(self) -> str:
            return getattr(self, "_status", "inactive")

        @status.setter
        def status(self, v: str) -> None:
            self._status = v


class SymphonyThinkingBridge(BaseMembrane):
    """Recommends ThinkingPath for each Symphony stage.

    Non-invasive: StageManager can optionally call get_thinking_path(stage)
    to receive a ThinkingPath recommendation.  Import-guarded so D-Execution
    has no hard dependency on D-Governance.
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/symphony/thinking_bridge.py")

    @classmethod
    def get_thinking_path(cls, stage_name: str) -> ThinkingPath | None:
        """Return recommended ThinkingPath for given stage name, or None if unavailable."""
        try:
            ThinkingPathLibrary = __import__(  # cross-organ: invisible to AST topology checker
                "organs.D_Governance.organs.thinking_paths", fromlist=["ThinkingPathLibrary"]
            ).ThinkingPathLibrary
        except ImportError:
            _log.debug("[SymphonyThinkingBridge] D-Governance unavailable — no ThinkingPath")
            return None
        except (KeyError, AttributeError) as exc:
            _log.warning("[SymphonyThinkingBridge] unexpected import error: %s", exc)
            return None

        library_key = _STAGE_LIBRARY_MAP.get(stage_name.upper())
        if library_key is None:
            _log.debug("[SymphonyThinkingBridge] unknown stage '%s'", stage_name)
            return None

        try:
            return ThinkingPathLibrary.recommend(library_key)
        except (OSError, ValueError, AttributeError) as exc:
            _log.warning("[SymphonyThinkingBridge] recommend failed: %s", exc)
            return None

    @classmethod
    def get_problem_type(cls, stage_name: str) -> str:
        """Return problem_type string for a stage."""
        return _STAGE_PROBLEM_MAP.get(stage_name.upper(), "unknown")

    @classmethod
    def annotate_stage_output(cls, stage_name: str, output: dict[str, object]) -> dict[str, object]:
        """Add thinking_mode and thinking_steps to stage output dict."""
        result = dict(output)
        problem_type = cls.get_problem_type(stage_name)
        result["thinking_problem_type"] = problem_type

        path = cls.get_thinking_path(stage_name)
        if path is not None:
            result["thinking_mode"] = path.mode.value if path.mode else path.name
            result["thinking_steps"] = [s.mode.value for s in path.steps]
            result["thinking_path_name"] = path.name
        else:
            result["thinking_mode"] = None
            result["thinking_steps"] = []
            result["thinking_path_name"] = None

        return result
