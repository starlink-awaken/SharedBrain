from collections.abc import Callable as Callable
from pathlib import Path

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .pipeline_models import BatchItem as BatchItem
from .pipeline_models import BatchResult as BatchResult
from .pipeline_models import PipelineState as PipelineState
from .pipeline_models import PipelineStatus as PipelineStatus
from .pipeline_models import ProgressInfo as ProgressInfo
from .pipeline_models import StepResult as StepResult
from .pipeline_models import StepStatus as StepStatus
from .pipeline_steps import AgentContextStep as AgentContextStep
from .pipeline_steps import AlignStep as AlignStep
from .pipeline_steps import BatchAlignStep as BatchAlignStep
from .pipeline_steps import BatchEvolveStep as BatchEvolveStep
from .pipeline_steps import BatchScanStep as BatchScanStep
from .pipeline_steps import BatchValidateStep as BatchValidateStep
from .pipeline_steps import EvolveStep as EvolveStep
from .pipeline_steps import PipelineStep as PipelineStep
from .pipeline_steps import RootNamespaceStep as RootNamespaceStep
from .pipeline_steps import ScanStep as ScanStep
from .pipeline_steps import SectionIndexStep as SectionIndexStep
from .pipeline_steps import ValidateStep as ValidateStep

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: str
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def call(self, *a: object, **kw: object) -> object: ...
    @property
    def status(self) -> object: ...
    @status.setter
    def status(self, v: object) -> None: ...

LAYER_AUTHORITY: dict[str, int]

class Pipeline(BaseMembrane):
    root: Incomplete
    checkpoint_dir: Incomplete
    enable_checkpoint: Incomplete
    max_workers: Incomplete
    def __init__(
        self,
        root: Path | str = ...,
        checkpoint_dir: Path | str | None = None,
        enable_checkpoint: bool = True,
        max_workers: int = 4,
    ) -> None: ...
    def add_step(self, step: PipelineStep) -> Pipeline: ...
    def remove_step(self, name: str) -> bool: ...
    def clear_steps(self) -> None: ...
    def health_check(self) -> dict: ...
    def run(
        self, resume: bool = False, progress_callback: Callable[[ProgressInfo], None] | None = None
    ) -> PipelineState: ...
    def run_batch(
        self,
        items: list[BatchItem],
        steps: list[str] | None = None,
        progress_callback: Callable[[ProgressInfo], None] | None = None,
    ) -> BatchResult: ...
    def get_progress(self) -> ProgressInfo: ...
    def get_results(self) -> dict: ...

def create_scan_pipeline(
    root: Path | str = ...,
    docs_dir: Path | str | None = None,
    code_dir: Path | str | None = None,
    parallel: bool = True,
    max_workers: int = 4,
) -> Pipeline: ...
def create_full_pipeline(
    root: Path | str = ...,
    docs_dir: Path | str | None = None,
    code_dir: Path | str | None = None,
    validate_threshold: float = 90.0,
    evolve_auto_apply: bool = False,
    parallel: bool = True,
    max_workers: int = 4,
    enable_doc_governance: bool = True,
) -> Pipeline: ...
def process_batch(
    paths: list[Path],
    root: Path | str = ...,
    steps: list[str] | None = None,
    max_workers: int = 4,
    progress_callback: Callable[[ProgressInfo], None] | None = None,
) -> BatchResult: ...
