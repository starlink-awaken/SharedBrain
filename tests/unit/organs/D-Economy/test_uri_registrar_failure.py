from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@Kiro'
Layer: L3
Summary: Test suite for D-Economy URI route registration failure scenarios.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Uri Registrar Failure ≡ Test
# 内涵 ≝ {Test, Uri, Registrar, Failure}
# 外延 ≝ {e | e ∈ D-Economy ∧ implements(e, TestUriRegistrarFailure)}
# 功能 ⊢ {Test_Uri, Uri_Registrar, Registrar_Init}
# =============================================================================



import asyncio
from unittest.mock import MagicMock, patch

import pytest


def _get_registered_handler(mock_router: MagicMock, resource: str):
    for call in mock_router.register.call_args_list:
        domain, registered_resource, handler = call[0]
        if domain == "economy" and registered_resource == resource:
            return handler
    raise AssertionError(f"Handler for resource {resource!r} was not registered")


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

        async def test_handler():
            result = await economy_handler("bos://economy/market/status", {})
            return result

        # The handler catches exceptions and returns error dict with status="error"
        result = asyncio.run(test_handler())
        assert result["status"] == "error"

    def test_economy_ledger_handler_returns_error_for_missing_ledger_class(self):
        """Test ledger handler returns error when no ledger class exists."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()

        # Mock module without ledger class
        mock_module = MagicMock()
        mock_module.EnergyLedger = None
        mock_module.Ledger = None

        register_economy_routes(mock_router)
        ledger_handler = _get_registered_handler(mock_router, "ledger")

        with patch("importlib.import_module", return_value=mock_module):
            with patch("organs.D_Economy.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_parsed = MagicMock(resource="ledger", action="deduct")
                mock_uri_cls.parse.return_value = mock_parsed
                result = asyncio.run(ledger_handler("bos://economy/ledger/deduct", {}))

        assert result["status"] == "error"
        assert result["code"] == "ledger_unavailable"

    def test_economy_ledger_handler_returns_error_for_unknown_action_without_callable_backend(self):
        """Test ledger handler returns error when no callable backend can service the action."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()
        register_economy_routes(mock_router)
        ledger_handler = _get_registered_handler(mock_router, "ledger")

        mock_ledger = MagicMock()
        del mock_ledger.call

        mock_module = MagicMock()
        mock_module.EnergyLedger = MagicMock(return_value=mock_ledger)
        mock_module.Ledger = None

        with patch("importlib.import_module", return_value=mock_module):
            with patch("organs.D_Economy.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_parsed = MagicMock(resource="ledger", action="unknown_action")
                mock_uri_cls.parse.return_value = mock_parsed
                result = asyncio.run(ledger_handler("bos://economy/ledger/unknown_action", {}))

        assert result["status"] == "error"
        assert result["code"] == "ledger_action_unavailable"
        assert result["detail"]["action"] == "unknown_action"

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

    def test_economy_ledger_handler_keeps_real_callable_success_path(self):
        """Test ledger handler preserves real callable backend success payloads."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()
        register_economy_routes(mock_router)
        ledger_handler = _get_registered_handler(mock_router, "ledger")

        expected = {"status": "ok", "balance": 100}
        mock_ledger = MagicMock()
        mock_ledger.call.return_value = expected

        mock_module = MagicMock()
        mock_module.EnergyLedger = MagicMock(return_value=mock_ledger)
        mock_module.Ledger = None

        with patch("importlib.import_module", return_value=mock_module):
            with patch("organs.D_Economy.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_parsed = MagicMock(resource="ledger", action="status")
                mock_uri_cls.parse.return_value = mock_parsed
                result = asyncio.run(ledger_handler("bos://economy/ledger/status", {"agent_id": "a1"}))

        assert result == expected
        mock_ledger.call.assert_called_once_with("status", {"agent_id": "a1"})

    def test_economy_extension_handler_normalizes_none_params_for_reputation(self):
        """Test reputation route safely handles omitted params payloads."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()
        register_economy_routes(mock_router)
        reputation_handler = _get_registered_handler(mock_router, "reputation")

        mock_ledger = MagicMock()
        mock_ledger.get_reputation.return_value = {"reputation": 0.0}

        mock_module = MagicMock()
        mock_module.ReputationLedger = MagicMock(return_value=mock_ledger)

        with patch("importlib.import_module", return_value=mock_module):
            with patch("organs.D_Economy.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_uri_cls.parse.return_value = MagicMock(resource="reputation", action="get")
                result = asyncio.run(reputation_handler("bos://economy/reputation/get"))

        assert result == {"reputation": 0.0}
        mock_ledger.get_reputation.assert_called_once_with(None)

    def test_economy_ledger_adjust_leverage_returns_error_without_method(self):
        """Test adjust leverage returns explicit error when ledger method is absent."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_router = MagicMock()
        register_economy_routes(mock_router)
        ledger_handler = _get_registered_handler(mock_router, "ledger")

        mock_ledger = MagicMock(spec=["call"])
        mock_ledger.call.return_value = {"status": "unexpected"}

        mock_module = MagicMock()
        mock_module.EnergyLedger = MagicMock(return_value=mock_ledger)
        mock_module.Ledger = None

        with patch("importlib.import_module", return_value=mock_module):
            with patch("organs.D_Economy.organs.uri_registrar.BOSUri") as mock_uri_cls:
                mock_uri_cls.parse.return_value = MagicMock(resource="ledger", action="adjust_leverage")
                result = asyncio.run(
                    ledger_handler(
                        "bos://economy/ledger/adjust_leverage",
                        {"worker_id": "w1", "delta": 2},
                    )
                )

        assert result["status"] == "error"
        assert result["code"] == "ledger_action_unavailable"
        assert result["detail"]["reason"] == "missing_adjust_worker_leverage"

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
