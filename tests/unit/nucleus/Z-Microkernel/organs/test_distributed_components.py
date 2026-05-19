from __future__ import annotations

#!/usr/bin/env python3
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
# Test Distributed Components ≡ Test
# 内涵 ≝ {Test, Distributed, Components}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestDistributedComponents)}
# 功能 ⊢ {Test_Distributed, Distributed_Components, Components_Init}
# =============================================================================

"""
Tests for distributed components:
- PersistentRateLimiter
- DistributedMessageJanitor
- Integration with bridge
"""

import os
import unittest
from pathlib import Path

import pytest

# Setup paths
BOS_ROOT = str(Path(__file__).parent.parent.parent.parent.parent)

from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import agent_send_envelope
from nucleus.Z_Spore.interfaces.rate_limiter import register_rate_limiter
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
from organs.D_Execution.organs.distributed_message_janitor import DistributedMessageJanitor
from organs.D_Immunity.organs.persistent_rate_limiter import (
    PersistentRateLimiter,
    RateLimitConfig,
)


@pytest.fixture(autouse=True)
def _set_bos_root(monkeypatch):
    monkeypatch.setenv("BOS_ROOT", BOS_ROOT)


class TestPersistentRateLimiter(unittest.TestCase):
    """Test PersistentRateLimiter functionality"""

    def setUp(self):
        """Create fresh rate limiter for each test"""
        self.limiter = PersistentRateLimiter(db_path=":memory:")
        self.config = RateLimitConfig(requests_per_window=5, window_seconds=60)

    def test_basic_limit(self):
        """Test basic rate limiting"""
        source = "test_source"

        # Should allow first 5 requests
        for i in range(5):
            allowed, info = self.limiter.check_limit(source, config=self.config)
            self.assertTrue(allowed, f"Request {i + 1} should be allowed")

        # 6th request should be denied
        allowed, info = self.limiter.check_limit(source, config=self.config)
        self.assertFalse(allowed, "6th request should be denied")
        self.assertEqual(info["reason"], "source_rate_limited")

    def test_target_limit(self):
        """Test target-based rate limiting"""
        source = "test_source"
        target = "test_target"

        # Target limit is 2x source limit = 10
        # But we are also limited by source limit (5)
        # So we can only make 5 requests from same source
        for i in range(5):
            allowed, info = self.limiter.check_limit(source, target=target, config=self.config)
            self.assertTrue(allowed, f"Request {i + 1} should be allowed")

        # 6th request should be denied due to source limit
        allowed, info = self.limiter.check_limit(source, target=target, config=self.config)
        self.assertFalse(allowed, "6th request should be denied (source limit)")
        self.assertEqual(info["reason"], "source_rate_limited")

    def test_stats(self):
        """Test statistics collection"""
        source = "stats_test"

        # Make some requests
        for _ in range(3):
            self.limiter.check_limit(source, config=self.config)

        stats = self.limiter.get_stats(source)
        self.assertEqual(stats["source_recent"], 3)
        self.assertIn("top_sources", stats)


class TestDistributedMessageJanitor(unittest.TestCase):
    """Test DistributedMessageJanitor functionality"""

    def setUp(self):
        """Set up test environment"""
        # Use temp directory for test DB
        os.environ["BOS_ROUTER_DB"] = "/tmp/test_janitor_messages.db"

        # Create fresh janitor
        self.janitor = DistributedMessageJanitor(interval_seconds=1)

    def tearDown(self):
        """Clean up"""
        self.janitor.stop()
        # Clean up test DB
        if os.path.exists("/tmp/test_janitor_messages.db"):
            os.remove("/tmp/test_janitor_messages.db")
        os.environ.pop("BOS_ROUTER_DB", None)

    def test_leader_election(self):
        """Test leader election mechanism"""
        # Create two janitor instances with DIFFERENT IDs
        # (Mocking os.getpid/thread.ident is hard, so we manually set instance_id if possible
        # or rely on them running in same process but being different objects)

        janitor1 = DistributedMessageJanitor(interval_seconds=1)
        # Ensure unique instance ID for test
        janitor1._instance_id = "janitor_1"

        janitor2 = DistributedMessageJanitor(interval_seconds=1)
        janitor2._instance_id = "janitor_2"

        # Ensure coordination table exists
        janitor1._ensure_coordination_table()

        # Janitor 1 tries to become leader
        success1 = janitor1._try_acquire_leadership()

        # Janitor 2 tries to become leader
        success2 = janitor2._try_acquire_leadership()

        # Only one should succeed
        self.assertTrue(
            (success1 and not success2) or (not success1 and success2),
            f"Only one janitor should be leader (J1:{success1}, J2:{success2})",
        )

        self.assertTrue(
            (janitor1._is_leader and not janitor2._is_leader)
            or (not janitor1._is_leader and janitor2._is_leader),
            "Internal state should reflect leadership",
        )

        # Cleanup
        if janitor1._is_leader:
            janitor1._release_leadership()
        if janitor2._is_leader:
            janitor2._release_leadership()

    def test_leadership_renewal(self):
        """Test leader lease renewal"""
        # Become leader
        self.janitor._try_acquire_leadership()

        if self.janitor._is_leader:
            # Should be able to renew
            renewed = self.janitor._renew_leadership()
            self.assertTrue(renewed, "Should renew leadership")

            # Release
            self.janitor._release_leadership()
            self.assertFalse(self.janitor._is_leader)


class TestIntegration(unittest.TestCase):
    """Integration tests"""

    def setUp(self) -> None:
        import tempfile

        import nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge as _bridge
        import nucleus.Z_Spore.interfaces.rate_limiter as _rl_mod

        _rl_mod._registry = None

        # Isolate bridge DB to a temp file so tests are not affected by any
        # corruption or state in the shared production data/db/core/messages.db.
        self._bridge = _bridge
        self._orig_db_path = _bridge.DB_PATH
        self._tmp_db = tempfile.mktemp(suffix=".db")
        _bridge.DB_PATH = self._tmp_db
        _bridge._ensure_db()

    def tearDown(self) -> None:
        import nucleus.Z_Spore.interfaces.rate_limiter as _rl_mod

        _rl_mod._registry = None

        self._bridge.DB_PATH = self._orig_db_path
        if os.path.exists(self._tmp_db):
            os.remove(self._tmp_db)

    def test_bridge_with_limiter(self):
        """Test bridge integration with rate limiter"""
        # Register a limiter so the bridge doesn't reject the send
        register_rate_limiter(PersistentRateLimiter(db_path=":memory:"))

        # Create envelope
        envelope = MessageEnvelope(
            source="test_integration",
            target="test_target",
            type="COMMAND",
            payload={"content": "test"},
            eu_budget=10.0,
        )

        # Should send successfully
        msg_id = agent_send_envelope(envelope)
        self.assertIsNotNone(msg_id, "Should return message ID")


if __name__ == "__main__":
    unittest.main(verbosity=2)
