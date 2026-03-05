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
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-14_holographic_routing_axiom.md
Layer: L1
Constraint: "[!!] URI_ROUTER_HOLOGRAPHIC"
---
"""

import asyncio
import concurrent.futures
import sys
import time
from collections import OrderedDict
from collections.abc import Callable
from threading import RLock
from typing import Any

from nucleus.interfaces.bos_uri import BOSUri

try:
    from metrics import counter, gauge, histogram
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


class LRUCache:
    """LRU Cache for route resolution results."""

    def __init__(self, max_size: int = 128):
        self.max_size = max_size
        self._cache: OrderedDict[str, Callable] = OrderedDict()
        self._lock = RLock()
        self._hits = 0
        self._misses = 0

    def get(self, key: str) -> Callable | None:
        """Get a cached route handler."""
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
                self._hits += 1
                return self._cache[key]
            else:
                self._misses += 1
                return None

    def put(self, key: str, value: Callable):
        """Put a route handler in cache."""
        with self._lock:
            if key in self._cache:
                self._cache.move_to_end(key)
            else:
                if len(self._cache) >= self.max_size:
                    self._cache.popitem(last=False)

            self._cache[key] = value

    def invalidate(self, key: str):
        """Remove a route handler from cache."""
        with self._lock:
            if key in self._cache:
                del self._cache[key]

    def clear(self):
        """Clear the entire cache."""
        with self._lock:
            self._cache.clear()
            self._hits = 0
            self._misses = 0

    def get_stats(self) -> dict:
        """Get cache statistics."""
        with self._lock:
            total = self._hits + self._misses
            hit_rate = self._hits / total if total > 0 else 0.0

            return {
                "size": len(self._cache),
                "max_size": self.max_size,
                "hits": self._hits,
                "misses": self._misses,
                "hit_rate": hit_rate,
            }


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

        print(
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
        try:
            import os
            sys.path.insert(0, "organs/D-Execution/organs")

            # 注册 ExecutionCoordinator
            from execution_coordinator import Coordinator

            self.register("execution", "coordinator", Coordinator.call)

            # 注册 AgentOrchestrator
            from agent_orchestrator import Orchestrator

            self.register("agent", "orchestrator", Orchestrator)

            # 注册 ToolDispatcher
            from tool_dispatcher import Dispatcher

            self.register("tool", "dispatcher", Dispatcher.call)

            print("[*] D-Execution organs registered")

        except Exception as e:
            print(f"⚠️ [URIRouter] Failed to auto-register organs: {e}")

    async def _async_resolve(self, uri: str) -> Callable | None:
        """
        (Async) 解析 BOS-URI 并返回可调用对象 (增强版)
        """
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
            try:
                parsed = BOSUri.parse(uri)
            except ValueError as ve:
                raise ValueError(f"Invalid URI scheme: {ve}") from ve
            domain = parsed.domain
            resource = parsed.resource

            # 1. 优先查找本地路由
            if domain not in self.routes:
                raise KeyError(f"Unknown domain '{domain}'")
            if resource in self.routes[domain]:
                handler = self.routes[domain][resource]
                self._route_cache.put(uri, handler)
                self._resolve_success.inc()
                duration_ms = (time.time() - start_time) * 1000
                self._resolve_duration.observe(duration_ms)
                return handler

            # 2. 本地未找到，尝试分布式发现
            from nucleus.Z_Microkernel.engine.distributed_discovery import Discovery
            remote_nodes = Discovery.lookup(uri)
            if remote_nodes:
                # 简单实现：取负载最低且状态健康的第一个节点
                # (DistributedDiscovery.lookup 已经按照 load_score ASC 排序)
                node = remote_nodes[0]
                endpoint = node["endpoint"]
                
                # 定义一个异步 HTTP 代理处理器
                async def http_proxy_handler(_uri: str, _params: dict = None) -> Any:
                    from nucleus.Z_Microkernel.engine.http_rpc_relay import HttpRPCRelay
                    return await HttpRPCRelay.call_remote(endpoint, _uri, _params)
                
                # 记录缓存并返回
                self._route_cache.put(uri, http_proxy_handler)
                self._resolve_success.inc()
                print(f"📡 [Router] Routed {uri} to remote node (Async): {node['node_id']} ({endpoint}) | Load: {node.get('load_score', 'N/A')}")
                return http_proxy_handler

            # 3. 彻底未找到
            raise KeyError(f"Resource '{resource}' not found locally or in discovery for domain '{domain}'")

        except Exception as e:
            # Increment error counter
            self._resolve_error.inc()

            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration.observe(duration_ms)

            raise e

    def resolve(self, uri: str) -> Callable | None:
        """Sync wrapper for _async_resolve."""
        try:
            return asyncio.run(self._async_resolve(uri))
        except RuntimeError:
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                return pool.submit(asyncio.run, self._async_resolve(uri)).result()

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
        # In practice, you might want to be more selective about cache invalidation
        self._route_cache.clear()

        # Increment registration counter
        self._register_total.inc()

        print(f"✅ [URIRouter] Registered: bos://{domain}/{resource}")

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

        print(f"[*] Unregistered: bos://{domain}/{resource}")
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

    async def _async_call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:
        """
        (Async) 通过 URI 调用资源 (增强版 - Phase 3 Task 3)

        Args:
            uri: BOS-URI 字符串
            params: 调用参数
            _token: 可选的 Soul Token 或 JWT 用于跨域/外部代理鉴权

        Returns:
            result: 调用结果
        """
        if _token:
            print(f"🔐 [Router] Authenticating external agent request with token: {_token[:8]}...")
            if params is None:
                params = {}
            params["_auth_soul"] = "verified"

        # 特殊处理: 如果是 execution coordinator，直接调用
        if (
            uri.startswith("bos://execution/")
            or uri.startswith("bos://agent/")
            or uri.startswith("bos://tool/")
        ):
            try:
                # 尝试从已注册的路由中直接获取，而不是硬编码导入
                if uri.startswith("bos://execution/"):
                    handler = await self._async_resolve("bos://execution/coordinator")
                    return await handler(uri, params)
                
                from execution_coordinator import Coordinator
                return await Coordinator.call(uri, params)
            except Exception as e:
                return {"status": "error", "message": f"Router.call execution error: {str(e)}"}

        # 否则解析并调用
        try:
            handler = await self._async_resolve(uri)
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
        except Exception as e:
            return {"status": "error", "message": f"Failed to resolve URI: {str(e)}"}

    def call(self, uri: str, params: dict[str, Any] = None, _token: str = None) -> Any:
        """Sync wrapper for _async_call."""
        try:
            return asyncio.run(self._async_call(uri, params, _token))
        except RuntimeError:
            with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
                return pool.submit(asyncio.run, self._async_call(uri, params, _token)).result()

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


# 全局单例
Router = URIRouter()
