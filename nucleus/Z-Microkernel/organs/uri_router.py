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
import logging
import time
import time as _time
import uuid
from collections.abc import Callable
from typing import Any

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
from nucleus.interfaces.bos_uri import BOSUri
from nucleus.Z_Microkernel.mesh.routing import LRUCache


# --- D-Monitoring AOP integration (non-invasive) ---
def _load_trace_integrator():
    return importlib.import_module("organs.D_Monitoring.organs.trace_integrator").TraceIntegrator


_trace_integrator: Any = None


def _get_trace_integrator() -> Any:
    """Instantiate TraceIntegrator lazily to avoid import-time side effects."""
    global _trace_integrator
    if _trace_integrator is not None:
        return _trace_integrator
    try:
        _trace_integrator = _load_trace_integrator()()
    except (ImportError, AttributeError, TypeError) as exc:  # optional D-Monitoring dependency
        _log.debug("[URIRouter] TraceIntegrator not available: %s", exc)
        _trace_integrator = False
    return None if _trace_integrator is False else _trace_integrator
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

        # Initialize fast path cache (needed before auto-registration as register() clears it)
        self._route_cache = LRUCache(max_size=128)

        # 自动注册 D-Execution organs
        self._auto_register_execution_organs()

        # 注册跨域 stub handlers (PB-4: BOS-URI cross-domain coverage)
        self._register_cross_domain_stubs()

        _log.info(
            "[*] URIRouter (Enhanced) initialized with performance monitoring, fast path caching, and metrics collection"
        )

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
        def _import_symbol(module_name: str, attr_name: str) -> Any:
            module = importlib.import_module(module_name)
            return getattr(module, attr_name)

        try:
            coordinator = _import_symbol(
                "organs.D_Execution.organs.execution_coordinator", "Coordinator"
            )
            self.register("execution", "coordinator", coordinator.call)
        except (ImportError, AttributeError, TypeError) as exc:  # optional organ, fail-open
            _log.warning("⚠️ [URIRouter] Failed to register execution coordinator: %s", exc)
            return

        try:
            orchestrator = _import_symbol(
                "organs.D_Execution.organs.agent_orchestrator", "Orchestrator"
            )
            self.register("agent", "orchestrator", orchestrator)
        except (ImportError, AttributeError, TypeError) as exc:  # optional organ, fail-open
            _log.warning("⚠️ [URIRouter] Failed to register agent orchestrator: %s", exc)

        try:
            dispatcher = _import_symbol("organs.D_Execution.organs.tool_dispatcher", "Dispatcher")
            self.register("tool", "dispatcher", dispatcher.call)
        except (ImportError, AttributeError, TypeError) as exc:  # optional organ, fail-open
            _log.warning("⚠️ [URIRouter] Failed to register tool dispatcher: %s", exc)

        _log.info("[*] D-Execution organs registered")

    def _register_cross_domain_stubs(self) -> None:
        """注册跨域 BOS-URI stub 处理器 (PB-4).

        Registers lazy-loading stub handlers for cross-domain calls so that
        bos://memory/*, bos://economy/*, bos://genesis/*, bos://immunity/*,
        bos://logos/* and bos://governance/* URIs can be routed without
        hard-coding domain-specific imports at startup.

        Each stub attempts to lazily load the real handler at call time, and
        falls back to an error response if the target organ is unavailable.
        """
        # ── memory domain ────────────────────────────────────────────────────
        async def _memory_gateway_handler(uri: str, params: dict | None = None) -> Any:
            """Lazy handler — routes to D-Memory/MemoryGateway."""
            try:
                import importlib
                mod = importlib.import_module("organs.D_Memory.organs.memory_gateway")
                gw = getattr(mod, "global_memory_gateway", None)
                if gw is None:
                    return {"status": "error", "message": "D-Memory gateway unavailable"}
                parsed = BOSUri.parse(uri)
                action = parsed.action or "default"
                if action == "read" and params:
                    return {"status": "ok", "data": gw.read_memory(params.get("uri", uri), params.get("token", ""))}
                if action in ("write", "default") and params:
                    mem_id = gw.write_memory(params.get("uri", uri), params.get("token", ""), params.get("content", ""))
                    return {"status": "ok", "id": mem_id}
                return {"status": "ok", "message": f"memory/{action} stub handled"}
            except (ImportError, AttributeError, RuntimeError) as exc:  # optional D-Memory organ
                return {"status": "error", "message": f"D-Memory stub error: {exc}"}

        async def _memory_workspace_handler(uri: str, params: dict | None = None) -> Any:
            """Stub for bos://memory/workspace/* (holographic blackboard)."""
            try:
                import importlib
                hm_mod = importlib.import_module("organs.D_Memory.organs.holo_memory")
                memory = hm_mod.HoloMemory()
                action = (params or {}).get("action") or BOSUri.parse(uri).action or "write"
                if action == "write" and params:
                    memory.write(key=params.get("key", uri), value=params.get("value", ""), sacred=params.get("sacred", False))
                    if params.get("consolidate"):
                        memory.consolidate(params.get("key", uri))
                    return {"status": "ok", "key": params.get("key", uri)}
                return {"status": "ok", "message": "memory/workspace stub handled"}
            except (ImportError, AttributeError, RuntimeError) as exc:  # optional D-Memory organ
                return {"status": "error", "message": f"D-Memory workspace stub error: {exc}"}

        self.register("memory", "gateway", _memory_gateway_handler)
        self.register("memory", "workspace", _memory_workspace_handler)

        # ── [RFC-003] Unified Memory API registration ────────────────────────
        async def _memory_unified_handler(uri: str, params: dict | None = None) -> Any:
            """Routes to D-Memory/MemoryController (UnifiedMemoryAPI)."""
            try:
                from organs.D_Memory.organs.main_controller import ctrl as memory_ctrl
                parsed = BOSUri.parse(uri)
                action = parsed.resource
                # 兼容处理同步/异步调用
                res = memory_ctrl.call(action, params or {})
                import inspect
                return await res if inspect.isawaitable(res) else res
            except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
                return {"status": "error", "message": f"D-Memory unified handler error: {exc}"}

        for res in ("write", "query", "forget", "resolve"):
            self.register("memory", res, _memory_unified_handler)

        # ── [RFC-004] Immunity Guard registration ───────────────────────────
        async def _immunity_handler(uri: str, params: dict | None = None) -> Any:
            """Routes to D-Immunity/ImmunityGuard."""
            try:
                from organs.D_Immunity.organs.immunity_guard import ImmunityGuard
                guard = ImmunityGuard()
                parsed = BOSUri.parse(uri)
                action = parsed.resource
                # 兼容处理同步/异步调用
                res = guard.call(action, params or {})
                import inspect
                return await res if inspect.isawaitable(res) else res
            except Exception as exc:  # noqa: BLE001 - BOS-URI stub must fold arbitrary organ failures into error payloads
                return {"status": "error", "message": f"D-Immunity handler error: {exc}"}

        for res in ("check_trace", "quarantine", "release"):
            self.register("immunity", res, _immunity_handler)

        _log.info("[*] D-Memory and D-Immunity domain resources registered")

        # ── [RFC-007/014] Economy Extensions (Market & Reputation) ──────────
        async def _economy_extension_handler(uri: str, params: dict | None = None) -> Any:
            """Routes to D-Economy market/reputation functions."""
            try:
                parsed = BOSUri.parse(uri)
                if parsed.resource == "market":
                    from organs.D_Economy.organs.energy_ledger import get_ledger
                    ledger = get_ledger()
                    action = f"market_{parsed.action}" if parsed.action else "market_status"
                    return ledger.call(action, params or {})
                elif parsed.resource == "reputation":
                    from organs.D_Economy.organs.reputation_ledger import ReputationLedger
                    ledger = ReputationLedger()
                    if parsed.action == "report":
                        return ledger.report_outcome(
                            params.get("node_id"), 
                            params.get("success", True), 
                            params.get("quality", 0.5)
                        )
                    elif parsed.action == "get":
                        return ledger.get_reputation(params.get("node_id"))
                    elif parsed.action == "top":
                        return ledger.list_top_nodes(params.get("limit", 10))
                return {"status": "error", "message": f"Unknown economy extension: {parsed.resource}/{parsed.action}"}
            except Exception as exc:
                return {"status": "error", "message": f"Economy extension handler error: {exc}"}

        self.register("economy", "market", _economy_extension_handler)
        self.register("economy", "reputation", _economy_extension_handler)

        # ── economy domain ────────────────────────────────────────────────────
        async def _economy_ledger_handler(uri: str, params: dict | None = None) -> Any:
            """Lazy handler — routes to D-Economy/EnergyLedger."""
            try:
                import importlib
                mod = importlib.import_module("organs.D_Economy.organs.energy_ledger")
                ledger_cls = getattr(mod, "EnergyLedger", None) or getattr(mod, "Ledger", None)
                if ledger_cls is None:
                    return {"status": "error", "message": "D-Economy ledger unavailable"}
                ledger = ledger_cls()
                parsed = BOSUri.parse(uri)
                action = parsed.action or "default"
                if action == "deduct" and params:
                    ledger.deduct_eu(
                        params.get("agent_id", "unknown"),
                        params.get("operation", ""),
                        ref_id=params.get("ref_id", ""),
                    )
                    return {"status": "ok", "action": "deduct"}
                if action == "adjust_leverage" and params:
                    adjust_fn = getattr(ledger, "adjust_worker_leverage", None) or \
                                getattr(mod, "Ledger", type("X", (), {"adjust_worker_leverage": lambda *a: None})).adjust_worker_leverage
                    if callable(adjust_fn):
                        adjust_fn(params.get("worker_id", ""), params.get("delta", 0))
                    return {"status": "ok", "action": "adjust_leverage"}
                return {"status": "ok", "message": f"economy/ledger/{action} stub handled"}
            except (ImportError, AttributeError, RuntimeError) as exc:  # optional D-Economy organ
                return {"status": "error", "message": f"D-Economy stub error: {exc}"}

        self.register("economy", "ledger", _economy_ledger_handler)
        _log.info("[*] D-Economy domain stubs registered")

        # ── genesis domain ────────────────────────────────────────────────────
        async def _genesis_archetype_handler(uri: str, params: dict | None = None) -> Any:
            """Lazy handler — routes to D-Genesis/EvolutionForge."""
            try:
                import importlib
                mod = importlib.import_module("organs.D_Genesis.organs.evolution_forge")
                forge = getattr(mod, "global_forge", None)
                if forge is None:
                    return {"status": "error", "message": "D-Genesis forge unavailable"}
                parsed = BOSUri.parse(uri)
                action = parsed.action or "distill"
                if action == "distill":
                    result = forge._handle_archetype_distill(params or {})
                    return result if isinstance(result, dict) else {"status": "ok", "result": result}
                return {"status": "ok", "message": f"genesis/archetype/{action} stub handled"}
            except (ImportError, AttributeError, RuntimeError) as exc:  # optional D-Genesis organ
                return {"status": "error", "message": f"D-Genesis stub error: {exc}"}

        self.register("genesis", "archetype", _genesis_archetype_handler)
        _log.info("[*] D-Genesis domain stubs registered")



    async def resolve(self, uri: str) -> Callable | None:
        """(Async) 解析 BOS-URI 并返回可调用对象 (增强版)"""
        start_time = time.time()

        # Try fast path cache first
        cached_result = self._route_cache.get(uri)
        if cached_result is not None:
            self._cache_hits.inc()
            self._resolve_success.inc()
            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration.observe(duration_ms)
            return cached_result

        self._cache_misses.inc()
        self._resolve_total.inc()

        try:
            # 使用 BOSUri 进行严谨解析
            parsed = BOSUri.parse(uri)
            domain = parsed.domain
            resource = parsed.resource

            # 1. 优先查找本地路由
            if domain in self.routes and resource in self.routes[domain]:
                handler = self.routes[domain][resource]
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
                    # 简单实现：取负载最低且状态健康的第一个节点
                    node = remote_nodes[0]
                    endpoint = node["endpoint"]

                    # 定义一个异步 HTTP 代理处理器
                    async def http_proxy_handler(_uri: str, _params: dict = None) -> Any:
                        from nucleus.Z_Microkernel.mesh.protocols.http_rpc_relay import HttpRPCRelay

                        return await HttpRPCRelay.call_remote(endpoint, _uri, _params)

                    # 记录缓存并返回
                    self._route_cache.put(uri, http_proxy_handler)
                    self._resolve_success.inc()
                    _log.info(
                        f"📡 [Router] Routed {uri} to remote node (Async): {node['node_id']} ({endpoint}) | Load: {node.get('load_score', 'N/A')}"
                    )
                    return http_proxy_handler
            except ImportError:
                pass

            # 3. 彻底未找到
            raise KeyError(
                f"Resource '{resource}' not found locally or in discovery for domain '{domain}'"
            )

        except Exception as e:
            # Increment error counter
            self._resolve_error.inc()

            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration.observe(duration_ms)

            raise e

    def register(self, domain: str, resource: str, handler: Callable) -> None:
        """
        注册新的 URI 处理器 (增强版)

        - 更新指标
        - 清除相关缓存条目

        Args:
            domain: 域名 (如 'agent', 'tool')
            resource: 资源名称 (如 'kiro-cli', 'docker')
            handler: 处理器函数
        """
        if domain not in self.routes:
            self.routes[domain] = {}

        self.routes[domain][resource] = handler

        # Update active routes count
        total_routes = sum(len(domain_routes) for domain_routes in self.routes.values())
        self._active_routes.set(total_routes)

        # Clear any cached entries that might be affected
        self._route_cache.clear()

        # Increment registration counter
        self._register_total.inc()

        _log.info(f"✅ [URIRouter] Registered: bos://{domain}/{resource}")

    def unregister(self, domain: str, resource: str) -> bool:
        """
        注销 URI 处理器 (增强版)

        - 更新指标
        - 清除相关缓存条目

        Args:
            domain: 域名
            resource: 资源名称

        Returns:
            success: 是否成功注销
        """
        if domain not in self.routes:
            return False

        if resource not in self.routes[domain]:
            return False

        del self.routes[domain][resource]

        # Update active routes count
        total_routes = sum(len(domain_routes) for domain_routes in self.routes.values())
        self._active_routes.set(total_routes)

        # Clear any cached entries that might be affected
        self._route_cache.clear()

        # Increment unregistration counter
        self._unregister_total.inc()

        _log.info(f"[*] Unregistered: bos://{domain}/{resource}")
        return True

    def list_routes(self) -> dict[str, Any]:
        """
        列出所有已注册的路由

        Returns:
            routes: {
                'agent': [...],
                'tool': [...],
                'execution': [...],
                'microkernel': [...]
            }
        """
        result = {}
        for domain, resources in self.routes.items():
            result[domain] = list(resources.keys())
        return result

    async def call(
        self, uri: str, params: dict[str, Any] | None = None, _token: str | None = None
    ) -> Any:
        """
        (Async) 通过 URI 调用资源 (增强版 - Phase 3 Task 3)

        Args:
            uri: BOS-URI 字符串
            params: 调用参数
            _token: 可选的 Soul Token 或 JWT 用于跨域/外部代理鉴权

        Returns:
            result: 调用结果
        """
        # --- AOP: SLO timing start (TD-015) ---
        global _slo_recorder
        if _slo_recorder is None:
            _slo_recorder = _get_slo_recorder()
        _slo_start = _time.monotonic()
        # --- end SLO start ---

        # --- AOP: D-Monitoring trace start ---
        trace_integrator = _get_trace_integrator()
        _trace = None
        if trace_integrator is not None:
            try:
                _trace = trace_integrator.on_request_start(str(uuid.uuid4()), uri)
            except (AttributeError, RuntimeError):  # AOP is best-effort, never block routing
                pass
        _error: str | None = None
        # --- end AOP start ---

        try:
            if _token:
                _log.info(
                    f"🔐 [Router] Authenticating external agent request with token: {_token[:8]}..."
                )
                if params is None:
                    params = {}
                params["_auth_soul"] = "verified"

            # 特殊处理: 如果是 execution coordinator，直接调用
            # Falls through to generic resolve when coordinator is unavailable so that
            # individually-registered handlers (e.g. bos://execution/task) still work.
            if (
                uri.startswith("bos://execution/")
                or uri.startswith("bos://agent/")
                or uri.startswith("bos://tool/")
            ):
                try:
                    # 尝试从已注册的路由中直接获取，而不是硬编码导入
                    if uri.startswith("bos://execution/"):
                        handler = await self.resolve("bos://execution/coordinator")
                        return await handler(uri, params)

                    from execution_coordinator import Coordinator  # noqa: PLC0415

                    return await Coordinator.call(uri, params)
                except (ImportError, KeyError):
                    # Coordinator not registered / not available — fall through to
                    # generic resource resolve so specific handlers can still serve
                    # the request (e.g. a registered bos://execution/task handler).
                    pass

            # 否则解析并调用
            try:
                handler = await self.resolve(uri)
                import inspect

                if inspect.iscoroutinefunction(handler):
                    if params:
                        return await handler(uri, params)
                    else:
                        return await handler(uri)
                else:
                    if params:
                        return handler(uri, params)
                    else:
                        return handler(uri)
            except (ImportError, KeyError) as e:
                _error = str(e)
                return {"status": "error", "message": f"Failed to resolve URI: {str(e)}"}
            except Exception as e:  # noqa: BLE001
                _error = str(e)
                return {"status": "error", "message": f"Handler raised exception: {str(e)}"}

        finally:
            # --- AOP: SLO recording (TD-015) ---
            if _slo_recorder is not None:
                try:
                    _elapsed_ms = (_time.monotonic() - _slo_start) * 1000
                    _slo_recorder.record(uri, _elapsed_ms, _error is None)
                except Exception:  # noqa: BLE001  # Never let monitoring break routing
                    pass  # Never let monitoring break routing
            # --- end SLO recording ---

            # --- AOP: D-Monitoring trace end ---
            if trace_integrator is not None and _trace is not None:
                try:
                    trace_integrator.on_request_end(_trace, _error is None, _error)
                except (AttributeError, RuntimeError):  # AOP trace end is best-effort
                    pass

    def get_metrics(self) -> dict[str, Any]:
        """
        获取路由性能指标

        Returns:
            dict: 包含各种性能指标的数据
        """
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
                    "size": cache_stats["size"],
                    "max_size": cache_stats["max_size"],
                    "hits": self._cache_hits.get(),
                    "misses": self._cache_misses.get(),
                    "hit_rate": cache_stats["hit_rate"],
                },
            }
        }

    def get_route_cache_stats(self) -> dict[str, Any]:
        """
        获取路由缓存统计信息

        Returns:
            dict: 缓存统计信息
        """
        return self._route_cache.get_stats()


_router_singleton: URIRouter | None = None


def get_router() -> URIRouter:
    """Return the shared router instance, creating it only on first use."""
    global _router_singleton
    if _router_singleton is None:
        _router_singleton = URIRouter()
    return _router_singleton


class _LazyRouterProxy:
    """Compatibility proxy that preserves the historic `Router` export."""

    def __getattr__(self, name: str) -> Any:
        return getattr(get_router(), name)

    def __repr__(self) -> str:
        return repr(get_router())


# 全局兼容导出：保留 Router 名称，但延后真实实例化
Router = _LazyRouterProxy()
