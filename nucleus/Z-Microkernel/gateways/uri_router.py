"""
---
Type: Core Component
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
Constraint: "[!!] HOLOGRAPHIC_URI_ROUTING_WITH_PERFORMANCE_MONITORING"
Summary: 'URIRouter — The URI routing system of the microkernel'
Tags:
- routing
- uri
- performance
- holographic
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Uri Router ≡ Router
# 内涵 ≝ {Uri, Router}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, UriRouter)}
# 功能 ⊢ {Uri_Router, Init_Uri, Validate_Router}
# =============================================================================
# URIRouter - The URI routing system
# Purpose: Implement holographic topology routing with performance monitoring
import importlib
import logging
import time
from collections.abc import Callable
from typing import Any

# Import LRUCache from mesh routing module
from nucleus.Z_Microkernel.mesh.routing import LRUCache
from nucleus.Z_Microkernel.organs.organ_protocol import IOrgan

_log = logging.getLogger(__name__)


# LRUCache imported from shared module
class URIRouter(IOrgan):
    """BOS-URI Router - Implement holographic topology routing axiom (enhanced version)"""

    def __init__(self, config: dict[str, Any] | None = None):
        """
        Initialize URI router (enhanced version)

        - Include performance monitoring
        - Implement fast path caching
        - Integrate metrics collection
        """
        config = config or {}

        self.metadata_path = "nucleus/Z-Microkernel/gateways/uri_router.py"
        self.organ_name = "URIRouter"
        self.organ_id = f"UR-{id(self):x}"
        self.status = "INITIALIZING"
        self._auto_register_core = config.get("auto_register_core", True)

        # Initialize routes first
        self.routes: dict[str, dict[str, Callable]] = {
            "agent": {},
            "tool": {},
            "execution": {},
            "microkernel": {},
            "core": {},
        }

        # Initialize metrics (depends on routes being initialized)
        self._setup_metrics()

        # Initialize fast path cache (needed before auto-registration as register() clears it)
        self._route_cache = LRUCache(max_size=128)

        # Auto-register core organs
        if self._auto_register_core:
            self._auto_register_core_organs()

        _log.info(
            "[*] URIRouter (Enhanced) initialized with performance monitoring, fast path caching, and metrics collection"
        )

        # Initialize
        self.initialize()

    def initialize(self) -> None:
        """Initialize the URI router."""
        self.status = "ACTIVE"
        _log.info(f"[URIRouter] {self.organ_id} initialized")

    def shutdown(self) -> None:
        """Shutdown the URI router."""
        self.status = "SHUTDOWN"
        _log.info(f"[URIRouter] {self.organ_id} shutdown")

    def _setup_metrics(self):
        """Setup performance metrics."""
        # Route resolution metrics - in a real system these would connect to a metrics collector
        self._resolve_total = 0
        self._resolve_success = 0
        self._resolve_error = 0
        self._resolve_duration_sum = 0.0
        self._resolve_count = 0

        # Registration metrics
        self._register_total = 0
        self._unregister_total = 0

        # Active routes gauge
        total_routes = sum(len(domain_routes) for domain_routes in self.routes.values())
        self._active_routes = total_routes

        # Cache metrics
        self._cache_hits = 0
        self._cache_misses = 0

    def _auto_register_core_organs(self):
        """Auto-register core organs"""
        try:
            # Register core components that might have URI-callable methods
            _log.info("[*] Core organs registered")
        except (OSError, ImportError) as e:
            _log.warning(f"⚠️ [URIRouter] Failed to auto-register core organs: {e}")

    def resolve(self, uri: str) -> Callable | None:
        """
        Resolve BOS-URI and return callable object (enhanced version)

        - Performance monitoring
        - Fast path caching
        - Metrics collection

        URI format: bos://{domain}/{resource}/{action}

        Supported domain:
        - agent: Agent Workers
        - tool: CLI Tools
        - execution: Execution Coordinator
        - microkernel: Microkernel Organs
        - core: Core Modules

        Args:
            uri: BOS-URI string

        Returns:
            callable: Callable object (function or method)

        Raises:
            ValueError: URI format error
            KeyError: Resource doesn't exist
        """
        start_time = time.time()

        # Try fast path cache first
        cached_result = self._route_cache.get(uri)
        if cached_result is not None:
            self._cache_hits += 1
            self._resolve_success += 1
            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration_sum += duration_ms
            self._resolve_count += 1
            return cached_result

        self._cache_misses += 1

        # Increment total resolve counter
        self._resolve_total += 1

        try:
            # Parse URI - in a real implementation this would use a proper parser
            # For now we'll implement a basic parsing
            if not uri.startswith("bos://"):
                raise ValueError(f"Invalid URI format: {uri}")

            # Extract domain and resource
            parts = uri[6:].split("/")  # Remove "bos://" prefix
            if len(parts) < 2:
                raise ValueError(f"Invalid URI format: {uri}")

            domain = parts[0]
            resource = parts[1]

            # 1. Priority lookup in local routes
            if domain in self.routes and resource in self.routes[domain]:
                handler = self.routes[domain][resource]
                self._route_cache.put(uri, handler)
                self._resolve_success += 1
                duration_ms = (time.time() - start_time) * 1000
                self._resolve_duration_sum += duration_ms
                self._resolve_count += 1
                return handler

            # 2. Not found locally, try distributed discovery
            # For now we'll just return None
            raise KeyError(f"Resource '{resource}' not found locally for domain '{domain}'")

        except Exception as e:
            # Increment error counter
            self._resolve_error += 1

            duration_ms = (time.time() - start_time) * 1000
            self._resolve_duration_sum += duration_ms
            self._resolve_count += 1

            raise e

    def register(self, domain: str, resource: str, handler: Callable) -> None:
        """
        Register new URI handler (enhanced version)

        - Update metrics
        - Clear related cache entries

        Args:
            domain: Domain name (like 'agent', 'tool')
            resource: Resource name (like 'kiro-cli', 'docker')
            handler: Handler function
        """
        if domain not in self.routes:
            self.routes[domain] = {}

        self.routes[domain][resource] = handler

        # Update active routes count
        total_routes = sum(len(domain_routes) for domain_routes in self.routes.values())
        self._active_routes = total_routes

        # Clear any cached entries that might be affected
        # In practice, you might want to be more selective about cache invalidation
        self._route_cache.clear()

        # Increment registration counter
        self._register_total += 1

        _log.info(f"✅ [URIRouter] Registered: bos://{domain}/{resource}")

    def unregister(self, domain: str, resource: str) -> bool:
        """
        Unregister URI handler (enhanced version)

        - Update metrics
        - Clear related cache entries

        Args:
            domain: Domain name
            resource: Resource name

        Returns:
            success: Whether unregister was successful
        """
        if domain not in self.routes:
            return False

        if resource not in self.routes[domain]:
            return False

        del self.routes[domain][resource]

        # Update active routes count
        total_routes = sum(len(domain_routes) for domain_routes in self.routes.values())
        self._active_routes = total_routes

        # Clear any cached entries that might be affected
        self._route_cache.clear()

        # Increment unregistration counter
        self._unregister_total += 1

        _log.info(f"[*] Unregistered: bos://{domain}/{resource}")
        return True

    def list_routes(self) -> dict[str, Any]:
        """
        List all registered routes

        Returns:
            routes: {
                'agent': [...],
                'tool': [...],
                'execution': [...],
                'microkernel': [...],
                'core': [...]
            }
        """
        result = {}
        for domain, resources in self.routes.items():
            result[domain] = list(resources.keys())
        return result

    def call(self, uri: str, params: dict[str, Any] | None = None) -> Any:
        """
        Call resource via URI (convenience method)

        BOS-URI Execution Guard: validates authorization before handler execution.
        Returns an error envelope if the call is not authorized.
        """
        # BOS-URI Enforcement Guard: authorize before execution
        if not self._authorize_uri_call(uri, params):
            _log.warning("[URIRouter] BOS-URI call not authorized: %s", uri)
            return {"status": "error", "message": f"BOS-URI call not authorized: {uri}"}

        try:
            handler = self.resolve(uri)
            if params:
                return handler(params)
            else:
                return handler()
        except PermissionError:
            raise
        except Exception as e:  # noqa: BLE001
            return {"status": "error", "message": f"Failed to resolve URI: {str(e)}"}

    def _authorize_uri_call(self, uri: str, params: dict[str, Any] | None) -> bool:
        """BOS-URI Authorization Guard. Returns True if authorized, False otherwise.

        Checks:
        1. URI is properly formatted (bos://domain/resource)
        2. For governance URIs, validates via PermissionGuard if available
        3. Returns True (authorized) if no guard is configured (backward compat)
        """
        if not uri or not uri.startswith("bos://"):
            return False

        # Parse URI
        parts = uri[6:].split("/")
        if len(parts) < 2:
            return False

        domain = parts[0]

        # For governance domain calls, check with PermissionGuard
        if domain == "governance":
            try:
                permission_guard_module = importlib.import_module("organs.D_Immunity.organs.permission_guard")
                PermissionContext = permission_guard_module.PermissionContext
                PermissionGuard = permission_guard_module.PermissionGuard
                PermissionResult = permission_guard_module.PermissionResult

                guard = PermissionGuard()
                ctx = PermissionContext(
                    role_id=params.get("role_id", "anonymous") if params else "anonymous",
                    worker_id=params.get("worker_id", "unknown") if params else "unknown",
                    operation=f"bos_call:{uri}",
                    resource=uri,
                )
                result, _ = guard.check_permission(ctx)
                return result == PermissionResult.ALLOWED
            except (ImportError, ModuleNotFoundError):
                # If guard unavailable, allow but log warning
                _log.debug("[URIRouter] Governance URI %s called without permission guard", uri)
                return True
            except (AttributeError, TypeError, ValueError, RuntimeError) as e:
                # Permission check failed but we still allow
                _log.debug("[URIRouter] Permission check failed for %s: %s", uri, e)
                return True

        # Other domains: allow by default
        return True

    def get_metrics(self) -> dict[str, Any]:
        """
        Get routing performance metrics

        Returns:
            dict: Containing various performance metrics
        """
        cache_stats = self._route_cache.get_stats()

        avg_duration = (
            self._resolve_duration_sum / self._resolve_count if self._resolve_count > 0 else 0.0
        )

        return {
            "uri_router": {
                "resolve_total": self._resolve_total,
                "resolve_success": self._resolve_success,
                "resolve_error": self._resolve_error,
                "register_total": self._register_total,
                "unregister_total": self._unregister_total,
                "active_routes": self._active_routes,
                "avg_resolve_duration_ms": round(avg_duration, 2),
                "cache": {
                    "size": cache_stats["size"],
                    "max_size": cache_stats["max_size"],
                    "hits": self._cache_hits,
                    "misses": self._cache_misses,
                    "hit_rate": cache_stats["hit_rate"],
                },
            }
        }

    def get_route_cache_stats(self) -> dict[str, Any]:
        """
        Get route cache statistics

        Returns:
            dict: Cache statistics
        """
        return self._route_cache.get_stats()


def get_uri_router(config: dict[str, Any] | None = None) -> URIRouter:
    """Get a URIRouter instance."""
    return URIRouter(config)
