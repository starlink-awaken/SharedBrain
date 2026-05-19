from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for test_plugin_system.py'
Tags:
- auto-metadata
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Plugin System ≡ Test
# 内涵 ≝ {Test, Plugin, System}
# 外延 ≝ {e | e ∈ D-Logos ∧ implements(e, TestPluginSystem)}
# 功能 ⊢ {Test_Plugin, Plugin_System, System_Init}
# =============================================================================


"""插件系统测试"""

import logging
import tempfile
from pathlib import Path
from unittest import TestCase

_log = logging.getLogger(__name__)

from organs.D_Logos.organs.plugin_system import (
    JsonProcessor,
    MarkdownProcessor,
    PluginManager,
    PluginMetadata,
    PluginPipeline,
    PluginRegistry,
    ReStructuredTextProcessor,
    YamlProcessor,
)


class TestPluginMetadata(TestCase):
    """插件元数据测试"""

    def test_create_metadata(self):
        """测试创建元数据"""
        metadata = PluginMetadata(
            name="test_plugin",
            version="1.0.0",
            description="Test plugin",
            supported_extensions=[".txt"],
        )
        self.assertEqual(metadata.name, "test_plugin")
        self.assertEqual(metadata.version, "1.0.0")
        self.assertEqual(metadata.description, "Test plugin")
        self.assertEqual(metadata.supported_extensions, [".txt"])


class TestDocPlugin(TestCase):
    """文档插件基类测试"""

    def test_enabled_property(self):
        """测试启用/禁用属性"""
        plugin = MarkdownProcessor()
        self.assertTrue(plugin.enabled)

        plugin.enabled = False
        self.assertFalse(plugin.enabled)

        # 禁用时返回错误
        result = plugin.process("# Hello")
        self.assertFalse(result.get("success"))


class TestMarkdownProcessor(TestCase):
    """Markdown 处理器测试"""

    def setUp(self):
        """设置测试"""
        self.processor = MarkdownProcessor()

    def test_process_markdown(self):
        """测试处理 Markdown 文档"""
        content = """# Hello World

This is **bold** and *italic* text.

```python
def hello():
    pass
```

- Item 1
- Item 2
"""
        result = self.processor.process(content)

        self.assertTrue(result["success"])
        self.assertEqual(result["type"], "markdown")
        self.assertEqual(len(result["headings"]), 1)
        self.assertEqual(result["headings"][0]["text"], "Hello World")
        self.assertEqual(len(result["code_blocks"]), 1)
        self.assertEqual(result["code_blocks"][0]["language"], "python")

    def test_supported_extensions(self):
        """测试支持的扩展名"""
        self.assertIn(".md", self.processor.supported_extensions)
        self.assertIn(".markdown", self.processor.supported_extensions)


class TestReStructuredTextProcessor(TestCase):
    """reStructuredText 处理器测试"""

    def setUp(self):
        """设置测试"""
        self.processor = ReStructuredTextProcessor()

    def test_process_rst(self):
        """测试处理 reStructuredText 文档"""
        content = """Title
=====

Subtitle
--------

This is a paragraph with `inline code`.

.. code-block:: python

    def hello():
        pass

- Item 1
- Item 2
"""
        result = self.processor.process(content)

        self.assertTrue(result["success"])
        self.assertEqual(result["type"], "restructuredtext")
        self.assertTrue(len(result["sections"]) >= 1)
        self.assertTrue(len(result["code_blocks"]) >= 1)

    def test_supported_extensions(self):
        """测试支持的扩展名"""
        self.assertIn(".rst", self.processor.supported_extensions)


class TestYamlProcessor(TestCase):
    """YAML 处理器测试"""

    def setUp(self):
        """设置测试"""
        self.processor = YamlProcessor()

    def test_process_yaml(self):
        """测试处理 YAML 文档"""
        content = """name: Test
version: 1.0.0
features:
  - feature1
  - feature2
"""
        result = self.processor.process(content)

        self.assertTrue(result["success"])
        self.assertEqual(result["type"], "yaml")
        self.assertEqual(result["data"]["name"], "Test")
        self.assertEqual(result["data"]["version"], "1.0.0")
        self.assertIn("features", result["keys"])

    def test_supported_extensions(self):
        """测试支持的扩展名"""
        self.assertIn(".yaml", self.processor.supported_extensions)
        self.assertIn(".yml", self.processor.supported_extensions)


class TestJsonProcessor(TestCase):
    """JSON 处理器测试"""

    def setUp(self):
        """设置测试"""
        self.processor = JsonProcessor()

    def test_process_json(self):
        """测试处理 JSON 文档"""
        content = """{
    "name": "Test",
    "version": "1.0.0",
    "features": ["feature1", "feature2"]
}"""
        result = self.processor.process(content)

        self.assertTrue(result["success"])
        self.assertEqual(result["type"], "json")
        self.assertEqual(result["data"]["name"], "Test")
        self.assertIn("features", result["keys"])

    def test_supported_extensions(self):
        """测试支持的扩展名"""
        self.assertIn(".json", self.processor.supported_extensions)


