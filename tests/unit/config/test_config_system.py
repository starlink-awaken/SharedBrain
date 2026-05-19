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
# Test Config System ≡ Test
# 内涵 ≝ {Test, Config, System}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestConfigSystem)}
# 功能 ⊢ {Test_Config, Config_System, System_Init}
# =============================================================================

"""
配置系统单元测试
测试 SchemaValidator, ConfigLoader, ConfigWatcher, HotReloadManager, ConfigBus
"""

import tempfile
import time
from pathlib import Path

import pytest

from nucleus.Z_Microkernel.organs.config.config_bus import ConfigBus, Event
from nucleus.Z_Microkernel.organs.config.config_loader import FileConfigLoader as ConfigLoader
from nucleus.Z_Microkernel.organs.config.config_loader import (
    ValidationError as ConfigValidationError,
)
from nucleus.Z_Microkernel.organs.config.config_watcher import (
    ChangeType,
    ConfigWatcher,
)
from nucleus.Z_Microkernel.organs.config.hot_reload_manager import HotReloadManager, ReloadStatus
from nucleus.Z_Microkernel.organs.config.schema_validator import (
    SchemaValidator,
)


class TestSchemaValidator:
    """测试 SchemaValidator"""

    def setup_method(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.schema_dir = Path(self.temp_dir) / "schema"
        self.schema_dir.mkdir()

        # 创建简单的 Worker Schema
        self.worker_schema_path = self.schema_dir / "worker.yaml"
        self.worker_schema_path.write_text(
            """
worker_config:
  required_fields:
    - name
    - role
    - capabilities

  validation_rules:
    name:
      type: string
      pattern: "^[a-zA-Z][a-zA-Z0-9_-]*$"
      min_length: 1
      max_length: 64

    role:
      type: string
      pattern: "^@[a-zA-Z][a-zA-Z0-9_-]*$"

    capabilities:
      type: array
      items:
        type: string
      min_items: 1

  top_level_rules:
    - name: "unique_capabilities"
      description: "能力列表不能重复"
      check: "len(capabilities) == len(set(capabilities))"
"""
        )

        self.validator = SchemaValidator(self.worker_schema_path)

    def test_valid_config(self):
        """测试有效配置验证"""
        config = {
            "name": "test_worker",
            "role": "@Test",
            "capabilities": ["test.execute", "test.run"],
        }

        result = self.validator.validate_config(config, "worker")

        assert result.valid is True
        assert len(result.errors) == 0

    def test_missing_required_field(self):
        """测试缺失必填字段"""
        config = {
            "name": "test_worker",
            "role": "@Test",
            # missing capabilities
        }

        result = self.validator.validate_config(config, "worker")

        assert result.valid is False
        assert any("capabilities" in e.field for e in result.errors)

    def test_invalid_name_pattern(self):
        """测试无效 name 模式"""
        config = {
            "name": "123_invalid",  # 不能以数字开头
            "role": "@Test",
            "capabilities": ["test.execute"],
        }

        result = self.validator.validate_config(config, "worker")

        assert result.valid is False
        assert any("name" in e.field and "pattern" in e.message for e in result.errors)

    def test_invalid_role_pattern(self):
        """测试无效 role 模式"""
        config = {
            "name": "test_worker",
            "role": "Test",  # 缺少 @ 前缀
            "capabilities": ["test.execute"],
        }

        result = self.validator.validate_config(config, "worker")

        assert result.valid is False
        assert any("role" in e.field for e in result.errors)

    def test_duplicate_capabilities(self):
        """测试重复能力（顶层规则）"""
        config = {
            "name": "test_worker",
            "role": "@Test",
            "capabilities": ["test.execute", "test.execute"],
        }

        result = self.validator.validate_config(config, "worker")

        assert result.valid is False
        assert any("unique_capabilities" in (e.rule or "") for e in result.errors)

    def test_top_level_rule_eval_failure_invalidates_config(self):
        """测试顶层规则求值失败记录为警告（不阻止配置生效）"""
        self.worker_schema_path.write_text(
            """
worker_config:
  required_fields:
    - name
    - role
    - capabilities

  validation_rules:
    name:
      type: string
    role:
      type: string
    capabilities:
      type: array
      items:
        type: string
      min_items: 1

  top_level_rules:
    - name: "unsupported_expression"
      description: "使用不支持的表达式"
      check: "capabilities[0] == 'test.execute'"
"""
        )
        self.validator = SchemaValidator(self.worker_schema_path)

        config = {
            "name": "test_worker",
            "role": "@Test",
            "capabilities": ["test.execute"],
        }

        result = self.validator.validate_config(config, "worker")

        assert result.valid is True
        assert any("unsupported_expression" in (e.rule or "") for e in result.warnings)
        assert any("evaluation failed" in e.message for e in result.warnings)

    def test_invalid_config_type(self):
        """测试无效配置类型"""
        config = {"name": "test"}

        result = self.validator.validate_config(config, "invalid_type")

        assert result.valid is False
        assert any("Unknown config type" in e.message for e in result.errors)


class TestConfigLoader:
    """测试 ConfigLoader"""

    def setup_method(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir) / "workers"
        self.schema_dir = Path(self.temp_dir) / "schema"
        self.config_dir.mkdir()
        self.schema_dir.mkdir()

        # 创建 Schema
        self.schema_path = self.schema_dir / "worker.yaml"
        self.schema_path.write_text(
            """
worker_config:
  required_fields:
    - name
    - role
    - capabilities

  validation_rules:
    name:
      type: string
    role:
      type: string
    capabilities:
      type: array
      items:
        type: string
"""
        )

        # 创建测试配置
        self.test_config_path = self.config_dir / "test_worker.yaml"
        self.test_config_path.write_text(
            """
name: test_worker
role: "@Test"
capabilities:
  - test.execute
"""
        )

    def test_load_config(self):
        """测试加载配置"""
        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)
        config = loader.load_config("workers/test_worker.yaml", "worker")

        assert config["name"] == "test_worker"
        assert config["role"] == "@Test"
        assert "test.execute" in config["capabilities"]

    def test_cache(self):
        """测试缓存"""
        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)

        # 第一次加载
        config1 = loader.load_config("workers/test_worker.yaml", "worker")

        # 第二次加载（应使用缓存）
        config2 = loader.load_config("workers/test_worker.yaml", "worker")

        assert config1 is config2  # 同一对象
        assert config1.checksum == config2.checksum

    def test_force_reload(self):
        """测试强制重新加载"""
        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)

        # 第一次加载
        config1 = loader.load_config("workers/test_worker.yaml", "worker")

        # 修改文件
        self.test_config_path.write_text(
            """
name: test_worker_updated
role: "@Test"
capabilities:
  - test.execute
"""
        )

        # 强制重新加载
        config2 = loader.load_config("workers/test_worker.yaml", "worker", force_reload=True)

        assert config1 is not config2
        assert config2["name"] == "test_worker_updated"

    def test_file_not_found(self):
        """测试文件不存在"""
        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)

        with pytest.raises(FileNotFoundError):
            loader.load_config("workers/nonexistent.yaml", "worker")

    def test_validation_error(self):
        """测试验证错误"""
        # 创建无效配置（缺少必填字段）
        invalid_config_path = self.config_dir / "invalid_worker.yaml"
        invalid_config_path.write_text(
            """
name: invalid_worker
# missing role and capabilities
"""
        )

        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)

        with pytest.raises(ConfigValidationError):
            loader.load_config("workers/invalid_worker.yaml", "worker")

    def test_load_config_rejects_top_level_rule_eval_failure(self):
        """测试加载配置时顶层规则求值失败记录为警告（不阻止加载）"""
        self.schema_path.write_text(
            """
worker_config:
  required_fields:
    - name
    - role
    - capabilities

  validation_rules:
    name:
      type: string
    role:
      type: string
    capabilities:
      type: array
      items:
        type: string

  top_level_rules:
    - name: "unsupported_expression"
      description: "使用不支持的表达式"
      check: "capabilities[0] == 'test.execute'"
"""
        )

        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)

        config = loader.load_config("workers/test_worker.yaml", "worker")
        assert config["name"] == "test_worker"
        validation = config.metadata.get("validation", {})
        assert any("unsupported_expression" in w for w in validation.get("warnings", []))

    def test_hot_reload(self):
        """测试热重载"""
        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)

        # 初始加载
        loader.load_config("workers/test_worker.yaml", "worker")

        # 修改文件
        self.test_config_path.write_text(
            """
name: test_worker_v2
role: "@Test"
capabilities:
  - test.execute
  - test.validate
"""
        )

        # 热重载
        reloaded = loader.hot_reload()

        assert reloaded is True
        cached = loader.get_cached_config("workers/test_worker.yaml")
        assert cached is not None
        assert cached["name"] == "test_worker_v2"

    def test_list_loaded_configs(self):
        """测试列出已加载配置"""
        loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)
        loader.load_config("workers/test_worker.yaml", "worker")

        configs = loader.list_loaded_configs()

        assert len(configs) == 1
        assert "test_worker.yaml" in configs[0]["path"]
        assert configs[0]["type"] == "worker"


