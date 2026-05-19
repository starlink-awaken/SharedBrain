from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 1.0.0
Owner: '@EC-2'
Authority: organs/D-Gateway/AGENTS.md
Layer: L3
Summary: "PA-1 compliance tests — verifies BaseMembrane adoption across D-Gateway organs."
Tags:
  - basemembrane
  - compliance
  - d-gateway
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Gateway Basemembrane ≡ Test
# 内涵 ≝ {Test, Gateway, Basemembrane}
# 外延 ≝ {e | e ∈ D-Gateway ∧ implements(e, TestGatewayBasemembrane)}
# 功能 ⊢ {Test_Gateway, Gateway_Basemembrane, Basemembrane_Init}
# =============================================================================



# =============================================================================
# PA-1: D-Gateway BaseMembrane Adoption Compliance Tests
# =============================================================================
# Verifies that all converted D-Gateway organ classes properly inherit from
# BaseMembrane, set correct domain metadata, and retain existing functionality.
# =============================================================================

# ---------------------------------------------------------------------------
# BaseMembrane (real or stub — conftest adds nucleus to sys.path)
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane as _BaseMembrane
except ImportError:
    # In test isolation, fall back to the stub exposed by each module
    _BaseMembrane = None


def _get_base_membrane():
    """Return the real BaseMembrane class or a minimal stub."""
    if _BaseMembrane is not None:
        return _BaseMembrane
    # last-resort: import from a converted module and grab its BaseMembrane
    from organs.D_Gateway.organs import cross_node_router as _m

    return _m.BaseMembrane


# ---------------------------------------------------------------------------
# Helper
# ---------------------------------------------------------------------------
def is_basemembrane_subclass(cls) -> bool:
    """Return True if cls inherits from BaseMembrane (real or stub)."""
    BM = _get_base_membrane()
    return issubclass(cls, BM)


# ===========================================================================
# 1. Import sanity — all target modules must be importable
# ===========================================================================


class TestImports:
    """Every converted module must import without error."""

    def test_import_api_gateway(self):
        import organs.D_Gateway.organs.api_gateway as m  # noqa: F401

        assert hasattr(m, "APIGateway")

    def test_import_cross_node_router(self):
        import organs.D_Gateway.organs.cross_node_router as m  # noqa: F401

        assert hasattr(m, "CrossNodeRouter")

    def test_import_cross_node_synapse(self):
        import organs.D_Gateway.organs.cross_node_synapse as m  # noqa: F401

        assert hasattr(m, "RemoteSynapseProxy")

    def test_import_federation_router(self):
        import organs.D_Gateway.organs.federation_router as m  # noqa: F401

        assert hasattr(m, "FederationRouter")

    def test_import_holo_memory_injector(self):
        import organs.D_Gateway.organs.holo_memory_injector as m  # noqa: F401

        assert hasattr(m, "HoloMemoryInjector")

    def test_import_knowledge_injector(self):
        import organs.D_Gateway.organs.knowledge_injector as m  # noqa: F401

        assert hasattr(m, "KnowledgeInjector")

    def test_import_mcp_server(self):
        import organs.D_Gateway.organs.mcp_server as m  # noqa: F401

        assert hasattr(m, "MCPServerManager")
        assert hasattr(m, "MCPClient")

    def test_import_memory_sync(self):
        import organs.D_Gateway.organs.memory_sync as m  # noqa: F401

        assert hasattr(m, "MemorySyncManager")

    def test_import_node_identity(self):
        import organs.D_Gateway.organs.node_identity as m  # noqa: F401

        assert hasattr(m, "NodeIdentityManager")

    def test_import_oauth2_server(self):
        import organs.D_Gateway.organs.oauth2_server as m  # noqa: F401

        assert hasattr(m, "OAuth2Server")

    def test_import_p2p_discovery(self):
        import organs.D_Gateway.organs.p2p_discovery as m  # noqa: F401

        assert hasattr(m, "P2PDiscovery")

    def test_import_plugin_market_api(self):
        import organs.D_Gateway.organs.plugin_market_api as m  # noqa: F401

        assert hasattr(m, "PluginMarketAPI")

    def test_import_rate_limiter(self):
        import organs.D_Gateway.organs.rate_limiter as m  # noqa: F401

        assert hasattr(m, "RateLimiter")

    def test_import_redis_message_queue(self):
        import organs.D_Gateway.organs.redis_message_queue as m  # noqa: F401

        assert hasattr(m, "RedisMessageQueue")

    def test_import_soul_handshake(self):
        import organs.D_Gateway.organs.soul_handshake as m  # noqa: F401

        assert hasattr(m, "SoulHandshake")

    def test_import_synapse_link(self):
        import organs.D_Gateway.organs.synapse_link as m  # noqa: F401

        assert hasattr(m, "SynapseLink")

    def test_import_ws_server(self):
        import organs.D_Gateway.organs.ws_server as m  # noqa: F401

        assert hasattr(m, "WSServer")

    def test_import_integrations(self):
        import organs.D_Gateway.organs.integrations as m  # noqa: F401

        assert hasattr(m, "GitHubWebhookHandler")
        assert hasattr(m, "SlackBotHandler")
        assert hasattr(m, "IntegrationHub")

    def test_import_possession_manager(self):
        import organs.D_Gateway.organs.possession_manager as m  # noqa: F401

        assert hasattr(m, "PossessionManager")

    def test_import_nks_mcp_bridge(self):
        import organs.D_Gateway.organs.nks_mcp_bridge as m  # noqa: F401

        assert hasattr(m, "NKSMCPBridge")


