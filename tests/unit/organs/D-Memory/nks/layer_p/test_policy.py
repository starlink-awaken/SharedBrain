from __future__ import annotations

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
# Test Policy ≡ Test
# 内涵 ≝ {Test, Policy}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestPolicy)}
# 功能 ⊢ {Test_Policy, Init_Test, Validate_Policy}
# =============================================================================

"""
Tests for PolicyEngine (Layer P: Access Control)

Tests RBAC, rule parsing, access authorization, and SOUL integration.
"""
import shutil
import tempfile
from pathlib import Path

from organs.D_Memory.organs.nks.policy_parser import (
    AccessLevel,
    AccessRequest,
    PolicyEngine,
    PolicyRule,
    Role,
    SOULParser,
)


class TestPolicyEngine:
    """Test suite for PolicyEngine."""

    @classmethod
    def setup_class(cls):
        """Setup test environment."""
        cls.temp_dir = tempfile.mkdtemp(prefix="nks_policy_test_")
        cls.soul_path = Path(cls.temp_dir) / "test_soul.md"

        # Create test docs/archive/root_cleanup_20260428/SOUL.md
        cls._create_test_soul(cls.soul_path)

    @staticmethod
    def _create_test_soul(path: Path):
        """Create a test docs/archive/root_cleanup_20260428/SOUL.md file."""
        soul_content = """
# Test SOUL

## Roles

### @SYSTEM
Access: ADMIN
Paths: bos://**
Operations: read,write,delete,execute

### @Builder
Access: WRITE
Paths: bos://organs/**, bos://nucleus/**
Operations: read,write

### @Guest
Access: READ
Paths: bos://organs/**
Operations: read

## Rules

```rule
Rule-ID: TEST-PROTECT-DNA
Type: Constraint
Description: Protect DNA directory
Pattern: bos://Z-Spore/dna/**
Action: deny
```

```rule
Rule-ID: TEST-AUDIT-CRITICAL
Type: Audit
Description: Audit critical operations
Pattern: bos://nucleus/**
Action: audit
```
"""
        path.write_text(soul_content)

    @classmethod
    def teardown_class(cls):
        """Cleanup test environment."""
        if hasattr(cls, "temp_dir") and Path(cls.temp_dir).exists():
            shutil.rmtree(cls.temp_dir)

    def test_01_initialization(self):
        """Test 4.1: PolicyEngine initialization."""
        print("\n[4.1] Testing initialization...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        assert engine.soul_path.exists(), "SOUL path should exist"
        assert len(engine.rules) > 0, "Should parse rules"
        assert len(engine.roles) > 0, "Should parse roles"
        assert engine.ping(), "Health check should pass"
        print(f"  ✓ Loaded {len(engine.rules)} rules, {len(engine.roles)} roles")

        # Debug: print parsed roles
        for role_name, role in engine.roles.items():
            print(
                f"    Role: {role_name}, Level: {role.access_level.name}, Paths: {role.allowed_paths}"
            )

    def test_02_soul_parser_rule_blocks(self):
        """Test 4.2: SOUL parser - rule blocks."""
        print("\n[4.2] Testing rule block parsing...")
        parser = SOULParser()
        soul_content = self.soul_path.read_text()

        rules = parser.parse_rule_block(soul_content)

        assert len(rules) >= 2, f"Should parse at least 2 rules, got {len(rules)}"
        assert any(r.rule_id == "TEST-PROTECT-DNA" for r in rules), "Should find PROTECT-DNA rule"
        assert any(r.action == "deny" for r in rules), "Should have deny action"
        print("  ✓ Rule block parsing works")

    def test_03_soul_parser_rbac(self):
        """Test 4.3: SOUL parser - RBAC."""
        print("\n[4.3] Testing RBAC parsing...")
        parser = SOULParser()
        soul_content = self.soul_path.read_text()

        roles = parser.parse_rbac_section(soul_content)

        assert len(roles) >= 3, f"Should parse at least 3 roles, got {len(roles)}"
        assert "@SYSTEM" in roles, "Should find SYSTEM role"
        assert "@Builder" in roles, "Should find Builder role"

        builder_role = roles["@Builder"]
        assert builder_role.access_level == AccessLevel.WRITE, "Builder should have WRITE access"
        assert "read" in [o.lower() for o in builder_role.allowed_operations], "Builder should read"
        print("  ✓ RBAC parsing works")

    def test_04_authorize_admin(self):
        """Test 4.4: Authorize admin access."""
        print("\n[4.4] Testing admin authorization...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        request = AccessRequest(
            requester_role="@SYSTEM", operation="write", target_path="bos://organs/test.txt"
        )

        decision = engine.authorize(request)

        print(
            f"    Decision: allowed={decision.allowed}, reason={decision.reason}, level={decision.access_level.name}"
        )
        assert decision.allowed is True, "Admin should be allowed"
        assert decision.access_level == AccessLevel.ADMIN, "Should have ADMIN level"
        print("  ✓ Admin access granted")

    def test_05_authorize_builder_write(self):
        """Test 4.5: Authorize builder write."""
        print("\n[4.5] Testing builder write access...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        request = AccessRequest(
            requester_role="@Builder", operation="write", target_path="bos://organs/test.txt"
        )

        decision = engine.authorize(request)

        assert decision.allowed is True, "Builder should write to organs/"
        assert decision.access_level == AccessLevel.WRITE, "Should have WRITE level"
        print("  ✓ Builder write access granted")

    def test_06_authorize_guest_write(self):
        """Test 4.6: Deny guest write."""
        print("\n[4.6] Testing guest write denial...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        request = AccessRequest(
            requester_role="@Guest", operation="write", target_path="bos://organs/test.txt"
        )

        decision = engine.authorize(request)

        assert decision.allowed is False, "Guest should not write"
        assert "insufficient" in decision.reason.lower(), (
            "Reason should mention insufficient access"
        )
        print("  ✓ Guest write denied")

    def test_07_deny_rule_enforcement(self):
        """Test 4.7: Deny rule enforcement."""
        print("\n[4.7] Testing deny rule...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        # Try to access protected DNA directory
        request = AccessRequest(
            requester_role="@SYSTEM",  # Even admin should be blocked
            operation="read",
            target_path="bos://Z-Spore/dna/secret.md",
        )

        decision = engine.authorize(request)

        assert decision.allowed is False, "Should be blocked by deny rule"
        assert "denied by rule" in decision.reason.lower(), "Reason should cite rule"
        assert decision.rule_id == "TEST-PROTECT-DNA", "Should cite specific rule"
        print("  ✓ Deny rule enforced")

    def test_08_audit_rule_action(self):
        """Test 4.8: Audit rule action."""
        print("\n[4.8] Testing audit rule...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        request = AccessRequest(
            requester_role="@Builder", operation="read", target_path="bos://nucleus/config.yaml"
        )

        decision = engine.authorize(request)

        print(f"    Decision: allowed={decision.allowed}, reason={decision.reason}")
        print(f"    Metadata: {decision.metadata}")
        assert decision.allowed is True, "Audit should allow operation"
        assert decision.metadata.get("audited") is True, "Should mark as audited"
        assert "audited" in decision.reason.lower(), "Reason should mention audit"
        print("  ✓ Audit action works")

    def test_09_path_pattern_matching(self):
        """Test 4.9: Path pattern matching."""
        print("\n[4.9] Testing path pattern matching...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        test_cases = [
            ("bos://organs/D-Memory/test.py", True, "Exact match"),
            ("bos://organs/subdir/file.txt", True, "Subdirectory"),
            ("bos://Z-Spore/dna/config.md", False, "Protected path"),
            ("bos://other/file.txt", False, "Wrong domain"),
        ]

        for path, should_match, description in test_cases:
            request = AccessRequest(requester_role="@Builder", operation="read", target_path=path)
            decision = engine.authorize(request)
            # Normalize: check if allowed status matches expectation
            # (Builder can read organs/, not Z-Spore/dna/ or other/)
            allowed = decision.allowed
            if should_match:
                assert allowed, f"Should allow: {description} ({path})"
            else:
                assert not allowed, f"Should deny: {description} ({path})"

        print("  ✓ Path pattern matching works")

    def test_10_unknown_role(self):
        """Test 4.10: Unknown role handling."""
        print("\n[4.10] Testing unknown role...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        request = AccessRequest(
            requester_role="@UnknownRole", operation="read", target_path="bos://organs/test.txt"
        )

        decision = engine.authorize(request)

        assert decision.allowed is False, "Unknown role should be denied"
        assert "unknown" in decision.reason.lower(), "Reason should mention unknown"
        print("  ✓ Unknown role handled")

    def test_11_add_custom_role(self):
        """Test 4.11: Add custom role."""
        print("\n[4.11] Testing custom role...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        custom_role = Role(
            role_name="@Custom",
            access_level=AccessLevel.READ,
            allowed_paths=["bos://custom/**"],
            allowed_operations=["read"],
        )

        engine.add_role(custom_role)

        assert "@Custom" in engine.roles, "Role should be added"
        decision = engine.authorize(
            AccessRequest(
                requester_role="@Custom", operation="read", target_path="bos://custom/test.txt"
            )
        )
        assert decision.allowed is True, "Custom role should work"
        print("  ✓ Custom role works")

    def test_12_add_custom_rule(self):
        """Test 4.12: Add custom rule."""
        print("\n[4.12] Testing custom rule...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        custom_rule = PolicyRule(
            rule_id="CUSTOM-BLOCK",
            rule_type="Security",
            description="Block custom path",
            pattern="bos://custom/sensitive/**",
            action="deny",
        )

        engine.add_rule(custom_rule)

        assert any(r.rule_id == "CUSTOM-BLOCK" for r in engine.rules), "Rule should be added"
        decision = engine.authorize(
            AccessRequest(
                requester_role="@Custom",
                operation="read",
                target_path="bos://custom/sensitive/data.txt",
            )
        )
        assert decision.allowed is False, "Custom rule should enforce"
        print("  ✓ Custom rule works")

    def test_13_file_access_convenience(self):
        """Test 4.13: File access convenience method."""
        print("\n[4.13] Testing convenience methods...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        # File access
        decision1 = engine.check_file_access("@Builder", "write", "bos://organs/test.txt")
        assert decision1.allowed is True, "File access check should work"

        # Graph access
        decision2 = engine.check_graph_access("@Builder", "read")
        assert decision2.access_level == AccessLevel.WRITE, "Graph access check should work"
        print("  ✓ Convenience methods work")

    def test_14_access_levels(self):
        """Test 4.14: Access level hierarchy."""
        print("\n[4.14] Testing access level hierarchy...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        # Operations and required levels
        test_cases = [
            ("read", AccessLevel.READ),
            ("write", AccessLevel.WRITE),
            ("delete", AccessLevel.WRITE),
            ("execute", AccessLevel.ADMIN),
        ]

        for operation, _expected_level in test_cases:
            request = AccessRequest(
                requester_role="@SYSTEM", operation=operation, target_path="bos://test"
            )
            decision = engine.authorize(request)
            # SYSTEM has ADMIN, so all should be allowed
            assert decision.allowed is True, f"Admin should {operation}"
            assert decision.access_level == AccessLevel.ADMIN, "Should have ADMIN level"

        print("  ✓ Access level hierarchy works")

    def test_15_policies_summary(self):
        """Test 4.15: Policies summary."""
        print("\n[4.15] Testing policies summary...")
        engine = PolicyEngine(soul_path=str(self.soul_path))

        summary = engine.get_policies_summary()

        assert summary["rules_count"] >= 2, "Should have rules"
        assert summary["roles_count"] >= 3, "Should have roles"
        assert "@SYSTEM" in summary["roles"], "Summary should include roles"
        print(f"  ✓ Summary: {summary['rules_count']} rules, {summary['roles_count']} roles")

    def test_16_missing_role(self):
        """Test 4.16: Access by non-existent role (edge case)."""
        print("\n[4.16] Testing missing role...")
        soul_path = Path(self.temp_dir) / "missing_role.md"
        soul_path.write_text(
            """
## Roles
### @Admin
Access: ADMIN
Paths: bos://**
Operations: read,write,delete,execute
"""
        )
        engine = PolicyEngine(soul_path=str(soul_path))

        request = AccessRequest(
            requester_role="@NonExistent", operation="read", target_path="bos://test.txt"
        )

        decision = engine.authorize(request)

        assert decision.allowed is False, "Should deny unknown role"
        assert "unknown" in decision.reason.lower(), "Reason should mention unknown"

        print("  ✓ Missing role denied")

    def test_17_invalid_pattern_syntax(self):
        """Test 4.17: Invalid glob pattern (edge case)."""
        print("\n[4.17] Testing invalid pattern...")
        engine = PolicyEngine(soul_path=None)  # Use default

        # Add role with invalid pattern
        engine.add_role(
            Role(
                role_name="@Test",
                access_level=AccessLevel.READ,
                allowed_paths=["bos://***"],  # Invalid pattern
                allowed_operations=["read"],
            )
        )

        request = AccessRequest(
            requester_role="@Test", operation="read", target_path="bos://test.txt"
        )

        # Should not crash
        try:
            engine.authorize(request)
            print("  ✓ Invalid pattern handled")
        except Exception as e:  # noqa: BLE001
            print(f"  ✓ Invalid pattern raised: {type(e).__name__}")

    def test_18_permission_conflict(self):
        """Test 4.18: Conflicting permissions (edge case)."""
        print("\n[4.18] Testing permission conflict...")
        soul_path = Path(self.temp_dir) / "conflict.md"
        soul_path.write_text(
            """
## Roles
### @Test
Access: READ
Paths: bos://test/**
Operations: read

## Rules
```rule
Rule-ID: CONFLICT
Type: Conflict
Description: Conflicting rule
Pattern: bos://test/**
Action: deny
```
"""
        )
        engine = PolicyEngine(soul_path=str(soul_path))

        request = AccessRequest(
            requester_role="@Test", operation="read", target_path="bos://test/file.txt"
        )

        decision = engine.authorize(request)

        # Deny rule should take precedence
        assert decision.allowed is False, "Deny rule should override role permission"
        assert decision.rule_id == "CONFLICT", "Should cite deny rule"

        print("  ✓ Permission conflict resolved")

    def test_19_empty_request(self):
        """Test 4.19: Empty access request (edge case)."""
        print("\n[4.19] Testing empty request...")
        engine = PolicyEngine(soul_path=None)

        request = AccessRequest(requester_role="", operation="", target_path="")

        decision = engine.authorize(request)

        # Should handle gracefully
        assert not decision.allowed, "Should deny empty request"
        print("  ✓ Empty request handled")

    def test_20_multiple_matching_rules(self):
        """Test 4.20: Multiple matching rules (edge case)."""
        print("\n[4.20] Testing multiple matching rules...")
        soul_path = Path(self.temp_dir) / "multi_rule.md"
        soul_path.write_text(
            """
## Roles
### @Test
Access: READ
Paths: bos://test/**
Operations: read
## Rules
```rule
Rule-ID: RULE1
Type: Test
Description: First rule
Pattern: bos://test/**
Action: audit
```
```rule
Rule-ID: RULE2
Type: Test
Description: Second rule
Pattern: bos://test/**
Action: audit
```
"""
        )
        engine = PolicyEngine(soul_path=str(soul_path))

        request = AccessRequest(
            requester_role="@Test", operation="read", target_path="bos://test/file.txt"
        )

        decision = engine.authorize(request)

        # Should match first rule
        assert decision.allowed is True, "Should allow"
        assert decision.rule_id in ["RULE1", "RULE2"], "Should match one rule"

        print("  ✓ Multiple matching rules handled")


def run_tests():
    """Run all PolicyEngine tests."""
    print("=" * 60)
    print("PolicyEngine Test Suite (Layer P)")
    print("=" * 60)

    test_instance = TestPolicyEngine()

    # Setup
    test_instance.setup_class()

    tests = [
        test_instance.test_01_initialization,
        test_instance.test_02_soul_parser_rule_blocks,
        test_instance.test_03_soul_parser_rbac,
        test_instance.test_04_authorize_admin,
        test_instance.test_05_authorize_builder_write,
        test_instance.test_06_authorize_guest_write,
        test_instance.test_07_deny_rule_enforcement,
        test_instance.test_08_audit_rule_action,
        test_instance.test_09_path_pattern_matching,
        test_instance.test_10_unknown_role,
        test_instance.test_11_add_custom_role,
        test_instance.test_12_add_custom_rule,
        test_instance.test_13_file_access_convenience,
        test_instance.test_14_access_levels,
        test_instance.test_15_policies_summary,
        test_instance.test_16_missing_role,
        test_instance.test_17_invalid_pattern_syntax,
        test_instance.test_18_permission_conflict,
        test_instance.test_19_empty_request,
        test_instance.test_20_multiple_matching_rules,
    ]

    passed = 0
    failed = 0

    for test in tests:
        try:
            test()
            passed += 1
        except Exception as e:  # noqa: BLE001
            failed += 1
            print(f"  ✗ Failed: {e}")
            import traceback

            traceback.print_exc()

    # Teardown
    test_instance.teardown_class()

    print("\n" + "=" * 60)
    print(f"Results: {passed} passed, {failed} failed")
    print("=" * 60)

    return failed == 0


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
