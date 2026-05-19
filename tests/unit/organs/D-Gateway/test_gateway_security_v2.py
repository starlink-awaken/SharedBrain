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
# Test Gateway Security V2 ≡ Test
# 内涵 ≝ {Test, Gateway, Security, V2}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGatewaySecurityV2)}
# 功能 ⊢ {Test_Gateway, Gateway_Security, Security_Init}
# =============================================================================

"""
---
Type: organ
Status: active
Layer: D-Gateway
Summary: Wave 10A security, ops-maturity, and documentation tests for M9-Gateway.
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Spore/dna/organ-contract-v1.md
---

Tests introduced in Wave 10A to bring Security ≥4.5, OpsMaturity ≥4.5,
and Documentation ≥4.5 scores:

Security:
- OAuth2 rate limiting: fires after 5 failures in 60 s window
- OAuth2 rate limiting: resets after window expires (old entries pruned)
- BOS_CLUSTER_KEY missing raises ValueError in CrossNodeRouter
- verify_secret uses constant-time comparison (secrets.compare_digest)

Operational Maturity:
- Prometheus /metrics endpoint returns correct content-type
- /metrics response contains expected counter lines
- /metrics includes uptime_seconds gauge
- Graceful shutdown sets _shutting_down flag

Documentation (structural):
- API_REFERENCE.md contains Auth Flow section
- API_REFERENCE.md contains Troubleshooting Guide
- API_REFERENCE.md contains Deployment Checklist
- docker-compose.yml exists and references BOS_CLUSTER_KEY
"""
import asyncio
import os
import time
import unittest
from pathlib import Path
from unittest.mock import MagicMock

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

GATEWAY_DIR = Path(__file__).parents[4] / "organs" / "D-Gateway"


def _make_oauth2_server():
    from organs.D_Gateway.organs.oauth2_server import OAuth2Server

    return OAuth2Server()


def _make_gateway():
    from organs.D_Gateway.organs.api_gateway import APIGateway
    from organs.D_Gateway.organs.rate_limiter import RateLimiter

    return APIGateway(
        oauth2_server=_make_oauth2_server(),
        rate_limiter=RateLimiter(),
    )


def _make_client(grant_types=None):
    """Return a registered OAuth2Client with known credentials."""
    from organs.D_Gateway.organs.auth_models import GrantType, OAuth2Client

    return OAuth2Client(
        client_id="test-client",
        client_secret="super-secret",
        client_name="Test Client",
        grant_types=grant_types or [GrantType.CLIENT_CREDENTIALS],
        scopes={"read"},
        active=True,
    )


# ---------------------------------------------------------------------------
# Security: OAuth2 Auth Rate Limiting
# ---------------------------------------------------------------------------


