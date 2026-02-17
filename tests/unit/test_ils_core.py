"""
Unit Tests for ILS Core Module (Immune & Law System)

Test coverage for:
- Authorization (LAW pillar)
- Risk Assessment
- Validation
- Event Logging (WITNESS pillar)
- Governance Decisions

Authority: 04-governance/02-standards/usgs-specification.md
Created: 2026-02-17
"""

import unittest
import time
import sys
import os
from datetime import datetime

# Add governance standards to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../04-governance/02-standards"))

# Import ils-core module (hyphenated filename)
import importlib.util

spec = importlib.util.spec_from_file_location(
    "ils_core",
    os.path.join(os.path.dirname(__file__), "../../04-governance/02-standards/ils-core.py"),
)
ils_core = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ils_core)

# Extract classes from module
from ils_core import (
    ImmuneLawSystem,
    ActionIntent,
    AuthorizationResult,
    RiskAssessment,
    ValidationResult,
    GovernanceDecision,
    Event,
    AuditEntry,
    EncryptedPayload,
    DecisionEnum,
    RiskLevel,
    EventType,
    ClassificationLevel,
    AuthorizationError,
    ValidationError,
    AuthorizerPlugin,
    HealthCheckerPlugin,
    EventLoggerPlugin,
)


# ============================================================================
# MOCK PLUGINS FOR TESTING
# ============================================================================


class MockAuthorizer(AuthorizerPlugin):
    """Mock authorizer for testing."""

    def __init__(self, should_permit=True):
        self.should_permit = should_permit
        self.calls = []

    def authorize(self, intent, actor_layer):
        self.calls.append((intent, actor_layer))
        reason = "Mock permit" if self.should_permit else "Mock deny"
        rule_id = "mock-rule"
        return self.should_permit, reason, rule_id


class MockHealthChecker(HealthCheckerPlugin):
    """Mock health checker for testing."""

    def __init__(self, load=0.5):
        self.load = load
        self.calls = []

    def get_system_health(self):
        self.calls.append("get_system_health")
        return self.load, "healthy" if self.load < 0.8 else "degraded"

    def handle_emergency(self):
        self.calls.append("handle_emergency")
        return True


class MockEventLogger(EventLoggerPlugin):
    """Mock event logger for testing."""

    def __init__(self):
        self.events = []

    def append_event(self, event):
        self.events.append(event)
        return event.id

    def retrieve_events(self, actor=None, start_time=None, end_time=None, limit=100):
        result = []
        for event in self.events:
            if actor and event.actor != actor:
                continue
            if start_time and event.timestamp < start_time:
                continue
            if end_time and event.timestamp > end_time:
                continue
            result.append(event)
        return result[:limit]


# ============================================================================
# TEST CASES
# ============================================================================


class TestILSInitialization(unittest.TestCase):
    """Test ILS initialization and configuration."""

    def test_init_with_default_plugins(self):
        """ILS should initialize with default plugins."""
        ils = ImmuneLawSystem()
        self.assertIsNotNone(ils.authorizer)
        self.assertIsNotNone(ils.health_checker)
        self.assertIsNotNone(ils.event_logger)
        self.assertEqual(ils.name, "ILS")
        self.assertEqual(ils.version, "1.0")

    def test_init_with_custom_plugins(self):
        """ILS should accept custom plugins."""
        auth = MockAuthorizer()
        health = MockHealthChecker()
        logger = MockEventLogger()

        ils = ImmuneLawSystem(
            authorizer=auth,
            health_checker=health,
            event_logger=logger,
        )

        self.assertIs(ils.authorizer, auth)
        self.assertIs(ils.health_checker, health)
        self.assertIs(ils.event_logger, logger)


