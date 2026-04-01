from dataclasses import dataclass

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

from .graph_store import Entity as Entity
from .graph_store import GraphStore as GraphStore
from .impact_analyzer import ImpactAnalyzer as ImpactAnalyzer
from .impact_analyzer import ImpactReport as ImpactReport
from .query_engine import GraphQueryEngine as GraphQueryEngine

@dataclass
class SelectionTestInfo:
    test_file: str
    test_function: str | None
    test_class: str | None
    line_number: int
    decorators: list[str]
    estimated_duration: float
    last_modified: float
    entity_mappings: list[str]

@dataclass
class SelectionItem:
    test_file: str
    test_function: str | None
    selection_reason: str
    priority: int
    estimated_duration: float
    coverage_score: float
    strategy: str

@dataclass
class SelectionReport:
    selected_tests: list[SelectionItem]
    total_tests_in_suite: int
    selection_ratio: float
    estimated_duration: float
    coverage_percentage: float
    selection_breakdown: dict[str, int]
    parallel_groups: list[list[SelectionItem]]
    def to_dict(self) -> dict: ...
    def get_summary(self) -> str: ...

@dataclass
class SelectionHistoryRecord:
    test_file: str
    test_function: str | None
    passed: bool
    duration: float
    timestamp: float
    changed_files: list[str]
    failure_reason: str | None = ...

class SmartTestSelector(BaseMembrane):
    STRATEGY_PRIORITIES: Incomplete
    DEFAULT_STRATEGIES: Incomplete
    DEFAULT_TEST_PATTERNS: Incomplete
    DEFAULT_MAX_DEPTH: int
    store: Incomplete
    engine: Incomplete
    impact_analyzer: Incomplete
    test_history_db: Incomplete
    def __init__(
        self,
        graph_store: GraphStore,
        query_engine: GraphQueryEngine,
        test_history_db: str | None = None,
    ) -> None: ...
    def select_tests(
        self,
        changed_files: list[str],
        strategies: list[str] | None = None,
        max_tests: int | None = None,
        max_duration: float | None = None,
        min_coverage: float = 0.8,
    ) -> SelectionReport: ...
    def discover_tests(
        self, test_directory: str = "tests", pattern: str = "test_*.py"
    ) -> list[SelectionTestInfo]: ...
    def update_test_history(self, test_results: dict[str, dict]) -> bool: ...
    def get_test_coverage_for_entity(self, entity_id: str) -> list[str]: ...
    def register_test_coverage(
        self,
        test_file: str,
        test_function: str | None,
        entity_ids: list[str],
        coverage_type: str = "direct",
    ) -> bool: ...
    def analyze_test_failure_patterns(self, test_file: str) -> dict: ...
    def ping(self) -> bool: ...
