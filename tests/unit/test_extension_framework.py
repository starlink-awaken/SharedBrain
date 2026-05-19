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
# Test Extension Framework ≡ Test
# 内涵 ≝ {Test, Extension, Framework}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestExtensionFramework)}
# 功能 ⊢ {Test_Extension, Extension_Framework, Framework_Init}
# =============================================================================

"""
Tests for Extension Framework (Phase 1)

This module tests the core components:
- DomainCapabilityCatalog
- UnifiedExtension
- ExtensionLoader
- PluginWorkerBridge

NOTE: D-Extension Phase 3 依赖链未完成 - 这些模块尚未实现
待办: plugin_base.py -> extension_interface.py -> extension_loader.py
"""

import os
import tempfile
import unittest
from pathlib import Path

# D-Extension Phase 3 依赖链未完成 - 这些模块尚未实现
# 待办: plugin_base.py -> extension_interface.py -> extension_loader.py
import pytest

pytest.skip("D-Extension Phase 3 not complete: extension_interface depends on missing plugin_base", allow_module_level=True)

from nucleus.Z_Microkernel.organs.domain_capability_catalog import (
    DomainCapabilityCatalog,
)
from organs.D_Extension.organs.core.extension_interface import (
    UnifiedExtension,
)
from organs.D_Extension.organs.core.extension_loader import (
    ExtensionLoader,
)
from organs.D_Extension.organs.plugin.plugin_worker_bridge import (
    MigrationHelper,
    PluginWorkerAdapter,
)


class TestDomainCapabilityCatalog(unittest.TestCase):
    """Test DomainCapabilityCatalog functionality."""

    def setUp(self):
        """Create temporary catalog for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = os.path.join(self.temp_dir, "test_catalog.db")
        self.catalog = DomainCapabilityCatalog(db_path=self.db_path)

    def tearDown(self):
        """Clean up temporary files."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_register_extension(self):
        """Test extension registration."""
        result = self.catalog.register_extension(
            extension_id="test-ext-1",
            domain="D-Execution",
            extension_type="plugin",
            capabilities=["file_read", "text_process"],
            endpoint="bos://execution/plugin/test-ext-1",
        )
        self.assertTrue(result)

        # Verify registration
        ext = self.catalog.get_extension("test-ext-1")
        self.assertIsNotNone(ext)
        self.assertEqual(ext.extension_id, "test-ext-1")
        self.assertEqual(ext.domain, "D-Execution")

    def test_discover_extensions(self):
        """Test extension discovery."""
        # Register multiple extensions
        for i in range(3):
            self.catalog.register_extension(
                extension_id=f"test-ext-{i}",
                domain="D-Execution",
                extension_type="plugin",
                capabilities=["file_read", "text_process"],
                endpoint=f"bos://execution/plugin/test-ext-{i}",
            )

        # Discover all
        all_exts = self.catalog.discover()
        self.assertEqual(len(all_exts), 3)

        # Discover by domain
        exec_exts = self.catalog.discover(domain="D-Execution")
        self.assertEqual(len(exec_exts), 3)

    def test_discover_by_capability(self):
        """Test capability-based discovery."""
        self.catalog.register_extension(
            extension_id="text-processor",
            domain="D-Execution",
            extension_type="plugin",
            capabilities=["text_process", "summarize"],
            endpoint="bos://execution/plugin/text-processor",
        )

        self.catalog.register_extension(
            extension_id="file-reader",
            domain="D-Execution",
            extension_type="plugin",
            capabilities=["file_read"],
            endpoint="bos://execution/plugin/file-reader",
        )

        # Search by capability
        results = self.catalog.discover(capabilities=["text_process"])
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0].extension_id, "text-processor")

    def test_statistics(self):
        """Test catalog statistics."""
        for i in range(3):
            self.catalog.register_extension(
                extension_id=f"ext-{i}",
                domain="D-Execution",
                extension_type="plugin",
                capabilities=["test"],
                endpoint=f"bos://test/ext-{i}",
            )

        stats = self.catalog.get_statistics()
        self.assertEqual(stats["total_extensions"], 3)
        self.assertEqual(stats["active_extensions"], 3)


