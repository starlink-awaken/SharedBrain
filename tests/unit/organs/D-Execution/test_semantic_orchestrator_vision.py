import os
import sys
import unittest
from pathlib import Path
import tempfile
import sqlite3

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from semantic_orchestrator import SemanticOrchestrator
from intent_particle import VisionParticle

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
        
        # mock CapabilityMatcher to return a dummy worker
        class MockWorker:
            def __init__(self, wid, caps):
                self.worker_id = wid
                self.capabilities = caps
                
        class MockMatcher:
            def match_from_registry(self, hint):
                if "architect" in hint:
                    return MockWorker("W-ARCH-001", ["architect", "system_design"])
                elif "coding" in hint:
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
        
        particles = self.orchestrator.decompose_vision_particle(vp)
        
        self.assertTrue(len(particles) > 0, "Should decompose to symphony tasks")
        
        # Find scaffolding task
        scaffolding_p = next(p for p in particles if "[Scaffolding]" in p.intent)
        self.assertEqual(scaffolding_p.assigned_worker, "W-ARCH-001")
        
        # Find implementation task
        impl_p = next(p for p in particles if "[Implementation]" in p.intent)
        self.assertEqual(impl_p.assigned_worker, "W-DEV-001")

if __name__ == "__main__":
    unittest.main()
