"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Vision Digestor ≡ Test
# 内涵 ≝ {Test, Vision, Digestor}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestVisionDigestor)}
# 功能 ⊢ {Test_Vision, Vision_Digestor, Digestor_Init}
# =============================================================================

import os
import sqlite3
import sys
import tempfile
import unittest
import unittest.mock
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
        # Disable MetabolicLock for unit tests — lock validation requires live economy/energy
        # context that's not available in isolated unit tests.
        self.digestor.lock = None
        # Disable MetaEvolveEngine so vision decomposition uses the deterministic Symphony fallback.
        self._meta_engine_patcher = unittest.mock.patch("intent_digestor._MetaEngineClass", None)
        self._meta_engine_patcher.start()
        self.addCleanup(self._meta_engine_patcher.stop)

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
            len(particles),
            4,
            "Vision should be decomposed into 4 standard Symphony lifecycle particles",
        )

        anchoring, scaffolding, implementation, polishing = particles

        # Check intents generated correctly
        self.assertIn("[Anchoring]", anchoring.intent)
        self.assertIn("[Scaffolding]", scaffolding.intent)
        self.assertIn("[Implementation]", implementation.intent)
        self.assertIn("[Polishing]", polishing.intent)

        # Check topology
        self.assertEqual(anchoring.parent_id, vp.id)
        self.assertEqual(scaffolding.parent_id, vp.id)

        self.assertIn(anchoring.id, scaffolding.dependencies)
        self.assertIn(scaffolding.id, implementation.dependencies)
        self.assertIn(implementation.id, polishing.dependencies)

        # Check required capabilities inheritance
        self.assertIn("vision_analysis", anchoring.required_capabilities)
        self.assertIn("architect", scaffolding.required_capabilities)


if __name__ == "__main__":
    unittest.main()
