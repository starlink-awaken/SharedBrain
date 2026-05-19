from __future__ import annotations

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
# Test Semantic Orchestrator Vision ≡ Test
# 内涵 ≝ {Test, Semantic, Orchestrator, Vision}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestSemanticOrchestratorVision)}
# 功能 ⊢ {Test_Semantic, Semantic_Orchestrator, Orchestrator_Init}
# =============================================================================
import os
import sqlite3
import tempfile
import unittest
import unittest.mock

from organs.D_Execution.organs.intent_particle import VisionParticle
from organs.D_Execution.organs.semantic_orchestrator import SemanticOrchestrator


class TestSemanticOrchestratorVision(unittest.TestCase):
    def setUp(self):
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

        self.orchestrator = SemanticOrchestrator(db_path=self.db_path)
        # Disable MetabolicLock for unit tests — lock validation requires live economy context.
        if hasattr(self.orchestrator, "lock"):
            self.orchestrator.lock = None
        if hasattr(self.orchestrator, "digestor") and hasattr(self.orchestrator.digestor, "lock"):
            self.orchestrator.digestor.lock = None

        # Disable MetaEvolveEngine so vision decomposition uses the deterministic Symphony fallback.
        self._meta_engine_patcher = unittest.mock.patch(
            "organs.D_Execution.organs.intent_digestor._MetaEngineClass",
            None,
        )
        self._meta_engine_patcher.start()
        self.addCleanup(self._meta_engine_patcher.stop)

        # mock CapabilityMatcher to return a dummy worker
        class MockWorker:
            def __init__(self, wid, caps):
                self.worker_id = wid
                self.capabilities = caps

        class MockMatcher:
            def match_from_registry(self, hint):
                if "architect" in hint:
                    return MockWorker("W-ARCH-001", ["architect", "system_design"])
                elif "coding" in hint or "code.implementation" in hint or "engineering" in hint:
                    return MockWorker("W-DEV-001", ["coding", "python"])
                else:
                    return MockWorker("W-GEN-001", ["general"])

        self.orchestrator._matcher = MockMatcher()

    def tearDown(self):
        self.test_dir.cleanup()

    def test_decompose_vision_particle(self):
        vp = VisionParticle(
            intent="Build B-OS Kernel",
            vision_domain="core_system",
            context_snapshot={"metabolic_strategy": "NONE"},
            estimated_eu=50.0,
        )

        # Need to insert the vision particle into DB first
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO metabolic_particles (id, intent, stage, estimated_eu) VALUES (?, ?, ?, ?)",
            (vp.id, vp.intent, vp.stage.value, vp.estimated_eu),
        )
        conn.commit()
        conn.close()

        # Patch MetabolicLock to None so the internal IntentDigestor skips lock validation
        with unittest.mock.patch("organs.D_Execution.organs.intent_digestor.MetabolicLock", None):
            particles = self.orchestrator.decompose_vision_particle(vp)

        self.assertEqual(len(particles), 4, "Should decompose to 4 deterministic symphony tasks")

        # Find scaffolding task
        scaffolding_p = next(p for p in particles if "[Scaffolding]" in p.intent)
        self.assertEqual(scaffolding_p.assigned_worker, "W-ARCH-001")

        # Find implementation task
        impl_p = next(p for p in particles if "[Implementation]" in p.intent)
        self.assertEqual(impl_p.assigned_worker, "W-DEV-001")


if __name__ == "__main__":
    unittest.main()
