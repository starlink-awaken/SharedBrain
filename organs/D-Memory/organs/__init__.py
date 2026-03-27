"""D-Memory organs package."""

from __future__ import annotations

# Re-export SQLiteRoleStateStore so callers can import from the package level.
from organs.D_Memory.organs.role_runtime_state_sqlite import SQLiteRoleStateStore  # noqa: F401


def __getattr__(name: str) -> object:
    if name in {"FactGraph", "get_fact_graph", "get_graph", "reset_graph"}:
        from organs.D_Memory.organs.fact_graph import (
            FactGraph,
            get_fact_graph,
            get_graph,
            reset_graph,
        )

        exports = {
            "FactGraph": FactGraph,
            "get_fact_graph": get_fact_graph,
            "get_graph": get_graph,
            "reset_graph": reset_graph,
        }
        return exports[name]
    if name in {
        "FactGraphHealthChecker",
        "get_fact_graph_health_checker",
        "reset_health_checker",
    }:
        from organs.D_Memory.organs.fact_graph_health import (
            FactGraphHealthChecker,
            get_fact_graph_health_checker,
            reset_health_checker,
        )

        exports = {
            "FactGraphHealthChecker": FactGraphHealthChecker,
            "get_fact_graph_health_checker": get_fact_graph_health_checker,
            "reset_health_checker": reset_health_checker,
        }
        return exports[name]
    if name in {"SearchService", "StorageService"}:
        from organs.D_Memory.organs.services.search_service import SearchService
        from organs.D_Memory.organs.services.storage_service import StorageService

        exports = {
            "SearchService": SearchService,
            "StorageService": StorageService,
        }
        return exports[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


__all__ = [
    "FactGraph",
    "FactGraphHealthChecker",
    "SQLiteRoleStateStore",
    "SearchService",
    "StorageService",
    "get_fact_graph",
    "get_fact_graph_health_checker",
    "get_graph",
    "reset_graph",
    "reset_health_checker",
]