class TestOAuth2RateLimiting(unittest.TestCase):
    """Verify brute-force protection in OAuth2Server.issue_token."""

    def setUp(self):
        from organs.D_Gateway.organs.auth_models import GrantType

        self.server = _make_oauth2_server()
        self.client = _make_client()
        self.server.register_client(self.client)
        self.grant_type_cc = GrantType.CLIENT_CREDENTIALS

    def _fail_attempt(self):
        """Trigger one authentication failure."""
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        with self.assertRaises(AuthenticationError):
            self.server.issue_token(
                client_id="test-client",
                client_secret="WRONG_SECRET",
                grant_type=self.grant_type_cc,
            )

    def test_rate_limit_fires_after_five_failures(self):
        """After 5 failures within 60 s, a 6th attempt gets rate_limit_exceeded."""
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        for _ in range(5):
            self._fail_attempt()

        # 6th attempt should be rate-limited
        with self.assertRaises(AuthenticationError) as ctx:
            self.server.issue_token(
                client_id="test-client",
                client_secret="WRONG_SECRET",
                grant_type=self.grant_type_cc,
            )
        self.assertEqual(ctx.exception.code, "rate_limit_exceeded")

    def test_rate_limit_message_includes_client_id(self):
        """Error message names the client_id for easier debugging."""
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        for _ in range(5):
            self._fail_attempt()

        with self.assertRaises(AuthenticationError) as ctx:
            self.server.issue_token(
                client_id="test-client",
                client_secret="bad",
                grant_type=self.grant_type_cc,
            )
        self.assertIn("test-client", str(ctx.exception))

    def test_rate_limit_resets_after_window_expires(self):
        """Old failures outside the 60 s window don't count toward the limit."""
        # Inject 4 stale failures (older than 60 s)
        stale_time = time.monotonic() - 61.0
        self.server._auth_failures["test-client"] = [stale_time] * 4

        # 5th failure is within window — should NOT trigger rate limit yet
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        with self.assertRaises(AuthenticationError) as ctx:
            self.server.issue_token(
                client_id="test-client",
                client_secret="WRONG_SECRET",
                grant_type=self.grant_type_cc,
            )
        # Should be invalid_client, not rate_limit_exceeded
        self.assertNotEqual(ctx.exception.code, "rate_limit_exceeded")

    def test_rate_limit_not_triggered_before_five_failures(self):
        """Four failures should NOT trigger the rate limit."""
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        for _ in range(4):
            with self.assertRaises(AuthenticationError) as ctx:
                self.server.issue_token(
                    client_id="test-client",
                    client_secret="WRONG",
                    grant_type=self.grant_type_cc,
                )
            self.assertNotEqual(
                ctx.exception.code,
                "rate_limit_exceeded",
                f"Rate limit fired too early on attempt {_ + 1}",
            )

    def test_rate_limit_different_client_ids_are_independent(self):
        """Rate limit on one client_id must not affect another."""
        from organs.D_Gateway.organs.auth_models import AuthenticationError

        # Exhaust rate limit for "test-client"
        for _ in range(5):
            self._fail_attempt()

        # A different client_id should get through (unknown → invalid_client, not rate_limit)
        with self.assertRaises(AuthenticationError) as ctx:
            self.server.issue_token(
                client_id="other-client",
                client_secret="irrelevant",
                grant_type=self.grant_type_cc,
            )
        self.assertNotEqual(ctx.exception.code, "rate_limit_exceeded")


# ---------------------------------------------------------------------------
# Security: BOS_CLUSTER_KEY requirement in CrossNodeRouter
# ---------------------------------------------------------------------------


class TestCrossNodeRouterClusterKey(unittest.TestCase):
    """BOS_CLUSTER_KEY must be set before cross-node dispatch is attempted."""

    def setUp(self):
        # Ensure env var is absent for these tests
        self._original = os.environ.pop("BOS_CLUSTER_KEY", None)

    def tearDown(self):
        if self._original is not None:
            os.environ["BOS_CLUSTER_KEY"] = self._original
        else:
            os.environ.pop("BOS_CLUSTER_KEY", None)

    def test_missing_cluster_key_raises_value_error(self):
        """dispatch_to_remote must raise ValueError when BOS_CLUSTER_KEY is unset."""
        from organs.D_Gateway.organs.cross_node_router import CrossNodeRouter

        # Provide a fake registry that returns one active node
        fake_node = {
            "node_id": "node-1",
            "ip": "127.0.0.1",
            "port": 9999,
            "capabilities": '{"skills": ["compute"]}',
        }
        mock_registry = MagicMock()
        mock_registry.get_active_nodes.return_value = [fake_node]

        router = CrossNodeRouter(node_registry=mock_registry)

        with self.assertRaises(ValueError) as ctx:
            asyncio.run(
                router.dispatch_to_remote(
                    task_payload={"task": "test"},
                    required_capability="compute",
                )
            )
        self.assertIn("BOS_CLUSTER_KEY", str(ctx.exception))

    def test_missing_cluster_key_no_fallback_secret(self):
        """Absence of BOS_CLUSTER_KEY must never silently use a default secret."""
        from organs.D_Gateway.organs import cross_node_router as cnr

        # The _DEFAULT_CLUSTER_KEY constant must no longer exist
        self.assertFalse(
            hasattr(cnr, "_DEFAULT_CLUSTER_KEY"),
            "_DEFAULT_CLUSTER_KEY constant must be removed (security anti-pattern)",
        )