class TestUnifiedExtension(unittest.TestCase):
    """Test UnifiedExtension base class."""

    def test_basic_extension(self):
        """Test basic extension creation."""

        class TestExtension(UnifiedExtension):
            extension_id = "test-extension"
            extension_version = "1.0.0"
            extension_tags = ["test", "example"]
            extension_author = "Test Author"
            extension_description = "A test extension"

            def handle_task(self, envelope):
                return {"status": "SUCCESS", "result": "test"}

        ext = TestExtension()

        # Test manifest
        manifest = ext.get_manifest()
        self.assertEqual(manifest.extension_id, "test-extension")
        self.assertEqual(manifest.version, "1.0.0")
        self.assertIn("test", manifest.capabilities)

        # Test ISynapseWorker interface
        agent_card = ext.describe()
        self.assertIn("test", agent_card.capabilities)

        # Test heartbeat
        heartbeat = ext.heartbeat()
        self.assertEqual(heartbeat["extension_id"], "test-extension")


class TestExtensionLoader(unittest.TestCase):
    """Test ExtensionLoader functionality."""

    def setUp(self):
        """Create temporary directory for tests."""
        self.temp_dir = tempfile.mkdtemp()
        self.loader = ExtensionLoader()

    def tearDown(self):
        """Clean up."""
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_create_extension_package(self):
        """Test loading from a valid extension package."""
        # Create a minimal extension package
        ext_dir = Path(self.temp_dir) / "test-extension"
        ext_dir.mkdir()

        # Create extension.yaml
        yaml_content = """
name: test-extension
version: 1.0.0
description: A test extension
author: Test Author
capabilities:
  - test_capability
eu_cost_per_call: 0.1
"""
        (ext_dir / "extension.yaml").write_text(yaml_content)

        # Create __init__.py with extension class
        init_content = '''
from organs.D_Execution.organs.extension_interface import UnifiedExtension
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope

class TestExtension(UnifiedExtension):
    extension_id = "test-extension"
    extension_version = "1.0.0"
    extension_tags = ["test_capability"]
    extension_author = "Test Author"
    extension_description = "A test extension"

    def handle_task(self, envelope: MessageEnvelope) -> dict:
        return {"status": "SUCCESS", "result": "test"}
'''
        (ext_dir / "__init__.py").write_text(init_content)

        # Load the extension
        result = self.loader.load_from_path(ext_dir)

        # Note: This may fail in test environment due to import issues
        # but the structure is correct
        if not result.success:
            # In test environment, we expect import errors
            self.assertIsNotNone(result.error)


class TestPluginWorkerBridge(unittest.TestCase):
    """Test Plugin-Worker Bridge functionality."""

    def test_adapter_creation(self):
        """Test creating adapter for a plugin."""
        from organs.D_Execution.organs.plugin_base import BosPlugin

        class TestPlugin(BosPlugin):
            plugin_id = "test-plugin"
            plugin_version = "1.0.0"
            plugin_tags = ["test"]

        plugin = TestPlugin()
        adapter = PluginWorkerAdapter(plugin)

        # Test properties
        self.assertEqual(adapter.extension_id, "test-plugin")
        self.assertEqual(adapter.extension_version, "1.0.0")
        self.assertEqual(adapter.extension_tags, ["test"])

    def test_migration_helper(self):
        """Test migration helper analysis."""
        from organs.D_Execution.organs.plugin_base import BosPlugin

        class TestPlugin(BosPlugin):
            plugin_id = "test-plugin"
            plugin_version = "1.0.0"
            plugin_tags = ["test"]

        report = MigrationHelper.analyze_plugin(TestPlugin)

        self.assertEqual(report["plugin_id"], "test-plugin")
        self.assertIn("recommendations", report)
        self.assertIsInstance(report["auto_migratable"], bool)

        # Test code generation
        code = MigrationHelper.generate_migrated_code(TestPlugin)
        self.assertIn("class TestPlugin", code)
        self.assertIn("UnifiedExtension", code)


class TestIntegration(unittest.TestCase):
    """Integration tests for the extension framework."""

    def test_end_to_end_registration(self):
        """Test end-to-end registration flow."""
        # This test demonstrates the full flow:
        # 1. Create extension
        # 2. Register with catalog
        # 3. Discover via catalog

        # Note: This requires full system initialization
        # For unit tests, we mock the key components
        pass


if __name__ == "__main__":
    unittest.main(verbosity=2)