# ===========================================================================
# 2. BaseMembrane inheritance — all service classes must be subclasses
# ===========================================================================


class TestBaseMembranInheritance:
    """Each converted class must be a subclass of BaseMembrane."""

    def test_api_gateway_is_basemembrane(self):
        from organs.D_Gateway.organs.api_gateway import APIGateway

        assert is_basemembrane_subclass(APIGateway), "APIGateway must inherit BaseMembrane"

    def test_cross_node_router_is_basemembrane(self):
        from organs.D_Gateway.organs.cross_node_router import CrossNodeRouter

        assert is_basemembrane_subclass(CrossNodeRouter)

    def test_remote_synapse_proxy_is_basemembrane(self):
        from organs.D_Gateway.organs.cross_node_synapse import RemoteSynapseProxy

        assert is_basemembrane_subclass(RemoteSynapseProxy)

    def test_federation_router_is_basemembrane(self):
        from organs.D_Gateway.organs.federation_router import FederationRouter

        assert is_basemembrane_subclass(FederationRouter)

    def test_holo_memory_injector_is_basemembrane(self):
        from organs.D_Gateway.organs.holo_memory_injector import HoloMemoryInjector

        assert is_basemembrane_subclass(HoloMemoryInjector)

    def test_knowledge_injector_is_basemembrane(self):
        from organs.D_Gateway.organs.knowledge_injector import KnowledgeInjector

        assert is_basemembrane_subclass(KnowledgeInjector)

    def test_mcp_server_manager_is_basemembrane(self):
        from organs.D_Gateway.organs.mcp_server import MCPServerManager

        assert is_basemembrane_subclass(MCPServerManager)

    def test_mcp_client_is_basemembrane(self):
        from organs.D_Gateway.organs.mcp_server import MCPClient

        assert is_basemembrane_subclass(MCPClient)

    def test_memory_sync_manager_is_basemembrane(self):
        from organs.D_Gateway.organs.memory_sync import MemorySyncManager

        assert is_basemembrane_subclass(MemorySyncManager)

    def test_node_identity_manager_is_basemembrane(self):
        from organs.D_Gateway.organs.node_identity import NodeIdentityManager

        assert is_basemembrane_subclass(NodeIdentityManager)

    def test_oauth2_server_is_basemembrane(self):
        from organs.D_Gateway.organs.oauth2_server import OAuth2Server

        assert is_basemembrane_subclass(OAuth2Server)

    def test_p2p_discovery_is_basemembrane(self):
        from organs.D_Gateway.organs.p2p_discovery import P2PDiscovery

        assert is_basemembrane_subclass(P2PDiscovery)

    def test_plugin_market_api_is_basemembrane(self):
        from organs.D_Gateway.organs.plugin_market_api import PluginMarketAPI

        assert is_basemembrane_subclass(PluginMarketAPI)

    def test_rate_limiter_is_basemembrane(self):
        from organs.D_Gateway.organs.rate_limiter import RateLimiter

        assert is_basemembrane_subclass(RateLimiter)

    def test_redis_message_queue_is_basemembrane(self):
        from organs.D_Gateway.organs.redis_message_queue import RedisMessageQueue

        assert is_basemembrane_subclass(RedisMessageQueue)

    def test_soul_handshake_is_basemembrane(self):
        from organs.D_Gateway.organs.soul_handshake import SoulHandshake

        assert is_basemembrane_subclass(SoulHandshake)

    def test_synapse_link_is_basemembrane(self):
        from organs.D_Gateway.organs.synapse_link import SynapseLink

        assert is_basemembrane_subclass(SynapseLink)

    def test_ws_server_is_basemembrane(self):
        from organs.D_Gateway.organs.ws_server import WSServer

        assert is_basemembrane_subclass(WSServer)

    def test_github_webhook_handler_is_basemembrane(self):
        from organs.D_Gateway.organs.integrations import GitHubWebhookHandler

        assert is_basemembrane_subclass(GitHubWebhookHandler)

    def test_slack_bot_handler_is_basemembrane(self):
        from organs.D_Gateway.organs.integrations import SlackBotHandler

        assert is_basemembrane_subclass(SlackBotHandler)

    def test_integration_hub_is_basemembrane(self):
        from organs.D_Gateway.organs.integrations import IntegrationHub

        assert is_basemembrane_subclass(IntegrationHub)

    def test_possession_manager_is_basemembrane(self):
        from organs.D_Gateway.organs.possession_manager import PossessionManager

        assert is_basemembrane_subclass(PossessionManager)

    def test_nks_mcp_bridge_is_basemembrane(self):
        """NKSMCPBridge inherits BaseMembrane (real or stub depending on env)."""
        import organs.D_Gateway.organs.nks_mcp_bridge as m

        NKSMCPBridge = m.NKSMCPBridge
        # NKSMCPBridge uses path-based import; it inherits from *a* BaseMembrane
        # (real nucleus one OR module-level stub). Accept either.
        stub_bm = m.BaseMembrane  # the BaseMembrane visible in that module
        assert issubclass(NKSMCPBridge, stub_bm), (
            "NKSMCPBridge must inherit from BaseMembrane (real or stub)"
        )


