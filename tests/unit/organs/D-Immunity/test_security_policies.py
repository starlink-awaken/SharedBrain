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
# Test Security Policies ≡ Test
# 内涵 ≝ {Test, Security, Policies}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestSecurityPolicies)}
# 功能 ⊢ {Test_Security, Security_Policies, Policies_Init}
# =============================================================================

# ---
# domain: D-Immunity
# layer: organ
# status: active
# ---

"""Tests for D-Immunity security policies — real logic, no mocks."""

import sqlite3
import time

import pytest

from organs.D_Immunity.organs.policies import PolicyResult, PolicyVerdict
from organs.D_Immunity.organs.policies.anomaly_detection_policy import AnomalyDetectionPolicy
from organs.D_Immunity.organs.policies.audit_trail_policy import AuditTrailPolicy
from organs.D_Immunity.organs.policies.input_sanitizer_policy import InputSanitizerPolicy
from organs.D_Immunity.organs.policies.integrity_check_policy import IntegrityCheckPolicy
from organs.D_Immunity.organs.policies.network_isolation_policy import NetworkIsolationPolicy
from organs.D_Immunity.organs.policies.privilege_escalation_policy import PrivilegeEscalationPolicy
from organs.D_Immunity.organs.policies.rate_limit_policy import RateLimitPolicy
from organs.D_Immunity.organs.policies.resource_quota_policy import ResourceQuotaPolicy
from organs.D_Immunity.organs.policies.secret_rotation_policy import SecretRotationPolicy
from organs.D_Immunity.organs.policies.session_timeout_policy import SessionTimeoutPolicy

# ── PolicyResult ─────────────────────────────────────────────────────────────


class TestPolicyResult:
    def test_allow_result(self):
        r = PolicyResult(
            verdict=PolicyVerdict.ALLOW,
            policy_name="test",
            reason="ok",
        )
        assert r.allowed is True
        assert r.denied is False
        assert r.verdict == PolicyVerdict.ALLOW

    def test_deny_result(self):
        r = PolicyResult(
            verdict=PolicyVerdict.DENY,
            policy_name="test",
            reason="blocked",
        )
        assert r.denied is True
        assert r.allowed is False

    def test_warn_result(self):
        r = PolicyResult(
            verdict=PolicyVerdict.WARN,
            policy_name="test",
            reason="heads up",
        )
        assert not r.allowed
        assert not r.denied

    def test_immutable(self):
        r = PolicyResult(verdict=PolicyVerdict.ALLOW, policy_name="x", reason="y")
        with pytest.raises(AttributeError):
            r.verdict = PolicyVerdict.DENY  # type: ignore[misc]


# ── RateLimitPolicy ──────────────────────────────────────────────────────────


class TestRateLimitPolicy:
    def test_allow_within_capacity(self):
        policy = RateLimitPolicy(rate=10.0, capacity=5)
        result = policy.evaluate({"client_id": "user1"})
        assert result.allowed

    def test_deny_when_exhausted(self):
        policy = RateLimitPolicy(rate=0.001, capacity=2)
        policy.evaluate({"client_id": "u"})
        policy.evaluate({"client_id": "u"})
        result = policy.evaluate({"client_id": "u"})
        assert result.denied

    def test_tokens_refill(self):
        policy = RateLimitPolicy(rate=1000.0, capacity=10)
        # Exhaust tokens
        for _ in range(10):
            policy.evaluate({"client_id": "r"})
        # Immediate retry should still work due to high refill rate
        time.sleep(0.02)
        result = policy.evaluate({"client_id": "r"})
        assert result.allowed

    def test_separate_clients(self):
        policy = RateLimitPolicy(rate=0.001, capacity=1)
        r1 = policy.evaluate({"client_id": "a"})
        r2 = policy.evaluate({"client_id": "b"})
        assert r1.allowed
        assert r2.allowed

    def test_bucket_info(self):
        policy = RateLimitPolicy(rate=10.0, capacity=100)
        policy.evaluate({"client_id": "x"})
        info = policy.get_bucket_info("x")
        assert info is not None
        assert info["capacity"] == 100
        assert info["requests"] == 1

    def test_invalid_params(self):
        with pytest.raises(ValueError):
            RateLimitPolicy(rate=-1)
        with pytest.raises(ValueError):
            RateLimitPolicy(capacity=0)

    def test_custom_tokens_required(self):
        policy = RateLimitPolicy(rate=0.001, capacity=5)
        result = policy.evaluate({"client_id": "big", "tokens_required": 3})
        assert result.allowed
        result = policy.evaluate({"client_id": "big", "tokens_required": 3})
        assert result.denied


