import time
from dataclasses import dataclass, field

from rich.panel import Panel as Panel

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

@dataclass
class AggregatedReport:
    task_id: str
    total_workers: int
    successful: int
    failed: int
    success_rate: float
    avg_quality: float
    combined_output: str
    markdown_report: str
    key_findings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    eu_consumed: float = ...
    duration_s: float = ...
    orchestration_metadata: dict[str, dict[str, str]] = field(default_factory=dict)
    created_at: float = field(default_factory=time.time)

class ResultAggregator(BaseMembrane):
    def __init__(self) -> None: ...
    def aggregate(self, results: list, task_id: str = "") -> AggregatedReport: ...
    def to_markdown(self, report: AggregatedReport) -> str: ...
    def extract_key_findings(self, outputs: list[str]) -> list[str]: ...
    def to_rich_panel(self, report: AggregatedReport) -> Panel: ...