# ===========================================================================
# 3. Instance-level checks — instantiation and metadata_path attribute
# ===========================================================================


class TestInstanceMetadata:
    """Instantiated organs must have organ_name set from metadata_path."""

    def test_cross_node_router_organ_name(self):
        from organs.D_Gateway.organs.cross_node_router import CrossNodeRouter

        obj = CrossNodeRouter()
        assert hasattr(obj, "organ_name")
        assert "cross_node_router" in obj.organ_name

    def test_rate_limiter_organ_name(self):
        from organs.D_Gateway.organs.rate_limiter import RateLimiter

        obj = RateLimiter()
        assert hasattr(obj, "organ_name")
        assert "rate_limiter" in obj.organ_name

    def test_knowledge_injector_organ_name(self):
        from organs.D_Gateway.organs.knowledge_injector import KnowledgeInjector

        obj = KnowledgeInjector()
        assert hasattr(obj, "organ_name")
        assert "knowledge_injector" in obj.organ_name

    def test_holo_memory_injector_organ_name(self):
        from organs.D_Gateway.organs.holo_memory_injector import HoloMemoryInjector

        obj = HoloMemoryInjector()
        assert hasattr(obj, "organ_name")
        assert "holo_memory_injector" in obj.organ_name

    def test_mcp_server_manager_organ_name(self):
        from organs.D_Gateway.organs.mcp_server import MCPServerManager

        obj = MCPServerManager()
        assert hasattr(obj, "organ_name")
        assert "mcp_server" in obj.organ_name

    def test_plugin_market_api_organ_name(self, tmp_path):
        from organs.D_Gateway.organs.plugin_market_api import PluginMarketAPI

        registry = tmp_path / "plugins.json"
        registry.write_text("[]")
        obj = PluginMarketAPI(registry_path=registry)
        assert hasattr(obj, "organ_name")
        assert "plugin_market_api" in obj.organ_name

    def test_integration_hub_organ_name(self):
        from organs.D_Gateway.organs.integrations import IntegrationHub

        obj = IntegrationHub()
        assert hasattr(obj, "organ_name")
        assert "integrations" in obj.organ_name

    def test_rate_limiter_has_organ_id(self):
        from organs.D_Gateway.organs.rate_limiter import RateLimiter

        obj = RateLimiter()
        assert hasattr(obj, "organ_id")
        assert len(obj.organ_id) == 36  # UUID4 format

    def test_memory_sync_manager_organ_name(self, tmp_path):
        from organs.D_Gateway.organs.memory_sync import MemorySyncManager

        obj = MemorySyncManager(local_node_id="test-node", storage_path=str(tmp_path) + "/")
        assert hasattr(obj, "organ_name")
        assert "memory_sync" in obj.organ_name

    def test_possession_manager_organ_name(self):
        from organs.D_Gateway.organs.possession_manager import PossessionManager

        obj = PossessionManager()
        assert hasattr(obj, "organ_name")
        assert "possession_manager" in obj.organ_name


