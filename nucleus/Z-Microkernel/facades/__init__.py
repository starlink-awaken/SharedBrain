"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
#   Init   ≡ Module
# 内涵 ≝ {, , Init, , }
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Init)}
# 功能 ⊢ {Init_  Init  , Execute_  Init  , Validate_  Init  }
# =============================================================================

"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Facade layer for Z-Microkernel to Z-Spore access
---

Facade modules provide clean interfaces for Organs (L2) to access
Z-Spore (L0) and Z-Microkernel (L1) functionality without
direct imports that violate layer boundaries.
"""

# Helper functions for common facade usage patterns
from nucleus.Z_Microkernel.facades.facade_helpers import (
    check_permission_safe,
    get_facade_instance,
    lazy_import,
    safe_resolve_db_path,
    safe_resolve_path,
    with_fallback,
)

from .gene_package_facade import (
    GenePackageLike,
    create_gene_package,
    deserialize_gene_package,
    get_gene_package_class,
)
from .governance_facade import (
    DecisionResult,
    DecisionStatus,
    GovernanceFacade,
    PermissionCheck,
    get_governance_facade,
)
from .market_config_facade import MarketConfigLike, get_market_config
from .path_resolver_facade import PathResolverFacade, get_path_resolver

__all__ = [
    "DecisionResult",
    "DecisionStatus",
    "GenePackageLike",
    "GovernanceFacade",
    "MarketConfigLike",
    "PathResolverFacade",
    "PermissionCheck",
    "check_permission_safe",
    "create_gene_package",
    "deserialize_gene_package",
    "get_facade_instance",
    "get_gene_package_class",
    "get_governance_facade",
    "get_market_config",
    "get_path_resolver",
    "lazy_import",
    "safe_resolve_db_path",
    "safe_resolve_path",
    "with_fallback",
]