# ── InputSanitizerPolicy ────────────────────────────────────────────────────


class TestInputSanitizerPolicy:
    def test_valid_bos_uri(self):
        policy = InputSanitizerPolicy()
        result = policy.evaluate({"uri": "bos://D-Memory/facts/query"})
        assert result.allowed

    def test_invalid_bos_uri_format(self):
        policy = InputSanitizerPolicy()
        result = policy.evaluate({"uri": "http://evil.com/pwn"})
        assert result.denied
        assert "Invalid BOS URI" in result.reason

    def test_sql_injection_in_payload(self):
        policy = InputSanitizerPolicy()
        result = policy.evaluate({"payload": "' UNION SELECT * FROM users--"})
        assert result.denied
        assert "sql_injection" in result.reason

    def test_shell_injection_in_payload(self):
        policy = InputSanitizerPolicy()
        result = policy.evaluate({"payload": "hello; rm -rf /"})
        assert result.denied

    def test_path_traversal(self):
        policy = InputSanitizerPolicy()
        result = policy.evaluate({"payload": "../../etc/passwd"})
        assert result.denied

    def test_payload_too_large(self):
        policy = InputSanitizerPolicy(max_payload_size=100)
        result = policy.evaluate({"payload": "x" * 200})
        assert result.denied
        assert "max size" in result.reason

    def test_clean_payload_allowed(self):
        policy = InputSanitizerPolicy()
        result = policy.evaluate({"payload": '{"action": "query", "key": "test"}'})
        assert result.allowed

    def test_none_fields_allowed(self):
        policy = InputSanitizerPolicy()
        result = policy.evaluate({})
        assert result.allowed

    def test_extra_deny_pattern(self):
        import re

        policy = InputSanitizerPolicy(extra_deny_patterns=[re.compile(r"BLOCKED")])
        result = policy.evaluate({"payload": "this is BLOCKED content"})
        assert result.denied


# ── PrivilegeEscalationPolicy ────────────────────────────────────────────────


class TestPrivilegeEscalationPolicy:
    def test_same_level_allowed(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "admin", "target_role": "admin"})
        assert result.allowed

    def test_downgrade_allowed(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "admin", "target_role": "viewer"})
        assert result.allowed

    def test_escalation_denied(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "editor", "target_role": "admin"})
        assert result.denied
        assert "escalation denied" in result.reason

    def test_prime_can_assign_anything(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "prime", "target_role": "admin"})
        assert result.allowed

    def test_viewer_cannot_assign_editor(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "viewer", "target_role": "editor"})
        assert result.denied

    def test_unknown_caller_role(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "hacker", "target_role": "viewer"})
        assert result.denied
        assert "Unknown caller role" in result.reason

    def test_unknown_target_role(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "admin", "target_role": "superadmin"})
        assert result.denied

    def test_role_level(self):
        policy = PrivilegeEscalationPolicy()
        assert policy.role_level("viewer") == 0
        assert policy.role_level("prime") == 3
        assert policy.role_level("unknown") == -1

    def test_case_insensitive(self):
        policy = PrivilegeEscalationPolicy()
        result = policy.evaluate({"caller_role": "Admin", "target_role": "Viewer"})
        assert result.allowed


# ── SessionTimeoutPolicy ────────────────────────────────────────────────────


