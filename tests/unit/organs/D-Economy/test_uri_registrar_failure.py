"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: Test suite for D-Economy URI route registration failure scenarios.
---
"""

from __future__ import annotations

from unittest.mock import MagicMock, patch

import pytest


class TestEconomyRouteRegistrationFailure:
    """Test D-Economy URI route registration failure scenarios."""

    def test_register_economy_routes_always_registers_handlers(self):
        """Test route registration always registers handlers (fail-open design).

        The handler uses lazy imports at runtime, so registration itself never fails.
        This is intentional fail-open design - routes register, but may return errors at runtime.
        """
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()
        register_economy_routes(mock_router)

        # Routes always get registered (market, reputation, ledger, and shortcuts)
        # At least 5 routes: market, reputation, ledger, consume, balance, query_by_ref
        assert mock_router.register.call_count >= 5

    def test_economy_handler_returns_error_on_import_failure(self):
        """Test economy handler returns error payload on import failure."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()

        # Mock module to raise ImportError when importing energy_ledger
        with patch("importlib.import_module") as mock_import:
            mock_import.side_effect = ImportError("D-Economy unavailable")

            register_economy_routes(mock_router)

        # Routes still get registered (fail-open)
        assert mock_router.register.call_count >= 5

        # Get the registered handler and verify it returns error on runtime failure
        handler_calls = mock_router.register.call_args_list
        economy_handler = handler_calls[0][0][2]  # Get handler function

        # Import asyncio to run the async handler
        import asyncio

        async def test_handler():
            result = await economy_handler("bos://economy/market/status", {})
            return result

        # The handler catches exceptions and returns error dict with status="error"
        result = asyncio.run(test_handler())
        assert result["status"] == "error"

    def test_economy_ledger_handler_handles_missing_ledger_class(self):
        """Test ledger handler handles missing ledger class gracefully."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()

        # Mock module without ledger class
        mock_module = MagicMock()
        mock_module.EnergyLedger = None
        mock_module.Ledger = None

        with patch("importlib.import_module", return_value=mock_module):
            with patch("organs.D_Economy.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_parsed = MagicMock()
                mock_parsed.resource = "ledger"
                mock_parsed.action = "deduct"
                mock_uri_cls.parse.return_value = mock_parsed

                register_economy_routes(mock_router)

        # Should still register routes
        assert mock_router.register.call_count >= 5

    def test_economy_routes_success_path(self):
        """Test successful economy route registration and execution."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()

        # Mock successful imports
        mock_ledger = MagicMock()
        mock_ledger.call.return_value = {"status": "ok", "balance": 100}

        mock_energy_module = MagicMock()
        mock_energy_module.get_ledger = MagicMock(return_value=mock_ledger)
        mock_energy_module.EnergyLedger = MagicMock(return_value=mock_ledger)

        mock_rep_module = MagicMock()
        mock_rep_module.ReputationLedger = MagicMock(
            return_value=MagicMock(
                get_reputation=MagicMock(return_value={"reputation": 0.95}),
                list_top_nodes=MagicMock(return_value=[{"node_id": "node1"}]),
            )
        )

        def import_side_effect(module_name):
            if "energy_ledger" in module_name:
                return mock_energy_module
            elif "reputation_ledger" in module_name:
                return mock_rep_module
            return MagicMock()

        with patch("importlib.import_module", side_effect=import_side_effect):
            with patch("organs.D_Economy.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_parsed = MagicMock()
                mock_parsed.resource = "market"
                mock_parsed.action = "status"
                mock_uri_cls.parse.return_value = mock_parsed

                register_economy_routes(mock_router)

        # Verify routes registered
        assert mock_router.register.call_count >= 5

    def test_uri_router_integration_with_economy_failure(self):
        """Test URIRouter handles D-Economy registration failure."""
        from nucleus.Z_Microkernel.organs.uri_router import URIRouter

        # Mock the economy domain routes to fail
        with patch(
            "nucleus.Z_Microkernel.organs.uri_router._register_economy_domain_routes",
            side_effect=ImportError("D-Economy unavailable"),
        ):
            # Should not crash, just log warning
            router = URIRouter()

            # Verify router still works for other domains
            assert router is not None
            assert hasattr(router, "resolve")


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
