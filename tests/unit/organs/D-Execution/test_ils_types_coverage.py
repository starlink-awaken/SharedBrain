"""
Coverage boost tests for organs/D-Execution/organs/ils_types.py

Tests all enums, dataclasses, properties, and exception types.
"""

from __future__ import annotations

import importlib.util
import time
import unittest
from importlib import import_module
from pathlib import Path

if __package__ in {None, ""}:
    bootstrap_path = Path(__file__).with_name("bootstrap.py")
    spec = importlib.util.spec_from_file_location(
        "tests_unit_organs_bootstrap",
        bootstrap_path,
    )
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load bootstrap helper from {bootstrap_path}")
    bootstrap_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(bootstrap_module)
    ensure_project_root_on_sys_path = bootstrap_module.ensure_project_root_on_sys_path
else:
    ensure_project_root_on_sys_path = import_module(
        f"{__package__}.bootstrap"
    ).ensure_project_root_on_sys_path

ensure_project_root_on_sys_path(Path(__file__).resolve().parents[4])

from organs.D_Execution.organs.ils_types import (
    ActionIntent,
    AuthorizationError,
    AuthorizationResult,
    DecisionEnum,
    Event,
    EventType,
    GovernanceDecision,
    RiskAssessment,
    RiskLevel,
    ValidationError,
    ValidationResult,
)


class TestDecisionEnum(unittest.TestCase):
    def test_values(self):
        self.assertEqual(DecisionEnum.PERMIT, "permit")
        self.assertEqual(DecisionEnum.DENY, "deny")
        self.assertEqual(DecisionEnum.CONDITIONAL, "conditional")

    def test_membership(self):
        self.assertIn(DecisionEnum.PERMIT, list(DecisionEnum))
        self.assertIn(DecisionEnum.DENY, list(DecisionEnum))
        self.assertIn(DecisionEnum.CONDITIONAL, list(DecisionEnum))


class TestRiskLevel(unittest.TestCase):
    def test_values(self):
        self.assertEqual(RiskLevel.SAFE, "safe")
        self.assertEqual(RiskLevel.RISKY, "risky")
        self.assertEqual(RiskLevel.CRITICAL, "critical")


class TestEventType(unittest.TestCase):
    def test_values(self):
        self.assertEqual(EventType.AUTHORIZATION, "authorization")
        self.assertEqual(EventType.GOVERNANCE, "governance")
        self.assertEqual(EventType.VALIDATION, "validation")
        self.assertEqual(EventType.RISK_ASSESSMENT, "risk_assessment")
        self.assertEqual(EventType.SYSTEM, "system")


class TestActionIntent(unittest.TestCase):
    def test_minimal_required_fields(self):
        ai = ActionIntent(
            id="intent-001",
            actor="@Prime",
            target_path="/some/path",
            operation="write",
            target_layer=3,
            actor_layer=2,
        )
        self.assertEqual(ai.id, "intent-001")
        self.assertEqual(ai.actor, "@Prime")
        self.assertEqual(ai.target_path, "/some/path")
        self.assertEqual(ai.operation, "write")
        self.assertEqual(ai.target_layer, 3)
        self.assertEqual(ai.actor_layer, 2)
        self.assertTrue(ai.reversible)  # default
        self.assertEqual(ai.priority, 2)  # default
        self.assertEqual(ai.context, {})  # default

    def test_all_fields(self):
        ai = ActionIntent(
            id="intent-002",
            actor="@Sage",
            target_path="/data/file.md",
            operation="delete",
            target_layer=0,
            actor_layer=4,
            reversible=False,
            priority=1,
            context={"reason": "cleanup"},
        )
        self.assertFalse(ai.reversible)
        self.assertEqual(ai.priority, 1)
        self.assertEqual(ai.context["reason"], "cleanup")


class TestAuthorizationResult(unittest.TestCase):
    def test_basic(self):
        ar = AuthorizationResult(
            decision=DecisionEnum.PERMIT,
            reason="layer check passed",
            rule_id="RULE-001",
        )
        self.assertEqual(ar.decision, DecisionEnum.PERMIT)
        self.assertEqual(ar.reason, "layer check passed")
        self.assertEqual(ar.rule_id, "RULE-001")
        self.assertEqual(ar.metadata, {})

    def test_with_metadata(self):
        ar = AuthorizationResult(
            decision=DecisionEnum.DENY,
            reason="cross-layer violation",
            rule_id="RULE-002",
            metadata={"layer_delta": 3},
        )
        self.assertEqual(ar.decision, DecisionEnum.DENY)
        self.assertEqual(ar.metadata["layer_delta"], 3)


