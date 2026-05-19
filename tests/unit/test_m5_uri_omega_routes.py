from __future__ import annotations

"""
---
Type: test
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: tests/AGENTS.md
Layer: L0
Summary: 'Unit tests for M5-Omega URI route registration across all four new modules.'
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test M5 Uri Omega Routes ≡ Test
# 内涵 ≝ {Test, M5, Uri, Omega, Routes}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestM5UriOmegaRoutes)}
# 功能 ⊢ {Test_M5, M5_Uri, Uri_Init}
# =============================================================================



import types
from unittest.mock import MagicMock, patch

import pytest

# ===========================================================================
# Helpers
# ===========================================================================


class _FakeRouter:
    """Minimal mock of URIRouter that records .register() calls."""

    def __init__(self):
        self.registered: dict[str, list[str]] = {}

    def register(self, domain: str, resource: str, handler):
        self.registered.setdefault(domain, []).append(resource)


# ===========================================================================
# 1. D-Gateway — healing routes
# ===========================================================================


class TestGatewayHealingRoutes:
    """FederatedHealingCoordinator routes are registered on the gateway domain."""

    def test_healing_routes_registered(self):
        from organs.D_Gateway.organs.uri_registrar import register_gateway_routes

        router = _FakeRouter()
        register_gateway_routes(router)

        gw = router.registered.get("gateway", [])
        for route in (
            "healing/propose",
            "healing/vote",
            "healing/consensus",
            "healing/apply",
            "healing/pending",
            "healing/history",
        ):
            assert route in gw, f"Missing gateway route: {route}"

    def test_legacy_routes_still_present(self):
        """Existing p2p / swarm / federation routes must survive the addition."""
        from organs.D_Gateway.organs.uri_registrar import register_gateway_routes

        router = _FakeRouter()
        register_gateway_routes(router)

        gw = router.registered.get("gateway", [])
        for legacy in ("p2p", "p2p/broadcast", "swarm", "federation/route_to_node"):
            assert legacy in gw, f"Legacy route removed: {legacy}"

    @pytest.mark.asyncio
    async def test_healing_handler_dispatches_action(self):
        """Handler should instantiate coordinator and call(action, params)."""
        from organs.D_Gateway.organs.uri_registrar import register_gateway_routes

        mock_coord = MagicMock()
        mock_coord.call.return_value = {"status": "ok", "patches": []}

        fake_module = types.ModuleType("fake_healing")
        fake_module.FederatedHealingCoordinator = MagicMock(return_value=mock_coord)

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        with patch(
            "organs.D_Gateway.organs.uri_registrar.importlib.import_module",
            return_value=fake_module,
        ):
            register_gateway_routes(_CapturingRouter())
            handler = captured_handlers["gateway/healing/pending"]
            result = await handler("bos://gateway/healing/pending", {"limit": 5})

        mock_coord.call.assert_called_once_with("pending", {"limit": 5})
        assert result["status"] == "ok"

    @pytest.mark.asyncio
    async def test_healing_handler_error_returns_error_dict(self):
        """Import failure produces a status=error dict, not an exception."""
        from organs.D_Gateway.organs.uri_registrar import register_gateway_routes

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        register_gateway_routes(_CapturingRouter())
        handler = captured_handlers["gateway/healing/propose"]
        result = await handler("bos://gateway/healing/propose", {})

        assert result["status"] == "error"
        assert "message" in result


# ===========================================================================
# 2. D-Economy — federated AMM routes
# ===========================================================================


class TestEconomyFederatedAMMRoutes:
    """FederatedAMM routes are registered on the economy domain."""

    def test_federated_amm_routes_registered(self):
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        router = _FakeRouter()
        register_economy_routes(router)

        eco = router.registered.get("economy", [])
        for route in (
            "federated_amm",
            "federated_amm/report_price",
            "federated_amm/receive_report",
            "federated_amm/consensus_price",
            "federated_amm/congestion",
            "federated_amm/arbitrage",
        ):
            assert route in eco, f"Missing economy route: {route}"

    def test_legacy_economy_routes_still_present(self):
        """Existing market / reputation / amm / ledger routes must survive."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        router = _FakeRouter()
        register_economy_routes(router)

        eco = router.registered.get("economy", [])
        for legacy in ("market", "reputation", "amm", "ledger"):
            assert legacy in eco, f"Legacy economy route removed: {legacy}"

    @pytest.mark.asyncio
    async def test_federated_amm_handler_dispatches_action(self):
        """Handler should instantiate FederatedAMM and call(action, params)."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        mock_amm = MagicMock()
        mock_amm.call.return_value = {"status": "success", "consensus_price": 1.0}

        fake_module = types.ModuleType("fake_federated_amm")
        fake_module.FederatedAMM = MagicMock(return_value=mock_amm)

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        with patch(
            "organs.D_Economy.organs.uri_registrar.importlib.import_module",
            return_value=fake_module,
        ):
            register_economy_routes(_CapturingRouter())
            handler = captured_handlers["economy/federated_amm/consensus_price"]
            result = await handler(
                "bos://economy/federated_amm/consensus_price", {"token_name": "EU"}
            )

        mock_amm.call.assert_called_once_with("consensus_price", {"token_name": "EU"})
        assert result["status"] == "success"

    @pytest.mark.asyncio
    async def test_federated_amm_handler_error_returns_error_dict(self):
        """Import failure produces a status=error dict."""
        from organs.D_Economy.organs.uri_registrar import register_economy_routes

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        register_economy_routes(_CapturingRouter())
        handler = captured_handlers["economy/federated_amm"]

        # Force an import failure inside the handler
        with patch(
            "organs.D_Economy.organs.uri_registrar.importlib.import_module",
            side_effect=ImportError("boom"),
        ):
            result = await handler("bos://economy/federated_amm", {})

        assert result["status"] == "error"
        assert "message" in result


# ===========================================================================
# 3. D-Monitoring — topology routes
# ===========================================================================


class TestMonitoringTopologyRoutes:
    """TopologyGraph routes are registered on the monitoring domain."""

    def test_topology_routes_registered(self):
        from organs.D_Monitoring.organs.uri_registrar import register_monitoring_routes

        router = _FakeRouter()
        register_monitoring_routes(router)

        mon = router.registered.get("monitoring", [])
        for route in (
            "topology",
            "topology/snapshot",
            "topology/register_node",
            "topology/add_edge",
            "topology/pulse",
            "topology/remove_node",
        ):
            assert route in mon, f"Missing monitoring route: {route}"

    @pytest.mark.asyncio
    async def test_topology_handler_dispatches_action(self):
        """Handler should instantiate TopologyGraph and call(action, params)."""
        from organs.D_Monitoring.organs.uri_registrar import register_monitoring_routes

        mock_graph = MagicMock()
        mock_graph.call.return_value = {"nodes": [], "edges": []}

        fake_module = types.ModuleType("fake_topology")
        fake_module.TopologyGraph = MagicMock(return_value=mock_graph)

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        with patch(
            "organs.D_Monitoring.organs.uri_registrar.importlib.import_module",
            return_value=fake_module,
        ):
            register_monitoring_routes(_CapturingRouter())
            handler = captured_handlers["monitoring/topology/snapshot"]
            result = await handler("bos://monitoring/topology/snapshot", {})

        mock_graph.call.assert_called_once_with("snapshot", {})
        assert "nodes" in result

    @pytest.mark.asyncio
    async def test_topology_handler_error_returns_error_dict(self):
        """Import failure produces a status=error dict."""
        from organs.D_Monitoring.organs.uri_registrar import register_monitoring_routes

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        register_monitoring_routes(_CapturingRouter())
        handler = captured_handlers["monitoring/topology"]

        # Force an import failure inside the handler
        with patch(
            "organs.D_Monitoring.organs.uri_registrar.importlib.import_module",
            side_effect=ImportError("boom"),
        ):
            result = await handler("bos://monitoring/topology", {})

        assert result["status"] == "error"
        assert "message" in result


# ===========================================================================
# 4. D-Logos — fault tolerance routes
# ===========================================================================


class TestLogosFaultToleranceRoutes:
    """FaultTolerancePolicy routes are registered on the logos domain."""

    def test_fault_tolerance_routes_registered(self):
        from organs.D_Logos.organs.uri_registrar import register_logos_routes

        router = _FakeRouter()
        register_logos_routes(router)

        logos = router.registered.get("logos", [])
        for route in (
            "fault_tolerance",
            "fault_tolerance/evaluate",
            "fault_tolerance/configure",
            "fault_tolerance/status",
            "fault_tolerance/stats",
        ):
            assert route in logos, f"Missing logos route: {route}"

    @pytest.mark.asyncio
    async def test_fault_tolerance_handler_dispatches_action(self):
        """Handler should instantiate FaultTolerancePolicy and call(action, params)."""
        from organs.D_Logos.organs.uri_registrar import register_logos_routes

        mock_policy = MagicMock()
        mock_policy.call.return_value = {"status": "ok", "mode": "normal"}

        fake_module = types.ModuleType("fake_fault_tol")
        fake_module.FaultTolerancePolicy = MagicMock(return_value=mock_policy)

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        with patch(
            "organs.D_Logos.organs.uri_registrar.importlib.import_module",
            return_value=fake_module,
        ):
            register_logos_routes(_CapturingRouter())
            handler = captured_handlers["logos/fault_tolerance/evaluate"]
            result = await handler("bos://logos/fault_tolerance/evaluate", {"operation": "test"})

        mock_policy.call.assert_called_once_with("evaluate", {"operation": "test"})
        assert result["status"] == "ok"

    @pytest.mark.asyncio
    async def test_fault_tolerance_handler_defaults_base_route_to_status(self):
        """Base route dispatches to the status action."""
        from organs.D_Logos.organs.uri_registrar import register_logos_routes

        mock_policy = MagicMock()
        mock_policy.call.return_value = {"status": "ok", "default_mode": "adaptive"}

        fake_module = types.ModuleType("fake_fault_tol")
        fake_module.FaultTolerancePolicy = MagicMock(return_value=mock_policy)

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        with patch(
            "organs.D_Logos.organs.uri_registrar.importlib.import_module",
            return_value=fake_module,
        ):
            register_logos_routes(_CapturingRouter())
            handler = captured_handlers["logos/fault_tolerance"]
            result = await handler("bos://logos/fault_tolerance", {})

        mock_policy.call.assert_called_once_with("status", {})
        assert result["status"] == "ok"
        assert result["default_mode"] == "adaptive"

    @pytest.mark.asyncio
    async def test_fault_tolerance_handler_error_returns_error_dict(self):
        """Import failure produces a status=error dict."""
        from organs.D_Logos.organs.uri_registrar import register_logos_routes

        captured_handlers: dict[str, object] = {}

        class _CapturingRouter:
            def register(self, domain, resource, handler):
                captured_handlers[f"{domain}/{resource}"] = handler

        register_logos_routes(_CapturingRouter())
        handler = captured_handlers["logos/fault_tolerance"]

        with patch(
            "organs.D_Logos.organs.uri_registrar.importlib.import_module",
            side_effect=ImportError("boom"),
        ):
            result = await handler("bos://logos/fault_tolerance", {})

        assert result["status"] == "error"
        assert "message" in result


# ===========================================================================
# 5. URI Router — domain registration includes Monitoring and Logos
# ===========================================================================


class TestURIRouterDomainRegistration:
    """URIRouter._register_domain_routes includes Monitoring and Logos."""

    def test_monitoring_wrapper_function_exists(self):
        """_register_monitoring_domain_routes must be defined at module level."""
        from nucleus.Z_Microkernel.organs import uri_router as mod

        assert hasattr(mod, "_register_monitoring_domain_routes")
        assert callable(mod._register_monitoring_domain_routes)

    def test_logos_wrapper_function_exists(self):
        """_register_logos_domain_routes must be defined at module level."""
        from nucleus.Z_Microkernel.organs import uri_router as mod

        assert hasattr(mod, "_register_logos_domain_routes")
        assert callable(mod._register_logos_domain_routes)

    def test_monitoring_wrapper_delegates_to_registrar(self):
        """_register_monitoring_domain_routes imports and delegates correctly."""
        from nucleus.Z_Microkernel.organs.uri_router import (
            _register_monitoring_domain_routes,
        )

        fake_registrar = types.ModuleType("fake_mon_reg")
        fake_registrar.register_monitoring_routes = MagicMock()

        fake_router = MagicMock()

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.importlib.import_module",
            return_value=fake_registrar,
        ):
            _register_monitoring_domain_routes(fake_router)

        fake_registrar.register_monitoring_routes.assert_called_once_with(fake_router)

    def test_logos_wrapper_delegates_to_registrar(self):
        """_register_logos_domain_routes imports and delegates correctly."""
        from nucleus.Z_Microkernel.organs.uri_router import (
            _register_logos_domain_routes,
        )

        fake_registrar = types.ModuleType("fake_logos_reg")
        fake_registrar.register_logos_routes = MagicMock()

        fake_router = MagicMock()

        with patch(
            "nucleus.Z_Microkernel.organs.uri_router.importlib.import_module",
            return_value=fake_registrar,
        ):
            _register_logos_domain_routes(fake_router)

        fake_registrar.register_logos_routes.assert_called_once_with(fake_router)

    def test_domains_list_includes_monitoring_and_logos(self):
        """The domains list in _register_domain_routes must include Monitoring + Logos."""
        import inspect

        from nucleus.Z_Microkernel.organs import uri_router as mod

        source = inspect.getsource(mod.URIRouter._register_domain_routes)
        assert "Monitoring" in source, "Monitoring domain not in _register_domain_routes"
        assert "Logos" in source, "Logos domain not in _register_domain_routes"
        assert "_register_monitoring_domain_routes" in source
        assert "_register_logos_domain_routes" in source
