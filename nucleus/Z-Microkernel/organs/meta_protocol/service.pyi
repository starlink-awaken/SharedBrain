from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    CognitiveResult as CognitiveResult,
)
from nucleus.Z_Microkernel.organs.meta_protocol.operations.base import (
    TransparencyAnnotation as TransparencyAnnotation,
)

class MetaProtocolService:
    @classmethod
    def get_instance(cls) -> MetaProtocolService: ...
    config: Incomplete
    def __init__(self) -> None: ...
    @property
    def operations(self) -> dict[str, Any]: ...
    @property
    def memory(self): ...
    def op1_future_lookback(
        self, decision: str, timepoint: str, context: dict | None = None
    ) -> CognitiveResult: ...
    def op2_multi_perspective_analysis(
        self, problem: str, perspectives: list[str] | None = None, context: dict | None = None
    ) -> CognitiveResult: ...
    def op3_counterfactual_test(
        self, decision: str, scenarios: list[str] | None = None, context: dict | None = None
    ) -> CognitiveResult: ...
    def op4_close_loop_validation(
        self,
        prediction: dict,
        actual_result: dict,
        assumptions: list[str],
        context: dict | None = None,
    ) -> CognitiveResult: ...
    def op5_process_audit(
        self,
        process_trace: dict,
        quality_standards: dict | None = None,
        context: dict | None = None,
    ) -> CognitiveResult: ...
    def op6_self_evolution(
        self,
        historical_data: dict,
        optimization_goals: list[str] | None = None,
        context: dict | None = None,
        dry_run: bool = False,
    ) -> CognitiveResult: ...
    def op7_knowledge_first(
        self, query: str, knowledge_sources: list[str] | None = None, context: dict | None = None
    ) -> CognitiveResult: ...
    def annotate_transparency(
        self,
        result: dict,
        perspectives_used: list[str],
        assumptions_made: list[str],
        uncertainty_intervals: dict | None = None,
    ) -> TransparencyAnnotation: ...