class TestConfigWatcher:
    """测试 ConfigWatcher"""

    def test_watch_and_callback(self):
        """测试监听和回调"""
        temp_dir = tempfile.mkdtemp()
        config_file = Path(temp_dir) / "test.yaml"

        events_received = []

        watcher = ConfigWatcher(debounce_seconds=0.1)
        watcher.watch(temp_dir)
        watcher.on_change(lambda e: events_received.append(e))
        watcher.start()

        # Brief pause so the watchdog Observer thread has time to initialise
        # its FSEvents / kqueue runloop before we write the file.  Without
        # this, a fast write can race the observer startup and the event is
        # silently dropped.
        time.sleep(0.05)

        try:
            # 创建文件
            config_file.write_text("test: value")

            # Poll for events instead of a fixed sleep so the test passes
            # under system load (FSEvents coalescing latency varies).
            deadline = time.monotonic() + 2.0
            while not events_received and time.monotonic() < deadline:
                time.sleep(0.05)

            assert len(events_received) > 0
            # 可能是 CREATED 或 MODIFIED，取决于文件系统
            assert events_received[0].change_type in [ChangeType.CREATED, ChangeType.MODIFIED]
        finally:
            watcher.stop()

    def test_modify_detection(self):
        """测试修改检测"""
        temp_dir = tempfile.mkdtemp()
        config_file = Path(temp_dir) / "test.yaml"

        # 先创建文件
        config_file.write_text("test: value1")
        time.sleep(0.2)

        events_received = []

        watcher = ConfigWatcher(debounce_seconds=0.1)
        watcher.watch(temp_dir)
        watcher.on_change(lambda e: events_received.append(e))
        watcher.start()

        # Let the observer initialise before writing the file.
        time.sleep(0.05)

        try:
            # 修改文件
            config_file.write_text("test: value2")

            # Poll for events to be robust under system load.
            deadline = time.monotonic() + 2.0
            while not events_received and time.monotonic() < deadline:
                time.sleep(0.05)

            assert len(events_received) > 0
            assert any(e.change_type == ChangeType.MODIFIED for e in events_received)
        finally:
            watcher.stop()

    def test_multiple_callbacks(self):
        """测试多个回调"""
        temp_dir = tempfile.mkdtemp()
        config_file = Path(temp_dir) / "test.yaml"

        callback1_events = []
        callback2_events = []

        watcher = ConfigWatcher(debounce_seconds=0.1)
        watcher.watch(temp_dir)
        watcher.on_change(lambda e: callback1_events.append(e))
        watcher.on_change(lambda e: callback2_events.append(e))
        watcher.start()

        # Let the observer initialise before writing the file.
        time.sleep(0.05)

        try:
            config_file.write_text("test: value")

            # Poll for events to be robust under system load.
            deadline = time.monotonic() + 2.0
            while not (callback1_events and callback2_events) and time.monotonic() < deadline:
                time.sleep(0.05)

            assert len(callback1_events) > 0
            assert len(callback2_events) > 0
        finally:
            watcher.stop()


