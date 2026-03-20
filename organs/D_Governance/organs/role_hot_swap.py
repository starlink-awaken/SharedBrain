# ---
# domain: D-Governance
# layer: organ
# status: active
# ---
from __future__ import annotations

import threading
import time
from dataclasses import dataclass, field


@dataclass
class RoleBinding:
    agent_id: str
    role_id: str
    bound_at: float = field(default_factory=time.time)
    expires_at: float | None = None
    metadata: dict = field(default_factory=dict)


@dataclass
class SwapResult:
    success: bool
    agent_id: str
    old_role: str | None = None
    new_role: str | None = None
    reason: str = ""


class RoleHotSwap:
    """Runtime role switching for agents without restart."""

    def __init__(self):
        self._bindings: dict[str, RoleBinding] = {}  # agent_id -> binding
        self._role_registry: dict[str, dict] = {}    # role_id -> role_config
        self._history: list[SwapResult] = []
        self._lock = threading.Lock()

    def register_role(self, role_id: str, config: dict | None = None) -> None:
        with self._lock:
            self._role_registry[role_id] = config or {}

    def unregister_role(self, role_id: str) -> bool:
        with self._lock:
            return self._role_registry.pop(role_id, None) is not None

    def list_roles(self) -> list[str]:
        with self._lock:
            return list(self._role_registry.keys())

    def bind(self, agent_id: str, role_id: str, ttl: float | None = None) -> SwapResult:
        with self._lock:
            if role_id not in self._role_registry:
                result = SwapResult(success=False, agent_id=agent_id, reason=f"Unknown role: {role_id}")
                self._history.append(result)
                return result
            old_binding = self._bindings.get(agent_id)
            old_role = old_binding.role_id if old_binding else None
            expires = time.time() + ttl if ttl else None
            self._bindings[agent_id] = RoleBinding(
                agent_id=agent_id,
                role_id=role_id,
                expires_at=expires,
            )
            result = SwapResult(success=True, agent_id=agent_id, old_role=old_role, new_role=role_id)
            self._history.append(result)
            return result

    def unbind(self, agent_id: str) -> SwapResult:
        with self._lock:
            binding = self._bindings.pop(agent_id, None)
            if binding is None:
                return SwapResult(success=False, agent_id=agent_id, reason="No binding found")
            result = SwapResult(success=True, agent_id=agent_id, old_role=binding.role_id, new_role=None)
            self._history.append(result)
            return result

    def get_role(self, agent_id: str) -> str | None:
        with self._lock:
            binding = self._bindings.get(agent_id)
            if binding is None:
                return None
            if binding.expires_at and time.time() > binding.expires_at:
                del self._bindings[agent_id]
                return None
            return binding.role_id

    def get_agents_by_role(self, role_id: str) -> list[str]:
        with self._lock:
            now = time.time()
            return [
                b.agent_id for b in self._bindings.values()
                if b.role_id == role_id and (b.expires_at is None or now <= b.expires_at)
            ]

    def swap(self, agent_id: str, new_role_id: str) -> SwapResult:
        """Atomic role swap — unbind old + bind new in one step."""
        return self.bind(agent_id, new_role_id)

    def get_history(self, limit: int = 50) -> list[SwapResult]:
        with self._lock:
            return list(self._history[-limit:])

    def cleanup_expired(self) -> int:
        with self._lock:
            now = time.time()
            expired = [
                aid for aid, b in self._bindings.items()
                if b.expires_at and now > b.expires_at
            ]
            for aid in expired:
                del self._bindings[aid]
            return len(expired)
