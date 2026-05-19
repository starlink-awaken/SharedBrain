from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal, TypeAlias, TypedDict

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

OutputFormat: TypeAlias = Literal["markdown", "plain", "json"]

class ResultRecord(TypedDict, total=False):
    success: object
    status: object
    error: object
    exception: object
    output: object
    findings: object
    message: object
    result: object
    data: object
    content: object
    confidence: object
    quality: object
    score: object

ResultLike: TypeAlias = Mapping[str, object] | object

@dataclass
class SummaryReport:
    task_id: str
    summary: str
    success_count: int
    failure_count: int
    total_workers: int
    key_findings: list[str] = field(default_factory=list)
    confidence: float = ...
    output_format: OutputFormat = ...
    generated_at: datetime = field(default_factory=Incomplete)

class ResultSummarizer(BaseMembrane):
    def __init__(self) -> None: ...
    def summarize(
        self, results: list[ResultLike], task_id: str, *, output_format: str = "markdown"
    ) -> SummaryReport: ...
    def to_markdown(self, report: SummaryReport) -> str: ...
    def to_plain(self, report: SummaryReport) -> str: ...
    def to_json(self, report: SummaryReport) -> str: ...
    def render(self, report: SummaryReport) -> str: ...
