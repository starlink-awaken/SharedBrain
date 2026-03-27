"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Summary: Multi-device session synchronization with active tracking
Authority: organs/D-Execution/AGENTS.md
---
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from threading import Lock
from typing import TYPE_CHECKING, Any

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

if TYPE_CHECKING:
    from .conflict_resolution import ConflictResolution, ResolutionStrategy
    from nucleus.Z_Microkernel.mesh.protocols.federation_state_syncer import VectorClock
    from organs.D_Memory.organs.core.crdt_engine import ORSet

try:
    from .conflict_resolution import ConflictResolution, ResolutionStrategy
    from nucleus.Z_Microkernel.mesh.protocols.federation_state_syncer import VectorClock
    from organs.D_Memory.organs.core.crdt_engine import ORSet
    _HAS_CONFLICT_RESOLUTION = True
except ImportError:
    ConflictResolution = None
    ResolutionStrategy = None
    VectorClock = None
    ORSet = None
    _HAS_CONFLICT_RESOLUTION = False


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# SessionSync ≡ Multi_Device_Sync
# 内涵 ≝ {Register, Unregister, Track, Sync}
# 外延 ≝ {s | s ∈ D-Execution ∧ syncs(s, Session)}
# 功能 ⊢ {Register_Device, Unregister_Device, Get_Last_Active, Sync_Session}
# =============================================================================


@dataclass
class DeviceInfo:
    """Information about a registered device."""

    device_id: str
    twin_id: str
    device_name: str
    device_type: str
    registered_at: str
    last_active: str
    session_id: str | None = None
    capabilities: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "DeviceInfo":
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})


