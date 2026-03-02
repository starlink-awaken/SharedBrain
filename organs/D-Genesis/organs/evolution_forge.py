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
        self.roles_dir = os.path.abspath(
            os.path.join(
                os.path.dirname(__file__),
                "..",
                "..",
                "..",
                "nucleus",
                "Z-Spore",
                "archetypes",
                "roles",
            )
        )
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

        base_value = 100.0  # Base utility points

        # Penalize slightly for excessive EU usage
        if consumed_eu <= 0:
            consumed_eu = 1.0  # Prevent division by zero

        roi = base_value / consumed_eu
        return round(roi, 2)

    def evaluate_and_update_roster(
        self, msg_id: str, source: str, content: str, consumed_eu: float
    ):
        roi = self._calculate_roi(content, consumed_eu)
        logger.info(
            f"🧬 [D-Genesis] Evaluated Task {msg_id} from {source}. Consumed: {consumed_eu} EU. ROI: {roi}"
        )

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            # [PATCH-05] Decouple evolutionary metrics from transient node ID
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS evolution_metrics (
                    role_name TEXT PRIMARY KEY,
                    lifetime_energy REAL DEFAULT 0.0,
                    average_roi REAL DEFAULT 0.0,
                    task_count INTEGER DEFAULT 0
                )
            """
            )

            # Use the source (which is the Role Name like 'On-Demand Coder') as the primary key
            cursor.execute(
                "SELECT lifetime_energy, average_roi, task_count FROM evolution_metrics WHERE role_name=?",
                (source,),
            )
            row = cursor.fetchone()

            if row:
                lifetime_energy, avg_roi, task_count = row
            else:
                lifetime_energy, avg_roi, task_count = 0.0, 0.0, 0

            new_lifetime = lifetime_energy + consumed_eu
            new_task_count = task_count + 1

            if new_lifetime > 0:
                new_avg = (avg_roi * lifetime_energy + roi * consumed_eu) / new_lifetime
            else:
                new_avg = roi

            cursor.execute(
                """
                INSERT INTO evolution_metrics (role_name, lifetime_energy, average_roi, task_count)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(role_name) DO UPDATE SET
                lifetime_energy=excluded.lifetime_energy,
                average_roi=excluded.average_roi,
                task_count=excluded.task_count
            """,
                (source, new_lifetime, round(new_avg, 2), new_task_count),
            )

            # [PATCH-07] Persist ROI to a permanent CSV ledger
            csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "roi_history.csv")
            os.makedirs(os.path.dirname(csv_path), exist_ok=True)
            import datetime

            timestamp = datetime.datetime.now().isoformat()

            write_header = not os.path.exists(csv_path)
            with open(csv_path, "a") as csv_file:
                if write_header:
                    csv_file.write("timestamp,msg_id,role_name,consumed_eu,roi_score\n")
                csv_file.write(f"{timestamp},{msg_id},{source},{consumed_eu},{roi}\n")

            # Crystallization Check
            if "On-Demand" in source and new_avg > 50.0 and new_lifetime > 20.0:
                self._crystallize_role(source, new_avg)

            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Failed to evaluate evolution: {e}")

    def _crystallize_role(self, role_name: str, avg_roi: float):
        """
        Writes the highly successful temporary role to the genetic pool (Z-Spore).
        """
        safe_name = role_name.lower().replace(" ", "_").replace("-", "_")
        file_path = os.path.join(self.roles_dir, f"{safe_name}.md")

        if os.path.exists(file_path):
            return  # Already crystallized

        logger.warning(
            f"💎 [D-Genesis] EVOLUTION TRIGGERED! Crystallizing '{role_name}' to Z-Spore (ROI: {avg_roi})"
        )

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
        with open(file_path, "w") as f:
            f.write(content)


# Singleton for use in orchestrator
global_forge = EvolutionForge()