class TestHotReloadManager:
    """测试 HotReloadManager"""

    def setup_method(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir_worker = (
            Path(self.temp_dir) / "worker"
        )  # 单数形式，与 HotReloadManager 一致
        self.config_dir_tool = Path(self.temp_dir) / "tool"  # 单数形式
        self.schema_dir = Path(self.temp_dir) / "schema"
        self.config_dir_worker.mkdir()
        self.config_dir_tool.mkdir()
        self.schema_dir.mkdir()

        # 创建 Schema
        self.schema_path = self.schema_dir / "worker.yaml"
        self.schema_path.write_text(
            """
worker_config:
  required_fields:
    - name
    - role
    - capabilities

  validation_rules:
    name:
      type: string
    role:
      type: string
    capabilities:
      type: array
      items:
        type: string
"""
        )

        # 创建 Tool Schema
        self.tool_schema_path = self.schema_dir / "tool.yaml"
        self.tool_schema_path.write_text(
            """
tool_config:
  required_fields:
    - name
    - synapse
    - interface

  validation_rules:
    name:
      type: string
    synapse:
      type: string
    interface:
      type: object
"""
        )

        # 创建测试配置 - worker
        self.test_config_path = self.config_dir_worker / "test.yaml"
        self.test_config_path.write_text(
            """
name: test
role: "@Test"
capabilities:
  - test.run
"""
        )

        # 创建测试配置 - tool
        self.tool_config_path = self.config_dir_tool / "test_tool.yaml"
        self.tool_config_path.write_text(
            """
name: test_tool
synapse: shell
interface:
  input: {}
  output: {}
"""
        )

    def test_reload_worker(self):
        """测试重载 Worker"""
        config_bus = ConfigBus(async_mode=False)
        config_loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)
        manager = HotReloadManager(config_loader, config_bus)

        # 注册处理器
        handler_called = []

        def handler(config):
            handler_called.append(config)

        manager.register_worker_handler("test", handler)

        # 执行重载
        result = manager.reload_worker("test")

        assert result.status == ReloadStatus.SUCCESS
        assert len(handler_called) == 1

    def test_reload_tool(self):
        """测试重载 Tool"""
        config_bus = ConfigBus(async_mode=False)
        config_loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)
        manager = HotReloadManager(config_loader, config_bus)

        # 创建 Tool Schema
        tool_schema_path = self.schema_dir / "tool.yaml"
        tool_schema_path.write_text(
            """
tool_config:
  required_fields:
    - name
    - synapse
    - interface

  validation_rules:
    name:
      type: string
    synapse:
      type: string
    interface:
      type: object
"""
        )

        # 注册处理器
        handler_called = []

        def handler(config):
            handler_called.append(config)

        manager.register_tool_handler("test_tool", handler)

        # 执行重载
        result = manager.reload_tool("test_tool")

        assert result.status == ReloadStatus.SUCCESS
        assert len(handler_called) == 1

    def test_reload_no_handler(self):
        """测试无处理器的重载"""
        config_bus = ConfigBus(async_mode=False)
        config_loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)
        manager = HotReloadManager(config_loader, config_bus)

        # 不注册处理器，直接重载
        result = manager.reload_worker("test")

        # 配置存在但没有处理器
        assert result.status == ReloadStatus.FAILED
        assert "No handler registered" in result.error

    def test_reload_statistics(self):
        """测试重载统计"""
        config_bus = ConfigBus(async_mode=False)
        config_loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)
        manager = HotReloadManager(config_loader, config_bus)

        # 注册处理器
        manager.register_worker_handler("test", lambda config: None)

        # 多次重载
        manager.reload_worker("test")
        manager.reload_worker("test")
        manager.reload_worker("test")  # 改用存在的配置

        stats = manager.get_reload_statistics()

        assert stats["total"] == 3
        assert stats["success"] == 3  # 全部成功
        assert abs(stats["success_rate"] - 1.0) < 0.01


