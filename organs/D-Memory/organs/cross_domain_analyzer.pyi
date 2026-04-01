from dataclasses import dataclass, field
from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

@dataclass
class DomainRelation:
    source_domain: str
    target_domain: str
    relation_type: str
    strength: float
    last_updated: float
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass
class InformationFlow:
    source_id: str
    source_domain: str
    target_id: str
    target_domain: str
    flow_type: str
    timestamp: float
    metadata: dict[str, Any] = field(default_factory=dict)

class CrossDomainAnalyzer(BaseMembrane):
    db_path: Incomplete
    def __init__(self, db_path: str = None) -> None: ...
    def initialize(self) -> None: ...
    def discover_relations(self) -> list[DomainRelation]: ...
    def record_flow(
        self,
        source_id: str,
        source_domain: str,
        target_id: str,
        target_domain: str,
        flow_type: str,
        metadata: dict[str, Any] = None,
    ) -> None: ...
    def query_across_domains(
        self, query: str, domains: list[str] = None, limit: int = 10
    ) -> list[dict[str, Any]]: ...
    def get_domain_graph(self) -> dict[str, dict[str, Any]]: ...
    def analyze_flow_patterns(self) -> dict[str, Any]: ...
    def get_analysis_report(self) -> dict[str, Any]: ...
    def validate_internal_state(self) -> bool: ...

CrossDomainAnalyzerInstance: Incomplete
