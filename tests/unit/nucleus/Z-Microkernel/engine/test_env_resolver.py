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

"""
单元测试：EnvResolver 环境解析器

测试范围：
- 单例模式验证
- 环境变量解析
- 配置文件加载
- 路径解析
"""

import os
import sys
import tempfile
from pathlib import Path
from unittest import TestCase

# 添加 Z-Spore/engine 到路径（Z-Spore 含连字符，无法作为包名直接导入）
BOS_ROOT = Path(__file__).parent.parent.parent.parent.parent
sys.path.insert(0, str(BOS_ROOT / "nucleus" / "Z-Spore" / "engine"))

from env_resolver import Config, EnvResolver  # noqa: E402


class TestEnvResolver(TestCase):
    """测试 EnvResolver 类"""

    def setUp(self):
        """每个测试前的设置"""
        # 重置单例
        EnvResolver._instance = None

        # 设置测试环境变量
        self.test_bos_root = tempfile.mkdtemp()
        os.environ["BOS_ROOT"] = self.test_bos_root

    def tearDown(self):
        """每个测试后的清理"""
        # 重置单例
        EnvResolver._instance = None

        # 清理环境变量
        if "BOS_ROOT" in os.environ:
            del os.environ["BOS_ROOT"]

        # 清理临时目录
        import shutil

        if hasattr(self, "test_bos_root") and os.path.exists(self.test_bos_root):
            shutil.rmtree(self.test_bos_root)

    def test_singleton_pattern(self):
        """测试单例模式"""
        instance1 = EnvResolver()
        instance2 = EnvResolver()

        # 两个实例应该是同一个对象
        self.assertIs(instance1, instance2)

    def test_bos_root_required(self):
        """测试 BOS_ROOT 环境变量是必需的"""
        # 删除 BOS_ROOT
        if "BOS_ROOT" in os.environ:
            del os.environ["BOS_ROOT"]

        # 重置单例
        EnvResolver._instance = None

        # 应该抛出 ValueError
        with self.assertRaises(ValueError) as context:
            EnvResolver()

        self.assertIn("BOS_ROOT", str(context.exception))
        self.assertIn("environment variable", str(context.exception).lower())

    def test_get_root(self):
        """测试获取根目录"""
        resolver = EnvResolver()
        root = resolver.get_root()

        # 应该返回 Path 对象
        self.assertIsInstance(root, Path)

        # 应该指向测试根目录（使用 resolve() 进行比较）
        self.assertEqual(root, Path(self.test_bos_root).resolve())

    def test_resolve_from_config(self):
        """测试从配置文件解析路径"""
        # 创建测试配置文件
        config_path = Path(self.test_bos_root) / "Z-Core" / "ACT-env.yaml"
        config_path.parent.mkdir(parents=True, exist_ok=True)

        config_content = """
PATHS:
  TEST_PATH: "test/directory"
  DATA_PATH: "data/storage"
"""
        config_path.write_text(config_content)

        # 重置单例以加载新配置
        EnvResolver._instance = None
        resolver = EnvResolver()

        # 测试路径解析
        test_path = resolver.resolve("TEST_PATH")
        self.assertIsInstance(test_path, Path)
        self.assertTrue(test_path.match("*/test/directory"))

    def test_resolve_from_env(self):
        """测试从环境变量解析路径"""
        # 设置环境变量
        os.environ["CUSTOM_PATH"] = "/custom/directory"

        # 重置单例
        EnvResolver._instance = None

        resolver = EnvResolver()

        # 测试路径解析
        custom_path = resolver.resolve("CUSTOM_PATH")
        self.assertEqual(custom_path, Path("/custom/directory"))

        # 清理
        del os.environ["CUSTOM_PATH"]

    def test_resolve_failure(self):
        """测试路径解析失败的情况"""
        resolver = EnvResolver()

        # 应该抛出异常
        with self.assertRaises(Exception) as context:
            resolver.resolve("NON_EXISTENT_PATH")

        self.assertIn("Unable to resolve", str(context.exception))

    def test_get_threshold(self):
        """测试获取阈值"""
        # 创建测试配置文件
        config_path = Path(self.test_bos_root) / "Z-Core" / "ACT-env.yaml"
        config_path.parent.mkdir(parents=True, exist_ok=True)

        config_content = """
THRESHOLD:
  MAX_RETRIES: 5
  TIMEOUT: 30
"""
        config_path.write_text(config_content)

        # 重置单例
        EnvResolver._instance = None

        resolver = EnvResolver()

        # 测试获取阈值
        max_retries = resolver.get_threshold("MAX_RETRIES")
        self.assertEqual(max_retries, 5)

        timeout = resolver.get_threshold("TIMEOUT")
        self.assertEqual(timeout, 30)

        # 测试默认值
        nonexistent = resolver.get_threshold("NON_EXISTENT", "default_value")
        self.assertEqual(nonexistent, "default_value")

    def test_yaml_config_priority(self):
        """测试 YAML 配置优先级高于 JSON"""
        # 创建两个配置文件
        yaml_path = Path(self.test_bos_root) / "Z-Core" / "ACT-env.yaml"
        json_path = Path(self.test_bos_root) / "Z-Core" / "ACT-env.json"
        yaml_path.parent.mkdir(parents=True, exist_ok=True)

        yaml_content = """
PATHS:
  PRIORITY: "yaml"
"""
        yaml_path.write_text(yaml_content)

        json_content = """
{
  "PATHS": {
    "PRIORITY": "json"
  }
}
"""
        json_path.write_text(json_content)

        # 重置单例
        EnvResolver._instance = None

        resolver = EnvResolver()

        # 应该使用 YAML 配置
        priority_path = resolver.resolve("PRIORITY")
        self.assertTrue(priority_path.match("*/yaml"))

    def test_fallback_to_empty_config(self):
        """测试没有配置文件时使用空配置"""
        # 不创建任何配置文件

        # 重置单例
        EnvResolver._instance = None

        resolver = EnvResolver()

        # 配置应该是空的
        self.assertEqual(resolver.config, {"PATHS": {}})

    def test_config_global_instance(self):
        """测试全局 Config 实例"""
        # 重置单例
        EnvResolver._instance = None

        Config._load_config()

        root = Config.get_root()
        self.assertIsInstance(root, Path)
        self.assertEqual(root, Path(self.test_bos_root).resolve())


