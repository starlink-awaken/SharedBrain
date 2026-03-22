import enum
import time
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

class ValidationStatus(Enum):
    UNVALIDATED = "unvalidated"
    VALIDATING = "validating"
    VALID = "valid"
    INVALID = "invalid"
    PARTIAL = "partial"

class FalsePositiveType(Enum):
    OVER_STRICT = "over_strict"
    PATTERN_MISMATCH = "pattern_mismatch"
    CONTEXT_MISSING = "context_missing"
    FALSE_ALARM = "false_alarm"

class FalseNegativeType(Enum):
    OVER_LENIENT = "over_lenient"
    PATTERN_MISSING = "pattern_missing"
    EDGE_CASE = "edge_case"
    SILENT_FAILURE = "silent_failure"

@dataclass
class ConfidenceScore:
    score: float
    precision: float
    recall: float
    f1_score: float
    benchmark_pass_rate: float
    factors: dict[str, float] = field(default_factory=dict)

@dataclass
class FalsePositive:
    id: str
    declaration_name: str
    issue_type: FalsePositiveType
    description: str
    original_alignment_issue_id: str
    root_cause: str
    suggestion: str
    detected_at: float = field(default_factory=time.time)

@dataclass
class FalseNegative:
    id: str
    declaration_name: str
    issue_type: FalseNegativeType
    description: str
    expected_issue: str
    root_cause: str
    suggestion: str
    detected_at: float = field(default_factory=time.time)

@dataclass
class GroundTruth:
    id: str
    project: str
    version: str
    timestamp: float
    files: dict[str, Any]
    expected_alignment: dict[str, Any]
    source: str
    @classmethod
    def create_from_audit(
        cls, project: str, version: str, files: dict[str, Any], expected_alignment: dict[str, Any]
    ) -> GroundTruth: ...

@dataclass
class BenchmarkResult:
    suite_name: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    pass_rate: float
    details: list[dict[str, Any]]
    duration: float

@dataclass
class ValidationVerification:
    id: str
    alignment_report_id: str
    status: ValidationStatus
    confidence: ConfidenceScore
    false_positives: list[FalsePositive]
    false_negatives: list[FalseNegative]
    verified_at: float = field(default_factory=time.time)
    notes: str = ...

class DocType(enum.Enum):
    STATE = "State"
    REFERENCE = "Reference"
    PROCESS = "Process"
    INTERNAL = "Internal"
    INDEX = "Index"
    LAW = "Law"
    CONTEXT = "context"

class ValidationIssueSeverity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

@dataclass
class ValidationIssue:
    severity: ValidationIssueSeverity
    message: str
    doc_path: Path | None = ...
    field_name: str | None = ...
