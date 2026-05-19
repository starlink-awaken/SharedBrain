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
# Test Fact Graph Node Id Validation ≡ Test
# 内涵 ≝ {Test, Fact, Graph, Node, Id, Validation}
# 外延 ≝ {e | e ∈ D-Memory ∧ implements(e, TestFactGraphNodeIdValidation)}
# 功能 ⊢ {Test_Fact, Fact_Graph, Graph_Init}
# =============================================================================

"""
Test BOS_NODE_ID validation in FactGraph

Tests for node ID uniqueness and format validation.
"""


import os
import tempfile
import unittest
from unittest.mock import patch

from organs.D_Memory.organs.fact_graph import FactGraph, reset_graph


class TestNodeIdValidation(unittest.TestCase):
    """Test BOS_NODE_ID validation logic."""

    def setUp(self):
        """Set up test environment with temporary database."""
        self.test_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.test_dir.name, "fact_graph.db")
        # Reset singleton for each test
        reset_graph()

    def tearDown(self):
        """Clean up test environment."""
        self.test_dir.cleanup()
        reset_graph()

    def test_valid_node_id_alphanumeric(self):
        """Test valid alphanumeric node ID."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "node123"}):
            graph = FactGraph(db_path=self.db_path)
            self.assertTrue(graph._validate_node_id())

    def test_valid_node_id_with_hyphens(self):
        """Test valid node ID with hyphens."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "prod-node-01"}):
            graph = FactGraph(db_path=self.db_path)
            self.assertTrue(graph._validate_node_id())

    def test_valid_node_id_with_uppercase(self):
        """Test valid node ID with uppercase letters."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "PROD-NODE-ALPHA"}):
            graph = FactGraph(db_path=self.db_path)
            self.assertTrue(graph._validate_node_id())

    def test_default_local_node_id(self):
        """Test default 'local' node ID (should warn but not fail)."""
        # Remove BOS_NODE_ID from environment
        env = os.environ.copy()
        env.pop("BOS_NODE_ID", None)
        with patch.dict(os.environ, env, clear=True):
            graph = FactGraph(db_path=self.db_path)
            # Should succeed but with a warning log
            self.assertTrue(graph._validate_node_id())

    def test_invalid_node_id_with_spaces(self):
        """Test invalid node ID containing spaces."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "node 123"}):
            with self.assertRaises(ValueError) as context:
                FactGraph(db_path=self.db_path)
            self.assertIn("Invalid BOS_NODE_ID format", str(context.exception))

    def test_invalid_node_id_with_special_chars(self):
        """Test invalid node ID with special characters."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "node@123#"}):
            with self.assertRaises(ValueError) as context:
                FactGraph(db_path=self.db_path)
            self.assertIn("Invalid BOS_NODE_ID format", str(context.exception))

    def test_valid_node_id_with_underscore(self):
        """Test valid node ID with underscore (common in hostnames)."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "node_123"}):
            graph = FactGraph(db_path=self.db_path)
            self.assertTrue(graph._validate_node_id())

    def test_valid_node_id_with_dots(self):
        """Test valid node ID with dots (FQDN hostnames use dots)."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "node.123.local"}):
            graph = FactGraph(db_path=self.db_path)
            self.assertTrue(graph._validate_node_id())

    def test_invalid_empty_node_id(self):
        """Test empty node ID string."""
        with patch.dict(os.environ, {"BOS_NODE_ID": ""}):
            graph = FactGraph(db_path=self.db_path)
            # Empty string falls back to 'local' default - should warn but not raise
            self.assertTrue(graph._validate_node_id())

    def test_valid_uuid_style_node_id(self):
        """Test node ID in UUID-like format (with hyphens)."""
        with patch.dict(os.environ, {"BOS_NODE_ID": "550e8400-e29b-41d4-a716-446655440000"}):
            graph = FactGraph(db_path=self.db_path)
            self.assertTrue(graph._validate_node_id())


if __name__ == "__main__":
    unittest.main()
