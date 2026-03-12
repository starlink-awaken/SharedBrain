"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================
import os
import sys
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Spore/engine"))

from context_compressor import ContextCompressor


class TestContextCompressor(unittest.TestCase):
    def setUp(self):
        self.mock_graph = {
            "metadata": {"version": "3.0.0"},
            "nodes": {
                "node1": {"name": "Node 1", "type": "File", "summary": "Summary 1"},
                "node2": {"name": "Node 2", "type": "Directory", "summary": "Summary 2"},
                "node3": {"name": "Node 3", "type": "File", "summary": "Summary 3"},
            },
            "edges": [
                {"source": "node1", "target": "node2", "type": "contains"},
                {"source": "node2", "target": "node3", "type": "contains"},
            ],
        }
        self.compressor = ContextCompressor(graph=self.mock_graph)

    def test_compress_nodes(self):
        """测试基础节点压缩"""
        nodes = ["node1", "node2"]
        result = self.compressor.compress(nodes)

        self.assertIn("Node 1", result)
        self.assertIn("Summary 1", result)
        self.assertIn("Node 2", result)
        self.assertIn("Summary 2", result)
        self.assertNotIn("Node 3", result)

    def test_expand_and_compress(self):
        """测试关联扩展并压缩"""
        # 从 node1 开始扩展，应该包含 node2
        result = self.compressor.compress(["node1"], depth=1)

        self.assertIn("Node 1", result)
        self.assertIn("Node 2", result)
        self.assertNotIn("Node 3", result)

    def test_format_output(self):
        """测试格式化输出是否紧凑"""
        result = self.compressor.compress(["node1"])
        # 应该是一个紧凑的文本表示
        self.assertTrue(len(result) < 200)
        self.assertTrue(result.startswith("HIFI_CONTEXT"))

    def test_missing_node(self):
        """测试缺失节点的处理"""
        result = self.compressor.compress(["nonexistent"])
        self.assertIn("HIFI_CONTEXT_START", result)
        self.assertIn("HIFI_CONTEXT_END", result)
        self.assertNotIn("nonexistent", result)

    def test_empty_seeds(self):
        """测试空起始节点"""
        result = self.compressor.compress([])
        self.assertEqual(result, "HIFI_CONTEXT_START\nHIFI_CONTEXT_END")

    def test_deep_expansion(self):
        """测试深层扩展"""
        result = self.compressor.compress(["node1"], depth=2)
        self.assertIn("Node 1", result)
        self.assertIn("Node 2", result)
        self.assertIn("Node 3", result)

    def test_invalid_graph_load(self):
        """测试加载非法路径图谱"""
        c = ContextCompressor(graph_path="nonexistent.json")
        self.assertEqual(c.graph, {"nodes": {}, "edges": []})
        self.assertFalse(c.validate_internal_state())


if __name__ == "__main__":
    unittest.main()