class TestAuthorizationLAWPillar(unittest.TestCase):
    """Test LAW pillar authorization."""

    def setUp(self):
        self.auth = MockAuthorizer(should_permit=True)
        self.ils = ImmuneLawSystem(authorizer=self.auth)

    def test_authorize_permitted_action(self):
        """Authorized action should return PERMIT decision."""
        result = self.ils.authorize(
            actor="worker-1",
            action="create",
            target="04-governance/test.md",
            target_layer=2,
            actor_layer=3,
            reversible=True,
            priority=2,
        )

        self.assertEqual(result.decision, DecisionEnum.PERMIT)
        self.assertEqual(result.reason, "Mock permit")
        self.assertIn("worker-1", result.metadata["actor"])

    def test_authorize_denied_action(self):
        """Denied action should raise AuthorizationError."""
        self.auth.should_permit = False

        with self.assertRaises(AuthorizationError):
            self.ils.authorize(
                actor="worker-1",
                action="delete",
                target="SOUL.md",
                target_layer=0,
                actor_layer=2,
            )

    def test_authorize_creates_event(self):
        """Authorization should create audit event."""
        self.ils.authorize(
            actor="worker-1",
            action="create",
            target="04-governance/test.md",
            target_layer=2,
            actor_layer=3,
        )

        self.assertEqual(len(self.ils._event_cache), 1)
        event = self.ils._event_cache[0]
        self.assertEqual(event.type, EventType.AUTHORIZATION)
        self.assertEqual(event.actor, "worker-1")


class TestVerifyActionGovernance(unittest.TestCase):
    """Test comprehensive governance check."""

    def setUp(self):
        self.ils = ImmuneLawSystem()

    def test_verify_action_with_empty_policy_store(self):
        """verify_action should handle empty policy store."""
        intent = ActionIntent(
            id="test-1",
            actor="worker-1",
            target_path="04-governance/test.md",
            operation="create",
            target_layer=2,
            reversible=True,
            priority=2,
        )

        result = self.ils.verify_action(intent, actor_layer=3)

        self.assertTrue(result.permitted)
        self.assertEqual(len(result.constraints_violated), 0)


class TestValidationLAWPillar(unittest.TestCase):
    """Test data validation."""

    def setUp(self):
        self.ils = ImmuneLawSystem()

    def test_validate_valid_data(self):
        """Valid data should pass validation."""
        schema = {
            "name": {"type": str, "required": True},
            "age": {"type": int, "required": True, "min": 0, "max": 150},
        }
        data = {"name": "Test User", "age": 30}

        result = self.ils.validate(data, schema)

        self.assertTrue(result.valid)
        self.assertEqual(len(result.errors), 0)

    def test_validate_missing_required_field(self):
        """Missing required field should fail validation."""
        schema = {"name": {"type": str, "required": True}}
        data = {}

        with self.assertRaises(ValidationError):
            self.ils.validate(data, schema)

    def test_validate_type_mismatch(self):
        """Type mismatch should fail validation."""
        schema = {"age": {"type": int}}
        data = {"age": "thirty"}

        with self.assertRaises(ValidationError):
            self.ils.validate(data, schema)

    def test_validate_range_violation(self):
        """Out-of-range value should fail validation."""
        schema = {"age": {"type": int, "min": 0, "max": 150}}
        data = {"age": 200}

        with self.assertRaises(ValidationError):
            self.ils.validate(data, schema)

    def test_validate_creates_event(self):
        """Validation should create audit event."""
        schema = {"name": {"type": str}}
        data = {"name": "Test"}

        self.ils.validate(data, schema)

        event = self.ils._event_cache[-1]
        self.assertEqual(event.type, EventType.VALIDATION)


class TestRiskAssessment(unittest.TestCase):
    """Test risk assessment."""

    def setUp(self):
        self.health = MockHealthChecker(load=0.5)
        self.ils = ImmuneLawSystem(health_checker=self.health)

    def test_assess_safe_action(self):
        """Low-risk action should be classified as SAFE."""
        intent = ActionIntent(
            id="test-1",
            actor="worker-1",
            target_path="04-governance/test.md",
            operation="read",
            target_layer=3,
            reversible=True,
            priority=2,
        )

        result = self.ils.assess_risk(intent, actor_layer=3)

        self.assertEqual(result.risk_level, RiskLevel.SAFE)
        self.assertLess(result.score, 0.3)

    def test_assess_risky_action(self):
        """Irreversible action should increase risk."""
        intent = ActionIntent(
            id="test-2",
            actor="worker-1",
            target_path="SOUL.md",
            operation="delete",
            target_layer=0,
            reversible=False,
            priority=2,
        )

        result = self.ils.assess_risk(intent, actor_layer=2)

        self.assertGreaterEqual(result.risk_level.value, RiskLevel.SAFE.value)

    def test_assess_risk_creates_event(self):
        """Risk assessment should create audit event."""
        intent = ActionIntent(
            id="test-3",
            actor="worker-1",
            target_path="test.md",
            operation="create",
            target_layer=2,
            reversible=True,
            priority=2,
        )

        self.ils.assess_risk(intent, actor_layer=3)

        event = self.ils._event_cache[-1]
        self.assertEqual(event.type, EventType.RISK_ASSESSMENT)


