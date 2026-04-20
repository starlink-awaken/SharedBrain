# ---
# domain: D-Logos
# layer: organ
# status: active
# ---
from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable

from ..pipeline_models import ProgressInfo, StepResult


class PipelineStep(ABC):
    """Pipeline 步骤基类"""

    def __init__(self, name: str):
        self.name = name
        self._result: StepResult | None = None
        self._progress_callback: Callable[[ProgressInfo], None] | None = None

    @abstractmethod
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult:
        """执行步骤"""
        pass

    def set_progress_callback(self, callback: Callable[[ProgressInfo], None]):
        """设置进度回调"""
        self._progress_callback = callback

    def _update_progress(self, progress: ProgressInfo):
        """更新进度"""
        if self._progress_callback:
            self._progress_callback(progress)

    @property
    def result(self) -> StepResult | None:
        return self._result