class SessionSync(BaseMembrane):
    """
    Multi-device session synchronization manager.

    Features:
    1. Device registration and deregistration
    2. Last-active timestamp tracking per device
    3. Session binding per device
    4. In-memory + optional file-based persistence
    """

    def __init__(
        self,
        registry_path: str = ".device_registry.json",
        persist: bool = True,
        conflict_strategy: Any = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/session_sync.py")
        self._registry_path = Path(registry_path)
        self._persist = persist
        self._devices: dict[str, DeviceInfo] = {}
        self._twin_devices: dict[str, set[str]] = {}  # twin_id -> set of device_ids
        self._device_sessions: dict[str, str | None] = {}  # device_id -> session_id
        self._lock = Lock()
        # Conflict resolution integration
        self._conflict_resolver: Any = None
        self._vector_clocks: dict[str, Any] = {}  # device_id -> VectorClock
        if _HAS_CONFLICT_RESOLUTION and ConflictResolution is not None:
            strat = conflict_strategy or ResolutionStrategy.CRDT_MERGE
            self._conflict_resolver = ConflictResolution(strategy=strat)  # type: ignore[reportOptionalMemberAccess]
        self._load_registry()

    # --------------------------------------------------------------------------
    # Device lifecycle
    # --------------------------------------------------------------------------

    def register_device(
        self,
        device_id: str,
        twin_id: str,
        device_name: str = "unknown",
        device_type: str = "desktop",
        capabilities: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
        session_id: str | None = None,
    ) -> DeviceInfo:
        """
        Register a new device or update an existing one.

        Args:
            device_id: Unique identifier for this device
            twin_id: The digital twin this device belongs to
            device_name: Human-readable device name
            device_type: Type of device (desktop, mobile, tablet, web)
            capabilities: List of device capabilities
            metadata: Additional device metadata
            session_id: Optional session this device is currently bound to

        Returns:
            DeviceInfo for the registered device
        """
        with self._lock:
            now = datetime.now(UTC).isoformat()
            device = DeviceInfo(
                device_id=device_id,
                twin_id=twin_id,
                device_name=device_name,
                device_type=device_type,
                registered_at=now,
                last_active=now,
                session_id=session_id,
                capabilities=capabilities or [],
                metadata=metadata or {},
            )

            self._devices[device_id] = device
            self._device_sessions[device_id] = session_id

            if twin_id not in self._twin_devices:
                self._twin_devices[twin_id] = set()
            self._twin_devices[twin_id].add(device_id)

            self._save_registry()
            _log.info("Device %s registered for twin %s (type=%s)", device_id, twin_id, device_type)

            return device

    def unregister_device(self, device_id: str) -> bool:
        """
        Remove a device from the registry.

        Args:
            device_id: ID of the device to unregister

        Returns:
            True if device was removed, False if not found
        """
        with self._lock:
            if device_id not in self._devices:
                return False

            device = self._devices[device_id]
            twin_id = device.twin_id

            del self._devices[device_id]
            self._device_sessions.pop(device_id, None)

            if twin_id in self._twin_devices:
                self._twin_devices[twin_id].discard(device_id)
                if not self._twin_devices[twin_id]:
                    del self._twin_devices[twin_id]

            self._save_registry()
            _log.info("Device %s unregistered from twin %s", device_id, twin_id)
            return True

    def get_device(self, device_id: str) -> DeviceInfo | None:
        """Retrieve device information."""
        with self._lock:
            return self._devices.get(device_id)

    def get_devices_for_twin(self, twin_id: str) -> list[DeviceInfo]:
        """Get all registered devices for a given twin."""
        with self._lock:
            device_ids = self._twin_devices.get(twin_id, set())
            return [self._devices[d] for d in device_ids if d in self._devices]

    def list_all_devices(self) -> list[DeviceInfo]:
        """List all registered devices."""
        with self._lock:
            return list(self._devices.values())

    # --------------------------------------------------------------------------
    # Active tracking
    # --------------------------------------------------------------------------

    def touch(self, device_id: str) -> bool:
        """
        Update the last-active timestamp for a device.

        Args:
            device_id: ID of the device to touch

        Returns:
            True if updated, False if device not found
        """
        with self._lock:
            if device_id not in self._devices:
                return False
            self._devices[device_id].last_active = datetime.now(UTC).isoformat()
            return True

    def get_last_active(self, device_id: str) -> str | None:
        """Return the last-active timestamp for a device, or None if unknown."""
        with self._lock:
            device = self._devices.get(device_id)
            return device.last_active if device else None

    def get_active_devices(
        self,
        twin_id: str | None = None,
        within_seconds: float = 300.0,
    ) -> list[DeviceInfo]:
        """
        Return devices that were active within the given time window.

        Args:
            twin_id: Optional filter by twin
            within_seconds: Consider devices active within this window (default 300s / 5 min)
        """
        import time

        cutoff = time.time() - within_seconds
        with self._lock:
            devices = self._devices.values() if twin_id is None else (
                self._devices[d] for d in self._twin_devices.get(twin_id, set())
                if d in self._devices
            )
            return [
                d for d in devices
                if datetime.fromisoformat(d.last_active).timestamp() >= cutoff
            ]

    # --------------------------------------------------------------------------
    # Session binding
    # --------------------------------------------------------------------------

    def bind_session(self, device_id: str, session_id: str) -> bool:
        """
        Bind a session to a device.

        Args:
            device_id: Target device
            session_id: Session to bind

        Returns:
            True if bound, False if device not found
        """
        with self._lock:
            if device_id not in self._devices:
                return False
            self._devices[device_id].session_id = session_id
            self._device_sessions[device_id] = session_id
            self._save_registry()
            return True

    def unbind_session(self, device_id: str) -> bool:
        """
        Unbind the current session from a device.

        Returns:
            True if unbound, False if device not found
        """
        with self._lock:
            if device_id not in self._devices:
                return False
            self._devices[device_id].session_id = None
            self._device_sessions[device_id] = None
            self._save_registry()
            return True

    def get_device_for_session(self, session_id: str) -> list[DeviceInfo]:
        """Find all devices currently bound to a given session."""
        with self._lock:
            return [d for d in self._devices.values() if d.session_id == session_id]

    # --------------------------------------------------------------------------
    # Persistence
    # --------------------------------------------------------------------------

    def _save_registry(self) -> None:
        """Persist the device registry to disk."""
        if not self._persist:
            return
        data = {
            "devices": {k: v.to_dict() for k, v in self._devices.items()},
            "version": 1,
            "saved_at": datetime.now(UTC).isoformat(),
        }
        self._registry_path.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")

    def _load_registry(self) -> None:
        """Load the device registry from disk."""
        if not self._registry_path.exists():
            return
        try:
            raw = json.loads(self._registry_path.read_text(encoding="utf-8"))
            for device_id, dev_data in raw.get("devices", {}).items():
                device = DeviceInfo.from_dict(dev_data)
                self._devices[device_id] = device
                self._device_sessions[device_id] = device.session_id

                if device.twin_id not in self._twin_devices:
                    self._twin_devices[device.twin_id] = set()
                self._twin_devices[device.twin_id].add(device_id)

            _log.info("Device registry loaded: %d devices", len(self._devices))
        except (json.JSONDecodeError, OSError, KeyError) as e:
            _log.warning("Failed to load device registry: %s", e)

    # --------------------------------------------------------------------------
    # Conflict resolution integration
    # --------------------------------------------------------------------------

    def resolve_state_conflict(
        self,
        session_id: str,
        local_state: dict[str, Any],
        remote_state: dict[str, Any],
        local_timestamp: str,
        remote_timestamp: str,
    ) -> dict[str, Any]:
        """
        Resolve concurrent session state edits between devices.

        Args:
            session_id: Session being synchronized
            local_state: Current local state
            remote_state: State from another device
            local_timestamp: ISO timestamp of local state
            remote_timestamp: ISO timestamp of remote state

        Returns:
            Merged/resolved state dict
        """
        if self._conflict_resolver is None:
            _log.warning("[SessionSync] No conflict resolver configured, using remote state")
            return remote_state

        return self._conflict_resolver.resolve_session_state(
            session_id, local_state, remote_state, local_timestamp, remote_timestamp
        )

    def set_conflict_strategy(self, strategy: Any) -> None:
        """Change the conflict resolution strategy at runtime."""
        if self._conflict_resolver is not None:
            self._conflict_resolver.set_strategy(strategy)
            _log.info("[SessionSync] Conflict strategy changed to: %s", strategy.value)

    def get_vector_clock(self, device_id: str) -> Any:
        """Get or create the vector clock for a device."""
        if not _HAS_CONFLICT_RESOLUTION or VectorClock is None:
            return None
        if device_id not in self._vector_clocks:
            self._vector_clocks[device_id] = VectorClock()
        return self._vector_clocks[device_id]

    def sync_vector_clock(self, device_id: str, remote_clock: dict[str, int]) -> None:
        """Merge a remote vector clock into the local one."""
        vc = self.get_vector_clock(device_id)
        if vc is not None:
            vc.merge(vc.__class__(remote_clock))

    # --------------------------------------------------------------------------
    # Session state persistence
    # --------------------------------------------------------------------------

    def save_session_state(self, state: dict[str, Any]) -> None:
        """
        Persist voice session state to disk for cross-device sync.

        Args:
            state: Session state dict with keys like session_id, state, transcript, device_id
        """
        session_id = state.get("session_id")
        if not session_id:
            return

        with self._lock:
            if self._persist:
                session_file = Path(f".session_{session_id}.json")
                data = {
                    **state,
                    "saved_at": datetime.now(UTC).isoformat(),
                }
                session_file.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
                _log.debug("[SessionSync] Session state saved for %s", session_id)