# ---------------------------------------------------------------------------
# Security: verify_secret constant-time comparison
# ---------------------------------------------------------------------------


class TestVerifySecretConstantTime(unittest.TestCase):
    """verify_secret must use secrets.compare_digest (documented security contract)."""

    def test_verify_secret_correct_returns_true(self):
        from organs.D_Gateway.organs.auth_models import OAuth2Client

        client = OAuth2Client(client_secret="my-secret")
        self.assertTrue(client.verify_secret("my-secret"))

    def test_verify_secret_wrong_returns_false(self):
        from organs.D_Gateway.organs.auth_models import OAuth2Client

        client = OAuth2Client(client_secret="my-secret")
        self.assertFalse(client.verify_secret("wrong"))

    def test_verify_secret_empty_string_returns_false(self):
        from organs.D_Gateway.organs.auth_models import OAuth2Client

        client = OAuth2Client(client_secret="my-secret")
        self.assertFalse(client.verify_secret(""))

    def test_verify_secret_uses_compare_digest(self):
        """Ensure implementation uses secrets.compare_digest, not plain ==."""
        import inspect

        from organs.D_Gateway.organs.auth_models import OAuth2Client

        src = inspect.getsource(OAuth2Client.verify_secret)
        self.assertIn("compare_digest", src, "verify_secret must use secrets.compare_digest")


# ---------------------------------------------------------------------------
# Operational Maturity: Prometheus /metrics endpoint
# ---------------------------------------------------------------------------


class TestMetricsEndpoint(unittest.IsolatedAsyncioTestCase):
    """The /metrics endpoint must return valid Prometheus exposition format."""

    async def asyncSetUp(self):
        self.gateway = _make_gateway()

    async def _call_metrics(self):
        """Invoke _metrics_handler with a fake aiohttp Request."""
        mock_request = MagicMock()
        return await self.gateway._metrics_handler(mock_request)

    async def test_metrics_content_type_is_text_plain(self):
        response = await self._call_metrics()
        self.assertEqual(response.content_type, "text/plain")

    async def test_metrics_contains_requests_total(self):
        response = await self._call_metrics()
        body = response.text
        self.assertIn("bos_gateway_requests_total", body)

    async def test_metrics_contains_errors_total(self):
        response = await self._call_metrics()
        body = response.text
        self.assertIn("bos_gateway_errors_total", body)

    async def test_metrics_contains_active_connections(self):
        response = await self._call_metrics()
        body = response.text
        self.assertIn("bos_gateway_active_connections", body)

    async def test_metrics_contains_uptime_seconds(self):
        response = await self._call_metrics()
        body = response.text
        self.assertIn("bos_gateway_uptime_seconds", body)

    async def test_metrics_uptime_is_positive_number(self):
        response = await self._call_metrics()
        body = response.text
        for line in body.splitlines():
            if line.startswith("bos_gateway_uptime_seconds "):
                value = float(line.split()[-1])
                self.assertGreaterEqual(value, 0.0)
                return
        self.fail("bos_gateway_uptime_seconds line not found in /metrics output")

    async def test_metrics_has_help_and_type_lines(self):
        """Each metric must have # HELP and # TYPE comment lines."""
        response = await self._call_metrics()
        body = response.text
        self.assertIn("# HELP bos_gateway_requests_total", body)
        self.assertIn("# TYPE bos_gateway_requests_total counter", body)
        self.assertIn("# HELP bos_gateway_uptime_seconds", body)
        self.assertIn("# TYPE bos_gateway_uptime_seconds gauge", body)