class TestEnvResolverEdgeCases(TestCase):
    """测试 EnvResolver 的边界情况"""

    def setUp(self):
        """每个测试前的设置"""
        # 重置单例
        EnvResolver._instance = None

        # 设置测试环境变量
        self.test_bos_root = tempfile.mkdtemp()
        os.environ["BOS_ROOT"] = self.test_bos_root

    def tearDown(self):
        """每个测试后的清理"""
        # 重置单例
        EnvResolver._instance = None

        # 清理环境变量
        if "BOS_ROOT" in os.environ:
            del os.environ["BOS_ROOT"]

        # 清理临时目录
        import shutil

        if hasattr(self, "test_bos_root") and os.path.exists(self.test_bos_root):
            shutil.rmtree(self.test_bos_root)

    def test_bos_root_with_trailing_slash(self):
        """测试 BOS_ROOT 带尾部斜杠"""
        os.environ["BOS_ROOT"] = self.test_bos_root + "/"

        # 重置单例
        EnvResolver._instance = None

        resolver = EnvResolver()
        root = resolver.get_root()

        # Path 应该规范化路径（使用 resolve() 进行比较）
        self.assertEqual(root, Path(self.test_bos_root).resolve())

    def test_bos_root_with_relative_path(self):
        """测试 BOS_ROOT 使用相对路径"""
        os.environ["BOS_ROOT"] = "."

        # 重置单例
        EnvResolver._instance = None

        resolver = EnvResolver()
        root = resolver.get_root()

        # 应该解析为绝对路径
        self.assertTrue(root.is_absolute())

    def test_invalid_yaml_config(self):
        """测试无效的 YAML 配置文件"""
        config_path = Path(self.test_bos_root) / "Z-Core" / "ACT-env.yaml"
        config_path.parent.mkdir(parents=True, exist_ok=True)

        # 写入无效的 YAML
        config_path.write_text("invalid: yaml: content:")

        # 重置单例
        EnvResolver._instance = None

        # 应该回退到 JSON 或空配置
        resolver = EnvResolver()
        self.assertIsNotNone(resolver)


if __name__ == "__main__":
    import unittest

    unittest.main()
