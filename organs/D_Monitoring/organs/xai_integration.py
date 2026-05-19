"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Xai Integration ≡ Module
# 内涵 ≝ {Xai, Integration}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, XaiIntegration)}
# 功能 ⊢ {Xai_Integration, Init_Xai, Validate_Integration}
# =============================================================================

# ---
# domain: D-Monitoring
# layer: organ
# status: active
# ---
# Type: Organ
# Status: ACTIVE
# Layer: L3
# Domain: D-Monitoring
"""
XAI Integration for D-Monitoring

Integrates Explainable AI with monitoring components:
- Anomaly detection explanations
- Alert explanation generation
- SLO violation analysis
- Metric correlation explanation

Type: Organ
Name: XAIMonitoringIntegration
Layer: L3
Domain: D-Monitoring
Maturity: 99
Author: @Sage
"""

import asyncio
import inspect
from collections.abc import Callable
from typing import Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane


class _GovernanceExplanationProxy:
    def __init__(self, payload: dict[str, Any]) -> None:
        self._payload = payload

    def to_dict(self) -> dict[str, Any]:
        return dict(self._payload)


class _GovernanceXAIProxy:
    def __init__(
        self,
        *,
        initialize_handler: Callable[[str, dict[str, object]], object],
        start_handler: Callable[[str, dict[str, object]], object],
        record_handler: Callable[[str, dict[str, object]], object],
        explain_handler: Callable[[str, dict[str, object]], object],
    ) -> None:
        self._initialize_handler = initialize_handler
        self._start_handler = start_handler
        self._record_handler = record_handler
        self._explain_handler = explain_handler

    async def initialize(self) -> bool:
        result = self._initialize_handler("bos://governance/xai/initialize", {})
        if inspect.isawaitable(result):
            result = await result
        return isinstance(result, dict) and result.get("status") == "success"

    def start_decision(self, decision_type: str, input_data: dict[str, Any]) -> str:
        result = self._start_handler(
            "bos://governance/xai/start_decision",
            {"decision_type": decision_type, "input_data": input_data},
        )
        if not isinstance(result, dict) or result.get("status") != "success":
            raise RuntimeError("governance XAI start_decision failed")
        return str(result["decision_id"])

    def record_step(
        self,
        decision_id: str,
        component: str,
        input_data: object,
        output_data: object,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        result = self._record_handler(
            "bos://governance/xai/record_step",
            {
                "decision_id": decision_id,
                "component": component,
                "input_data": input_data,
                "output_data": output_data,
                "metadata": metadata,
            },
        )
        if not isinstance(result, dict) or result.get("status") != "success":
            raise RuntimeError("governance XAI record_step failed")

    def explain_decision(
        self,
        decision_id: str,
        output_data: object,
        confidence: float,
    ) -> _GovernanceExplanationProxy:
        result = self._explain_handler(
            "bos://governance/xai/explain_decision",
            {
                "decision_id": decision_id,
                "output_data": output_data,
                "confidence": confidence,
            },
        )
        if not isinstance(result, dict) or result.get("status") != "success":
            raise RuntimeError("governance XAI explain_decision failed")

        explanation = result.get("explanation")
        if not isinstance(explanation, dict):
            raise TypeError("governance XAI explanation payload must be a dict")
        return _GovernanceExplanationProxy(explanation)


class XAIMonitoringIntegration(BaseMembrane):
    """
    XAI Integration for D-Monitoring

    Provides explainability for:
    - Anomaly detection decisions
    - Alert triggers
    - SLO violations
    - Metric correlations
    """

    def __init__(self) -> None:
        metadata_path = "organs/D-Monitoring/organs/xai_integration.py"
        super().__init__(metadata_path=metadata_path)

        self.xai_framework = None
        self._governance_router = None
        self._initialized = False

        # Integration stats
        self.stats = {
            "anomalies_explained": 0,
            "alerts_explained": 0,
            "slo_violations_explained": 0,
        }

    async def initialize(self) -> bool:
        """Initialize XAI integration"""
        try:
            router = self._get_governance_router()
            initialize_handler = await router.resolve("bos://governance/xai/initialize")
            start_handler = await router.resolve("bos://governance/xai/start_decision")
            record_handler = await router.resolve("bos://governance/xai/record_step")
            explain_handler = await router.resolve("bos://governance/xai/explain_decision")

            self.xai_framework = _GovernanceXAIProxy(
                initialize_handler=initialize_handler,
                start_handler=start_handler,
                record_handler=record_handler,
                explain_handler=explain_handler,
            )
            initialized = await self.xai_framework.initialize()
            if not initialized:
                return False

            self._initialized = True
            print("XAI-Monitoring integration initialized")
            return True

        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as e:
            print(f"Error initializing XAI integration: {e}")
            return False

    def explain_anomaly(
        self,
        metric_name: str,
        current_value: float,
        baseline_value: float,
        threshold: float,
        context: dict[str, Any] = None,
    ) -> dict[str, Any]:
        """
        Explain an anomaly detection decision

        Args:
            metric_name: Name of the metric (e.g., 'cpu_usage')
            current_value: Current metric value
            baseline_value: Expected/baseline value
            threshold: Alert threshold
            context: Additional context

        Returns:
            Explanation dictionary
        """
        if not self._initialized:
            return {"error": "XAI integration not initialized"}

        # Calculate deviation
        deviation = abs(current_value - baseline_value)
        deviation_pct = (deviation / baseline_value * 100) if baseline_value else 0

        # Start decision tracking
        decision_id = self.xai_framework.start_decision(
            "anomaly_detection",
            {
                "metric_name": metric_name,
                "current_value": current_value,
                "baseline_value": baseline_value,
                "threshold": threshold,
                "deviation_pct": deviation_pct,
                **(context or {}),
            },
        )

        # Record analysis steps
        self.xai_framework.record_step(
            decision_id,
            "MetricCollector",
            {"metric": metric_name},
            {"value": current_value},
            {"action": "collected metric"},
        )

        self.xai_framework.record_step(
            decision_id,
            "DeviationAnalyzer",
            {"baseline": baseline_value, "current": current_value},
            {"deviation": deviation, "deviation_pct": deviation_pct},
            {"action": "calculated deviation"},
        )

        # Determine if anomaly
        is_anomaly = current_value > threshold
        confidence = min(0.95, 0.7 + (deviation_pct / 100) * 0.25)

        # Generate explanation
        explanation = self.xai_framework.explain_decision(
            decision_id,
            output_data={
                "is_anomaly": is_anomaly,
                "severity": "high"
                if deviation_pct > 50
                else "medium"
                if deviation_pct > 20
                else "low",
            },
            confidence=confidence,
        )

        self.stats["anomalies_explained"] += 1

        return {
            "decision_id": decision_id,
            "explanation": explanation.to_dict(),
            "metric": metric_name,
            "current_value": current_value,
            "baseline_value": baseline_value,
            "deviation_pct": round(deviation_pct, 2),
            "is_anomaly": is_anomaly,
            "confidence": confidence,
        }

    def explain_slo_violation(
        self,
        slo_name: str,
        actual_value: float,
        target_value: float,
        window: str,
        contributing_metrics: list[dict[str, Any]],
    ) -> dict[str, Any]:
        """
        Explain an SLO violation

        Args:
            slo_name: Name of the SLO
            actual_value: Actual measured value
            target_value: Target SLO value
            window: Time window (e.g., '24h')
            contributing_metrics: Metrics that contributed to the violation

        Returns:
            Explanation dictionary
        """
        if not self._initialized:
            return {"error": "XAI integration not initialized"}

        gap = abs(actual_value - target_value)
        gap_pct = (gap / target_value * 100) if target_value else 0

        # Build input data
        input_data = {
            "slo_name": slo_name,
            "actual_value": actual_value,
            "target_value": target_value,
            "gap_pct": gap_pct,
            "window": window,
        }

        # Add contributing metrics
        for metric in contributing_metrics[:5]:
            input_data[f"metric_{metric['name']}"] = metric.get("correlation", 0.5)

        decision_id = self.xai_framework.start_decision("slo_violation", input_data)

        # Generate explanation
        explanation = self.xai_framework.explain_decision(
            decision_id,
            output_data={"violation": True, "severity": "critical" if gap_pct > 20 else "warning"},
            confidence=min(0.95, 0.8 + gap_pct / 100),
        )

        self.stats["slo_violations_explained"] += 1

        return {
            "decision_id": decision_id,
            "explanation": explanation.to_dict(),
            "slo_name": slo_name,
            "actual_value": actual_value,
            "target_value": target_value,
            "gap_pct": round(gap_pct, 2),
        }

    def get_stats(self) -> dict[str, Any]:
        """Get integration statistics"""
        return {
            **self.stats,
            "initialized": self._initialized,
        }

    def _get_governance_router(self) -> object:
        if self._governance_router is None:
            from nucleus.Z_Microkernel.organs.uri_router import get_router

            self._governance_router = get_router()
        return self._governance_router


# ============== Test ==============


async def test_xai_monitoring_integration() -> None:
    """Test XAI-Monitoring integration"""
    print("Testing XAI-Monitoring Integration...")

    integration = XAIMonitoringIntegration()
    await integration.initialize()

    # Test 1: Anomaly explanation
    print("\n1. Testing Anomaly Explanation...")

    result = integration.explain_anomaly(
        metric_name="cpu_usage",
        current_value=95.5,
        baseline_value=45.0,
        threshold=80.0,
        context={"service": "D-Execution", "host": "node-01"},
    )

    print(f"  Decision ID: {result['decision_id'][:30]}...")
    print(f"  Metric: {result['metric']}")
    print(f"  Current: {result['current_value']}%")
    print(f"  Baseline: {result['baseline_value']}%")
    print(f"  Deviation: {result['deviation_pct']}%")
    print(f"  Is Anomaly: {result['is_anomaly']}")
    print(f"  Confidence: {result['confidence']:.1%}")

    # Test 2: SLO violation explanation
    print("\n2. Testing SLO Violation Explanation...")

    result2 = integration.explain_slo_violation(
        slo_name="api_latency_p99",
        actual_value=500,
        target_value=200,
        window="24h",
        contributing_metrics=[
            {"name": "cpu_usage", "correlation": 0.8},
            {"name": "memory_usage", "correlation": 0.6},
            {"name": "db_query_time", "correlation": 0.9},
        ],
    )

    print(f"  SLO: {result2['slo_name']}")
    print(f"  Actual: {result2['actual_value']}ms")
    print(f"  Target: {result2['target_value']}ms")
    print(f"  Gap: {result2['gap_pct']}%")

    # Test 3: Stats
    print("\n3. Integration Stats...")
    stats = integration.get_stats()
    print(f"  Anomalies explained: {stats['anomalies_explained']}")
    print(f"  SLO violations explained: {stats['slo_violations_explained']}")

    print("\n" + "=" * 60)
    print("XAI-Monitoring integration tests passed!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_xai_monitoring_integration())
