from dataclasses import dataclass, field

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .graph_store import Entity as Entity
from .graph_store import GraphStore as GraphStore

@dataclass
class ImpactReport:
    changed_entities: list[Entity] = field(default_factory=list)
    direct_impacts: list[Entity] = field(default_factory=list)
    transitive_impacts: list[Entity] = field(default_factory=list)
    risk_score: float = ...
    suggested_tests: list[str] = field(default_factory=list)
    dependency_chains: list[list[str]] = field(default_factory=list)
    def to_dict(self) -> dict: ...

class ImpactAnalyzer(BaseMembrane):
    CHANGE_TYPE_WEIGHTS: Incomplete
    CHANGED_ENTITY_WEIGHT: float
    DIRECT_IMPACT_WEIGHT: float
    TRANSITIVE_IMPACT_WEIGHT: float
    MAX_RISK_SCORE: float
    DEFAULT_MAX_DEPTH: int
    DEFAULT_TEST_PATTERNS: Incomplete
    graph_store: Incomplete
    def __init__(
        self, graph_store: GraphStore | None = None, db_path: str | None = None
    ) -> None: ...
    def analyze_impact(
        self, changed_entity_ids: list[str], change_type: str = "modify"
    ) -> ImpactReport: ...
    def analyze_file_change(self, file_path: str, change_type: str = "modify") -> ImpactReport: ...
    def get_impact_summary(self, report: ImpactReport) -> str: ...
    def ping(self) -> bool: ...