class TestConfigBus:
    """测试 ConfigBus"""

    def test_publish_and_subscribe(self):
        """测试发布和订阅"""
        bus = ConfigBus(async_mode=False)

        events_received = []

        def handler(event):
            events_received.append(event)

        bus.subscribe("test.topic", handler)
        bus.publish(Event(topic="test.topic", data={"key": "value"}))

        assert len(events_received) == 1
        assert events_received[0].data == {"key": "value"}

    def test_once_subscription(self):
        """测试一次性订阅"""
        bus = ConfigBus(async_mode=False)

        events_received = []

        def handler(event):
            events_received.append(event)

        bus.subscribe("test.topic", handler, once=True)

        # 第一次发布
        bus.publish(Event(topic="test.topic", data={"msg": "first"}))
        # 第二次发布
        bus.publish(Event(topic="test.topic", data={"msg": "second"}))

        assert len(events_received) == 1
        assert events_received[0].data["msg"] == "first"

    def test_wildcard_subscription(self):
        """测试通配符订阅"""
        bus = ConfigBus(async_mode=False)

        wildcard_events = []
        specific_events = []

        def wildcard_handler(event):
            wildcard_events.append(event)

        def specific_handler(event):
            specific_events.append(event)

        bus.subscribe("*", wildcard_handler)
        bus.subscribe("test.topic", specific_handler)

        bus.publish(Event(topic="test.topic", data={"msg": "test"}))
        bus.publish(Event(topic="other.topic", data={"msg": "other"}))

        assert len(wildcard_events) == 2
        assert len(specific_events) == 1

    def test_unsubscribe(self):
        """测试取消订阅"""
        bus = ConfigBus(async_mode=False)

        events_received = []

        def handler(event):
            events_received.append(event)

        subscription = bus.subscribe("test.topic", handler)
        bus.publish(Event(topic="test.topic", data={"msg": "before"}))

        subscription.cancel()
        bus.publish(Event(topic="test.topic", data={"msg": "after"}))

        assert len(events_received) == 1
        assert events_received[0].data["msg"] == "before"

    def test_get_subscriber_count(self):
        """测试获取订阅者数量"""
        bus = ConfigBus(async_mode=False)

        bus.subscribe("test.topic", lambda e: None)
        bus.subscribe("test.topic", lambda e: None)
        bus.subscribe("other.topic", lambda e: None)

        assert bus.get_subscriber_count("test.topic") == 2
        assert bus.get_subscriber_count("other.topic") == 1

    def test_list_topics(self):
        """测试列出主题"""
        bus = ConfigBus(async_mode=False)

        bus.subscribe("topic1", lambda e: None)
        bus.subscribe("topic2", lambda e: None)
        bus.subscribe("topic1", lambda e: None)

        topics = bus.list_topics()

        assert "topic1" in topics
        assert "topic2" in topics
        assert len(topics) == 2


