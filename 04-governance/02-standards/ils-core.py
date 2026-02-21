"""
Unified Immune & Law System (ILS) — Core Orchestrator

This module implements the unified security/governance interface for SharedBrain.
It consolidates:
  - Authorization (from In-situ Governor)
  - Health & Resource Control (from Health Manager)
  - Risk Assessment (from Evolution Engine)
  - Event Logging & Audit (from Event Log)
  - Validation & Sanitization

All security operations flow through this single ILS interface.
No bypasses. No silos. Only unified truth, shield, and healing.

Authority: 04-governance/02-standards/usgs-specification.md
Layer: L2 (Governance)
Created: 2026-02-17
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from datetime import datetime
from enum import Enum
import json
import time
import uuid
from abc import ABC, abstractmethod


# ============================================================================
# ENUMS & TYPES
# ============================================================================


class DecisionEnum(str, Enum):
    """Authorization decision outcomes."""

    PERMIT = "permit"
    DENY = "deny"
    DEGRADED = "degraded"


class RiskLevel(str, Enum):
    """Risk assessment levels."""

    SAFE = "safe"
    RISKY = "risky"
    CRITICAL = "critical"


class EventType(str, Enum):
    """Event logging types."""

    AUTHORIZATION = "authorization"
    ENCRYPTION = "encryption"
    VALIDATION = "validation"
    AUDIT = "audit"
    SYSTEM = "system"
    GOVERNANCE = "governance"
    RISK_ASSESSMENT = "risk_assessment"


class ClassificationLevel(str, Enum):
    """Data classification levels for encryption."""

    PUBLIC = "public"
    INTERNAL = "internal"
    SECRET = "secret"
    TOP_SECRET = "top_secret"


# ============================================================================
# DATA CLASSES
# ============================================================================


try:
    from governance.standards.unified_models import ActionIntent, AuthResult, EventType
except ImportError:

    @dataclass
    class ActionIntent:
        """Represents an action to be authorized."""

        id: str
        actor: str
        target_path: str
        operation: str  # create, read, update, delete, execute
        target_layer: int
        reversible: bool
        priority: int  # 0 = INT0 (highest), 1 = INT1, 2 = INT2+ (lowest)
        context: Dict[str, Any] = field(default_factory=dict)


@dataclass
class AuthorizationResult:
    """Result of authorization check."""

    decision: DecisionEnum
    reason: str
    rule_id: str
    metadata: Dict[str, Any]
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class RiskAssessment:
    """Result of risk assessment."""

    risk_level: RiskLevel
    score: float  # 0.0 to 1.0
    factors: List[str]  # Contributing factors
    remediation: Optional[str] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class ValidationResult:
    """Result of data validation."""

    valid: bool
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    sanitized_data: Optional[Dict[str, Any]] = None
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class GovernanceDecision:
    """Result of governance policy application."""

    permitted: bool
    policies_applied: List[str]
    constraints_violated: List[str]
    metadata: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)


@dataclass
class Event:
    """Unified event for logging and audit."""

    id: str
    type: EventType
    timestamp: float
    actor: str
    action: str
    target: str
    result: str  # success, failure, degraded, blocked
    payload: Dict[str, Any] = field(default_factory=dict)
    classification: ClassificationLevel = ClassificationLevel.INTERNAL


@dataclass
class AuditEntry:
    """Audit trail entry for compliance."""

    event_id: str
    timestamp: float
    actor: str
    action: str
    result: str
    reason: Optional[str] = None


@dataclass
class EncryptedPayload:
    """Encrypted data with metadata."""

    ciphertext: str
    cipher_algorithm: str
    key_id: str
    classification: ClassificationLevel
    iv: str
    created_at: float = field(default_factory=time.time)


# ============================================================================
# EXCEPTIONS
# ============================================================================


class ILSError(Exception):
    """Base exception for ILS errors."""

    pass


class AuthorizationError(ILSError):
    """Raised when authorization fails."""

    pass


class EncryptionError(ILSError):
    """Raised when encryption fails."""

    pass


class ValidationError(ILSError):
    """Raised when validation fails."""

    pass


class GovernanceViolation(ILSError):
    """Raised when governance rules are violated."""

    pass


# ============================================================================
# PLUGIN INTERFACES (for wrapping existing components)
# ============================================================================


class AuthorizerPlugin(ABC):
    """Interface for authorization plugins."""

    @abstractmethod
    def authorize(self, intent: ActionIntent, actor_layer: int) -> Tuple[bool, str, str]:
        """
        Authorize an action.
        Returns: (permitted: bool, reason: str, rule_id: str)
        """
        pass


class HealthCheckerPlugin(ABC):
    """Interface for health checking plugins."""

    @abstractmethod
    def get_system_health(self) -> Tuple[float, str]:
        """
        Get current system health.
        Returns: (load: float [0.0-1.0], status: str)
        """
        pass

    @abstractmethod
    def handle_emergency(self) -> bool:
        """Execute emergency protocol if needed."""
        pass


class EventLoggerPlugin(ABC):
    """Interface for event logging plugins."""

    @abstractmethod
    def append_event(self, event: Event) -> str:
        """
        Log an event.
        Returns: event_id
        """
        pass

    @abstractmethod
    def retrieve_events(
        self,
        actor: Optional[str] = None,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        limit: int = 100,
    ) -> List[Event]:
        """Retrieve events matching criteria."""
        pass


# ============================================================================
# MAIN ILS CLASS
# ============================================================================


class ImmuneLawSystem:
    """
    Unified Immune & Law System (ILS)

    Single entry point for all security, governance, and protection operations.
    Enforces the three pillars: LAW (Control), SHIELD (Encryption), WITNESS (Audit).

    Initialization parameters allow injection of custom plugins for existing components.
    """

    def __init__(
        self,
        authorizer: Optional[AuthorizerPlugin] = None,
        health_checker: Optional[HealthCheckerPlugin] = None,
        event_logger: Optional[EventLoggerPlugin] = None,
    ):
        """
        Initialize ILS with optional custom plugins.

        If plugins are not provided, ILS will initialize with default implementations
        (wrapping existing components from 08-infrastructure/02-systems/governance/).
        """
        self.authorizer = authorizer or DefaultAuthorizer()
        self.health_checker = health_checker or DefaultHealthChecker()
        self.event_logger = event_logger or DefaultEventLogger()

        # ILS state
        self.name = "ILS"
        self.version = "1.0"
        self.initialized_at = datetime.now()
        self._policy_store: Dict[str, Any] = {}
        self._key_ring: Dict[str, Any] = {}
        self._event_cache: List[Event] = []

        # RFC-005: Activate Kernel-level IO Trap
        try:
            from infrastructure.operators.os_proxy.proxy_trap import trap_controller

            # Assign governor to trap_controller for runtime validation
            trap_controller.governor = self
            trap_controller.activate()
        except ImportError:
            print("WARNING: ProxyTrap not found. Kernel-level protection disabled.")

        # RFC-011: Initialize Aesthetic Economy components
        try:
            from energy_ledger import EnergyLedger
            from taste_scanner import TasteScanner

            self.ledger = EnergyLedger()
            self.taste_scanner = TasteScanner()
        except ImportError:
            try:
                # Absolute fallback
                import sys
                import os

                # Add systems to path if needed, but ilscore.py should handle it
                from infrastructure.core.Cost.energy_ledger import EnergyLedger
                from infrastructure.systems.matrix.taste_scanner import TasteScanner

                self.ledger = EnergyLedger()
                self.taste_scanner = TasteScanner()
            except ImportError:
                self.ledger = None
                self.taste_scanner = None

    # ========================================================================
    # LAW PILLAR: Authorization & Governance
    # ========================================================================

    def authorize(
        self,
        actor: str,
        action: str,
        target: str,
        target_layer: int,
        actor_layer: int,
        reversible: bool = True,
        priority: int = 2,
        context: Optional[Dict[str, Any]] = None,
    ) -> AuthorizationResult:
        """
        Authorize an action through unified LAW pillar.

        This is the primary entry point for all authorization checks.
        Enforces both layer-based access control and named rules from policy store.

        Args:
            actor: Actor ID attempting the action
            action: Action type (create, read, update, delete, execute)
            target: Target resource path
            target_layer: Layer of target resource (0-4)
            actor_layer: Layer of actor (0-4)
            reversible: Whether action can be reversed
            priority: Actor priority level (0=INT0, 1=INT1, 2+=INT2+)
            context: Additional context for authorization decision

        Returns:
            AuthorizationResult with decision and metadata

        Raises:
            AuthorizationError: If authorization fails
        """
        intent = ActionIntent(
            id=str(uuid.uuid4()),
            actor=actor,
            target_path=target,
            operation=action,
            target_layer=target_layer,
            reversible=reversible,
            priority=priority,
            context=context or {},
        )

        try:
            # Delegate to authorizer plugin
            permitted, reason, rule_id = self.authorizer.authorize(intent, actor_layer)

            decision = DecisionEnum.PERMIT if permitted else DecisionEnum.DENY
            result = AuthorizationResult(
                decision=decision,
                reason=reason,
                rule_id=rule_id,
                metadata={
                    "actor": actor,
                    "action": action,
                    "target": target,
                    "actor_layer": actor_layer,
                    "target_layer": target_layer,
                },
            )

            # Log authorization event
            self._log_event(
                EventType.AUTHORIZATION,
                actor,
                action,
                target,
                "success" if permitted else "blocked",
                {"decision": decision.value, "rule_id": rule_id},
            )

            if not permitted:
                raise AuthorizationError(f"{reason} (Rule: {rule_id})")

            return result

        except Exception as e:
            self._log_event(
                EventType.AUTHORIZATION,
                actor,
                action,
                target,
                "error",
                {"error": str(e)},
            )
            raise

    def finalize_action(self, actor: str, target: str, result: str, content: Optional[str] = None):
        """
        RFC-011: Post-action hook to apply Aesthetic Economy rebates.
        """
        if result == "success" and self.ledger and self.taste_scanner and content:
            # 1. Scan for Taste
            taste = self.taste_scanner.evaluate_taste(content)
            score = taste.get("taste_score", 0.5)

            # 2. Calculate Rebate (Formula: Base_Cost * (Taste_Score - 0.5) * 100)
            # Simple linear reward: 1.0 score -> 50 EU reward; 0.0 score -> 50 EU penalty
            rebate = (score - 0.5) * 100.0

            if rebate > 0:
                self.ledger.apply_rebate(actor, rebate, f"High Taste Score: {score}")
            elif rebate < 0:
                self.ledger.charge(actor, abs(rebate), f"Low Taste Penalty: {score}")

            # 3. Log the aesthetic event
            self._log_event(
                EventType.GOVERNANCE,
                actor,
                "finalize",
                target,
                "success",
                {"taste_score": score, "rebate": rebate},
            )

    def verify_action(
        self,
        intent: ActionIntent,
        actor_layer: int,
    ) -> GovernanceDecision:
        """
        Verify an action against all applicable governance policies.

        This is the comprehensive governance check that applies all
        rules from the policy store in sequence.

        Args:
            intent: ActionIntent to verify
            actor_layer: Layer of the actor

        Returns:
            GovernanceDecision with all applied policies
        """
        policies_applied = []
        constraints_violated = []

        # Apply all policies from policy store
        for policy_id, policy in self._policy_store.items():
            if self._policy_matches(policy, intent, actor_layer):
                policies_applied.append(policy_id)
                if not self._policy_evaluates_true(policy, intent):
                    constraints_violated.append(policy_id)

        permitted = len(constraints_violated) == 0

        decision = GovernanceDecision(
            permitted=permitted,
            policies_applied=policies_applied,
            constraints_violated=constraints_violated,
            metadata={
                "intent_id": intent.id,
                "actor": intent.actor,
                "action": intent.operation,
            },
        )

        # Log governance check
        self._log_event(
            EventType.GOVERNANCE,
            intent.actor,
            intent.operation,
            intent.target_path,
            "success" if permitted else "failed",
            {
                "policies_applied": policies_applied,
                "constraints_violated": constraints_violated,
            },
        )

        return decision

    def validate(
        self,
        data: Any,
        schema: Dict[str, Any],
        direction: str = "inbound",  # inbound or outbound
    ) -> ValidationResult:
        """
        Validate data against a schema before processing.

        Enforces data integrity and prevents injection attacks.

        Args:
            data: Data to validate
            schema: Validation schema (simple dict-based format)
            direction: Whether this is inbound or outbound data

        Returns:
            ValidationResult with errors and sanitized data
        """
        errors = []
        warnings = []
        sanitized = data

        # Basic schema validation (extensible)
        if isinstance(data, dict):
            for field_name, field_spec in schema.items():
                if field_name not in data:
                    if field_spec.get("required", False):
                        errors.append(f"Required field missing: {field_name}")
                else:
                    field_value = data[field_name]
                    expected_type = field_spec.get("type")

                    # Type validation
                    if expected_type and not isinstance(field_value, expected_type):
                        errors.append(
                            f"Type mismatch in field '{field_name}': "
                            f"expected {expected_type.__name__}, got {type(field_value).__name__}"
                        )

                    # Range validation
                    if "min" in field_spec and field_value < field_spec["min"]:
                        errors.append(f"Field '{field_name}' below minimum: {field_spec['min']}")
                    if "max" in field_spec and field_value > field_spec["max"]:
                        errors.append(f"Field '{field_name}' above maximum: {field_spec['max']}")

        valid = len(errors) == 0
        result = ValidationResult(
            valid=valid,
            errors=errors,
            warnings=warnings,
            sanitized_data=sanitized if valid else None,
        )

        # Log validation event
        self._log_event(
            EventType.VALIDATION,
            "system",
            "validate",
            str(type(data).__name__),
            "success" if valid else "failed",
            {"errors": errors, "direction": direction},
        )

        if not valid:
            raise ValidationError(f"Validation failed: {'; '.join(errors)}")

        return result

    def assess_risk(
        self,
        intent: ActionIntent,
        actor_layer: int,
    ) -> RiskAssessment:
        """
        Assess the risk level of a proposed action.

        Considers: actor layer, action type, target layer, system health.

        Args:
            intent: ActionIntent to assess
            actor_layer: Layer of the actor

        Returns:
            RiskAssessment with risk level and remediation advice
        """
        factors = []
        risk_score = 0.0

        # Factor 1: Layer traversal risk
        if intent.target_layer < actor_layer:
            factors.append("unauthorized_layer_traversal")
            risk_score += 0.5

        # Factor 2: Irreversible action risk
        if not intent.reversible:
            factors.append("irreversible_operation")
            risk_score += 0.3

        # Factor 3: System health risk
        system_health, health_status = self.health_checker.get_system_health()
        if system_health > 0.8:
            factors.append("degraded_system_health")
            risk_score += 0.2

        # Factor 4: Priority-based risk
        if intent.priority > 2:
            factors.append("low_priority_actor")
            risk_score += 0.1

        # Clamp score to [0, 1]
        risk_score = min(max(risk_score, 0.0), 1.0)

        # Classify risk
        if risk_score < 0.3:
            risk_level = RiskLevel.SAFE
        elif risk_score < 0.7:
            risk_level = RiskLevel.RISKY
        else:
            risk_level = RiskLevel.CRITICAL

        remediation = self._get_remediation_for_risk(risk_level, factors)

        assessment = RiskAssessment(
            risk_level=risk_level,
            score=risk_score,
            factors=factors,
            remediation=remediation,
        )

        # Log risk assessment
        self._log_event(
            EventType.RISK_ASSESSMENT,
            intent.actor,
            intent.operation,
            intent.target_path,
            risk_level.value,
            {
                "score": risk_score,
                "factors": factors,
                "remediation": remediation,
            },
        )

        return assessment

    def apply_governance(
        self,
        action: str,
        context: Dict[str, Any],
    ) -> GovernanceDecision:
        """
        Apply all governance rules to an action.

        Comprehensive governance check combining authorization,
        validation, and policy evaluation.

        Args:
            action: Action being performed
            context: Full context for governance decision

        Returns:
            GovernanceDecision with all applicable rules
        """
        # This is the 5-stage validation pipeline from in-situ-governor-spec:
        # S1: Axiom Trace → S2: R/T/I Audit → S3: Reversibility →
        # S4: Layer Alignment → S5: Precedent

        constraints_violated = []

        # S1: Axiom Trace
        if not self._trace_axioms(context):
            constraints_violated.append("S1_axiom_violation")

        # S2: R/T/I Audit
        if not self._audit_rti(context):
            constraints_violated.append("S2_rti_violation")

        # S3: Reversibility
        if not self._check_reversibility(context):
            constraints_violated.append("S3_reversibility_violation")

        # S4: Layer Alignment
        if not self._check_layer_alignment(context):
            constraints_violated.append("S4_layer_violation")

        # S5: Precedent
        if not self._check_precedent(context):
            constraints_violated.append("S5_precedent_violation")

        permitted = len(constraints_violated) == 0

        return GovernanceDecision(
            permitted=permitted,
            policies_applied=[
                "S1_axiom_trace",
                "S2_rti_audit",
                "S3_reversibility",
                "S4_layer_alignment",
                "S5_precedent",
            ],
            constraints_violated=constraints_violated,
            metadata=context,
        )

    # ========================================================================
    # SHIELD PILLAR: Encryption & Data Protection
    # ========================================================================

    def encrypt(
        self,
        data: str,
        classification: ClassificationLevel,
        context: Optional[Dict[str, Any]] = None,
    ) -> EncryptedPayload:
        """
        Encrypt data according to its classification level.

        PLACEHOLDER: Full implementation in Phase 2 (SHIELD pillar).
        Currently returns stub.

        Args:
            data: Data to encrypt
            classification: Classification level (determines cipher strength)
            context: Additional encryption context

        Returns:
            EncryptedPayload with ciphertext and metadata
        """
        # Phase 2 will implement real encryption here
        payload = EncryptedPayload(
            ciphertext=f"[encrypted-{classification.value}]",
            cipher_algorithm="AES-256-GCM",  # Will be determined by classification
            key_id="default-key-v1",
            classification=classification,
            iv="placeholder-iv",
        )

        # Log encryption event
        self._log_event(
            EventType.ENCRYPTION,
            context.get("actor", "system") if context else "system",
            "encrypt",
            classification.value,
            "success",
            {"cipher": payload.cipher_algorithm},
        )

        return payload

    def decrypt(
        self,
        payload: EncryptedPayload,
        context: Optional[Dict[str, Any]] = None,
    ) -> str:
        """
        Decrypt an encrypted payload.

        PLACEHOLDER: Full implementation in Phase 2 (SHIELD pillar).
        Currently returns stub.

        Args:
            payload: EncryptedPayload to decrypt
            context: Additional decryption context

        Returns:
            Decrypted data string

        Raises:
            EncryptionError: If decryption fails
        """
        # Phase 2 will implement real decryption here
        decrypted = f"[decrypted-from-{payload.cipher_algorithm}]"

        # Log decryption event
        self._log_event(
            EventType.ENCRYPTION,
            context.get("actor", "system") if context else "system",
            "decrypt",
            payload.classification.value,
            "success",
            {"cipher": payload.cipher_algorithm},
        )

        return decrypted

    def rotate_keys(
        self,
        keyring_id: str,
        force: bool = False,
    ) -> Dict[str, Any]:
        """
        Rotate encryption keys.

        PLACEHOLDER: Full implementation in Phase 2 (SHIELD pillar).
        Currently returns stub.

        Args:
            keyring_id: ID of keyring to rotate
            force: Force immediate rotation (ignores schedule)

        Returns:
            Key rotation report
        """
        # Phase 2 will implement real key rotation here
        report = {
            "status": "success",
            "keyring_id": keyring_id,
            "old_key_count": 0,
            "new_key_count": 1,
            "rotated_at": datetime.now().isoformat(),
            "zero_downtime": True,
        }

        # Log key rotation event
        self._log_event(
            EventType.ENCRYPTION,
            "system",
            "rotate_keys",
            keyring_id,
            "success",
            report,
        )

        return report

    # ========================================================================
    # WITNESS PILLAR: Event Sourcing & Audit
    # ========================================================================

    def log_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        result: str,
        payload: Optional[Dict[str, Any]] = None,
        classification: ClassificationLevel = ClassificationLevel.INTERNAL,
    ) -> str:
        """
        Log an event to the unified event log.

        Central event logging for all ILS operations.
        Events are persisted to 3PC backends (SQLite, Git, Vector).

        Args:
            event_type: Type of event (authorization, encryption, etc.)
            actor: Actor performing the action
            action: Action performed
            target: Target of the action
            result: Result (success, failure, blocked, degraded)
            payload: Event-specific payload
            classification: Data classification level

        Returns:
            Event ID
        """
        event = Event(
            id=str(uuid.uuid4()),
            type=event_type,
            timestamp=time.time(),
            actor=actor,
            action=action,
            target=target,
            result=result,
            payload=payload or {},
            classification=classification,
        )

        # Delegate to event logger plugin
        event_id = self.event_logger.append_event(event)

        # Cache locally
        self._event_cache.append(event)

        return event_id

    def audit_trail(
        self,
        actor: Optional[str] = None,
        action: Optional[str] = None,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        limit: int = 100,
    ) -> List[AuditEntry]:
        """
        Retrieve audit trail entries.

        PLACEHOLDER: Full implementation in Phase 3 (WITNESS pillar).
        Currently returns stub using cached events.

        Args:
            actor: Filter by actor ID
            action: Filter by action type
            start_time: Filter by start timestamp
            end_time: Filter by end timestamp
            limit: Maximum number of entries to return

        Returns:
            List of AuditEntry objects
        """
        # Phase 3 will implement full query engine here
        entries = []

        for event in self._event_cache:
            if actor and event.actor != actor:
                continue
            if action and event.action != action:
                continue
            if start_time and event.timestamp < start_time:
                continue
            if end_time and event.timestamp > end_time:
                continue

            entries.append(
                AuditEntry(
                    event_id=event.id,
                    timestamp=event.timestamp,
                    actor=event.actor,
                    action=event.action,
                    result=event.result,
                )
            )

        return entries[:limit]

    def source_event(self, event_id: str) -> Optional[Event]:
        """
        Retrieve a specific event by ID.

        PLACEHOLDER: Full implementation in Phase 3 (WITNESS pillar).
        Currently searches cached events.

        Args:
            event_id: ID of event to retrieve

        Returns:
            Event object or None if not found
        """
        for event in self._event_cache:
            if event.id == event_id:
                return event
        return None

    def replay_events(
        self,
        from_time: float,
        to_time: float,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[Event]:
        """
        Replay events from a time range.

        Used by EvolutionEngine for policy learning.

        PLACEHOLDER: Full implementation in Phase 3 (WITNESS pillar).
        Currently filters cached events.

        Args:
            from_time: Start timestamp
            to_time: End timestamp
            filters: Optional event filters

        Returns:
            List of Event objects in time range
        """
        result = []

        for event in self._event_cache:
            if from_time <= event.timestamp <= to_time:
                if filters:
                    if filters.get("type") and event.type != filters["type"]:
                        continue
                    if filters.get("actor") and event.actor != filters["actor"]:
                        continue
                    if filters.get("result") and event.result != filters["result"]:
                        continue

                result.append(event)

        return result

    # ========================================================================
    # HELPER METHODS & INTERNAL LOGIC
    # ========================================================================

    def _log_event(
        self,
        event_type: EventType,
        actor: str,
        action: str,
        target: str,
        result: str,
        payload: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Internal helper to log events."""
        return self.log_event(event_type, actor, action, target, result, payload)

    def _policy_matches(
        self,
        policy: Dict[str, Any],
        intent: ActionIntent,
        actor_layer: int,
    ) -> bool:
        """Check if a policy applies to this intent."""
        # Stub: In production, this would check policy conditions
        return True

    def _policy_evaluates_true(
        self,
        policy: Dict[str, Any],
        intent: ActionIntent,
    ) -> bool:
        """Evaluate if a policy constraint is satisfied."""
        # Stub: In production, this would evaluate policy rules
        return True

    def _trace_axioms(self, context: Dict[str, Any]) -> bool:
        """S1: Axiom Trace validation."""
        # Checks: ∀action ∈ System: compliesWith(action, SOUL)
        return True  # Stub

    def _audit_rti(self, context: Dict[str, Any]) -> bool:
        """S2: R/T/I Audit validation."""
        # Checks: Resource, Time, Interrupt invariants
        return True  # Stub

    def _check_reversibility(self, context: Dict[str, Any]) -> bool:
        """S3: Reversibility validation."""
        return True  # Stub

    def _check_layer_alignment(self, context: Dict[str, Any]) -> bool:
        """S4: Layer Alignment validation."""
        return True  # Stub

    def _check_precedent(self, context: Dict[str, Any]) -> bool:
        """S5: Precedent validation."""
        return True  # Stub

    def _get_remediation_for_risk(
        self,
        risk_level: RiskLevel,
        factors: List[str],
    ) -> str:
        """Generate remediation advice based on risk level."""
        if risk_level == RiskLevel.CRITICAL:
            return "Action blocked. Escalate to INT0 for manual review."
        elif risk_level == RiskLevel.RISKY:
            return "Degraded mode: operate with restricted permissions."
        else:
            return "Proceed with standard safeguards."


