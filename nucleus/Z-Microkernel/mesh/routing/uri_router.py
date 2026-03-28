from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Shared_Component ≡ URI_Router
# 内涵 ≝ {Resolution, Registration, Routing}
# 外延 ≝ {r | r ∈ Z-Microkernel ∧ routes(r, BOS_URI)}
# 功能 ⊢ {ResolveURI, RegisterRoute, UnregisterRoute}
# =============================================================================

"""
---
Type: Utility
Status: ACTIVE
Version: 1.0.0
Owner: '@System'
Layer: L0
Constraint: "[!!] SHARED_UTILITY"
Summary: 'Unified URI Router - BOS-URI routing with performance monitoring'
Tags:
- uri
- routing
- bos
- performance
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
---
"""

import importlib
import logging
import time
from collections.abc import Callable
from typing import Any

from .lru_cache import LRUCache

_log = logging.getLogger(__name__)

# Try to import BOSUri, fallback to simple parser
try:
    from nucleus.Z_Spore.interfaces.bos_uri import BOSUri
except ImportError:
    BOSUri = None

# Try to import metrics, use fallback
try:
    from nucleus.Z_Spore.engine.metrics import counter, gauge, histogram
except ImportError:
    # Fallback implementations
    class CounterFallback:
        def __init__(self, name, description=""):
            self.name = name
            self.value = 0

        def inc(self, value=1.0):
            self.value += value

        def get(self):
            return self.value

    class GaugeFallback:
        def __init__(self, name, description=""):
            self.name = name
            self.value = 0

        def set(self, value):
            self.value = value

        def get(self):
            return self.value

    class HistogramFallback:
        def __init__(self, name, description=""):
            self.name = name
            self.values = []

        def observe(self, value):
            self.values.append(value)

        def get_avg(self):
            return sum(self.values) / len(self.values) if self.values else 0

    def counter(name, description=""):
        return CounterFallback(name, description)

    def gauge(name, description=""):
        return GaugeFallback(name, description)

    def histogram(name, description=""):
        return HistogramFallback(name, description)


