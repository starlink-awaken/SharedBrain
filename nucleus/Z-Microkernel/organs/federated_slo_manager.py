from __future__ import annotations

"""
---
Type: Infrastructure
Status: Active
Layer: Z-Microkernel
Owner: '@Prime'
Constraint: '[!!] FEDERATED_SLO'
Summary: FederatedSLOManager — 联邦SLO一致性管理，跨节点SLO协调
Tags:
- federated
- slo
- consistency
- cross-node
- distributed
Authority: docs/improvement_plan_unified.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Federated Slo Manager ≡ Manager
# 内涵 ≝ {Federated, Slo, Manager}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, FederatedSloManager)}
# 功能 ⊢ {Federated_Slo, Slo_Manager, Manager_Init}
# =============================================================================



import logging
import time
from dataclasses import dataclass

_log = logging.getLogger(__name__)


@dataclass
class NodeSLOStatus:
    """节点SLO状态"""

    node_id: str
    endpoint: str
    p95_latency: float
    p99_latency: float
    availability: float
    last_updated: float
    in_compliance: bool


@dataclass
class FederatedSLOPolicy:
    """联邦SLO策略"""

    endpoint: str
    global_p95_target: float
    global_p99_target: float
    global_availability_target: float
    node_tolerance: float = 0.1  # 10%容忍度


class FederatedSLOManager:
    """联邦SLO管理器

    核心能力:
    - 跨节点SLO状态聚合
    - 全局SLO一致性检查
    - 节点间SLO差异告警
    - 自动负载均衡建议
    - 分区容错处理
    """

    def __init__(self) -> None:
        self._metadata_path = "nucleus/Z-Microkernel/organs/federated_slo_manager.py"

        # 节点SLO状态
        self._node_status: dict[str, NodeSLOStatus] = {}

        # 联邦策略
        self._policies: dict[str, FederatedSLOPolicy] = {}

        # 历史一致性记录
        self._consistency_history: list[dict] = []

    def register_node_slo(
        self,
        node_id: str,
        endpoint: str,
        p95_latency: float,
        p99_latency: float,
        availability: float,
    ) -> None:
        """注册节点SLO状态"""
        policy = self._policies.get(endpoint)

        in_compliance = True
        if policy:
            # 检查是否在容忍度内
            p95_ok = p95_latency <= policy.global_p95_target * (1 + policy.node_tolerance)
            p99_ok = p99_latency <= policy.global_p99_target * (1 + policy.node_tolerance)
            avail_ok = availability >= policy.global_availability_target * (
                1 - policy.node_tolerance
            )
            in_compliance = p95_ok and p99_ok and avail_ok

        status = NodeSLOStatus(
            node_id=node_id,
            endpoint=endpoint,
            p95_latency=p95_latency,
            p99_latency=p99_latency,
            availability=availability,
            last_updated=time.time(),
            in_compliance=in_compliance,
        )

        key = f"{node_id}:{endpoint}"
        self._node_status[key] = status

        if not in_compliance:
            _log.warning(f"Node {node_id} SLO non-compliant for {endpoint}")

    def define_federated_policy(
        self,
        endpoint: str,
        p95_target: float,
        p99_target: float,
        availability_target: float,
        tolerance: float = 0.1,
    ) -> FederatedSLOPolicy:
        """定义联邦SLO策略"""
        policy = FederatedSLOPolicy(
            endpoint=endpoint,
            global_p95_target=p95_target,
            global_p99_target=p99_target,
            global_availability_target=availability_target,
            node_tolerance=tolerance,
        )
        self._policies[endpoint] = policy
        return policy

    def get_global_slo_view(self, endpoint: str) -> dict:
        """获取全局SLO视图"""
        relevant_status = [s for s in self._node_status.values() if s.endpoint == endpoint]

        if not relevant_status:
            return {"status": "no_data"}

        # 计算全局统计
        avg_p95 = sum(s.p95_latency for s in relevant_status) / len(relevant_status)
        avg_p99 = sum(s.p99_latency for s in relevant_status) / len(relevant_status)
        avg_availability = sum(s.availability for s in relevant_status) / len(relevant_status)

        compliance_rate = sum(1 for s in relevant_status if s.in_compliance) / len(relevant_status)

        # 找出最佳/最差节点
        best_node = min(relevant_status, key=lambda s: s.p95_latency)
        worst_node = max(relevant_status, key=lambda s: s.p95_latency)

        policy = self._policies.get(endpoint)

        return {
            "endpoint": endpoint,
            "nodes_count": len(relevant_status),
            "global_p95": avg_p95,
            "global_p99": avg_p99,
            "global_availability": avg_availability,
            "compliance_rate": compliance_rate,
            "best_node": best_node.node_id,
            "worst_node": worst_node.node_id,
            "p95_spread": worst_node.p95_latency - best_node.p95_latency,
            "target_met": (
                (not policy or avg_p95 <= policy.global_p95_target)
                and (not policy or avg_p99 <= policy.global_p99_target)
                and (not policy or avg_availability >= policy.global_availability_target)
            ),
        }

    def detect_slo_imbalance(self, endpoint: str) -> list[dict]:
        """检测SLO不平衡"""
        relevant_status = [s for s in self._node_status.values() if s.endpoint == endpoint]

        if len(relevant_status) < 2:
            return []

        imbalances = []

        # 计算标准差
        p95_values = [s.p95_latency for s in relevant_status]
        avg_p95 = sum(p95_values) / len(p95_values)
        variance = sum((x - avg_p95) ** 2 for x in p95_values) / len(p95_values)
        std_dev = variance**0.5

        # 找出偏离过大的节点
        for status in relevant_status:
            if abs(status.p95_latency - avg_p95) > 2 * std_dev:
                imbalances.append(
                    {
                        "node": status.node_id,
                        "metric": "p95_latency",
                        "value": status.p95_latency,
                        "average": avg_p95,
                        "deviation": abs(status.p95_latency - avg_p95),
                        "severity": "high"
                        if abs(status.p95_latency - avg_p95) > 3 * std_dev
                        else "medium",
                    }
                )

        return imbalances

    def get_load_rebalancing_suggestions(self, endpoint: str) -> list[dict]:
        """获取负载重均衡建议"""
        imbalances = self.detect_slo_imbalance(endpoint)

        if not imbalances:
            return []

        suggestions = []

        # 找出过载和欠载节点
        overloaded = [i for i in imbalances if i["value"] > i["average"]]
        underloaded = [i for i in imbalances if i["value"] < i["average"]]

        for over in overloaded:
            if underloaded:
                under = underloaded.pop(0)
                suggestions.append(
                    {
                        "action": "migrate_traffic",
                        "from_node": over["node"],
                        "to_node": under["node"],
                        "reason": f"Balance load: {over['node']} is {over['deviation']:.1f}ms slower than average",
                        "expected_improvement": f"~{over['deviation'] * 0.3:.1f}ms reduction",
                    }
                )

        return suggestions

    def get_federated_stats(self) -> dict:
        """获取联邦统计"""
        return {
            "monitored_nodes": len({s.node_id for s in self._node_status.values()}),
            "monitored_endpoints": len({s.endpoint for s in self._node_status.values()}),
            "defined_policies": len(self._policies),
            "compliant_nodes": sum(1 for s in self._node_status.values() if s.in_compliance),
            "total_records": len(self._node_status),
        }