class TestPluginRegistry(TestCase):
    """插件注册表测试"""

    def setUp(self):
        """设置测试"""
        self.registry = PluginRegistry()

    def test_register_plugin(self):
        """测试注册插件"""
        plugin = MarkdownProcessor()
        self.registry.register(plugin)
        self.assertIn("markdown", self.registry)

    def test_register_duplicate(self):
        """测试重复注册"""
        plugin1 = MarkdownProcessor()
        plugin2 = MarkdownProcessor()
        self.registry.register(plugin1)

        with self.assertRaises(ValueError):
            self.registry.register(plugin2)

    def test_unregister_plugin(self):
        """测试注销插件"""
        plugin = MarkdownProcessor()
        self.registry.register(plugin)
        self.registry.unregister("markdown")
        self.assertNotIn("markdown", self.registry)

    def test_get_plugin(self):
        """测试获取插件"""
        plugin = MarkdownProcessor()
        self.registry.register(plugin)

        retrieved = self.registry.get_plugin("markdown")
        self.assertIsNotNone(retrieved)
        self.assertEqual(retrieved.name, "markdown")

    def test_list_plugins(self):
        """测试列出插件"""
        self.registry.register(MarkdownProcessor())
        self.registry.register(YamlProcessor())

        plugins = self.registry.list_plugins()
        self.assertEqual(len(plugins), 2)
        self.assertIn("markdown", plugins)
        self.assertIn("yaml", plugins)

    def test_registry_is_plain_helper_without_membrane_attrs(self):
        self.assertFalse(hasattr(self.registry, "organ_id"))
        self.assertFalse(hasattr(self.registry, "organ_name"))
        self.assertFalse(hasattr(self.registry, "status"))
        self.assertFalse(hasattr(self.registry, "metadata_path"))


class TestPluginPipeline(TestCase):
    """插件管道测试"""

    def setUp(self):
        """设置测试"""
        self.pipeline = PluginPipeline()

    def test_add_plugin(self):
        """测试添加插件"""
        plugin = MarkdownProcessor()
        self.pipeline.add(plugin)
        self.assertEqual(len(self.pipeline), 1)

    def test_remove_plugin(self):
        """测试移除插件"""
        plugin = MarkdownProcessor()
        self.pipeline.add(plugin)
        self.pipeline.remove("markdown")
        self.assertEqual(len(self.pipeline), 0)

    def test_process_pipeline(self):
        """测试管道处理"""
        pipeline = PluginPipeline(
            [
                MarkdownProcessor(),
                JsonProcessor(),
            ]
        )

        results = pipeline.process('{"key": "value"}')
        self.assertEqual(len(results), 2)
        self.assertTrue(results[0]["success"])
        self.assertTrue(results[1]["success"])


class TestPluginManager(TestCase):
    """插件管理器测试"""

    def setUp(self):
        """设置测试"""
        self.manager = PluginManager()

    def test_builtin_plugins(self):
        """测试内置插件"""
        plugins = self.manager.list_plugins()
        self.assertIn("markdown", plugins)
        self.assertIn("restructuredtext", plugins)
        self.assertIn("yaml", plugins)
        self.assertIn("json", plugins)

    def test_enable_disable_plugin(self):
        """测试启用/禁用插件"""
        self.assertTrue(self.manager.enable("markdown"))
        self.assertTrue(self.manager.disable("markdown"))

        plugin = self.manager.get_plugin("markdown")
        self.assertFalse(plugin.enabled)

    def test_process_content(self):
        """测试处理内容"""
        result = self.manager.process_content("# Hello World", "markdown")
        self.assertTrue(result["success"])
        self.assertEqual(result["type"], "markdown")

    def test_process_content_auto_detect(self):
        """测试自动检测类型"""
        json_content = '{"key": "value"}'
        result = self.manager.process_content(json_content)
        self.assertTrue(result["success"])

    def test_create_pipeline(self):
        """测试创建管道"""
        pipeline = self.manager.create_pipeline(["markdown", "yaml"])
        self.assertIsNotNone(pipeline)
        self.assertEqual(len(pipeline), 2)

    def test_process_file(self):
        """测试处理文件"""
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False) as f:
            f.write("# Test\n\nContent")
            temp_path = f.name

        try:
            result = self.manager.process(temp_path)
            self.assertTrue(result["success"])
        finally:
            Path(temp_path).unlink()

    def test_manager_is_plain_helper_without_membrane_attrs(self):
        self.assertFalse(hasattr(self.manager, "organ_id"))
        self.assertFalse(hasattr(self.manager, "organ_name"))
        self.assertFalse(hasattr(self.manager, "status"))
        self.assertFalse(hasattr(self.manager, "metadata_path"))


class TestPluginSystemImportHygiene(TestCase):
    def test_plugin_system_source_no_longer_mentions_basemembrane(self):
        source = Path(__file__).resolve().parents[4] / "organs/D_Logos/organs/plugin_system.py"
        self.assertNotIn("BaseMembrane", source.read_text(encoding="utf-8"))


if __name__ == "__main__":
    import unittest

    unittest.main()