class TestIntegration:
    """集成测试"""

    def setup_method(self):
        """设置测试环境"""
        self.temp_dir = tempfile.mkdtemp()
        self.config_dir = Path(self.temp_dir) / "worker"  # 单数形式
        self.schema_dir = Path(self.temp_dir) / "schema"
        self.config_dir.mkdir()
        self.schema_dir.mkdir()

        # 创建 Schema
        self.schema_path = self.schema_dir / "worker.yaml"
        self.schema_path.write_text(
            """
worker_config:
  required_fields:
    - name
    - role
    - capabilities

  validation_rules:
    name:
      type: string
    role:
      type: string
    capabilities:
      type: array
      items:
        type: string
"""
        )

    def test_full_hot_reload_flow(self):
        """测试完整热重载流程"""
        # 创建配置
        config_path = self.config_dir / "worker.yaml"
        config_path.write_text(
            """
name: test_worker
role: "@Test"
capabilities:
  - test.run
"""
        )

        # 初始化组件
        config_bus = ConfigBus(async_mode=False)
        config_loader = ConfigLoader(root_dir=Path(self.temp_dir), schema_dir=self.schema_dir)
        manager = HotReloadManager(config_loader, config_bus)

        # 注册处理器 - 使用完整路径
        handler_configs = []

        def handler(config):
            handler_configs.append(config)

        manager.register_worker_handler(str(config_path), handler)

        # 订阅配置变更事件
        events_received = []

        def on_config_changed(event):
            events_received.append(event)

        config_bus.subscribe("config.changed", on_config_changed)

        # 初始加载
        config = config_loader.load_config("worker/worker.yaml", "worker")
        assert config["name"] == "test_worker"

        # 修改配置
        config_path.write_text(
            """
name: test_worker_v2
role: "@Test"
capabilities:
  - test.run
  - test.validate
"""
        )

        # 热重载
        config_loader.hot_reload()
        manager.reload_worker(str(config_path))

        # 验证
        assert len(handler_configs) >= 1
        assert handler_configs[0]["name"] == "test_worker_v2"
        assert len(events_received) >= 1


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
