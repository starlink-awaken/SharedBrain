"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Copilot'
Authority: organs/D-Economy/AGENTS.md
Layer: L3
Constraint: "[!!] REWARD_BRIDGE_ACTIVE"
Summary: 'RewardBridge — links D-Genesis RL outcomes to D-Economy reward
  distribution. Registers domain reward sources, distributes EU-denominated
  rewards to agents, and keeps an in-memory history per agent.'
Tags:
- reward
- bridge
- rl
- economy
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# RewardBridge ≡ Reward_Distributor
# 内涵 ≝ {RL_Outcome, EU_Reward, Domain_Source}
# 外延 ≝ {e | e ∈ D-Economy ∧ bridges(e, D-Genesis, D-Economy)}
# 功能 ⊢ {RegisterSource, DistributeReward, GetHistory}
# =============================================================================
import logging
import time
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass, field

_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# BaseMembrane — with graceful fallback stub
# ---------------------------------------------------------------------------
try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:

        class BaseMembrane:  # type: ignore[no-redef]
            """Stub used when the real BaseMembrane is not importable."""

            def __init__(self, metadata_path: str = "") -> None:
                self._metadata_path = metadata_path

            def validate_internal_state(self) -> bool:
                return True


__all__ = ["RewardRecord", "RewardBridge"]


# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class RewardRecord:
    """A single reward distribution event."""

    agent_id: str
    amount: float
    reason: str
    domain: str
    timestamp: float = field(default_factory=time.time)


# ---------------------------------------------------------------------------
# RewardBridge
# ---------------------------------------------------------------------------


class RewardBridge(BaseMembrane):
    """Links D-Genesis RL outcomes to D-Economy EU reward distribution.

    Usage
    -----
    bridge = RewardBridge()
    bridge.register_reward_source("D-Genesis", callback=my_rl_callback)
    bridge.distribute_reward("agent-42", 25.0, reason="task_complete")
    history = bridge.get_reward_history("agent-42")
    """

    def __init__(self) -> None:
        super().__init__(metadata_path="organs/D-Economy/organs/reward_bridge.py")
        # {domain: callback}
        self._sources: dict[str, Callable[..., None]] = {}
        # {agent_id: [RewardRecord, ...]}
        self._history: dict[str, list[RewardRecord]] = defaultdict(list)
        _log.debug("RewardBridge initialised")

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def register_reward_source(
        self,
        domain: str,
        callback: Callable[..., None] | None = None,
    ) -> None:
        """Register a domain as a valid reward source.

        Parameters
        ----------
        domain:
            Logical domain name (e.g. ``"D-Genesis"``).
        callback:
            Optional callable invoked on every ``distribute_reward`` call
            routed to this domain.  Signature: ``callback(record: RewardRecord)``.
        """
        if not domain:
            raise ValueError("domain must be a non-empty string")
        self._sources[domain] = callback or (lambda _: None)
        _log.debug("Reward source registered: %s", domain)

    def distribute_reward(
        self,
        agent_id: str,
        amount: float,
        reason: str,
        *,
        domain: str = "default",
    ) -> RewardRecord:
        """Distribute EU-denominated *amount* to *agent_id*.

        Parameters
        ----------
        agent_id:
            Target agent identifier.
        amount:
            Reward magnitude (EU).  Must be ≥ 0.
        reason:
            Human-readable justification string.
        domain:
            Source domain to credit; if registered, its callback is fired.

        Returns
        -------
        RewardRecord
            The persisted record for this distribution event.
        """
        if amount < 0:
            raise ValueError(f"Reward amount must be non-negative, got {amount}")
        if not agent_id:
            raise ValueError("agent_id must be non-empty")

        record = RewardRecord(
            agent_id=agent_id,
            amount=amount,
            reason=reason,
            domain=domain,
        )
        self._history[agent_id].append(record)

        # Fire domain callback if registered
        cb = self._sources.get(domain)
        if cb is not None:
            try:
                cb(record)
            except Exception as exc:  # pragma: no cover  # noqa: BLE001
                _log.warning("Reward callback for domain %r raised: %s", domain, exc)

        _log.debug(
            "Reward distributed: agent=%s amount=%.2f reason=%s domain=%s",
            agent_id,
            amount,
            reason,
            domain,
        )
        return record

    def get_reward_history(self, agent_id: str) -> list[RewardRecord]:
        """Return all reward records for *agent_id* (empty list if none).

        Parameters
        ----------
        agent_id:
            Agent whose history to retrieve.

        Returns
        -------
        list[RewardRecord]
            Chronologically ordered list of reward events (oldest first).
        """
        return list(self._history.get(agent_id, []))

    def total_rewarded(self, agent_id: str) -> float:
        """Return the sum of all rewards distributed to *agent_id*."""
        return sum(r.amount for r in self._history.get(agent_id, []))

    def registered_sources(self) -> list[str]:
        """Return names of currently registered reward sources."""
        return list(self._sources.keys())

    def validate_internal_state(self) -> bool:  # type: ignore[override]
        return True