class TestSessionTimeoutPolicy:
    def test_valid_session(self):
        policy = SessionTimeoutPolicy(default_ttl=60.0)
        policy.create_session("s1")
        result = policy.evaluate({"session_id": "s1"})
        assert result.allowed

    def test_expired_session(self):
        policy = SessionTimeoutPolicy(default_ttl=0.01)
        policy.create_session("s2")
        time.sleep(0.02)
        result = policy.evaluate({"session_id": "s2"})
        assert result.denied
        assert "expired" in result.reason

    def test_unknown_session(self):
        policy = SessionTimeoutPolicy()
        result = policy.evaluate({"session_id": "nope"})
        assert result.denied
        assert "Unknown session" in result.reason

    def test_destroy_session(self):
        policy = SessionTimeoutPolicy()
        policy.create_session("s3")
        assert policy.destroy_session("s3") is True
        assert policy.destroy_session("s3") is False

    def test_custom_ttl_capped_by_max(self):
        policy = SessionTimeoutPolicy(default_ttl=100, max_ttl=50)
        policy.create_session("s4", ttl=200)
        # Session was created with ttl capped to max_ttl=50
        result = policy.evaluate({"session_id": "s4"})
        assert result.allowed

    def test_active_session_count(self):
        policy = SessionTimeoutPolicy()
        policy.create_session("a")
        policy.create_session("b")
        assert policy.active_session_count() == 2

    def test_invalid_ttl(self):
        with pytest.raises(ValueError):
            SessionTimeoutPolicy(default_ttl=-1)


# ── ResourceQuotaPolicy ─────────────────────────────────────────────────────


class TestResourceQuotaPolicy:
    def test_all_within_limits(self):
        # Use very generous limits — should pass on any dev machine
        policy = ResourceQuotaPolicy(
            memory_limit_mb=999_999,
            disk_min_free_mb=1,
        )
        result = policy.evaluate({"check": "all"})
        assert result.allowed

    def test_memory_check_returns_rss(self):
        policy = ResourceQuotaPolicy(memory_limit_mb=999_999)
        result = policy.evaluate({"check": "memory"})
        assert "rss_mb" in result.metadata

    def test_disk_check_returns_free(self):
        policy = ResourceQuotaPolicy(disk_min_free_mb=1)
        result = policy.evaluate({"check": "disk"})
        assert "disk_free_mb" in result.metadata
        assert result.metadata["disk_free_mb"] > 0

    def test_disk_too_low_denied(self):
        # Demand more free space than any disk has
        policy = ResourceQuotaPolicy(disk_min_free_mb=999_999_999)
        result = policy.evaluate({"check": "disk"})
        assert result.denied


# ── AuditTrailPolicy ────────────────────────────────────────────────────────


class TestAuditTrailPolicy:
    def test_always_allows(self):
        policy = AuditTrailPolicy(db_path=":memory:")
        result = policy.evaluate(
            {
                "actor": "admin",
                "action": "deploy",
                "resource": "bos://D-Execution/tasks",
            }
        )
        assert result.allowed
        assert "audit_id" in result.metadata
        policy.close()

    def test_records_persisted(self):
        policy = AuditTrailPolicy(db_path=":memory:")
        policy.evaluate({"actor": "alice", "action": "read"})
        policy.evaluate({"actor": "bob", "action": "write"})
        assert policy.record_count() == 2
        policy.close()

    def test_query_trail_by_actor(self):
        policy = AuditTrailPolicy(db_path=":memory:")
        policy.evaluate({"actor": "alice", "action": "a1"})
        policy.evaluate({"actor": "bob", "action": "a2"})
        policy.evaluate({"actor": "alice", "action": "a3"})
        rows = policy.query_trail(actor="alice")
        assert len(rows) == 2
        assert all(r["actor"] == "alice" for r in rows)
        policy.close()

    def test_file_backed_db(self, tmp_path):
        db_file = str(tmp_path / "audit.db")
        policy = AuditTrailPolicy(db_path=db_file)
        policy.evaluate({"actor": "sys", "action": "boot"})
        policy.close()

        # Reopen and verify persistence
        conn = sqlite3.connect(db_file)
        (count,) = conn.execute("SELECT COUNT(*) FROM audit_trail").fetchone()
        assert count == 1
        conn.close()

    def test_context_json_stored(self):
        policy = AuditTrailPolicy(db_path=":memory:")
        ctx = {"actor": "a", "action": "test", "extra": "data"}
        policy.evaluate(ctx)
        rows = policy.query_trail()
        assert len(rows) == 1
        policy.close()


# ── NetworkIsolationPolicy ──────────────────────────────────────────────────


