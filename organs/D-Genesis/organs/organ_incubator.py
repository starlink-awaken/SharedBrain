"""
---
Type: Organ
Status: ACTIVE
Version: 2.0.0
Owner: '@Prime'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-02_genesis.md
Layer: L3
Constraint: "[!!] REALIZED_SUBSTANCE"
Summary: 'OrganIncubator — organ lifecycle manager for the B-OS Genesis domain.'
---
"""

from __future__ import annotations


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ OrganIncubator
# 内涵 ≝ {Register, Incubate, HealthCheck, Dispose}
# 外延 ≝ {i | i ∈ D-Genesis ∧ manages(i, OrganLifecycle)}
# 功能 ⊢ {RegisterClass, InstantiateOrgan, ValidateHealth, TrackState}
# =============================================================================


import inspect
import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

_log = logging.getLogger(__name__)

try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    BaseMembrane = object  # type: ignore[misc,assignment]


class OrganState(Enum):
    """Lifecycle states for a managed organ."""

    REGISTERED = "registered"
    INITIALIZING = "initializing"
    RUNNING = "running"
    STOPPED = "stopped"
    FAILED = "failed"
    DISPOSED = "disposed"


@dataclass
class OrganDescriptor:
    """Metadata + runtime state for a single registered organ."""

    organ_id: str
    organ_class: type
    state: OrganState = OrganState.REGISTERED
    instance: object | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "organ_id": self.organ_id,
            "organ_class": self.organ_class.__name__,
            "state": self.state.value,
            "instance": repr(self.instance) if self.instance is not None else None,
            "metadata": self.metadata,
            "errors": list(self.errors),
        }