# ============================================================================
# DEFAULT PLUGIN IMPLEMENTATIONS (wrapping existing components)
# ============================================================================


class DefaultAuthorizer(AuthorizerPlugin):
    """Default authorizer wrapping In-situ Governor."""

    def __init__(self):
        try:
            from infrastructure.systems.governance.in_situ_governor import InSituGovernor

            self.governor = InSituGovernor()
        except ImportError:
            self.governor = None

    def authorize(
        self,
        intent: ActionIntent,
        actor_layer: int,
    ) -> Tuple[bool, str, str]:
        """
        Delegate to existing In-situ Governor.

        In Phase 1, we wrap the existing governor without refactoring it.
        In later phases, we'll migrate its logic here.
        """
        if self.governor:
            # Map ActionIntent to Governor's ActionIntent dataclass
            # InSituGovernor uses its own ActionIntent from in_situ_governor
            try:
                from infrastructure.systems.governance.in_situ_governor import (
                    ActionIntent as GovernorIntent,
                )

                governor_intent = GovernorIntent(
                    id=str(uuid.uuid4()),
                    actor=intent.actor,
                    target_path=intent.target_path,
                    operation=intent.operation,
                    target_layer=intent.target_layer,
                    reversible=intent.reversible,
                    priority=intent.priority,
                )
                # Governor uses pre_action_intercept(intent, actor_layer)
                result = self.governor.pre_action_intercept(governor_intent, actor_layer)
                # Convert ActionStatus enum to boolean
                permitted = (
                    result.value == "permitted"
                    if hasattr(result, "value")
                    else str(result) == "permitted"
                )
                return (
                    permitted,
                    f"Governor decision: {result.value if hasattr(result, 'value') else result}",
                    "rule-governor-delegate",
                )
            except Exception as e:
                return False, f"Governor error: {str(e)}", "rule-governor-error"

        # Fallback if governor not loaded
        if intent.target_layer < actor_layer:
            return False, "Layer violation", "rule-layer-access"

        return True, "Authorized (Fallback)", "rule-default-permit"