class TestGovernanceDecision(unittest.TestCase):
    def test_permitted_reason(self):
        gd = GovernanceDecision(permitted=True)
        self.assertEqual(gd.reason, "permitted")
        self.assertEqual(gd.policies_applied, [])
        self.assertEqual(gd.constraints_violated, [])

    def test_violated_reason(self):
        gd = GovernanceDecision(
            permitted=False,
            constraints_violated=["LAYER_VIOLATION", "AUTH_REQUIRED"],
        )
        self.assertIn("LAYER_VIOLATION", gd.reason)
        self.assertIn("AUTH_REQUIRED", gd.reason)
        self.assertFalse(gd.permitted)

    def test_policies_applied(self):
        gd = GovernanceDecision(
            permitted=True,
            policies_applied=["POL-001", "POL-002"],
        )
        self.assertEqual(len(gd.policies_applied), 2)

    def test_metadata(self):
        gd = GovernanceDecision(permitted=True, metadata={"ruleset": "v3"})
        self.assertEqual(gd.metadata["ruleset"], "v3")


class TestValidationResult(unittest.TestCase):
    def test_valid_empty(self):
        vr = ValidationResult(valid=True)
        self.assertTrue(vr.valid)
        self.assertEqual(vr.errors, [])
        self.assertEqual(vr.warnings, [])
        self.assertIsNone(vr.sanitized_data)

    def test_invalid_with_errors(self):
        vr = ValidationResult(
            valid=False,
            errors=["field_required: name", "type_error: age"],
            warnings=["deprecated_field: created"],
        )
        self.assertFalse(vr.valid)
        self.assertEqual(len(vr.errors), 2)
        self.assertEqual(len(vr.warnings), 1)

    def test_violations_alias(self):
        """violations property is an alias for errors."""
        vr = ValidationResult(valid=False, errors=["e1", "e2"])
        self.assertEqual(vr.violations, vr.errors)

    def test_sanitized_data(self):
        vr = ValidationResult(valid=True, sanitized_data={"name": "Alice"})
        self.assertEqual(vr.sanitized_data["name"], "Alice")

    def test_metadata(self):
        vr = ValidationResult(valid=True, metadata={"schema": "v2"})
        self.assertEqual(vr.metadata["schema"], "v2")


class TestRiskAssessment(unittest.TestCase):
    def test_basic(self):
        ra = RiskAssessment(risk_level=RiskLevel.SAFE, score=0.1)
        self.assertEqual(ra.risk_level, RiskLevel.SAFE)
        self.assertAlmostEqual(ra.score, 0.1)
        self.assertEqual(ra.factors, [])
        self.assertEqual(ra.remediation, "")

    def test_risky_with_factors(self):
        ra = RiskAssessment(
            risk_level=RiskLevel.RISKY,
            score=0.7,
            factors=["external_call", "high_privilege"],
            remediation="Require approval before execution",
        )
        self.assertEqual(ra.risk_level, RiskLevel.RISKY)
        self.assertIn("external_call", ra.factors)
        self.assertIn("Require", ra.remediation)

    def test_critical(self):
        ra = RiskAssessment(
            risk_level=RiskLevel.CRITICAL,
            score=0.99,
            metadata={"threat": "data_exfiltration"},
        )
        self.assertEqual(ra.risk_level, RiskLevel.CRITICAL)
        self.assertEqual(ra.metadata["threat"], "data_exfiltration")


class TestEvent(unittest.TestCase):
    def test_basic_event(self):
        before = time.time()
        ev = Event(
            id="evt-001",
            event_type=EventType.AUTHORIZATION,
            actor="@Prime",
            action="write",
            target="/data/file.md",
            status="permitted",
        )
        after = time.time()
        self.assertEqual(ev.id, "evt-001")
        self.assertEqual(ev.event_type, EventType.AUTHORIZATION)
        self.assertEqual(ev.actor, "@Prime")
        self.assertEqual(ev.status, "permitted")
        self.assertEqual(ev.details, {})
        self.assertGreaterEqual(ev.timestamp, before)
        self.assertLessEqual(ev.timestamp, after)

    def test_event_with_details(self):
        ev = Event(
            id="evt-002",
            event_type=EventType.GOVERNANCE,
            actor="@Sage",
            action="batch_delete",
            target="/logs/old/",
            status="denied",
            details={"policy": "RETENTION_POLICY"},
            timestamp=1234567890.0,
        )
        self.assertEqual(ev.timestamp, 1234567890.0)
        self.assertEqual(ev.details["policy"], "RETENTION_POLICY")


class TestExceptions(unittest.TestCase):
    def test_authorization_error(self):
        with self.assertRaises(AuthorizationError):
            raise AuthorizationError("Action denied by LAW pillar")

    def test_authorization_error_is_exception(self):
        self.assertTrue(issubclass(AuthorizationError, Exception))

    def test_validation_error(self):
        with self.assertRaises(ValidationError):
            raise ValidationError("Schema validation failed")

    def test_validation_error_is_exception(self):
        self.assertTrue(issubclass(ValidationError, Exception))

    def test_authorization_error_message(self):
        try:
            raise AuthorizationError("cross-layer write rejected")
        except AuthorizationError as e:
            self.assertIn("cross-layer", str(e))

    def test_validation_error_message(self):
        try:
            raise ValidationError("field 'name' is required")
        except ValidationError as e:
            self.assertIn("required", str(e))


if __name__ == "__main__":
    unittest.main()