class TestNetworkIsolationPolicy:
    def test_default_bos_ports_allowed(self):
        policy = NetworkIsolationPolicy()
        result = policy.evaluate({"host": "localhost", "port": 7420})
        assert result.allowed

    def test_non_allowed_port_denied(self):
        policy = NetworkIsolationPolicy()
        result = policy.evaluate({"host": "localhost", "port": 9999})
        assert result.denied
        assert "not in allowlist" in result.reason

    def test_host_allowlist(self):
        policy = NetworkIsolationPolicy(
            allowed_hosts={"trusted.example.com", "localhost"},
            allowed_ports={443},
        )
        assert policy.evaluate({"host": "trusted.example.com", "port": 443}).allowed
        assert policy.evaluate({"host": "evil.com", "port": 443}).denied

    def test_cidr_allowlist(self):
        policy = NetworkIsolationPolicy(
            allowed_cidrs=["10.0.0.0/8"],
            allowed_ports={7420},
        )
        assert policy.evaluate({"host": "10.0.1.5", "port": 7420}).allowed

    def test_cidr_deny(self):
        policy = NetworkIsolationPolicy(
            allowed_hosts=None,
            allowed_cidrs=["10.0.0.0/8"],
            allowed_ports={7420},
        )
        result = policy.evaluate({"host": "192.168.1.1", "port": 7420})
        assert result.denied

    def test_host_case_insensitive(self):
        policy = NetworkIsolationPolicy(
            allowed_hosts={"MyHost.COM"},
            allowed_ports={80},
        )
        assert policy.evaluate({"host": "myhost.com", "port": 80}).allowed


# ── SecretRotationPolicy ────────────────────────────────────────────────────


class TestSecretRotationPolicy:
    def test_fresh_secret_allowed(self):
        policy = SecretRotationPolicy(max_age_seconds=3600)
        policy.register_secret("api_key")
        result = policy.evaluate({"secret_name": "api_key"})
        assert result.allowed

    def test_expired_secret_denied(self):
        policy = SecretRotationPolicy(max_age_seconds=3600)
        # Register as if created 2 hours ago
        policy.register_secret("old_key", created_at=time.time() - 7200)
        result = policy.evaluate({"secret_name": "old_key"})
        assert result.denied
        assert "overdue" in result.reason

    def test_warn_near_expiry(self):
        policy = SecretRotationPolicy(max_age_seconds=100, warn_threshold=0.5)
        # Created 60s ago → past 50% threshold but not expired
        policy.register_secret("warn_key", created_at=time.time() - 60)
        result = policy.evaluate({"secret_name": "warn_key"})
        assert result.verdict == PolicyVerdict.WARN

    def test_unknown_secret_denied(self):
        policy = SecretRotationPolicy()
        result = policy.evaluate({"secret_name": "missing"})
        assert result.denied

    def test_rotation_resets_age(self):
        policy = SecretRotationPolicy(max_age_seconds=100)
        policy.register_secret("k", created_at=time.time() - 200)
        assert policy.evaluate({"secret_name": "k"}).denied
        policy.rotate_secret("k")
        assert policy.evaluate({"secret_name": "k"}).allowed

    def test_rotate_unknown_returns_false(self):
        policy = SecretRotationPolicy()
        assert policy.rotate_secret("nope") is False

    def test_invalid_max_age(self):
        with pytest.raises(ValueError):
            SecretRotationPolicy(max_age_seconds=0)


# ── IntegrityCheckPolicy ────────────────────────────────────────────────────


class TestIntegrityCheckPolicy:
    def test_verify_registered_file(self, tmp_path):
        f = tmp_path / "test.txt"
        f.write_text("hello world")
        policy = IntegrityCheckPolicy()
        policy.register_file(str(f))
        result = policy.evaluate({"path": str(f)})
        assert result.allowed

    def test_tampered_file_denied(self, tmp_path):
        f = tmp_path / "data.bin"
        f.write_bytes(b"original content")
        policy = IntegrityCheckPolicy()
        policy.register_file(str(f))
        f.write_bytes(b"tampered content")
        result = policy.evaluate({"path": str(f)})
        assert result.denied
        assert "mismatch" in result.reason

    def test_missing_file_denied(self, tmp_path):
        f = tmp_path / "gone.txt"
        f.write_text("temp")
        policy = IntegrityCheckPolicy()
        policy.register_file(str(f))
        f.unlink()
        result = policy.evaluate({"path": str(f)})
        assert result.denied
        assert "missing" in result.reason

    def test_unregistered_file_denied(self):
        policy = IntegrityCheckPolicy()
        result = policy.evaluate({"path": "/some/random/file.txt"})
        assert result.denied
        assert "not registered" in result.reason

    def test_explicit_hash_registration(self, tmp_path):
        f = tmp_path / "known.txt"
        f.write_text("known content")
        actual_hash = IntegrityCheckPolicy.sha256_file(str(f))
        policy = IntegrityCheckPolicy()
        policy.register_file(str(f), expected_hash=actual_hash)
        assert policy.evaluate({"path": str(f)}).allowed

    def test_registered_files_list(self, tmp_path):
        f1 = tmp_path / "a.txt"
        f2 = tmp_path / "b.txt"
        f1.write_text("a")
        f2.write_text("b")
        policy = IntegrityCheckPolicy()
        policy.register_file(str(f1))
        policy.register_file(str(f2))
        assert len(policy.registered_files()) == 2