class URIRouter:
    """BOS-URI Router - Unified implementation with performance monitoring"""

    def __init__(self, config: dict[str, Any] | None = None):
        """
        Initialize URI Router

        Args:
            config: Optional configuration dict
                - auto_register: Whether to auto-register execution organs
                - cache_size: LRU cache size (default: 128)
        """
        config = config or {}
        self._auto_register = config.get("auto_register", True)
        self._cache_size = config.get("cache_size", 128)

        # Initialize routes
        self.routes: dict[str, dict[str, Callable]] = {
            "agent": {},
            "tool": {},
            "execution": {},
            "microkernel": {},
            "core": {},
        }

        # Initialize metrics
        self._setup_metrics()

        # Initialize cache
        self._route_cache = LRUCache(max_size=self._cache_size)

        # [TRK-028] 语义注解映射 (URI -> Concept ID)
        self._semantic_map: dict[str, str] = {}

        # Auto-register if enabled
        if self._auto_register:
            self._auto_register_execution_organs()

        _log.info("[*] URIRouter initialized (shared module)")

    def annotate_semantic(self, uri: str, concept_id: str) -> None:
        """为特定 URI 添加本体概念注解。"""
        self._semantic_map[uri] = concept_id
        _log.debug("🧬 [URIRouter] Annotated %s -> %s", uri, concept_id)

    def get_semantic_annotation(self, uri: str) -> str | None:
        """获取 URI 的语义注解。"""
        return self._semantic_map.get(uri)

    def find_by_concept(self, concept_id: str) -> list[str]:
        """寻找关联了特定本体概念的所有 URI。"""
        return [uri for uri, cid in self._semantic_map.items() if cid == concept_id]

    def _setup_metrics(self) -> None:
        """Initialize performance metric counters and gauges.

        Sets up counters for resolve/register/unregister operations,
        a gauge for active routes, and cache hit/miss counters.
        Initializes the active routes gauge to the current route count.
        """
        self._resolve_total = counter("uri_router_resolve_total", "Total URI resolve operations")
        self._resolve_success = counter("uri_router_resolve_success", "Successful URI resolves")
        self._resolve_error = counter("uri_router_resolve_error", "Failed URI resolves")
        self._resolve_duration = histogram("uri_router_resolve_duration_ms", "URI resolve duration")

        self._register_total = counter("uri_router_register_total", "Total registration operations")
        self._unregister_total = counter(
            "uri_router_unregister_total", "Total unregistration operations"
        )

        self._active_routes = gauge("uri_router_active_routes", "Active registered routes count")

        self._cache_hits = counter("uri_router_cache_hits", "Cache hits")
        self._cache_misses = counter("uri_router_cache_misses", "Cache misses")

        total_routes = sum(len(r) for r in self.routes.values())
        self._active_routes.set(total_routes)

    def _auto_register_execution_organs(self):
        """Auto-register D-Execution organs via proper package imports."""
        try:
            coordinator_module = importlib.import_module(
                "organs.D_Execution.organs.execution_coordinator"
            )
            Coordinator = coordinator_module.Coordinator

            self.register("execution", "coordinator", Coordinator.call)

            orchestrator_module = importlib.import_module(
                "organs.D_Execution.organs.agent_orchestrator"
            )
            Orchestrator = orchestrator_module.Orchestrator

            self.register("agent", "orchestrator", Orchestrator)

            dispatcher_module = importlib.import_module("organs.D_Execution.organs.tool_dispatcher")
            Dispatcher = dispatcher_module.Dispatcher

            self.register("tool", "dispatcher", Dispatcher.call)

            # Register System Hot-Reload (TRK-026)
            async def _hot_reload_handler(uri: str, params: dict | None = None) -> Any:
                from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
                loader = HotLoader()
                module_name = (params or {}).get("module")
                if not module_name:
                    return {"status": "error", "message": "Missing 'module' parameter"}

                module = await loader.safe_reload(module_name)
                if module:
                    return {"status": "success", "message": f"Module '{module_name}' reloaded"}
                return {"status": "error", "message": f"Failed to reload '{module_name}'"}

            self.register("sys", "hot-reload", _hot_reload_handler)

            # [TRK-028] Initial Semantic Bridge Annotations
            self.annotate_semantic("bos://sys/hot-reload", "bos:SystemEvolution")
            self.annotate_semantic("bos://memory/fact/add", "bos:KnowledgeIngestion")
            self.annotate_semantic("bos://execution/task/create", "bos:TaskOrchestration")

            async def _reload_status_handler(uri: str, params: dict | None = None) -> Any:
                from nucleus.Z_Microkernel.infrastructure.hot_loader import HotLoader
                return {
                    "status": "success",
                    "generations": HotLoader.get_all_generations(),
                    "patch_counts": HotLoader.get_patch_counts(),
                    "security_violations": HotLoader.get_security_violations()
                }

            self.register("sys", "reload-status", _reload_status_handler)

            # Auto-register D-Memory (M3-T4)
            try:
                memory_ctrl_module = importlib.import_module(
                    "organs.D_Memory.organs.main_controller"
                )
                memory_ctrl = memory_ctrl_module.ctrl
                self.register("memory", "write", memory_ctrl.call)
                self.register("memory", "query", memory_ctrl.call)
                self.register("memory", "forget", memory_ctrl.call)
                self.register("memory", "resolve", memory_ctrl.call)
            except (ImportError, AttributeError):
                _log.warning("⚠️ [URIRouter] D-Memory controller unavailable for auto-registration")

            _log.info("[*] D-Execution and D-Memory organs registered")

        except ImportError as e:
            _log.warning(f"⚠️ [URIRouter] Failed to auto-register organs: {e}")

    # =========================================================================
    # Synchronous Methods
    # =========================================================================

    def resolve(self, uri: str) -> Callable | None:
        """Resolve BOS-URI and return callable (sync version)."""
        # Try cache first
        cached = self._route_cache.get(uri)
        if cached is not None:
            self._cache_hits.inc()
            self._resolve_success.inc()
            return cached

        self._cache_misses.inc()
        self._resolve_total.inc()

        try:
            domain, resource = self._parse_uri(uri)

            if domain in self.routes and resource in self.routes[domain]:
                handler = self.routes[domain][resource]
                self._route_cache.put(uri, handler)
                self._resolve_success.inc()
                return handler

            raise KeyError(f"Resource '{resource}' not found in domain '{domain}'")

        except Exception as e:
            self._resolve_error.inc()
            raise e

    async def resolve_async(self, uri: str) -> Callable | None:
        """Resolve BOS-URI and return callable (async version with metrics)."""
        start_time = time.time()

        # Try cache first
        cached = self._route_cache.get(uri)
        if cached is not None:
            self._cache_hits.inc()
            self._resolve_success.inc()
            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration.observe(duration_ms)
            return cached

        self._cache_misses.inc()
        self._resolve_total.inc()

        try:
            if BOSUri:
                parsed = BOSUri.parse(uri)
                domain, resource = parsed.domain, parsed.resource
            else:
                domain, resource = self._parse_uri(uri)

            # 1. Local lookup
            if domain in self.routes and resource in self.routes[domain]:
                handler = self.routes[domain][resource]
                self._route_cache.put(uri, handler)
                self._resolve_success.inc()
                duration_ms = (time.time() - start_time) * 1000
                self._resolve_duration.observe(duration_ms)
                return handler

            # 2. Try distributed discovery (if available)
            try:
                from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import (
                    Discovery,  # type: ignore
                )

                remote_nodes = Discovery.lookup(uri)
                if remote_nodes:
                    node = remote_nodes[0]

                    async def http_proxy_handler(_uri: str, _params: dict | None = None):
                        from nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay import (
                            HttpRPCRelay,  # type: ignore
                        )

                        return await HttpRPCRelay.call_remote(node["endpoint"], _uri, _params)

                    self._route_cache.put(uri, http_proxy_handler)
                    self._resolve_success.inc()
                    return http_proxy_handler
            except ImportError:
                pass

            # 3. Not found
            raise KeyError(f"Resource '{resource}' not found in domain '{domain}'")

        except Exception as e:
            self._resolve_error.inc()
            raise e

    def register(self, domain: str, resource: str, handler: Callable) -> None:
        """Register a URI handler for a BOS-URI route.

        Registers a callable handler for the specified domain and resource
        in the routing table. Clears the route cache and updates metrics.

        Args:
            domain: The routing domain (e.g., "agent", "tool", "execution").
            resource: The resource name within the domain (e.g., "orchestrator").
            handler: The callable to invoke when the route is resolved.

        Raises:
            KeyError: If the handler raises during registration (bubbled up).
        """
        if domain not in self.routes:
            self.routes[domain] = {}

        self.routes[domain][resource] = handler

        total_routes = sum(len(r) for r in self.routes.values())
        self._active_routes.set(total_routes)

        self._route_cache.clear()
        self._register_total.inc()

        _log.info(f"✅ [URIRouter] Registered: bos://{domain}/{resource}")

    def unregister(self, domain: str, resource: str) -> bool:
        """Unregister a URI handler from the routing table.

        Removes the handler for the specified domain and resource.
        Clears the route cache and updates metrics regardless of outcome.

        Args:
            domain: The routing domain to remove the route from.
            resource: The resource name within the domain to unregister.

        Returns:
            True if the route was found and removed, False if not registered.
        """
        if domain not in self.routes:
            return False

        if resource not in self.routes[domain]:
            return False

        del self.routes[domain][resource]

        total_routes = sum(len(r) for r in self.routes.values())
        self._active_routes.set(total_routes)

        self._route_cache.clear()
        self._unregister_total.inc()

        _log.info(f"[*] Unregistered: bos://{domain}/{resource}")
        return True

    def list_routes(self) -> dict[str, list[str]]:
        """List all registered routes.

        Returns:
            A dict mapping each domain name to a list of its registered
            resource names. Only includes domains that have at least one route.
        """
        return {domain: list(resources.keys()) for domain, resources in self.routes.items()}

    def call(self, uri: str, params: dict[str, Any] | None = None) -> Any:
        """Call a resource via URI (sync)."""
        try:
            handler = self.resolve(uri)
            if params:
                return handler(uri, params)
            return handler(uri)
        except Exception as e:  # noqa: BLE001 — calls user-registered URI handler; handler implementations may raise any exception
            return {"status": "error", "message": str(e)}

    async def call_async(self, uri: str, params: dict[str, Any] | None = None) -> Any:
        """Call a resource via URI (async)."""
        try:
            handler = await self.resolve_async(uri)
            import inspect

            if inspect.iscoroutinefunction(handler):
                return await handler(uri, params) if params else await handler(uri)
            return handler(uri, params) if params else handler(uri)
        except ImportError as e:
            return {"status": "error", "message": str(e)}

    def get_metrics(self) -> dict[str, Any]:
        """Get routing performance metrics."""
        cache_stats = self._route_cache.get_stats()

        return {
            "uri_router": {
                "resolve_total": self._resolve_total.get(),
                "resolve_success": self._resolve_success.get(),
                "resolve_error": self._resolve_error.get(),
                "register_total": self._register_total.get(),
                "unregister_total": self._unregister_total.get(),
                "active_routes": self._active_routes.get(),
                "cache": cache_stats,
            }
        }

    def get_cache_stats(self) -> dict[str, Any]:
        """Get cache statistics."""
        return self._route_cache.get_stats()

    # =========================================================================
    # Internal Helpers
    # =========================================================================

    def _parse_uri(self, uri: str) -> tuple[str, str]:
        """Parse BOS-URI into domain and resource."""
        if not uri.startswith("bos://"):
            raise ValueError(f"Invalid URI scheme: {uri}")

        path = uri[6:]
        parts = path.split("/")

        if len(parts) < 2:
            raise ValueError(f"Invalid URI format: {uri}")

        return parts[0], parts[1]


def _create_default_router() -> URIRouter:
    """Create the shared default router on first use.

    Importing routing infrastructure should be side-effect free. The default
    router still auto-registers execution handlers, but only when a caller
    actually uses Router rather than when the module is imported.
    """

    return URIRouter(config={"auto_register": True})


class _LazyRouterProxy:
    """Lazy proxy for the shared router singleton."""

    def __init__(self) -> None:
        self._router: URIRouter | None = None

    def _get_router(self) -> URIRouter:
        if self._router is None:
            self._router = _create_default_router()
        return self._router

    def __getattr__(self, name: str) -> Any:
        return getattr(self._get_router(), name)

    def __repr__(self) -> str:
        state = "initialized" if self._router is not None else "uninitialized"
        return f"<LazyURIRouterProxy {state}>"


# Global singleton proxy
Router = _LazyRouterProxy()