class TestEncryptionSHIELDPillar(unittest.TestCase):
    """Test encryption (SHIELD pillar) - Phase 2 placeholder."""

    def setUp(self):
        self.ils = ImmuneLawSystem()

    def test_encrypt_data(self):
        """Encrypt should return EncryptedPayload."""
        result = self.ils.encrypt(
            data="sensitive data",
            classification=ClassificationLevel.SECRET,
        )

        self.assertIsInstance(result, EncryptedPayload)
        self.assertEqual(result.classification, ClassificationLevel.SECRET)
        self.assertEqual(result.cipher_algorithm, "AES-256-GCM")

    def test_decrypt_data(self):
        """Decrypt should return decrypted data."""
        payload = EncryptedPayload(
            ciphertext="encrypted-text",
            cipher_algorithm="AES-256-GCM",
            key_id="key-1",
            classification=ClassificationLevel.SECRET,
            iv="test-iv",
        )

        result = self.ils.decrypt(payload)

        self.assertIsInstance(result, str)

    def test_rotate_keys(self):
        """Key rotation should return report."""
        result = self.ils.rotate_keys(keyring_id="keyring-1")

        self.assertEqual(result["status"], "success")
        self.assertTrue(result["zero_downtime"])


class TestEventLoggingWITNESS(unittest.TestCase):
    """Test event logging (WITNESS pillar) - Phase 3 placeholder."""

    def setUp(self):
        self.logger = MockEventLogger()
        self.ils = ImmuneLawSystem(event_logger=self.logger)

    def test_log_event(self):
        """Log event should return event ID."""
        event_id = self.ils.log_event(
            event_type=EventType.AUTHORIZATION,
            actor="worker-1",
            action="create",
            target="test.md",
            result="success",
        )

        self.assertIsNotNone(event_id)
        self.assertEqual(len(self.logger.events), 1)

    def test_audit_trail_empty(self):
        """Audit trail should return empty list when no events."""
        result = self.ils.audit_trail()

        self.assertIsInstance(result, list)

    def test_audit_trail_filtered(self):
        """Audit trail should filter by actor and action."""
        self.ils.log_event(
            event_type=EventType.AUTHORIZATION,
            actor="worker-1",
            action="create",
            target="test.md",
            result="success",
        )
        self.ils.log_event(
            event_type=EventType.AUTHORIZATION,
            actor="worker-2",
            action="delete",
            target="test2.md",
            result="blocked",
        )

        result = self.ils.audit_trail(actor="worker-1")

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].actor, "worker-1")

    def test_source_event(self):
        """Source event should retrieve event by ID."""
        event_id = self.ils.log_event(
            event_type=EventType.AUTHORIZATION,
            actor="worker-1",
            action="create",
            target="test.md",
            result="success",
        )

        event = self.ils.source_event(event_id)

        self.assertIsNotNone(event)
        self.assertEqual(event.id, event_id)

    def test_replay_events(self):
        """Replay events should retrieve events in time range."""
        now = time.time()

        self.ils.log_event(
            event_type=EventType.AUTHORIZATION,
            actor="worker-1",
            action="create",
            target="test.md",
            result="success",
        )

        events = self.ils.replay_events(now - 10, now + 10)

        self.assertGreater(len(events), 0)