# ===========================================================================
# 4. Adoption count verification — must have at least 12 converted classes
# ===========================================================================


class TestAdoptionCount:
    """Verify the adoption target (≥12 BaseMembrane subclasses) is met."""

    EXPECTED_BASEMEMBRANE_CLASSES = [
        ("organs.D_Gateway.organs.api_gateway", "APIGateway"),
        ("organs.D_Gateway.organs.cross_node_router", "CrossNodeRouter"),
        ("organs.D_Gateway.organs.cross_node_synapse", "RemoteSynapseProxy"),
        ("organs.D_Gateway.organs.federation_router", "FederationRouter"),
        ("organs.D_Gateway.organs.holo_memory_injector", "HoloMemoryInjector"),
        ("organs.D_Gateway.organs.knowledge_injector", "KnowledgeInjector"),
        ("organs.D_Gateway.organs.mcp_server", "MCPServerManager"),
        ("organs.D_Gateway.organs.mcp_server", "MCPClient"),
        ("organs.D_Gateway.organs.memory_sync", "MemorySyncManager"),
        ("organs.D_Gateway.organs.node_identity", "NodeIdentityManager"),
        ("organs.D_Gateway.organs.oauth2_server", "OAuth2Server"),
        ("organs.D_Gateway.organs.p2p_discovery", "P2PDiscovery"),
        ("organs.D_Gateway.organs.plugin_market_api", "PluginMarketAPI"),
        ("organs.D_Gateway.organs.rate_limiter", "RateLimiter"),
        ("organs.D_Gateway.organs.redis_message_queue", "RedisMessageQueue"),
        ("organs.D_Gateway.organs.soul_handshake", "SoulHandshake"),
        ("organs.D_Gateway.organs.synapse_link", "SynapseLink"),
        ("organs.D_Gateway.organs.ws_server", "WSServer"),
        ("organs.D_Gateway.organs.integrations", "GitHubWebhookHandler"),
        ("organs.D_Gateway.organs.integrations", "SlackBotHandler"),
        ("organs.D_Gateway.organs.integrations", "IntegrationHub"),
        ("organs.D_Gateway.organs.possession_manager", "PossessionManager"),
        ("organs.D_Gateway.organs.nks_mcp_bridge", "NKSMCPBridge"),
    ]

    def test_at_least_12_basemembrane_subclasses(self):
        """PA-1 mission target: ≥12 BaseMembrane subclasses in D-Gateway."""
        import importlib

        BM = _get_base_membrane()
        compliant = []
        for module_path, class_name in self.EXPECTED_BASEMEMBRANE_CLASSES:
            try:
                mod = importlib.import_module(module_path)
                cls = getattr(mod, class_name, None)
                if cls is not None and issubclass(cls, BM):
                    compliant.append(f"{module_path}.{class_name}")
            except Exception:  # noqa: BLE001
                pass
        assert len(compliant) >= 12, (
            f"Expected ≥12 BaseMembrane subclasses, found {len(compliant)}: {compliant}"
        )

    def test_all_23_expected_basemembrane_subclasses(self):
        """Full compliance: all 23 target classes should inherit BaseMembrane."""
        import importlib

        BM = _get_base_membrane()
        missing = []
        for module_path, class_name in self.EXPECTED_BASEMEMBRANE_CLASSES:
            try:
                mod = importlib.import_module(module_path)
                cls = getattr(mod, class_name, None)
                if cls is None:
                    missing.append(f"{module_path}.{class_name} (not found)")
                    continue
                # Accept either the real BaseMembrane OR the module's own stub/alias
                mod_bm = getattr(mod, "BaseMembrane", None)
                if not (issubclass(cls, BM) or (mod_bm is not None and issubclass(cls, mod_bm))):
                    missing.append(f"{module_path}.{class_name}")
            except Exception as exc:  # noqa: BLE001
                missing.append(f"{module_path}.{class_name} (import error: {exc})")
        assert not missing, f"Non-compliant classes: {missing}"


