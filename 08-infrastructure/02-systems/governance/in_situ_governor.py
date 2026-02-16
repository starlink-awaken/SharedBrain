from enum import Enum
from dataclasses import dataclass
from typing import Dict, Any, Optional


class ActionStatus(str, Enum):
    PERMITTED = "permitted"
    BLOCKED = "blocked"
    DEGRADED = "degraded"
    PREEMPTED = "preempted"


@dataclass
class ActionIntent:
    id: str
    actor: str
    target_path: str
    operation: str
    target_layer: int
    reversible: bool
    priority: int


class GovernanceViolation(Exception):
    def __init__(self, reason: str, rule_id: str):
        self.reason = reason
        self.rule_id = rule_id
        super().__init__(f"[GovernanceViolation] {rule_id}: {reason}")

    def to_dict(self):
        return {"error": "GovernanceViolation", "rule": self.rule_id, "message": self.reason}


class InSituGovernor:
    def __init__(
        self,
        rules_path: str = "08-infrastructure/02-systems/governance/constraints/rules/meta-rules.yaml",
    ):
        self.rules_path = rules_path

    def pre_action_intercept(self, intent: ActionIntent, actor_layer: int) -> ActionStatus:
        if not self._validate_layer_access(intent.target_layer, actor_layer):
            raise GovernanceViolation(
                "Cross-layer violation detected: L3 Actor cannot modify L0-L2 without INT0.",
                "rule-layer-integrity",
            )

        return ActionStatus.PERMITTED

    def _validate_layer_access(self, target_layer: int, actor_layer: int) -> bool:
        if target_layer < actor_layer:
            return False
        return True
