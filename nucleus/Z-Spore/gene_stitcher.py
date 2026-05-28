"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-GN01-01_differentiation_protocol.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Gene Stitcher ≡ Module
# 内涵 ≝ {Gene, Stitcher}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, GeneStitcher)}
# 功能 ⊢ {Gene_Stitcher, Init_Gene, Validate_Stitcher}
# =============================================================================

"""
---
Type: Module
Status: Active
Layer: Z-Spore
Summary: GeneStitcher — converts MEMRL top-K strategies into RFC proposals for hot Archetype updates
---
GeneStitcher

Bridges the MEMRL Q-Learning engine to the RFC governance pipeline.
Scans Q-table for high-value strategies, translates them to Archetype
configuration proposals, and submits them as RFCs.

Only ENFORCED RFCs are applied (safety invariant: changes go through voting).
"""

import json
import logging
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from nucleus.Z_Core.L2_Law.rfc_pipeline import RFCPipeline

_log = logging.getLogger(__name__)

_Q_VALUE_THRESHOLD = 0.5  # only propose strategies with Q > threshold
_TOP_K = 10  # how many strategies to scan per cycle


class GeneStitcher:
    """
    Monitors MEMRL Q-table for high-value (state, action) pairs and
    submits them as Archetype-configuration RFCs.

    Flow:
      scan_and_propose()        — once per evolution cycle
        → top_strategies from MEMRL
        → build_archetype_proposal()
        → rfc_pipeline.propose()

      apply_enforced_rfcs()     — call after voting completes
        → list_rfcs(ENFORCED) not yet applied
        → hot_update_archetype_config()
    """

    def __init__(
        self,
        memrl_engine: Any,
        rfc_pipeline: RFCPipeline,
        proposer_id: str = "gene-stitcher",
        q_threshold: float = _Q_VALUE_THRESHOLD,
    ) -> None:
        self._memrl = memrl_engine
        self._rfc = rfc_pipeline
        self._proposer_id = proposer_id
        self._q_threshold = q_threshold
        self._applied_rfcs: set[str] = set()  # prevent double-apply
        self._archetype_config: dict = {}  # current live archetype config

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def scan_and_propose(self) -> list[str]:
        """Scan MEMRL top strategies and propose RFCs for high-Q ones.

        Returns list of newly created rfc_ids.
        """
        strategies = self._memrl.top_strategies(top_k=_TOP_K)
        rfc_ids = []
        for s in strategies:
            if s["q_value"] < self._q_threshold:
                continue
            proposal = self._build_archetype_proposal(s["state"], s["action"], s["q_value"])
            try:
                rfc_id = self._rfc.propose(
                    proposer_id=self._proposer_id,
                    title=f"MEMRL strategy: {s['state']}→{s['action']}",
                    body=json.dumps(proposal, indent=2),
                )
                rfc_ids.append(rfc_id)
                _log.info(
                    "GeneStitcher proposed RFC %s for strategy %s→%s (Q=%.3f)",
                    rfc_id,
                    s["state"],
                    s["action"],
                    s["q_value"],
                )
            except (json.JSONDecodeError, ValueError, KeyError, AttributeError) as exc:
                _log.warning("Failed to propose RFC for %s→%s: %s", s["state"], s["action"], exc)
        return rfc_ids

    def apply_enforced_rfcs(self) -> list[str]:
        """Apply all ENFORCED RFCs that haven't been applied yet.

        Returns list of applied rfc_ids.
        """
        from nucleus.Z_Core.L2_Law.rfc_pipeline import RFCState

        applied = []
        for rfc in self._rfc.list_rfcs(state=RFCState.ENFORCED):
            if rfc.rfc_id in self._applied_rfcs:
                continue
            try:
                proposal = json.loads(rfc.body)
                self._hot_update_archetype_config(rfc.rfc_id, proposal)
                self._applied_rfcs.add(rfc.rfc_id)
                applied.append(rfc.rfc_id)
                _log.info("GeneStitcher applied RFC %s: %s", rfc.rfc_id, rfc.title)
            except (json.JSONDecodeError, ValueError) as exc:
                _log.error("Failed to apply RFC %s: %s", rfc.rfc_id, exc)
        return applied

    def get_archetype_config(self) -> dict:
        """Return the current live archetype configuration."""
        return dict(self._archetype_config)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _build_archetype_proposal(self, state: str, action: str, q_value: float) -> dict:
        """Translate a (state, action) strategy into an Archetype config delta."""
        # Map state patterns to archetype domains
        domain = self._state_to_domain(state)
        return {
            "type": "archetype_config_update",
            "domain": domain,
            "change": {
                "preferred_action": action,
                "confidence": round(q_value, 4),
                "source": "memrl_q_table",
            },
            "state_pattern": state,
            "q_value": q_value,
        }

    def _state_to_domain(self, state: str) -> str:
        """Best-effort mapping from MEMRL state key to archetype domain."""
        state_lower = state.lower()
        if "task" in state_lower:
            return "execution"
        if "memory" in state_lower or "query" in state_lower:
            return "memory"
        if "security" in state_lower or "auth" in state_lower:
            return "immunity"
        if "federation" in state_lower or "node" in state_lower:
            return "gateway"
        return "general"

    def _hot_update_archetype_config(self, rfc_id: str, proposal: dict) -> None:
        """Apply a validated proposal to the live archetype config (in-memory)."""
        domain = proposal.get("domain", "general")
        change = proposal.get("change", {})
        if domain not in self._archetype_config:
            self._archetype_config[domain] = {}
        self._archetype_config[domain].update(change)
        self._archetype_config[domain]["_rfc_id"] = rfc_id
        _log.debug("Hot-updated archetype config for domain=%s: %s", domain, change)
