from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Literal

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class SummaryReport:
    task_id: str
    summary: str
    success_count: int
    failure_count: int
    total_workers: int
    key_findings: list[str] = field(default_factory=list)
    confidence: float = ...
    output_format: Literal["markdown", "plain", "json"] = ...
    generated_at: datetime = field(default_factory=Incomplete)

class ResultSummarizer(BaseMembrane):
    def __init__(self) -> None: ...
    def summarize(
        self, results: list[Any], task_id: str, *, output_format: str = "markdown"
    ) -> SummaryReport: ...
    def to_markdown(self, report: SummaryReport) -> str: ...
    def to_plain(self, report: SummaryReport) -> str: ...
    def to_json(self, report: SummaryReport) -> str: ...
    def render(self, report: SummaryReport) -> str: ...
