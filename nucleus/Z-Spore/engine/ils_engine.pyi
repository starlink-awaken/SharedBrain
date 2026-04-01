from typing import Any

from _typeshed import Incomplete

from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane as BaseMembrane

from ._shield_mixin import ShieldMixin as ShieldMixin
from ._witness_mixin import WitnessMixin as WitnessMixin
from .ils_defaults import DefaultAuthorizer as DefaultAuthorizer
from .ils_defaults import DefaultEventLogger as DefaultEventLogger
from .ils_defaults import DefaultHealthChecker as DefaultHealthChecker
from .ils_plugins import AuthorizerPlugin as AuthorizerPlugin
from .ils_plugins import EventLoggerPlugin as EventLoggerPlugin
from .ils_plugins import HealthCheckerPlugin as HealthCheckerPlugin
from .ils_types import ActionIntent as ActionIntent
from .ils_types import AuthorizationError as AuthorizationError
from .ils_types import AuthorizationResult as AuthorizationResult
from .ils_types import DecisionEnum as DecisionEnum
from .ils_types import Event as Event
from .ils_types import EventType as EventType
from .ils_types import GovernanceDecision as GovernanceDecision
from .ils_types import RiskAssessment as RiskAssessment
from .ils_types import RiskLevel as RiskLevel
from .ils_types import ValidationError as ValidationError
from .ils_types import ValidationResult as ValidationResult

BaseMembrane = object
logger: Incomplete

class ImmuneLawSystem(ShieldMixin, WitnessMixin, BaseMembrane):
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
    def assess_risk(
        self,
        intent: ActionIntent | None = None,
        actor_layer: int | None = None,
        actor: str | None = None,
        action: str | None = None,
        target: str | None = None,
        target_layer: int | None = None,
        reversible: bool = True,
        priority: int = 2,
        context: dict[str, Any] | None = None,
    ) -> RiskAssessment: ...
    def pre_action_intercept(self, intent: Any, actor_layer: int) -> bool: ...
    def apply_governance(self, action: str, context: dict[str, Any]) -> GovernanceDecision: ...
    def grant_elevation(
        self, actor: str, layer: str, duration_sec: int = 300
    ) -> tuple[bool, str]: ...
    def get_actor_level(self, actor: str) -> int: ...
    def get_layer_numeric(self, target_path: str) -> int: ...
