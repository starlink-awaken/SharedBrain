from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Version: 0.0.0
Owner: '@Forge'
Layer: L3
Summary: 'Unit tests for PluginRegistry and BosPlugin'
Tags: [plugin, registry, test]
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Plugin Registry ≡ Test
# 内涵 ≝ {Test, Plugin, Registry}
# 外延 ≝ {e | e ∈ D-Execution ∧ implements(e, TestPluginRegistry)}
# 功能 ⊢ {Test_Plugin, Plugin_Registry, Registry_Init}
# =============================================================================



import shutil
import tempfile
import unittest

from organs.D_Execution.organs.plugin_base import BosPlugin, PluginState
from organs.D_Execution.organs.plugin_registry import PluginRegistry


class MockPlugin(BosPlugin):
    plugin_id = "mock-plugin"
    plugin_version = "1.0.0"

    def __init__(self):
        super().__init__()
        self.activate_called = False
        self.deactivate_called = False

    def _on_activate(self):
        self.activate_called = True
        return True

    def _on_deactivate(self):
        self.deactivate_called = True
        return True


class TestPluginRegistry(unittest.TestCase):
    def setUp(self):
        self.registry = PluginRegistry()
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.test_dir)

    def test_register_and_get(self):
        self.registry.register("p1", MockPlugin, {})
        instance = self.registry.get("p1")
        self.assertIsNotNone(instance)
        self.assertIsInstance(instance, MockPlugin)

    def test_lifecycle(self):
        self.registry.register("p1", MockPlugin, {})
        self.assertTrue(self.registry.activate("p1"))
        p = self.registry.get("p1")
        self.assertTrue(p.activate_called)
        self.assertEqual(p.state, PluginState.ACTIVE)

        self.assertTrue(self.registry.deactivate("p1"))
        self.assertTrue(p.deactivate_called)
        self.assertEqual(p.state, PluginState.INACTIVE)

    def test_list_plugins(self):
        self.registry.register("p1", MockPlugin, {"tags": ["t1"]})
        plugins = self.registry.list_plugins()
        self.assertEqual(len(plugins), 1)
        self.assertEqual(plugins[0]["plugin_id"], "p1")


if __name__ == "__main__":
    unittest.main()