# ---------------------------------------------------------------------------
# Operational Maturity: Graceful shutdown
# ---------------------------------------------------------------------------


class TestGracefulShutdown(unittest.IsolatedAsyncioTestCase):
    """shutdown() must set _shutting_down and complete without error."""

    async def test_shutdown_sets_shutting_down_flag(self):
        gateway = _make_gateway()
        self.assertFalse(gateway._shutting_down)
        await gateway.shutdown()
        self.assertTrue(gateway._shutting_down)

    async def test_shutdown_is_idempotent(self):
        """Calling shutdown twice must not raise."""
        gateway = _make_gateway()
        await gateway.shutdown()
        await gateway.shutdown()  # must not raise
        self.assertTrue(gateway._shutting_down)

    async def test_shutting_down_default_is_false(self):
        gateway = _make_gateway()
        self.assertFalse(
            gateway._shutting_down,
            "_shutting_down must default to False so the gateway accepts requests at startup",
        )


# ---------------------------------------------------------------------------
# Documentation: API_REFERENCE.md structural assertions
# ---------------------------------------------------------------------------


class TestAPIReferenceDocumentation(unittest.TestCase):
    """API_REFERENCE.md must contain required sections added in Wave 10A."""

    @classmethod
    def setUpClass(cls):
        ref_path = GATEWAY_DIR / "docs" / "API_REFERENCE.md"
        cls.content = ref_path.read_text(encoding="utf-8")

    def test_auth_flow_section_present(self):
        self.assertIn("Authentication Flow", self.content)

    def test_auth_flow_contains_oauth2_description(self):
        self.assertIn("OAuth2", self.content)

    def test_troubleshooting_section_present(self):
        self.assertIn("Troubleshooting", self.content)

    def test_troubleshooting_covers_401(self):
        self.assertIn("401", self.content)

    def test_troubleshooting_covers_503(self):
        self.assertIn("503", self.content)

    def test_troubleshooting_covers_429(self):
        self.assertIn("429", self.content)

    def test_deployment_checklist_present(self):
        self.assertIn("Deployment Checklist", self.content)

    def test_deployment_checklist_mentions_bos_cluster_key(self):
        self.assertIn("BOS_CLUSTER_KEY", self.content)

    def test_deployment_checklist_mentions_health_endpoint(self):
        self.assertIn("/health", self.content)

    def test_deployment_checklist_mentions_metrics_endpoint(self):
        self.assertIn("/metrics", self.content)


# ---------------------------------------------------------------------------
# Operational Maturity: Deploy artefacts exist
# ---------------------------------------------------------------------------


class TestDeployArtefacts(unittest.TestCase):
    """docker-compose.yml and Dockerfile must exist and reference required vars."""

    def test_docker_compose_exists(self):
        compose_path = GATEWAY_DIR / "deploy" / "docker-compose.yml"
        self.assertTrue(compose_path.exists(), "docker-compose.yml not found")

    def test_docker_compose_references_cluster_key(self):
        compose_path = GATEWAY_DIR / "deploy" / "docker-compose.yml"
        content = compose_path.read_text(encoding="utf-8")
        self.assertIn("BOS_CLUSTER_KEY", content)

    def test_docker_compose_has_healthcheck(self):
        compose_path = GATEWAY_DIR / "deploy" / "docker-compose.yml"
        content = compose_path.read_text(encoding="utf-8")
        self.assertIn("healthcheck", content)

    def test_dockerfile_exists(self):
        dockerfile_path = GATEWAY_DIR / "deploy" / "Dockerfile"
        self.assertTrue(dockerfile_path.exists(), "Dockerfile not found")

    def test_dockerfile_exposes_port_9000(self):
        dockerfile_path = GATEWAY_DIR / "deploy" / "Dockerfile"
        content = dockerfile_path.read_text(encoding="utf-8")
        self.assertIn("9000", content)


if __name__ == "__main__":
    unittest.main()
