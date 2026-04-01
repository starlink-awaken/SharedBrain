import abc
from abc import ABC, abstractmethod
from collections.abc import Callable as Callable
from pathlib import Path

from _typeshed import Incomplete

from .alignment_engine import AlignmentEngine as AlignmentEngine
from .meta_evolve import MetaEvolveEngine as MetaEvolveEngine
from .meta_validate import MetaValidateEngine as MetaValidateEngine
from .pipeline_models import BatchItem as BatchItem
from .pipeline_models import BatchResult as BatchResult
from .pipeline_models import ProgressInfo as ProgressInfo
from .pipeline_models import StepResult as StepResult
from .pipeline_models import StepStatus as StepStatus

class PipelineStep(ABC, metaclass=abc.ABCMeta):
    name: Incomplete
    def __init__(self, name: str) -> None: ...
    @abstractmethod
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...
    def set_progress_callback(self, callback: Callable[[ProgressInfo], None]): ...
    @property
    def result(self) -> StepResult | None: ...

class ScanStep(PipelineStep):
    docs_dir: Incomplete
    code_dir: Incomplete
    parallel: Incomplete
    max_workers: Incomplete
    def __init__(
        self,
        docs_dir: Path | None = None,
        code_dir: Path | None = None,
        parallel: bool = True,
        max_workers: int = 4,
    ) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class BatchScanStep(PipelineStep):
    items: Incomplete
    parallel: Incomplete
    max_workers: Incomplete
    isolate_failures: Incomplete
    def __init__(
        self,
        items: list[BatchItem],
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class AlignStep(PipelineStep):
    def __init__(self) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class BatchAlignStep(PipelineStep):
    items: Incomplete
    parallel: Incomplete
    max_workers: Incomplete
    isolate_failures: Incomplete
    def __init__(
        self,
        items: list[BatchItem],
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class ValidateStep(PipelineStep):
    threshold: Incomplete
    def __init__(self, threshold: float = 90.0) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class BatchValidateStep(PipelineStep):
    items: Incomplete
    threshold: Incomplete
    parallel: Incomplete
    max_workers: Incomplete
    isolate_failures: Incomplete
    def __init__(
        self,
        items: list[BatchItem],
        threshold: float = 90.0,
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class EvolveStep(PipelineStep):
    auto_apply: Incomplete
    def __init__(self, auto_apply: bool = False) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class BatchEvolveStep(PipelineStep):
    items: Incomplete
    auto_apply: Incomplete
    parallel: Incomplete
    max_workers: Incomplete
    isolate_failures: Incomplete
    def __init__(
        self,
        items: list[BatchItem],
        auto_apply: bool = False,
        parallel: bool = True,
        max_workers: int = 4,
        isolate_failures: bool = True,
    ) -> None: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class RootNamespaceStep(PipelineStep):
    docs_root: Incomplete
    def __init__(self, docs_root: Path | None = None) -> None: ...
    def run(self, docs_root: Path) -> list[dict]: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class SectionIndexStep(PipelineStep):
    docs_root: Incomplete
    def __init__(self, docs_root: Path | None = None) -> None: ...
    def run(self, docs_root: Path) -> list[dict]: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...

class AgentContextStep(PipelineStep):
    root: Incomplete
    def __init__(self, root: Path | None = None) -> None: ...
    def run(self, root: Path) -> list[dict]: ...
    def execute(self, context: dict, progress: ProgressInfo) -> StepResult: ...
