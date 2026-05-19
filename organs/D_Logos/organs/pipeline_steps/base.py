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
# Base ≡ Module
# 内涵 ≝ {Base}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Base)}
# 功能 ⊢ {Init_Base, Execute_Base, Validate_Base}
# =============================================================================

# ---
# domain: D-Logos
# layer: organ
# status: active
# ---

from abc import ABC, abstractmethod
from collections.abc import Callable

from ..pipeline_models import ProgressInfo, StepResult


class PipelineStep(ABC):
    """Pipeline 步骤基类"""

    def __init__(self, name: str) -> None:
        self.name = name
        self._result: StepResult | None = None
        self._progress_callback: Callable[[ProgressInfo], None] | None = None

    @abstractmethod
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        """执行步骤"""
        pass

    def set_progress_callback(self, callback: Callable[[ProgressInfo], None]) -> None:
        """设置进度回调"""
        self._progress_callback = callback

    def _update_progress(self, progress: ProgressInfo) -> None:
        """更新进度"""
        if self._progress_callback:
            self._progress_callback(progress)

    @property
    def result(self) -> StepResult | None:
        return self._result
