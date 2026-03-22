from typing import Any

from _typeshed import Incomplete

from ._shield_mixin import ShieldMixin
from ._witness_mixin import WitnessMixin
from .ils_plugins import AuthorizerPlugin, EventLoggerPlugin, HealthCheckerPlugin
from .ils_types import (
    ActionIntent,
    AuthorizationResult,
    GovernanceDecision,
    RiskAssessment,
    ValidationResult,
)

__all__ = ["ImmuneLawSystem"]

class ImmuneLawSystem(ShieldMixin, WitnessMixin):
    authorizer: Incomplete
    health_checker: Incomplete
    event_logger: Incomplete
    name: str
    version: str
    initialized_at: Incomplete
    cedar: Incomplete
    ledger: Incomplete
    taste_scanner: Incomplete
    def __init__(
        self,
        authorizer: AuthorizerPlugin | None = None,
        health_checker: HealthCheckerPlugin | None = None,
        event_logger: EventLoggerPlugin | None = None,
    ) -> None: ...
    def authorize(
        self,
        actor: str,
        action: str,
        target: str,
        target_layer: int,
        actor_layer: int,
        reversible: bool = True,
        priority: int = 2,
        context: dict[str, Any] | None = None,
    ) -> AuthorizationResult: ...
    def finalize_action(self, actor: str, target: str, result: str, content: str | None = None): ...
    def verify_action(self, intent: ActionIntent, actor_layer: int) -> GovernanceDecision: ...
    def validate(
        self, data: Any, schema: dict[str, Any], direction: str = "inbound"
    ) -> ValidationResult: ...
    def assess_risk(self, intent: ActionIntent, actor_layer: int) -> RiskAssessment: ...
    def pre_action_intercept(self, intent: Any, actor_layer: int) -> bool: ...
    def apply_governance(self, action: str, context: dict[str, Any]) -> GovernanceDecision: ...
    def grant_elevation(
        self, actor: str, layer: str, duration_sec: int = 300
    ) -> tuple[bool, str]: ...
    def get_actor_level(self, actor: str) -> int: ...
    def get_layer_numeric(self, target_path: str) -> int: ...
