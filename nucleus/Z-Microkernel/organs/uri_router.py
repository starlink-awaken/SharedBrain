from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ System_Bus
# 内涵 ≝ {Routing, Scheduling, Communication}
# 外延 ≝ {m | m ∈ Z-Microkernel ∧ orchestrates(m, Communication)}
# 功能 ⊢ {RouteMessages, ScheduleTasks, ManageBus}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 3.0.0
Owner: '@Kiro'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L1
Constraint: "[!!] URI_ROUTER_HOLOGRAPHIC"
---
"""

import importlib
import inspect
import logging
import re
import time
import time as _time
import uuid
from collections.abc import Callable
from typing import Any, Literal, Protocol, cast

# ── SLO recording (TD-015) ────────────────────────────────────────────────────


def _get_slo_recorder() -> Any:
    """Lazy singleton factory — avoids circular imports at module load time."""
    try:
        return importlib.import_module("organs.D_Monitoring.organs.slo_recorder").SLORecorder()
    except ImportError:
        return None


_slo_recorder: Any = None

_log = logging.getLogger(__name__)

# Import from mesh routing module
from nucleus.Z_Microkernel.mesh.routing import LRUCache

try:
    from nucleus.Z_Spore.interfaces.bos_uri import BOSUri
except ImportError:
    class _ParsedBOSUriFallback:
        def __init__(self, domain: str, resource: str, action: str | None) -> None:
            self.domain = domain
            self.resource = resource
            self.action = action

    class BOSUri:  # type: ignore[no-redef]
        @classmethod
        def parse(cls, uri: str) -> _ParsedBOSUriFallback:
            path = uri.split("?", 1)[0]
            if path.startswith("bos://"):
                path = path[6:]
            parts = [segment for segment in path.strip("/").split("/") if segment]
            if len(parts) < 2:
                raise ValueError(f"Invalid BOS URI format: {uri}")
            action = parts[2] if len(parts) > 2 else None
            return _ParsedBOSUriFallback(parts[0], parts[1], action)


# --- D-Monitoring AOP integration (non-invasive) ---
class TraceIntegrator(Protocol):
    def on_request_start(self, request_id: str, uri: str) -> Any: ...

    def on_request_end(self, trace: Any, success: bool, error: str | None = None) -> None: ...


def _load_trace_integrator() -> type[TraceIntegrator] | None:
    try:
        integrator_cls = getattr(
            importlib.import_module(
            "organs.D_Monitoring.organs.trace_integrator"
            ),
            "TraceIntegrator",
            None,
        )
        if integrator_cls is None:
            return None
        return cast(type[TraceIntegrator], integrator_cls)
    except ImportError:
        return None


_trace_integrator: TraceIntegrator | Literal[False] | None = None


class CoreRouteRegistrationError(RuntimeError):
    """Raised when required core execution routes cannot be bootstrapped."""


def _unresolved_route_error(
    *,
    uri: str,
    message: str,
    domain: str = "",
    resource: str = "",
    action: str = "",
) -> dict[str, Any]:
    """Return a machine-readable unresolved-route error contract."""
    detail = {
        "reason": "route_unresolved",
        "uri": uri,
    }
    if domain:
        detail["domain"] = domain
    if resource:
        detail["resource"] = resource
    if action:
        detail["action"] = action
    return {
        "status": "error",
        "code": "uri_unresolved",
        "message": message,
        "detail": detail,
    }


def _get_trace_integrator() -> TraceIntegrator | None:
    """Instantiate TraceIntegrator lazily to avoid import-time side effects."""
    global _trace_integrator
    if _trace_integrator is not None:
        if _trace_integrator is False:
            return None
        return _trace_integrator
    trace_integrator = _load_trace_integrator()
    if trace_integrator is None:
        _trace_integrator = False
        return None
    try:
        _trace_integrator = trace_integrator()
    except (ImportError, AttributeError, TypeError) as exc:  # optional D-Monitoring dependency
        _log.debug("[URIRouter] TraceIntegrator not available: %s", exc)
        _trace_integrator = False
    return None if _trace_integrator is False else _trace_integrator


def _register_memory_domain_routes(router: Any) -> None:
    """Delegate D-Memory route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Memory.organs.uri_registrar")
        registrar.register_memory_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Memory registrar not available, skipping route registration")


