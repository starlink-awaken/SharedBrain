#!/usr/bin/env python3
"""
Tests for distributed components:
- PersistentRateLimiter
- DistributedMessageJanitor
- Integration with bridge
"""

import sys
import os
import time
import unittest
import threading
from pathlib import Path

# Setup paths
sys.path.insert(0, str(Path(__file__).parent.parent / "nucleus" / "Z-Microkernel" / "organs"))

from persistent_rate_limiter import PersistentRateLimiter, RateLimitConfig
from distributed_message_janitor import DistributedMessageJanitor


class TestPersistentRateLimiter(unittest.TestCase):
    """Test PersistentRateLimiter functionality"""
    
    def setUp(self):
        """Create fresh rate limiter for each test"""
        self.limiter = PersistentRateLimiter(db_path=":memory:")
        self.config = RateLimitConfig(
            requests_per_window=5,
            window_seconds=60
        )
    
    def test_basic_limit(self):
        """Test basic rate limiting"""
        source = "test_source"
        
        # Should allow first 5 requests
        for i in range(5):
            allowed, info = self.limiter.check_limit(source, config=self.config)
            self.assertTrue(allowed, f"Request {i+1} should be allowed")
        
        # 6th request should be denied
        allowed, info = self.limiter.check_limit(source, config=self.config)
        self.assertFalse(allowed, "6th request should be denied")
        self.assertEqual(info["reason"], "source_rate_limited")
    
    def test_target_limit(self):
        """Test target-based rate limiting"""
        source = "test_source"
        target = "test_target"
        
        # Target limit is 2x source limit = 10
        for i in range(10):
            allowed, info = self.limiter.check_limit(
                source, target=target, config=self.config
            )
            self.assertTrue(allowed, f"Request {i+1} should be allowed")
        
        # 11th request should be denied (target limit)
        allowed, info = self.limiter.check_limit(
            source="other_source", target=target, config=self.config
        )
        self.assertFalse(allowed, "Should hit target limit")
        self.assertEqual(info["reason"], "target_rate_limited")
    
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
    
    def test_leader_election(self):
        """Test leader election mechanism"""
        # Create two janitor instances
        janitor1 = DistributedMessageJanitor(interval_seconds=1)
        janitor2 = DistributedMessageJanitor(interval_seconds=1)
        
        # Both try to become leader
        result1 = janitor1._try_acquire_leadership()
        result2 = janitor2._try_acquire_leadership()
        
        # Only one should succeed
        self.assertTrue(
            (janitor1._is_leader and not janitor2._is_leader) or
            (not janitor1._is_leader and janitor2._is_leader),
            "Only one janitor should be leader"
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
    
    def test_bridge_with_limiter(self):
        """Test bridge integration with rate limiter"""
        sys.path.insert(0, str(Path(__file__).parent.parent / "nucleus" / "interfaces"))
        from synapse import MessageEnvelope
        
        # Import bridge
        from bos_agent_router_bridge import agent_send_envelope
        
        # Create envelope
        envelope = MessageEnvelope(
            source="test_integration",
            target="test_target",
            type="COMMAND",
            payload={"content": "test"},
            eu_budget=10.0
        )
        
        # Should send successfully
        msg_id = agent_send_envelope(envelope)
        self.assertIsNotNone(msg_id, "Should return message ID")


if __name__ == "__main__":
    unittest.main(verbosity=2)
