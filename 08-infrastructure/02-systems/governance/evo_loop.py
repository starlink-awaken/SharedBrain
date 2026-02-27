"""
Evo-Loop Auto-Patch Pipeline — RFC-016-C
=========================================
Connects PatternAnalyzer → RFC generation → GENE update → Governor validation
as an automated improvement loop.

Cycle:
  OBSERVE  → PatternAnalyzer.get_recent_patterns()
  CLUSTER  → ViolationClusterer groups violations by actor/action
  PROPOSE  → Convert top cluster into a patch proposal
  VALIDATE → governor.pre_action_intercept() — governance gate
  APPLY    → gene_master (best-effort) or log-only
  LOG      → 07-memory/05-knowledge/patterns/evo_patch_<timestamp>.json
"""

from __future__ import annotations

import json
import logging
import time
from pathlib import Path
from typing import Any

log = logging.getLogger("evo_loop")

_ROOT = Path(__file__).resolve().parents[3]
PATTERNS_DIR = _ROOT / "07-memory" / "05-knowledge" / "patterns"
AUDIT_DB = _ROOT / "l0_audit.db"


class EvoLoop:
    """Automated improvement loop: observe patterns → generate patch → validate → apply."""

    def __init__(self, audit_db_path: str | None = None) -> None:
        self.audit_db_path = audit_db_path or str(AUDIT_DB)
        PATTERNS_DIR.mkdir(parents=True, exist_ok=True)

    # ── Public API ────────────────────────────────────────────────────────────

    def run_cycle(self, governor: Any = None, gene_master: Any = None) -> dict:
        """Single evo-loop cycle.

        Returns:
            {"patches_proposed": N, "patches_applied": N, "skipped": N}
        """
        result = {"patches_proposed": 0, "patches_applied": 0, "skipped": 0}

        # ── 1. OBSERVE ────────────────────────────────────────────────────────
        try:
            from governance.evo_engine import ViolationClusterer, PatternAnalyzer
            clusterer = ViolationClusterer(self.audit_db_path)
            analyzer = PatternAnalyzer()
            patterns = clusterer.get_recent_patterns(limit=50)
        except Exception as exc:
            log.warning("EvoLoop OBSERVE failed (graceful degradation): %s", exc)
            return result

        if not patterns:
            log.info("EvoLoop: no recent patterns — nothing to evolve")
            return result

        # ── 2. CLUSTER ────────────────────────────────────────────────────────
        # ViolationClusterer.get_recent_patterns() already groups by actor/action;
        # sort descending by occurrence_count to surface the hottest cluster first.
        clusters = sorted(patterns, key=lambda p: p.get("occurrence_count", 0), reverse=True)
        log.info("EvoLoop CLUSTER: %d cluster(s) found", len(clusters))

        # ── 3. PROPOSE ────────────────────────────────────────────────────────
        proposals = self._violations_to_proposals(clusters)
        result["patches_proposed"] = len(proposals)

        if not proposals:
            log.info("EvoLoop PROPOSE: no actionable proposals generated")
            return result

        # ── 4–6. VALIDATE → APPLY → LOG per proposal ─────────────────────────
        for proposal in proposals:
            try:
                # Analyse the underlying cluster for richer metadata
                cluster = proposal.get("_cluster", {})
                threat = analyzer.analyze_pattern(cluster) if cluster else {}
                proposal["threat"] = threat

                # VALIDATE — must pass Governor gate
                validated = self._validate_with_governor(proposal, governor)
                if not validated:
                    result["skipped"] += 1
                    self._log_outcome(proposal, applied=False, reason="governor_rejected")
                    continue

                # APPLY
                applied = self._apply_patch(proposal, gene_master)
                if applied:
                    result["patches_applied"] += 1
                    self._log_outcome(proposal, applied=True)
                else:
                    result["skipped"] += 1
                    self._log_outcome(proposal, applied=False, reason="apply_failed")

            except Exception as exc:
                log.warning("EvoLoop proposal error (skipping): %s", exc)
                result["skipped"] += 1

        log.info(
            "EvoLoop cycle done — proposed=%d applied=%d skipped=%d",
            result["patches_proposed"],
            result["patches_applied"],
            result["skipped"],
        )
        return result

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _violations_to_proposals(self, clusters: list[dict]) -> list[dict]:
        """Convert violation clusters into actionable patch proposals."""
        proposals = []
        for cluster in clusters[:5]:          # cap at 5 proposals per cycle
            action = cluster.get("action", "")
            target = cluster.get("target", "")
            actor = cluster.get("actor", "")
            count = cluster.get("occurrence_count", 0)

            if not action or not actor:
                continue

            proposal = {
                "type": "defensive_barrier",
                "target": target or f"actor:{actor}",
                "change": f"Inject barrier for action='{action}' by actor='{actor}' (seen {count}×)",
                "actor": actor,
                "action": action,
                "occurrence_count": count,
                "rule_id": cluster.get("rule_id", "auto"),
                "_cluster": cluster,
            }
            proposals.append(proposal)

        return proposals

    def _validate_with_governor(self, proposal: dict, governor: Any) -> bool:
        """Run proposal through the Governor gate.  Returns True if permitted."""
        if governor is None:
            # No governor available — skip validation, do NOT auto-apply
            log.warning("EvoLoop: governor not set — skipping proposal (safety gate)")
            return False

        try:
            # Build a minimal ActionIntent for the governor
            try:
                from governance.in_situ_governor import ActionIntent
            except ImportError:
                try:
                    from unified_models import ActionIntent  # type: ignore[import]
                except ImportError:
                    log.warning("EvoLoop: cannot import ActionIntent — skipping governor check")
                    return False

            intent = ActionIntent(
                operation="create",
                target_path=f"07-memory/05-knowledge/patterns/{proposal['type']}",
                target_layer=7,   # L7 — memory / knowledge layer
                reversible=True,
            )
            status = governor.pre_action_intercept(intent, actor_layer=5)

            # ActionStatus.PERMITTED is truthy-enough; anything else → reject
            permitted = str(status).endswith("PERMITTED")
            if not permitted:
                log.info("EvoLoop governor returned %s for proposal — skipping", status)
            return permitted

        except Exception as exc:
            # GovernanceViolation or unexpected error → never apply
            log.warning("EvoLoop governor validation raised: %s — skipping", exc)
            return False

    def _apply_patch(self, proposal: dict, gene_master: Any) -> bool:
        """Apply a validated patch via gene_master. Returns True if applied."""
        if gene_master is None:
            # No gene_master — record the validated patch to disk only
            log.info("EvoLoop _apply_patch: gene_master not set — patch logged but not applied")
            return False

        try:
            # Prefer AutoRfcGenerator if reachable through gene_master or standalone
            from governance.evo_engine import AutoRfcGenerator

            # gene_master may expose a registry or memory attribute
            registry = getattr(gene_master, "registry", None)
            if registry is None:
                log.info("EvoLoop _apply_patch: gene_master has no .registry — patch logged only")
                return False

            rfc_gen = AutoRfcGenerator(registry)
            threat = proposal.get("threat") or {
                "actor": proposal.get("actor", "unknown"),
                "action": proposal.get("action", "unknown"),
                "target": proposal.get("target", "unknown"),
                "level": "MEDIUM",
            }
            gene_id = rfc_gen.generate_defensive_gene(threat)
            log.info("EvoLoop applied patch → gene_id=%s", gene_id)
            return True

        except Exception as exc:
            log.warning("EvoLoop _apply_patch failed: %s", exc)
            return False

    def _log_outcome(self, proposal: dict, applied: bool, reason: str = "ok") -> None:
        """Record outcome to 07-memory/05-knowledge/patterns/evo_patch_<timestamp>.json"""
        ts = int(time.time())
        patch_path = PATTERNS_DIR / f"evo_patch_{ts}.json"
        payload = {
            "timestamp": ts,
            "applied": applied,
            "reason": reason,
            "proposal": {k: v for k, v in proposal.items() if k != "_cluster"},
        }
        try:
            patch_path.write_text(json.dumps(payload, indent=2, default=str))
            log.debug("EvoLoop logged outcome → %s", patch_path.name)
        except Exception as exc:
            log.warning("EvoLoop _log_outcome write failed: %s", exc)