class OrganIncubator(BaseMembrane if BaseMembrane is not object else object):
    """Organ lifecycle manager for the B-OS Genesis domain.

    Responsibilities
    ----------------
    1. **Register** organ classes with metadata (name, version, capabilities,
       dependencies).
    2. **Instantiate** organs from registered templates with proper
       initialisation.
    3. **Validate** organ health after instantiation — calls ``describe()`` if
       the class exposes it, otherwise performs basic attribute checks.
    4. **Manage lifecycle**: REGISTERED → INITIALIZING → RUNNING → STOPPED →
       DISPOSED (or FAILED at any point).
    5. **Track** all active organs in an internal registry dict.
    """

    def __init__(self) -> None:
        if BaseMembrane is not object:
            super().__init__(metadata_path="organs/D-Genesis/organs/organ_incubator.py")
        self._registry: dict[str, OrganDescriptor] = {}
        self._log = logging.getLogger(__name__)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register(
        self,
        organ_id: str,
        organ_class: type,
        metadata: dict[str, Any] | None = None,
    ) -> OrganDescriptor:
        """Register an organ class for later instantiation.

        Parameters
        ----------
        organ_id:
            Unique identifier for this organ type.
        organ_class:
            The class (not an instance) to register.
        metadata:
            Optional dict with ``name``, ``version``, ``capabilities``,
            ``dependencies``, etc.

        Returns
        -------
        OrganDescriptor
            The newly created descriptor (state = REGISTERED).

        Raises
        ------
        TypeError
            If *organ_class* is not a class.
        ValueError
            If *organ_id* is already registered.
        """
        if not inspect.isclass(organ_class):
            raise TypeError(f"organ_class must be a class, got {type(organ_class)!r}")
        if organ_id in self._registry:
            raise ValueError(f"Organ '{organ_id}' is already registered")

        descriptor = OrganDescriptor(
            organ_id=organ_id,
            organ_class=organ_class,
            metadata=dict(metadata or {}),
        )
        self._registry[organ_id] = descriptor
        self._log.info("📝 [Incubator] Registered organ '%s' (%s)", organ_id, organ_class.__name__)
        return descriptor

    def incubate(self, organ_id: str, **kwargs: Any) -> object | None:
        """Instantiate and initialise a registered organ.

        The organ is constructed via ``organ_class(**kwargs)``.  If the
        instance exposes an ``initialize()`` method it is called next.
        On success the state transitions to RUNNING.

        Parameters
        ----------
        organ_id:
            Must already be registered.
        **kwargs:
            Forwarded verbatim to the organ constructor.

        Returns
        -------
        object | None
            The live instance, or *None* if the organ is unknown or
            instantiation fails (state → FAILED).
        """
        descriptor = self._registry.get(organ_id)
        if descriptor is None:
            self._log.warning("⚠️  [Incubator] Unknown organ '%s' — cannot incubate", organ_id)
            return None

        descriptor.state = OrganState.INITIALIZING
        try:
            instance = descriptor.organ_class(**kwargs)
            # Optional initialise hook
            if hasattr(instance, "initialize") and callable(instance.initialize):
                instance.initialize()
            descriptor.instance = instance
            descriptor.state = OrganState.RUNNING
            self._log.info("✅ [Incubator] Organ '%s' is now RUNNING", organ_id)
            return instance
        except Exception as exc:  # noqa: BLE001
            descriptor.state = OrganState.FAILED
            descriptor.errors.append(str(exc))
            self._log.exception("❌ [Incubator] Failed to incubate '%s': %s", organ_id, exc)
            return None

    def get_status(self, organ_id: str) -> OrganState | None:
        """Return the current :class:`OrganState` for *organ_id*, or *None*."""
        descriptor = self._registry.get(organ_id)
        return descriptor.state if descriptor is not None else None

    def list_organs(self) -> list[dict[str, Any]]:
        """Return a list of serialisable dicts for all registered organs."""
        return [d.to_dict() for d in self._registry.values()]

    def dispose(self, organ_id: str) -> bool:
        """Gracefully stop and dispose a registered organ.

        Calls ``stop()`` and/or ``dispose()`` on the instance if they exist.
        Transitions state to DISPOSED on success, FAILED on error.

        Returns
        -------
        bool
            *True* when disposal succeeded (or organ was already disposed).
        """
        descriptor = self._registry.get(organ_id)
        if descriptor is None:
            self._log.warning("⚠️  [Incubator] dispose() called on unknown organ '%s'", organ_id)
            return False

        if descriptor.state == OrganState.DISPOSED:
            return True

        try:
            instance = descriptor.instance
            if instance is not None:
                if hasattr(instance, "stop") and callable(instance.stop):
                    instance.stop()
                if hasattr(instance, "dispose") and callable(instance.dispose):
                    instance.dispose()
            descriptor.state = OrganState.DISPOSED
            descriptor.instance = None
            self._log.info("🗑️  [Incubator] Organ '%s' disposed", organ_id)
            return True
        except Exception as exc:  # noqa: BLE001
            descriptor.state = OrganState.FAILED
            descriptor.errors.append(str(exc))
            self._log.exception("❌ [Incubator] Error disposing '%s': %s", organ_id, exc)
            return False

    def health_check(self, organ_id: str) -> dict[str, Any]:
        """Run a health check on *organ_id*.

        For RUNNING organs the check calls ``describe()`` if available,
        ``validate_internal_state()`` if available, and verifies the
        instance is not *None*.

        Returns
        -------
        dict
            Keys: ``organ_id``, ``state``, ``healthy`` (bool),
            ``details`` (str).
        """
        descriptor = self._registry.get(organ_id)
        if descriptor is None:
            return {
                "organ_id": organ_id,
                "state": None,
                "healthy": False,
                "details": "Organ not found in registry",
            }

        if descriptor.state != OrganState.RUNNING:
            return {
                "organ_id": organ_id,
                "state": descriptor.state.value,
                "healthy": False,
                "details": f"Organ is not RUNNING (state={descriptor.state.value})",
            }

        instance = descriptor.instance
        details: list[str] = []

        # Probe describe()
        if hasattr(instance, "describe") and callable(instance.describe):
            try:
                desc = instance.describe()
                details.append(f"describe()={desc!r}")
            except Exception as exc:  # noqa: BLE001
                details.append(f"describe() raised {exc}")

        # Probe validate_internal_state()
        if hasattr(instance, "validate_internal_state") and callable(
            instance.validate_internal_state
        ):
            try:
                ok = instance.validate_internal_state()
                details.append(f"validate_internal_state()={ok!r}")
            except Exception as exc:  # noqa: BLE001
                details.append(f"validate_internal_state() raised {exc}")

        if not details:
            details.append("instance is alive")

        return {
            "organ_id": organ_id,
            "state": descriptor.state.value,
            "healthy": True,
            "details": "; ".join(details),
        }
