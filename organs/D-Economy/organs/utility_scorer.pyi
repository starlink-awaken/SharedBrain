from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane

BaseMembrane = object

class UtilityScorer(BaseMembrane):
    def score_task(
        self, domain: str, task_type: str, quality: float, latency_ms: float, eu_consumed: float
    ) -> float: ...
    def score_worker(
        self, success_rate: float, avg_quality: float, domain_coverage: int
    ) -> float: ...
    def marginal_system_utility(self, current_load: float, task_value: float) -> float: ...
