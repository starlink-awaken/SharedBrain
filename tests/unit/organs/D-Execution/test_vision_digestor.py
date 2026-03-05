import os
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from intent_digestor import IntentDigestor
from intent_particle import VisionParticle


class TestVisionDigestor(unittest.TestCase):
    def setUp(self):
        # We use memory db for tests, but we need to create the table first as IntentDigestor expects it
        self.test_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.test_dir.name, "test.db")
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """CREATE TABLE IF NOT EXISTS metabolic_particles (
                id TEXT PRIMARY KEY,
                parent_id TEXT,
                root_id TEXT,
                intent TEXT,
                stage TEXT,
                birth_time REAL,
                assignment_time REAL,
                completion_time REAL,
                estimated_eu REAL,
                actual_eu REAL,
                expected_nectar REAL,
                required_capabilities TEXT,
                retry_count INTEGER,
                max_retries INTEGER,
                created_at REAL,
                symphony_phase INTEGER,
                priority INTEGER,
                dependencies TEXT,
                payload TEXT,
                output TEXT,
                error_log TEXT
            )"""
        )
        conn.commit()
        conn.close()

        self.digestor = IntentDigestor(db_path=self.db_path)

    def tearDown(self):
        self.test_dir.cleanup()

    def test_vision_digestion_flow(self):
        vp = VisionParticle(
            intent="Build B-OS Kernel",
            vision_domain="core_system",
            context_snapshot={"metabolic_strategy": "NONE"},
            estimated_eu=50.0,
        )

        # Need to insert the vision particle into DB first so that digest() can update its stage
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO metabolic_particles (id, intent, stage, estimated_eu) VALUES (?, ?, ?, ?)",
            (vp.id, vp.intent, vp.stage.value, vp.estimated_eu),
        )
        conn.commit()
        conn.close()

        particles = self.digestor.digest(vp)

        self.assertEqual(
            len(particles), 3, "Vision should be decomposed into 3 standard lifecycle particles"
        )

        arch, impl, test = particles

        # Check intents generated correctly
        self.assertIn("Architecture Design", arch.intent)
        self.assertIn("Core Implementation", impl.intent)
        self.assertIn("Validation & Acceptance", test.intent)

        # Check topology
        self.assertEqual(arch.parent_id, vp.id)
        self.assertIn(arch.id, impl.dependencies)
        self.assertIn(impl.id, test.dependencies)

        # Check EU allocation
        self.assertEqual(arch.estimated_eu, 15.0)  # 0.3 * 50
        self.assertEqual(impl.estimated_eu, 25.0)  # 0.5 * 50
        self.assertEqual(test.estimated_eu, 10.0)  # 0.2 * 50

        # Check required capabilities inheritance
        self.assertIn("architect", arch.required_capabilities)


if __name__ == "__main__":
    unittest.main()
