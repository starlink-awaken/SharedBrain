"""
---
Type: Organ
Status: ACTIVE
Version: 0.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: "[!!] AUTO_ADDED_METADATA"
Summary: 'Auto-added metadata for organs/D-Genesis/organs/evolution_forge.py'
Tags:
- auto-metadata
---
"""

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
import queue
import sqlite3
import threading

logger = logging.getLogger("bos.genesis.forge")


class AsyncWriteQueue:
    """
    Phase 1 Fix: The Excretion Queue.
    Serializes mass SQLite writes during evolutionary death-waves to prevent 'database is locked'.
    """

    def __init__(self, db_path):
        self.db_path = db_path
        self.q = queue.Queue()
        self._running = True
        self.worker = threading.Thread(
            target=self._batch_writer, daemon=True, name="ExcretionQueue"
        )
        self.worker.start()

    def submit(self, msg_id, source, content, consumed_eu, roi):
        # Push to memory instantly (nanoseconds)
        self.q.put((msg_id, source, content, consumed_eu, roi))

    def _batch_writer(self):
        while self._running:
            batch = []
            try:
                # Block until at least one item arrives
                item = self.q.get(timeout=1.0)
                batch.append(item)
                # Drain the queue of anything else that arrived while we slept
                while not self.q.empty():
                    try:
                        batch.append(self.q.get_nowait())
                    except queue.Empty:
                        break
            except queue.Empty:
                continue

            if batch:
                self._flush_batch(batch)

    def _flush_batch(self, batch):
        import datetime

        try:
            conn = sqlite3.connect(self.db_path, timeout=30.0)
            conn.execute("PRAGMA journal_mode=WAL")
            cursor = conn.cursor()

            # Use transaction to lock once for the whole batch
            conn.execute("BEGIN EXCLUSIVE")

            for msg_id, source, _content, consumed_eu, roi in batch:
                # 1. Update message record
                cursor.execute(
                    "UPDATE messages SET energy_consumed=?, roi_score=? WHERE id=?",
                    (consumed_eu, roi, msg_id),
                )

                # 2. Update Node historical metrics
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
                new_avg = (
                    (avg_roi * lifetime_energy + roi * consumed_eu) / new_lifetime
                    if new_lifetime > 0
                    else roi
                )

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

                # 3. Write to CSV Audit Log
                csv_path = os.path.join(os.path.dirname(__file__), "..", "data", "roi_history.csv")
                write_header = not os.path.exists(csv_path)
                with open(csv_path, "a") as csv_file:
                    if write_header:
                        csv_file.write("timestamp,msg_id,role_name,consumed_eu,roi_score\n")
                    timestamp = datetime.datetime.now().isoformat()
                    csv_file.write(f"{timestamp},{msg_id},{source},{consumed_eu},{roi}\n")

            conn.commit()
            conn.close()
            logger.debug(
                f"🗄️ [D-Genesis] Successfully flushed batch of {len(batch)} evolutionary metrics to SQLite."
            )

        except Exception as e:
            logger.error(f"❌ [D-Genesis] Batch write failed: {e}")
            try:
                conn.rollback()
                conn.close()
            except Exception:
                pass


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
        # Initialize the singleton async writer
        self.writer_queue = AsyncWriteQueue(self.db_path)

    def _calculate_roi(self, content: str, consumed_eu: float) -> float:
        """
        Phase 4 Fix: Graph Progression Metrics.
        ROI = (W1 * Graph_Yield) / EU
        """
        if "EXECUTION FAILED" in content or "StarvationError" in content:
            return 0.0

        # Analyze the payload for tangible progression
        base_value = 10.0

        # 1. Did it produce structured JSON output? (Bonus for parseability)
        if "{" in content and "}" in content:
            base_value += 20.0

        # 2. Did it generate AST nodes? (Bonus for physical code)
        if "def " in content or "class " in content or "import " in content:
            base_value += 30.0

        # 3. Did it explicitly clear dependencies or pass tests?
        if "✅" in content or "success" in content.lower():
            base_value += 40.0

        if consumed_eu <= 0:
            consumed_eu = 0.5  # Min floor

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
