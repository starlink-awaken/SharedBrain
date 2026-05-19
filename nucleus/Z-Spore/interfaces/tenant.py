from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Layer: L3
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
---
"""


"""Multi-tenant EU quota management for SharedBrain B-OS."""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tenant ≡ Module
# 内涵 ≝ {Tenant, TenantManager, QuotaExceededError}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Tenant)}
# 功能 ⊢ {Create_Tenant, Deduct_EU, Reserve_EU, Reset_Quota}
# =============================================================================


import threading
import time
from dataclasses import dataclass, field
from typing import Optional  # noqa: F401  (available for callers)


class QuotaExceededError(Exception):
    """Raised when a tenant exceeds their EU quota."""


@dataclass
class Tenant:
    """Represents a single tenant with EU quota tracking."""

    tenant_id: str
    name: str
    eu_quota: float  # max EU per billing period
    eu_used: float = 0.0
    eu_reserved: float = 0.0  # pending operations
    created_at: float = field(default_factory=time.time)
    reset_interval_s: float = 86400.0  # 24 h default
    last_reset_at: float = field(default_factory=time.time)
    metadata: dict = field(default_factory=dict)

    def eu_available(self) -> float:
        """Return EU remaining within this billing period."""
        return max(0.0, self.eu_quota - self.eu_used - self.eu_reserved)

    def utilization_pct(self) -> float:
        """Return percentage of quota consumed (0-100)."""
        if self.eu_quota <= 0:
            return 0.0
        return round((self.eu_used / self.eu_quota) * 100, 2)

    def needs_reset(self) -> bool:
        """Return True if the billing period has elapsed."""
        return (time.time() - self.last_reset_at) >= self.reset_interval_s


class TenantManager:
    """Thread-safe manager for multi-tenant EU quota enforcement."""

    def __init__(self) -> None:
        self._tenants: dict[str, Tenant] = {}
        self._lock = threading.Lock()

    # ------------------------------------------------------------------
    # Tenant lifecycle
    # ------------------------------------------------------------------

    def create_tenant(
        self,
        tenant_id: str,
        name: str,
        eu_quota: float,
        **kwargs: object,
    ) -> Tenant:
        """Create and register a new tenant. Raises ValueError if duplicate."""
        with self._lock:
            if tenant_id in self._tenants:
                raise ValueError(f"Tenant {tenant_id!r} already exists")
            tenant = Tenant(tenant_id=tenant_id, name=name, eu_quota=eu_quota, **kwargs)
            self._tenants[tenant_id] = tenant
            return tenant

    def get_tenant(self, tenant_id: str) -> Tenant:
        """Return the Tenant object. Raises KeyError if not found."""
        with self._lock:
            if tenant_id not in self._tenants:
                raise KeyError(f"Tenant {tenant_id!r} not found")
            return self._tenants[tenant_id]

    def list_tenants(self) -> list[Tenant]:
        """Return a snapshot list of all registered tenants."""
        with self._lock:
            return list(self._tenants.values())

    # ------------------------------------------------------------------
    # EU operations
    # ------------------------------------------------------------------

    def deduct_eu(self, tenant_id: str, amount: float) -> None:
        """Deduct EU from tenant quota. Raises QuotaExceededError if insufficient."""
        with self._lock:
            tenant = self._tenants.get(tenant_id)
            if tenant is None:
                raise KeyError(f"Tenant {tenant_id!r} not found")
            self._maybe_reset(tenant)
            if amount > tenant.eu_available():
                raise QuotaExceededError(
                    f"Tenant {tenant_id!r} quota exceeded: "
                    f"requested={amount}, available={tenant.eu_available():.2f}"
                )
            tenant.eu_used += amount

    def reserve_eu(self, tenant_id: str, amount: float) -> None:
        """Reserve EU for a pending operation."""
        with self._lock:
            tenant = self._tenants.get(tenant_id)
            if tenant is None:
                raise KeyError(f"Tenant {tenant_id!r} not found")
            self._maybe_reset(tenant)
            if amount > tenant.eu_available():
                raise QuotaExceededError(
                    f"Tenant {tenant_id!r} cannot reserve {amount} EU: "
                    f"available={tenant.eu_available():.2f}"
                )
            tenant.eu_reserved += amount

    def release_reservation(
        self,
        tenant_id: str,
        amount: float,
        consumed: float = 0.0,
    ) -> None:
        """Release a reservation. `consumed` (<= amount) is actually charged."""
        with self._lock:
            tenant = self._tenants.get(tenant_id)
            if tenant is None:
                raise KeyError(f"Tenant {tenant_id!r} not found")
            tenant.eu_reserved = max(0.0, tenant.eu_reserved - amount)
            tenant.eu_used += min(consumed, amount)

    # ------------------------------------------------------------------
    # Quota management
    # ------------------------------------------------------------------

    def reset_tenant_quota(self, tenant_id: str) -> None:
        """Manually reset a tenant's EU usage to 0."""
        with self._lock:
            tenant = self._tenants.get(tenant_id)
            if tenant is None:
                raise KeyError(f"Tenant {tenant_id!r} not found")
            tenant.eu_used = 0.0
            tenant.eu_reserved = 0.0
            tenant.last_reset_at = time.time()

    def update_quota(self, tenant_id: str, new_quota: float) -> None:
        """Update the EU quota ceiling for a tenant."""
        with self._lock:
            tenant = self._tenants.get(tenant_id)
            if tenant is None:
                raise KeyError(f"Tenant {tenant_id!r} not found")
            tenant.eu_quota = new_quota

    # ------------------------------------------------------------------
    # Reporting
    # ------------------------------------------------------------------

    def get_status_report(self) -> list[dict]:
        """Return a serialisable status snapshot for all tenants."""
        with self._lock:
            return [
                {
                    "tenant_id": t.tenant_id,
                    "name": t.name,
                    "eu_quota": t.eu_quota,
                    "eu_used": round(t.eu_used, 4),
                    "eu_available": round(t.eu_available(), 4),
                    "utilization_pct": t.utilization_pct(),
                }
                for t in self._tenants.values()
            ]

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _maybe_reset(self, tenant: Tenant) -> None:
        """Auto-reset billing period if interval has elapsed (caller holds lock)."""
        if tenant.needs_reset():
            tenant.eu_used = 0.0
            tenant.eu_reserved = 0.0
            tenant.last_reset_at = time.time()


# ---------------------------------------------------------------------------
# Module-level singleton
# ---------------------------------------------------------------------------

_global_manager: TenantManager | None = None
_manager_lock = threading.Lock()


def get_tenant_manager() -> TenantManager:
    """Return the process-global TenantManager singleton."""
    global _global_manager  # noqa: PLW0603
    with _manager_lock:
        if _global_manager is None:
            _global_manager = TenantManager()
        return _global_manager
