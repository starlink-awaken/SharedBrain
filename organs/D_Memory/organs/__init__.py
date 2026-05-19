from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""D-Memory organs package."""


def __getattr__(name: str) -> object:
    if name == "SQLiteRoleStateStore":
        from organs.D_Memory.organs.role_runtime_state_sqlite import SQLiteRoleStateStore

        return SQLiteRoleStateStore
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