# ── AnomalyDetectionPolicy ─────────────────────────────────────────────────


class TestAnomalyDetectionPolicy:
    def test_insufficient_data_allows(self):
        policy = AnomalyDetectionPolicy(min_samples=10)
        result = policy.evaluate({"metric_key": "cpu", "value": 50.0})
        assert result.allowed
        assert "Insufficient" in result.reason

    def test_normal_value_allowed(self):
        policy = AnomalyDetectionPolicy(window_size=50, min_samples=5, z_threshold=3.0)
        # Pre-populate with normal values centered around 100
        for v in [100, 101, 99, 102, 98, 100, 101, 99, 100, 100]:
            policy.record("latency", v)
        result = policy.evaluate({"metric_key": "latency", "value": 101})
        assert result.allowed

    def test_anomaly_detected(self):
        policy = AnomalyDetectionPolicy(window_size=50, min_samples=5, z_threshold=3.0)
        # Values with slight variance, then a huge spike
        for v in [
            10.0,
            10.1,
            9.9,
            10.2,
            9.8,
            10.0,
            10.1,
            9.9,
            10.0,
            10.0,
            10.1,
            9.9,
            10.2,
            9.8,
            10.0,
            10.1,
            9.9,
            10.0,
            10.0,
            10.1,
        ]:
            policy.record("rps", v)
        result = policy.evaluate({"metric_key": "rps", "value": 10000.0})
        assert result.denied
        assert "Anomaly" in result.reason

    def test_warn_near_threshold(self):
        policy = AnomalyDetectionPolicy(window_size=50, min_samples=5, z_threshold=3.0)
        for v in [50.0] * 20:
            policy.record("metric", v)
        # Value that produces z-score between 0.7*threshold and threshold
        stats = policy.get_stats("metric")
        assert stats is not None
        # All same value → stddev is 0, so any deviation would be infinite
        # Use varied data instead
        policy2 = AnomalyDetectionPolicy(window_size=50, min_samples=5, z_threshold=3.0)
        import random

        random.seed(42)
        for _ in range(30):
            policy2.record("m2", random.gauss(100, 10))
        # Value at ~2.5 sigma should trigger WARN (> 0.7 * 3.0 = 2.1)
        stats2 = policy2.get_stats("m2")
        assert stats2 is not None
        warn_value = stats2["mean"] + 2.5 * stats2["stddev"]
        result = policy2.evaluate({"metric_key": "m2", "value": warn_value})
        assert result.verdict in (PolicyVerdict.WARN, PolicyVerdict.DENY)

    def test_zero_variance_allows(self):
        policy = AnomalyDetectionPolicy(window_size=50, min_samples=5, z_threshold=3.0)
        for _ in range(10):
            policy.record("const", 42.0)
        result = policy.evaluate({"metric_key": "const", "value": 42.0})
        assert result.allowed

    def test_get_stats(self):
        policy = AnomalyDetectionPolicy(window_size=50, min_samples=5)
        for v in [1, 2, 3, 4, 5]:
            policy.record("s", v)
        stats = policy.get_stats("s")
        assert stats is not None
        assert stats["count"] == 5
        assert stats["mean"] == 3.0
        assert stats["min"] == 1
        assert stats["max"] == 5

    def test_get_stats_unknown(self):
        policy = AnomalyDetectionPolicy()
        assert policy.get_stats("nope") is None

    def test_invalid_params(self):
        with pytest.raises(ValueError):
            AnomalyDetectionPolicy(window_size=1)
        with pytest.raises(ValueError):
            AnomalyDetectionPolicy(z_threshold=0)