def _register_immunity_domain_routes(router: Any) -> None:
    """Delegate D-Immunity route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Immunity.organs.uri_registrar")
        registrar.register_immunity_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Immunity registrar not available, skipping route registration")


def _register_economy_domain_routes(router: Any) -> None:
    """Delegate D-Economy route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Economy.organs.uri_registrar")
        registrar.register_economy_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Economy registrar not available, skipping route registration")


def _register_genesis_domain_routes(router: Any) -> None:
    """Delegate D-Genesis route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Genesis.organs.uri_registrar")
        registrar.register_genesis_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Genesis registrar not available, skipping route registration")


def _register_gateway_domain_routes(router: Any) -> None:
    """Delegate D-Gateway route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Gateway.organs.uri_registrar")
        registrar.register_gateway_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Gateway registrar not available, skipping route registration")


def _register_governance_domain_routes(router: Any) -> None:
    """Delegate D-Governance route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Governance.organs.uri_registrar")
        registrar.register_governance_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Governance registrar not available, skipping route registration")


def _register_monitoring_domain_routes(router: Any) -> None:
    """Delegate D-Monitoring route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Monitoring.organs.uri_registrar")
        registrar.register_monitoring_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Monitoring registrar not available, skipping route registration")


def _register_logos_domain_routes(router: Any) -> None:
    """Delegate D-Logos route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Logos.organs.uri_registrar")
        registrar.register_logos_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Logos registrar not available, skipping route registration")


def _register_harvest_domain_routes(router: Any) -> None:
    """Delegate D-Harvest route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Harvest.organs.uri_registrar")
        registrar.register_harvest_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Harvest registrar not available, skipping route registration")


def _register_knowledge_domain_routes(router: Any) -> None:
    """Delegate D-KnowledgeIntegration route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_KnowledgeIntegration.uri_registrar")
        registrar.register_knowledge_routes(router)
    except ImportError:
        _log.debug(
            "[URIRouter] D-KnowledgeIntegration registrar not available, skipping route registration"
        )


def _register_continuity_domain_routes(router: Any) -> None:
    """Delegate D-Continuity route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module("organs.D_Continuity.organs.uri_registrar")
        registrar.register_continuity_routes(router)
    except ImportError:
        _log.debug("[URIRouter] D-Continuity registrar not available, skipping route registration")


def _register_meta_protocol_routes(router: Any) -> None:
    """Delegate Meta-Protocol route registration to the domain-owned registrar."""
    try:
        registrar = importlib.import_module(
            "nucleus.Z_Microkernel.organs.meta_protocol.uri_registrar"
        )
        registrar.register_meta_protocol_routes(router)
    except ImportError:
        _log.debug("[URIRouter] Meta-Protocol registrar not available, skipping route registration")


# --- end D-Monitoring AOP ---

try:
    from nucleus.Z_Spore.engine.metrics import counter, gauge, histogram
except ImportError:
    # Fallback implementations if metrics module is not available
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