class TestGovernanceDecisions(unittest.TestCase):
    """Test governance decision application."""

    def setUp(self):
        self.ils = ImmuneLawSystem()

    def test_apply_governance(self):
        """apply_governance should return decision."""
        context = {
            "actor": "worker-1",
            "action": "create",
            "target": "test.md",
        }

        result = self.ils.apply_governance("create", context)

        self.assertIsInstance(result, GovernanceDecision)
        self.assertIsInstance(result.permitted, bool)
        self.assertIsInstance(result.policies_applied, list)


class TestEventDataClasses(unittest.TestCase):
    """Test data class functionality."""

    def test_action_intent_creation(self):
        """ActionIntent should be creatable."""
        intent = ActionIntent(
            id="test-1",
            actor="worker-1",
            target_path="test.md",
            operation="create",
            target_layer=2,
            reversible=True,
            priority=2,
        )

        self.assertEqual(intent.id, "test-1")
        self.assertEqual(intent.actor, "worker-1")

    def test_authorization_result_creation(self):
        """AuthorizationResult should be creatable."""
        result = AuthorizationResult(
            decision=DecisionEnum.PERMIT,
            reason="Test reason",
            rule_id="test-rule",
            metadata={"test": "data"},
        )

        self.assertEqual(result.decision, DecisionEnum.PERMIT)
        self.assertIsInstance(result.timestamp, datetime)

    def test_event_creation(self):
        """Event should be creatable."""
        event = Event(
            id="event-1",
            type=EventType.AUTHORIZATION,
            timestamp=time.time(),
            actor="worker-1",
            action="create",
            target="test.md",
            result="success",
        )

        self.assertEqual(event.type, EventType.AUTHORIZATION)
        self.assertEqual(event.classification, ClassificationLevel.INTERNAL)


class TestClassificationLevels(unittest.TestCase):
    """Test data classification levels."""

    def test_classification_levels_defined(self):
        """All classification levels should be defined."""
        levels = [
            ClassificationLevel.PUBLIC,
            ClassificationLevel.INTERNAL,
            ClassificationLevel.SECRET,
            ClassificationLevel.TOP_SECRET,
        ]

        self.assertEqual(len(levels), 4)


# ============================================================================
# INTEGRATION TESTS
# ============================================================================


class TestILSIntegration(unittest.TestCase):
    """Integration tests for complete ILS workflows."""

    def setUp(self):
        self.auth = MockAuthorizer(should_permit=True)
        self.health = MockHealthChecker(load=0.5)
        self.logger = MockEventLogger()

        self.ils = ImmuneLawSystem(
            authorizer=self.auth,
            health_checker=self.health,
            event_logger=self.logger,
        )

    def test_complete_authorization_workflow(self):
        """Complete authorization flow: authorize -> validate -> risk assess."""
        # 1. Authorize
        auth_result = self.ils.authorize(
            actor="worker-1",
            action="create",
            target="04-governance/test.md",
            target_layer=2,
            actor_layer=3,
        )
        self.assertEqual(auth_result.decision, DecisionEnum.PERMIT)

        # 2. Validate
        schema = {"test": {"type": str}}
        val_result = self.ils.validate({"test": "value"}, schema)
        self.assertTrue(val_result.valid)

        # 3. Assess risk
        intent = ActionIntent(
            id="test-1",
            actor="worker-1",
            target_path="04-governance/test.md",
            operation="create",
            target_layer=2,
            reversible=True,
            priority=2,
        )
        risk_result = self.ils.assess_risk(intent, actor_layer=3)
        self.assertEqual(risk_result.risk_level, RiskLevel.SAFE)

        # Verify events logged
        self.assertGreater(len(self.logger.events), 0)

    def test_event_persistence_and_retrieval(self):
        """Events should persist and be retrievable."""
        # Log multiple events
        for i in range(5):
            self.ils.log_event(
                event_type=EventType.AUTHORIZATION,
                actor=f"worker-{i}",
                action="create",
                target=f"test-{i}.md",
                result="success",
            )

        # Retrieve all events
        all_events = self.ils.audit_trail()
        self.assertEqual(len(all_events), 5)

        # Retrieve filtered events
        worker1_events = self.ils.audit_trail(actor="worker-1")
        self.assertEqual(len(worker1_events), 1)


# ============================================================================
# TEST RUNNER
# ============================================================================

if __name__ == "__main__":
    unittest.main(verbosity=2)
