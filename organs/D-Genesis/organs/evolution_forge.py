
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Genesis_Organ ≡ Evolution_Engine
# 内涵 ≝ {Evolve, Create, Transform}
# 外延 ≝ {g | g ∈ D-Genesis ∧ evolves(g, System)}
# 功能 ⊢ {EvolveSystem, CreateComponents, TransformStructure}
# =============================================================================

"""
D-Genesis: Evolution Forge
Implements deterministic ROI scoring and Bayesian crystallization of dynamic roles.
"""
import logging
import os
import sqlite3

logger = logging.getLogger("bos.genesis.forge")

class EvolutionForge:
    def __init__(self):
        self.db_path = os.path.expanduser("~/.bos-mcp/messages.db")
        self.roles_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', 'nucleus', 'Z-Spore', 'archetypes', 'roles'))
        os.makedirs(self.roles_dir, exist_ok=True)

    def _calculate_roi(self, content: str, consumed_eu: float) -> float:
        """
        Deterministic Heuristics for ROI calculation.
        Instead of asking an LLM to score, we use hard proxies.
        (In a real setup, this would parse test outputs or lint results).
        For this prototype, if it didn't fail and consumed EU, we give a base score.
        """
        if "EXECUTION FAILED" in content or "StarvationError" in content:
            return 0.0

        base_value = 100.0 # Base utility points

        # Penalize slightly for excessive EU usage
        if consumed_eu <= 0:
            consumed_eu = 1.0 # Prevent division by zero

        roi = base_value / consumed_eu
        return round(roi, 2)

    def evaluate_and_update_roster(self, msg_id: str, source: str, content: str, consumed_eu: float):
        """
        Updates the ROI for the worker and checks if a dynamic role should be crystallized.
        """
        roi = self._calculate_roi(content, consumed_eu)
        logger.info(f"🧬 [D-Genesis] Evaluated Task {msg_id} from {source}. Consumed: {consumed_eu} EU. ROI: {roi}")

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # 1. Update the message record
            cursor.execute("UPDATE messages SET energy_consumed=?, roi_score=? WHERE id=?",
                           (consumed_eu, roi, msg_id))

            # 2. Update the Node's historical performance (Bayesian approximation)
            # We track lifetime_energy and average_roi
            cursor.execute("SELECT role, node_type, lifetime_energy, average_roi FROM nodes WHERE id=?", (source,))
            row = cursor.fetchone()
            if row:
                role, node_type, lifetime_energy, avg_roi = row
                new_lifetime = lifetime_energy + consumed_eu

                # Moving average
                if lifetime_energy == 0:
                    new_avg = roi
                else:
                    new_avg = (avg_roi * lifetime_energy + roi * consumed_eu) / new_lifetime

                cursor.execute("UPDATE nodes SET lifetime_energy=?, average_roi=? WHERE id=?",
                               (new_lifetime, round(new_avg, 2), source))

                # 3. Crystallization Check
                # If it's an "On-Demand" or dynamic role, and it has proven highly effective
                if node_type == 'passive' and "On-Demand" in role and new_avg > 50.0 and new_lifetime > 20.0:
                    self._crystallize_role(role, new_avg)

            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Failed to evaluate evolution: {e}")

    def _crystallize_role(self, role_name: str, avg_roi: float):
        """
        Writes the highly successful temporary role to the genetic pool (Z-Spore).
        """
        safe_name = role_name.lower().replace(' ', '_').replace('-', '_')
        file_path = os.path.join(self.roles_dir, f"{safe_name}.md")

        if os.path.exists(file_path):
            return # Already crystallized

        logger.warning(f"💎 [D-Genesis] EVOLUTION TRIGGERED! Crystallizing '{role_name}' to Z-Spore (ROI: {avg_roi})")

        content = f"""---
name: {role_name}
type: Crystallized Role
roi_score: {avg_roi}
---

# Identity
You are {role_name}, a high-performing agent crystallized from Swarm dynamics.

# Core Directive
You have proven yourself highly efficient in the D-Economy framework. Maintain high ROI output.
"""
        with open(file_path, 'w') as f:
            f.write(content)

# Singleton for use in orchestrator
global_forge = EvolutionForge()
