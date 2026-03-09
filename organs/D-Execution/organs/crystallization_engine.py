import json
import logging
import os
from datetime import datetime, timezone
from typing import Any

try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:  # pragma: no cover
    try:
        from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
    except ImportError:
        from base_membrane import BaseMembrane


"""
---
Type: Infrastructure
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L0-L2
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for nucleus/Z-Microkernel/organs/crystallization_engine.py'
Tags:
- auto-metadata
Authority: organs/D-Execution/AGENTS.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Crystallization Engine ≡ Engine
# 内涵 ≝ {Crystallization, Engine}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, CrystallizationEngine)}
# 功能 ⊢ {Crystallization_Engine, Init_Crystallization, Validate_Engine}
# =============================================================================


_log = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Scoring weight constants (must sum to 1.0)
# ---------------------------------------------------------------------------
_W_ACCURACY = 0.40
_W_SPEED = 0.20
_W_COLLABORATION = 0.25
_W_CREATIVITY = 0.15

_DEFAULT_ROLES_PATH = "nucleus/Z-Spore/archetypes/roles/cambrian_generation/"


class CrystallizationEngine(BaseMembrane):
    """
    Evaluates agent performance and permanently crystallizes high-quality
    agents into role files that propagate archetypes through the swarm.

    omega_threshold: minimum score (0.0–1.0) required for crystallization.
    """

    def __init__(
        self,
        omega_threshold: float = 0.85,
        roles_path: str | None = None,
    ) -> None:
        super().__init__(metadata_path="organs/D-Execution/organs/crystallization_engine.py")
        self.omega_threshold = omega_threshold
        self.roles_path: str = roles_path if roles_path is not None else _DEFAULT_ROLES_PATH
        os.makedirs(self.roles_path, exist_ok=True)
        _log.info(
            "CrystallizationEngine initialized — threshold=%.2f roles_path=%s",
            self.omega_threshold,
            self.roles_path,
        )

    # ------------------------------------------------------------------
    # Scoring rubric
    # ------------------------------------------------------------------

    def score_agent(self, performance_data: dict[str, Any]) -> float:
        """
        Compute omega_score from performance metrics.

        Expected keys (all 0.0–1.0): accuracy, speed, collaboration, creativity.
        Missing keys default to 0.0.
        """
        accuracy = float(performance_data.get("accuracy", 0.0))
        speed = float(performance_data.get("speed", 0.0))
        collaboration = float(performance_data.get("collaboration", 0.0))
        creativity = float(performance_data.get("creativity", 0.0))

        omega = (
            accuracy * _W_ACCURACY
            + speed * _W_SPEED
            + collaboration * _W_COLLABORATION
            + creativity * _W_CREATIVITY
        )
        return round(min(1.0, max(0.0, omega)), 6)

    # ------------------------------------------------------------------
    # Crystallization decision
    # ------------------------------------------------------------------

    def should_crystallize(self, omega_score: float) -> bool:
        """Return True if omega_score meets or exceeds the threshold."""
        return omega_score >= self.omega_threshold

    # ------------------------------------------------------------------
    # Role permanence
    # ------------------------------------------------------------------

    def crystallize(
        self,
        agent_id: str,
        performance_data: dict[str, Any],
        persona: str,
    ) -> dict[str, Any]:
        """
        Attempt to crystallize an agent into a permanent role file.

        Returns:
            {
                "crystallized": bool,
                "omega_score": float,
                "role_file": str | None,
                "reason": str,
            }
        """
        omega_score = self.score_agent(performance_data)

        if not self.should_crystallize(omega_score):
            return {
                "crystallized": False,
                "omega_score": omega_score,
                "role_file": None,
                "reason": (
                    f"omega_score {omega_score:.4f} below threshold {self.omega_threshold:.4f}"
                ),
            }

        # Determine archetype from performance profile
        archetype = self._derive_archetype(performance_data)
        capabilities: list[str] = performance_data.get("capabilities", [])

        role_record: dict[str, Any] = {
            "agent_id": agent_id,
            "persona": persona,
            "omega_score": omega_score,
            "crystallized_at": datetime.now(tz=timezone.utc).isoformat(),
            "capabilities": capabilities,
            "archetype": archetype,
        }

        safe_id = agent_id.replace("/", "_").replace(":", "_")
        role_filename = f"{safe_id}_crystal.json"
        role_file = os.path.join(self.roles_path, role_filename)

        with open(role_file, "w", encoding="utf-8") as fh:
            json.dump(role_record, fh, indent=2, ensure_ascii=False)

        _log.info(
            "[CrystallizationEngine] Crystallized agent %s → %s (ω=%.4f)",
            agent_id,
            role_file,
            omega_score,
        )
        return {
            "crystallized": True,
            "omega_score": omega_score,
            "role_file": role_file,
            "reason": f"omega_score {omega_score:.4f} exceeds threshold {self.omega_threshold:.4f}",
        }

    # ------------------------------------------------------------------
    # Archetype propagation
    # ------------------------------------------------------------------

    def propagate_archetype(
        self,
        role_file: str,
        target_spore_dna: dict[str, Any],
    ) -> dict[str, Any]:
        """
        Read a crystallized role file and merge persona + omega_score
        into the target spore DNA dict.

        Returns the updated spore DNA dict.
        """
        with open(role_file, encoding="utf-8") as fh:
            role_data: dict[str, Any] = json.load(fh)

        updated = dict(target_spore_dna)
        updated["persona"] = role_data.get("persona", updated.get("persona", "default"))
        updated["omega_score"] = role_data.get("omega_score", 0.0)
        updated["archetype"] = role_data.get("archetype", "generalist")
        return updated

    # ------------------------------------------------------------------
    # Batch analysis
    # ------------------------------------------------------------------

    def analyze_and_crystallize(
        self,
        agents: list[dict[str, Any]] | None = None,
    ) -> list[dict[str, Any]]:
        """
        Batch crystallization.

        If agents is None: scan roles_path for existing JSON crystals and
        re-evaluate them (backward compatibility).
        If agents is provided: process each agent dict.

        Each agent dict should have:
            agent_id, performance_data, persona
        """
        results: list[dict[str, Any]] = []

        if agents is None:
            # Backward-compat: re-evaluate existing crystal files
            for fname in os.listdir(self.roles_path):
                if not fname.endswith(".json"):
                    continue
                fpath = os.path.join(self.roles_path, fname)
                try:
                    with open(fpath, encoding="utf-8") as fh:
                        existing: dict[str, Any] = json.load(fh)
                    result = self.crystallize(
                        agent_id=existing.get("agent_id", fname),
                        performance_data=existing,
                        persona=existing.get("persona", "default"),
                    )
                    results.append(result)
                except (OSError, json.JSONDecodeError) as exc:
                    _log.warning("[CrystallizationEngine] Skipping %s: %s", fpath, exc)
        else:
            for agent in agents:
                result = self.crystallize(
                    agent_id=agent.get("agent_id", "unknown"),
                    performance_data=agent.get("performance_data", {}),
                    persona=agent.get("persona", "default"),
                )
                results.append(result)

        return results

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _derive_archetype(self, performance_data: dict[str, Any]) -> str:
        """Infer an archetype label from the dominant performance dimension."""
        scores = {
            "executor": float(performance_data.get("speed", 0.0)),
            "analyst": float(performance_data.get("accuracy", 0.0)),
            "collaborator": float(performance_data.get("collaboration", 0.0)),
            "innovator": float(performance_data.get("creativity", 0.0)),
        }
        return max(scores, key=lambda k: scores[k])