# LRUCache imported from shared module
class URIRouter:
    """BOS-URI 路由器 - 实现全息拓扑路由公理 (增强版)"""

    def __init__(self):
        """
        初始化 URI 路由器 (增强版)

        - 包含性能监控
        - 实现快速路径缓存
        - 集成指标收集
        """
        # Initialize routes first
        self.routes: dict[str, dict[str, Callable]] = {
            "agent": {},
            "tool": {},
            "execution": {},
            "microkernel": {},
        }

        # Initialize metrics (depends on routes being initialized)
        self._setup_metrics()

        # Initialize fast path cache with TTL (600s) for handler caching
        self._route_cache = LRUCache(max_size=128, ttl=600.0)

        # Compiled regex patterns for fast route matching
        self._compiled_patterns: dict[str, list[tuple[str, re.Pattern]]] = {}

        # 自动注册 D-Execution organs
        self._auto_register_execution_organs()

        # 注册所有domain的路由
        self._register_domain_routes()

        # 编译路由模式为正则表达式以提升性能
        self._compile_route_patterns()

        # 预热常见路由缓存
        self._preWarm_cache()

        _log.info(
            "[*] URIRouter (Enhanced) base initialized with TTL caching, compiled patterns, and pre-warmed cache."
        )

    def _register_domain_routes(self):
        """Register all domain-owned routes via their dedicated registrars."""
        domains = [
            ("Gateway", _register_gateway_domain_routes),
            ("Memory", _register_memory_domain_routes),
            ("Immunity", _register_immunity_domain_routes),
            ("Economy", _register_economy_domain_routes),
            ("Genesis", _register_genesis_domain_routes),
            ("Governance", _register_governance_domain_routes),
            ("Monitoring", _register_monitoring_domain_routes),
            ("Logos", _register_logos_domain_routes),
            ("Harvest", _register_harvest_domain_routes),
            ("KnowledgeIntegration", _register_knowledge_domain_routes),
            ("Continuity", _register_continuity_domain_routes),
            ("MetaProtocol", _register_meta_protocol_routes),
        ]
        for name, registrar_fn in domains:
            try:
                registrar_fn(self)
            except (ImportError, AttributeError, TypeError) as exc:
                _log.debug("[URIRouter] %s domain skipped: %s", name, exc)

    def _compile_route_patterns(self) -> None:
        """
        编译路由模式为预编译的正则表达式以提升性能。

        为每个domain的路由创建编译后的正则表达式模式，
        避免在每次路由查找时重新编译正则表达式。
        """
        self._compiled_patterns = {}

        for domain, routes in self.routes.items():
            patterns = []
            for resource_key in routes.keys():
                # 将路由键转换为正则表达式模式
                # 例如: "coordinator" -> r"^coordinator$"
                #      "orchestrator" -> r"^orchestrator$"
                pattern_str = f"^{re.escape(resource_key)}$"
                try:
                    compiled = re.compile(pattern_str)
                    patterns.append((resource_key, compiled))
                except re.error as e:
                    _log.warning(f"[URIRouter] Failed to compile pattern for {resource_key}: {e}")

            self._compiled_patterns[domain] = patterns

        _log.info(
            f"[URIRouter] Compiled {len(self._compiled_patterns)} domains with route patterns"
        )

    def _preWarm_cache(self) -> None:
        """
        预热路由缓存以提升首次访问性能。

        预加载常见和核心路由到缓存中，避免首次访问的冷启动延迟。
        目标是确保常见路由的首次解析时间 <5ms。
        """
        common_routes = []

        # 收集所有已注册的路由
        for domain, routes in self.routes.items():
            for resource_key, handler in routes.items():
                # 构建完整的BOS-URI
                uri = f"bos://{domain}/{resource_key}"
                common_routes.append((uri, handler))

        if common_routes:
            # 使用LRUCache的pre_warm方法批量加载
            route_dict = dict(common_routes)
            self._route_cache.pre_warm(route_dict)
            _log.info(f"[URIRouter] Pre-warmed cache with {len(common_routes)} common routes")

    def _setup_metrics(self):
        """Setup performance metrics."""
        # Route resolution metrics
        self._resolve_total = counter("uri_router_resolve_total", "Total URI resolve operations")
        self._resolve_success = counter(
            "uri_router_resolve_success_total", "Successful URI resolves"
        )
        self._resolve_error = counter("uri_router_resolve_error_total", "Failed URI resolves")
        self._resolve_duration = histogram(
            "uri_router_resolve_duration_ms", "URI resolve duration in milliseconds"
        )

        # Registration metrics
        self._register_total = counter("uri_router_register_total", "Total registration operations")
        self._unregister_total = counter(
            "uri_router_unregister_total", "Total unregistration operations"
        )

        # Active routes gauge
        self._active_routes = gauge("uri_router_active_routes", "Active registered routes count")

        # Cache metrics
        self._cache_hits = counter("uri_router_cache_hits_total", "Cache hits")
        self._cache_misses = counter("uri_router_cache_misses_total", "Cache misses")
        self._cache_evictions = counter("uri_router_cache_evictions_total", "Cache evictions")

        # Calculate initial active route count
        total_routes = sum(len(domain_routes) for domain_routes in self.routes.values())
        self._active_routes.set(total_routes)

    def _auto_register_execution_organs(self):
        """自动注册 D-Execution 域的 organs"""

        def _import_symbol(module_name: str, attr_name: str) -> object:
            module = importlib.import_module(module_name)
            return getattr(module, attr_name)

        def _bind_required_route(
            *, domain: str, resource: str, module_name: str, attr_name: str, handler_attr: str | None = None
        ) -> None:
            try:
                symbol = _import_symbol(module_name, attr_name)
                handler = getattr(symbol, handler_attr) if handler_attr else symbol
                if handler_attr and not callable(handler):
                    binding = f"{module_name}.{attr_name}"
                    if handler_attr:
                        binding = f"{binding}.{handler_attr}"
                    raise TypeError(f"{binding} must be callable")
                self.register(domain, resource, handler)
            except (ImportError, AttributeError, TypeError) as exc:
                binding = f"{module_name}.{attr_name}"
                if handler_attr:
                    binding = f"{binding}.{handler_attr}"
                raise CoreRouteRegistrationError(
                    f"Required core route bos://{domain}/{resource} failed during bootstrap at {binding}: {exc}"
                ) from exc

        _bind_required_route(
            domain="execution",
            resource="coordinator",
            module_name="organs.D_Execution.organs.execution_coordinator",
            attr_name="Coordinator",
            handler_attr="call",
        )
        _bind_required_route(
            domain="agent",
            resource="orchestrator",
            module_name="organs.D_Execution.organs.agent_orchestrator",
            attr_name="Orchestrator",
        )
        _bind_required_route(
            domain="tool",
            resource="dispatcher",
            module_name="organs.D_Execution.organs.tool_dispatcher",
            attr_name="Dispatcher",
            handler_attr="call",
        )

        _log.info("[*] D-Execution organs registered")

    def _register_cross_domain_stubs(self) -> None:
        """Deprecated: use _register_domain_routes() which covers all domains."""
        import warnings

        warnings.warn(
            "_register_cross_domain_stubs is deprecated; use _register_domain_routes() instead",
            DeprecationWarning,
            stacklevel=2,
        )
        self._register_domain_routes()

    async def resolve(self, uri: str) -> Callable | None:
        """(Async) 解析 BOS-URI 并返回可调用对象 (增强版)"""
        start_time = time.time()

        # Try fast path cache first
        cached_result = self._route_cache.get(uri)
        if cached_result is not None:
            _log.info(f"[URIRouter] Cache hit for {uri}")
            self._cache_hits.inc()
            self._resolve_success.inc()
            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration.observe(duration_ms)
            return cached_result

        _log.info(f"[URIRouter] Resolving {uri}...")
        self._cache_misses.inc()
        self._resolve_total.inc()

        try:
            # 使用 BOSUri 进行严谨解析
            parsed = BOSUri.parse(uri)

            # 1. 优先查找本地路由
            handler = self._get_handler(parsed)
            if handler:
                self._route_cache.put(uri, handler)
                self._resolve_success.inc()
                duration_ms = (time.time() - start_time) * 1000
                self._resolve_duration.observe(duration_ms)
                return handler

            # 2. 本地未找到，尝试分布式发现
            try:
                from nucleus.Z_Microkernel.mesh.discovery.distributed_discovery import Discovery

                remote_nodes = Discovery.lookup(uri)
                if remote_nodes:
                    node = remote_nodes[0]
                    endpoint = node["endpoint"]

                    async def http_proxy_handler(_uri: str, _params: dict = None) -> Any:
                        from nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay import HttpRPCRelay

                        return await HttpRPCRelay.call_remote(endpoint, _uri, _params)

                    self._route_cache.put(uri, http_proxy_handler)
                    self._resolve_success.inc()
                    _log.info(
                        f"📡 [Router] Routed {uri} to remote node (Async): {node['node_id']} ({endpoint})"
                    )
                    return http_proxy_handler
            except ImportError:
                pass

            # 3. 彻底未找到
            raise KeyError(
                f"Resource '{parsed.resource}' not found locally or in discovery for domain '{parsed.domain}'"
            )

        except Exception as e:
            self._resolve_error.inc()
            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration.observe(duration_ms)
            raise e

    def _get_handler(self, parsed: Any) -> Callable | None:
        """从内部路由表提取处理器"""
        domain = parsed.domain
        resource = parsed.resource
        action = getattr(parsed, "action", None)

        domain_routes = self.routes.get(domain, {})

        # 1. 尝试全路径匹配 (resource/action)
        if action:
            full_key = f"{resource}/{action}"
            handler = domain_routes.get(full_key)
            if handler:
                return handler

        # 2. 尝试基础资源匹配
        handler = domain_routes.get(resource)

        if not handler:
            _log.warning(f"[URIRouter] No handler for bos://{domain}/{resource}/{action}")
        return handler

    def register(self, domain: str, resource: str, handler: Callable) -> None:
        """
        注册新的 URI 处理器 (增强版)
        """
        # Ensure domain exists
        if domain not in self.routes:
            self.routes[domain] = {}

        # Log exact registration
        _log.info(f"✅ [URIRouter] Binding bos://{domain}/{resource} to {handler}")

        self.routes[domain][resource] = handler

        # Update active routes count
        total_routes = sum(len(domain_routes) for domain_routes in self.routes.values())
        self._active_routes.set(total_routes)

        # Clear cache to ensure new route is picked up immediately
        self._route_cache.clear()
        self._register_total.inc()

    def unregister(self, domain: str, resource: str) -> bool:
        """注销 URI 处理器"""
        if domain not in self.routes or resource not in self.routes[domain]:
            return False

        del self.routes[domain][resource]
        self._active_routes.set(sum(len(d) for d in self.routes.values()))
        self._route_cache.clear()
        self._unregister_total.inc()
        return True

    def list_routes(self) -> dict[str, Any]:
        """列出所有已注册的路由"""
        return {domain: list(res.keys()) for domain, res in self.routes.items()}

    async def call(
        self, uri: str, params: dict[str, Any] | None = None, _token: str | None = None
    ) -> Any:
        """(Async) 通过 URI 调用资源 (增强版)"""
        _log.info(f"[URIRouter] call() invoked for: {uri}")
        global _slo_recorder
        if _slo_recorder is None:
            _slo_recorder = _get_slo_recorder()
        _slo_start = _time.monotonic()

        trace_integrator = _get_trace_integrator()
        _trace = None
        if trace_integrator is not None:
            try:
                _trace = trace_integrator.on_request_start(str(uuid.uuid4()), uri)
            except (AttributeError, RuntimeError):
                pass
        _error: str | None = None

        try:
            if _token:
                if params is None:
                    params = {}
                params["_auth_soul"] = "verified"

            # 特殊处理核心域
            if (
                uri.startswith("bos://execution/")
                or uri.startswith("bos://agent/")
                or uri.startswith("bos://tool/")
            ):
                try:
                    if uri.startswith("bos://execution/"):
                        handler = await self.resolve("bos://execution/coordinator")
                        return await handler(uri, params)
                    coordinator_module = importlib.import_module(
                        "organs.D_Execution.organs.execution_coordinator"
                    )
                    Coordinator = coordinator_module.Coordinator
                    return await Coordinator.call(uri, params)
                except (ImportError, KeyError):
                    pass

            # 否则解析并调用
            _log.info(f"[URIRouter] Resolving {uri}...")
            try:
                handler = await self.resolve(uri)
                _log.info(f"[URIRouter] Resolved handler for {uri}: {handler}")

                if handler is None:
                    _error = f"Resource not found for URI: {uri}"
                    parsed = BOSUri.parse(uri)
                    return _unresolved_route_error(
                        uri=uri,
                        message=_error,
                        domain=str(parsed.domain),
                        resource=str(parsed.resource),
                        action=str(getattr(parsed, "action", "") or ""),
                    )

                # [PB-5] Robust execution
                _log.info(f"[URIRouter] Executing handler for {uri}...")
                try:
                    # Detect if handler expects (uri, params) or just (params)
                    sig = inspect.signature(handler)
                    if len(sig.parameters) == 1:
                        res = handler(params)
                    elif len(sig.parameters) == 2:
                        res = handler(uri, params)
                    else:
                        # Fallback for bound methods or complex sigs
                        if params is not None:
                            res = handler(uri, params)
                        else:
                            res = handler(uri)

                    _log.info(f"[URIRouter] Handler returned type: {type(res)}")
                    if inspect.isawaitable(res):
                        _log.info(f"[URIRouter] Awaiting result for {uri}")
                        return await res
                    return res
                except Exception as exc:
                    _log.error(
                        f"[URIRouter] Error executing handler for {uri}: {exc}", exc_info=True
                    )
                    raise exc

            except (ImportError, KeyError) as e:
                _error = str(e)
                parsed = BOSUri.parse(uri)
                return _unresolved_route_error(
                    uri=uri,
                    message=f"Failed to resolve URI: {str(e)}",
                    domain=str(parsed.domain),
                    resource=str(parsed.resource),
                    action=str(getattr(parsed, "action", "") or ""),
                )
            except Exception as e:  # noqa: BLE001
                _error = str(e)
                return {"status": "error", "message": f"Handler raised exception: {str(e)}"}

        finally:
            if _slo_recorder is not None:
                try:
                    _elapsed_ms = (_time.monotonic() - _slo_start) * 1000
                    _slo_recorder.record(uri, _elapsed_ms, _error is None)
                except (AttributeError, RuntimeError, TypeError, ValueError):
                    pass
            if trace_integrator is not None and _trace is not None:
                try:
                    trace_integrator.on_request_end(_trace, _error is None, _error)
                except (AttributeError, RuntimeError):
                    pass

    def get_metrics(self) -> dict[str, Any]:
        """获取路由性能指标"""
        cache_stats = self._route_cache.get_stats()
        return {
            "uri_router": {
                "resolve_total": self._resolve_total.get(),
                "resolve_success": self._resolve_success.get(),
                "resolve_error": self._resolve_error.get(),
                "register_total": self._register_total.get(),
                "unregister_total": self._unregister_total.get(),
                "active_routes": self._active_routes.get(),
                "cache": {
                    "hits": self._cache_hits.get(),
                    "misses": self._cache_misses.get(),
                    "hit_rate": cache_stats["hit_rate"],
                },
            }
        }

    def get_route_cache_stats(self) -> dict[str, Any]:
        """获取路由缓存统计信息"""
        return self._route_cache.get_stats()


_router_singleton: URIRouter | None = None


def get_router() -> URIRouter:
    """Return the shared router instance, creating it only on first use."""
    global _router_singleton
    if _router_singleton is None:
        instance = URIRouter()
        _router_singleton = instance
        # Now that singleton is set, we can safely perform domain registrations
        # which might call get_router() recursively.
        instance._register_domain_routes()
    return _router_singleton


class _LazyRouterProxy:
    """Compatibility proxy that preserves the historic `Router` export."""

    def __getattr__(self, name: str) -> Any:
        return getattr(get_router(), name)

    def __repr__(self) -> str:
        return repr(get_router())


# 全局兼容导出：保留 Router 名称，但延后真实实例化
Router = _LazyRouterProxy()