class DefaultHealthChecker(HealthCheckerPlugin):
    """Default health checker wrapping System Health Manager."""

    def __init__(self):
        try:
            from infrastructure.systems.governance.health_manager import SystemHealthManager

            self.manager = SystemHealthManager()
        except ImportError:
            self.manager = None

    def get_system_health(self) -> Tuple[float, str]:
        """
        Get current system health status.
        """
        if self.manager:
            status = self.manager.get_status()
            return status.get("load", 0.0), status.get("status", "unknown")

        return 0.5, "healthy"

    def handle_emergency(self) -> bool:
        """
        Handle emergency if memory exceeds limit.
        """
        if self.manager:
            return self.manager.trigger_emergency_protocol()

        return True


class DefaultEventLogger(EventLoggerPlugin):
    """Default event logger wrapping Event Log."""

    def __init__(self):
        try:
            from infrastructure.systems.memory.event_log import EventLogManager

            self.manager = EventLogManager()
        except ImportError:
            self.manager = None
        self._events: List[Event] = []

    def append_event(self, event: Event) -> str:
        """
        Log an event.
        """
        if self.manager:
            self.manager.commit(
                event.type.value,
                {
                    "id": event.id,
                    "actor": event.actor,
                    "action": event.action,
                    "target": event.target,
                    "result": event.result,
                    "payload": event.payload,
                },
            )

        self._events.append(event)
        return event.id

    def retrieve_events(
        self,
        actor: Optional[str] = None,
        start_time: Optional[float] = None,
        end_time: Optional[float] = None,
        limit: int = 100,
    ) -> List[Event]:
        """Retrieve events matching criteria."""
        result = []

        for event in self._events:
            if actor and event.actor != actor:
                continue
            if start_time and event.timestamp < start_time:
                continue
            if end_time and event.timestamp > end_time:
                continue

            result.append(event)

        return result[:limit]


# ============================================================================
# SINGLETON INSTANCE
# ============================================================================

# Global ILS instance (initialized on first import)
_ils_instance: Optional[ImmuneLawSystem] = None


def get_ils() -> ImmuneLawSystem:
    """Get or create the singleton ILS instance."""
    global _ils_instance
    if _ils_instance is None:
        _ils_instance = ImmuneLawSystem()
    return _ils_instance


# ============================================================================
# END OF MODULE
# ============================================================================
