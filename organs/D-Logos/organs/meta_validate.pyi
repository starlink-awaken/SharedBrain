from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
from organs.D_Logos.organs.doc_type_validator import DocTypeValidator as DocTypeValidator
from organs.D_Logos.organs.meta_validate_benchmark import _MetaBenchmarkMixin
from organs.D_Logos.organs.meta_validate_persist import _MetaPersistenceMixin
from organs.D_Logos.organs.meta_validate_types import BenchmarkResult as BenchmarkResult
from organs.D_Logos.organs.meta_validate_types import ConfidenceScore as ConfidenceScore
from organs.D_Logos.organs.meta_validate_types import GroundTruth as GroundTruth
from organs.D_Logos.organs.meta_validate_types import (
    ValidationIssueSeverity as ValidationIssueSeverity,
)
from organs.D_Logos.organs.meta_validate_types import ValidationStatus as ValidationStatus
from organs.D_Logos.organs.meta_validate_types import (
    ValidationVerification as ValidationVerification,
)
from organs.D_Logos.organs.meta_validate_verify import _MetaVerifyMixin
from organs.D_Logos.organs.quality_probe import ScanResult

__all__ = [
    "BenchmarkResult",
    "ConfidenceScore",
    "DocTypeValidator",
    "GroundTruth",
    "MetaValidateEngine",
    "MetaValidationReport",
    "ValidationIssueSeverity",
    "ValidationResult",
    "ValidationStatus",
    "ValidationVerification",
]

class BaseMembrane:
    metadata_path: Incomplete
    organ_name: Incomplete
    organ_id: str
    def __init__(self, metadata_path: str = "unknown") -> None: ...
    def initialize(self) -> None: ...
    def shutdown(self) -> None: ...
    def call(self, *a, **kw): ...
    @property
    def status(self): ...
    @status.setter
    def status(self, v) -> None: ...

@dataclass
class ValidationResult:
    file_path: Path
    probe_issues: int
    manual_issues: int
    false_positives: int
    false_negatives: int
    accuracy: float
    precision: float
    recall: float
    def to_dict(self) -> dict: ...

@dataclass
class MetaValidationReport:
    timestamp: str
    sample_size: int
    total_results: int
    overall_accuracy: float
    overall_precision: float
    overall_recall: float
    false_positive_rate: float
    false_negative_rate: float
    calibration_suggestions: list[str]
    results: list[ValidationResult] = field(default_factory=list)
    def to_dict(self) -> dict: ...

class MetaValidateEngine(
    BaseMembrane, _MetaVerifyMixin, _MetaBenchmarkMixin, _MetaPersistenceMixin
):
    root: Incomplete
    data_dir: Incomplete
    config: Incomplete
    probe: Incomplete
    doc_type_validator: Incomplete
    ground_truths: dict[str, GroundTruth]
    validation_history: list[ValidationVerification]
    manual_checks: Incomplete
    def __init__(self, root: Path | str | None = None, config_path: str | None = None) -> None: ...
    def health_check(self) -> dict[str, Any]: ...
    def describe(self) -> dict[str, Any]: ...
    def heartbeat(self) -> dict[str, Any]: ...
    def call(self, action: str, **kwargs: Any) -> dict[str, Any]: ...
    def validate_sample(
        self, scan_dir: Path, sample_size: int = 30, pattern: str = "**/*.md"
    ) -> MetaValidationReport: ...
    def calibrate_scoring(self, historical_data: list[ScanResult]) -> dict[str, float]: ...
    def run_benchmark(self, suite_name: str) -> BenchmarkResult: ...
    def verify_alignment_result(
        self, alignment_report: Any, ground_truth: GroundTruth | None = None
    ) -> ValidationVerification: ...