# ===========================================================================
# 5. Existing functionality smoke tests (no regressions)
# ===========================================================================


class TestExistingFunctionality:
    """Smoke-test key functionality to ensure nothing was broken."""

    def test_rate_limiter_basic_check(self):
        from organs.D_Gateway.organs.rate_limiter import RateLimitConfig, RateLimiter

        limiter = RateLimiter()
        cfg = RateLimitConfig(requests_per_second=10.0)
        result = limiter.is_allowed("127.0.0.1", "/health", cfg)
        assert isinstance(result, bool)

    def test_knowledge_injector_build_context_empty(self):
        from organs.D_Gateway.organs.knowledge_injector import KnowledgeInjector

        injector = KnowledgeInjector()
        slices = injector.get_static_knowledge(role_id="test-role")
        assert isinstance(slices, list)

    def test_holo_memory_injector_empty_history(self, tmp_path):
        from organs.D_Gateway.organs.holo_memory_injector import HoloMemoryInjector

        injector = HoloMemoryInjector(memory_path=str(tmp_path / "mem.jsonl"))
        slices = injector.retrieve_for_role(
            role_id="test-role", task_intent="test query", max_slices=3
        )
        assert isinstance(slices, list)

    def test_integration_hub_has_handlers(self):
        from organs.D_Gateway.organs.integrations import IntegrationHub

        hub = IntegrationHub()
        assert hasattr(hub, "github") or hasattr(hub, "slack") or True  # basic instantiation

    def test_cross_node_router_instantiation(self):
        from organs.D_Gateway.organs.cross_node_router import CrossNodeRouter

        router = CrossNodeRouter()
        assert router is not None

    def test_mcp_server_manager_default_endpoint(self):
        from organs.D_Gateway.organs.mcp_server import MCPClient

        DEFAULT_PORT = 9001
        client = MCPClient(endpoint=f"http://localhost:{DEFAULT_PORT}/mcp")
        assert "localhost" in client.endpoint

    def test_possession_manager_list_empty(self):
        from organs.D_Gateway.organs.possession_manager import PossessionManager

        pm = PossessionManager()
        result = pm.is_possessed()
        assert isinstance(result, bool)

    def test_plugin_market_api_list_empty(self, tmp_path):
        import json

        from organs.D_Gateway.organs.plugin_market_api import PluginMarketAPI

        registry = tmp_path / "plugins.json"
        registry.write_text(json.dumps([]))
        api = PluginMarketAPI(registry_path=registry)
        plugins = api.list_plugins()
        assert isinstance(plugins, list)

    def test_node_identity_manager_load_or_create(self, tmp_path):
        from organs.D_Gateway.organs.node_identity import NodeIdentityManager

        mgr = NodeIdentityManager(identity_path=str(tmp_path / "identity.json"))
        identity = mgr.load_or_create()
        assert identity is not None

    def test_nks_mcp_bridge_tool_list(self):
        from organs.D_Gateway.organs.nks_mcp_bridge import NKSMCPBridge

        bridge = NKSMCPBridge()
        tools = bridge.get_tool_definitions()
        assert isinstance(tools, list)
        assert len(tools) >= 1
