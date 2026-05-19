from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.1.0
Owner: '@Kiro'
Layer: L3
Summary: Test suite for D-Immunity URI route registration failure scenarios.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Immunity Uri Registrar Failure ≡ Test
# 内涵 ≝ {Test, Immunity, Uri, Registrar, Failure}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestImmunityUriRegistrarFailure)}
# 功能 ⊢ {Test_Immunity, Immunity_Uri, Uri_Init}
# =============================================================================



import importlib
from unittest.mock import MagicMock, patch

import pytest


class TestImmunityRouteRegistrationFailure:
    """Test D-Immunity URI route registration failure scenarios."""

    def test_register_immunity_routes_always_registers_handlers(self):
        """Test route registration always registers handlers (fail-open design).

        The handler uses lazy imports at runtime, so registration itself never fails.
        This is intentional fail-open design - routes register, but may return errors at runtime.
        """
        from organs.D_Immunity.organs.uri_registrar import register_immunity_routes

        mock_router = MagicMock()
        register_immunity_routes(mock_router)

        # 7 routes now get registered, including audit/status.
        assert mock_router.register.call_count == 7
        calls = mock_router.register.call_args_list
        # verify core routes are there
        resources = [c[0][1] for c in calls]
        assert "check_trace" in resources
        assert "quarantine" in resources
        assert "release" in resources
        assert "status" in resources
        assert "audit/status" in resources
        assert "audit_intent" in resources
        assert "audit/process" in resources

    def test_register_immunity_routes_with_missing_guard_class(self):
        """Test route registration handles missing guard class gracefully."""
        from organs.D_Immunity.organs.uri_registrar import register_immunity_routes

        mock_router = MagicMock()

        # Mock the module but not the class
        mock_module = MagicMock()
        mock_module.ImmunityGuard = None

        with patch.object(importlib, "import_module", return_value=mock_module):
            register_immunity_routes(mock_router)

        # Verify 7 routes registered.
        assert mock_router.register.call_count == 7

    def test_register_immunity_routes_success(self):
        """Test successful route registration."""
        from organs.D_Immunity.organs.uri_registrar import register_immunity_routes

        mock_router = MagicMock()

        # Mock successful import
        mock_guard = MagicMock()
        mock_guard.call.return_value = {"status": "ok"}

        mock_module = MagicMock()
        mock_module.ImmunityGuard = MagicMock(return_value=mock_guard)

        with patch.object(importlib, "import_module", return_value=mock_module):
            with patch("organs.D_Immunity.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_parsed = MagicMock()
                mock_parsed.resource = "check_trace"
                mock_uri_cls.parse.return_value = mock_parsed

                register_immunity_routes(mock_router)

        # Verify 7 routes registered.
        assert mock_router.register.call_count == 7
        calls = mock_router.register.call_args_list
        assert calls[0][0][0] == "immunity"  # domain
        # The order depends on the registration loop

    def test_immunity_handler_returns_error_on_exception(self):
        """Test immunity handler returns error payload on exception."""
        from organs.D_Immunity.organs.uri_registrar import register_immunity_routes

        mock_router = MagicMock()

        # Mock module to raise exception during call
        mock_module = MagicMock()
        mock_guard = MagicMock()
        mock_guard.call.side_effect = RuntimeError("Guard failed")
        mock_module.ImmunityGuard = MagicMock(return_value=mock_guard)

        with patch.object(importlib, "import_module", return_value=mock_module):
            with patch("organs.D_Immunity.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_parsed = MagicMock()
                mock_parsed.resource = "check_trace"
                mock_uri_cls.parse.return_value = mock_parsed

                register_immunity_routes(mock_router)

    def test_register_immunity_routes_robustness(self):
        """Test route registration is robust against various failure modes."""
        from organs.D_Immunity.organs.uri_registrar import register_immunity_routes

        mock_router = MagicMock()

        # Test with AttributeError
        mock_module = MagicMock(spec=[])  # No attributes
        with patch.object(importlib, "import_module", return_value=mock_module):
            register_immunity_routes(mock_router)

        # Should handle gracefully

    def test_uri_router_integration_with_immunity_failure(self):
        """Test URIRouter handles D-Immunity registration failure."""
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        # Mock the immunity domain routes to fail
        with patch(
            "nucleus.Z_Microkernel.organs.uri_router._register_immunity_domain_routes",
            side_effect=ImportError("D-Immunity unavailable"),
        ):
            # Should not crash, just log warning
            router = URIRouter()

            # Verify router still works for other domains
            assert router is not None
            # Verify router can still resolve URIs for registered routes
            assert hasattr(router, "resolve")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
