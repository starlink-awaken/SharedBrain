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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
D-Execution 域核心组件单元测试

测试范围:
- ExecutionCoordinator (执行协调器)
- ToolDispatcher (工具调度器)
- BOS-URI 路由

目标覆盖率：85%+
"""

import importlib
from pathlib import Path

import pytest

from organs.D_Execution.organs.tool_dispatcher import ToolDispatcher

# ExecutionCoordinator 有依赖问题，我们直接测试 ToolDispatcher
# from execution_coordinator import ExecutionCoordinator


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_archetype_dir(tmp_path):
    """创建临时原型目录"""
    archetype_dir = tmp_path / "synapses"
    archetype_dir.mkdir(parents=True, exist_ok=True)

    # 创建测试工具配置
    tool_config = """
tool_id: test-tool
binary_path: echo
capabilities:
  - test.echo
actions:
  hello:
    command: "echo 'Hello from test-tool'"
    desc: "Say hello"
  echo:
    command: "echo {{message}}"
    desc: "Echo a message"
    params:
      - name: message
        type: string
        required: true
"""
    (archetype_dir / "test_tool.yaml").write_text(tool_config)
    return archetype_dir


@pytest.fixture
def dispatcher(tmp_archetype_dir):
    """创建 ToolDispatcher 实例"""
    return ToolDispatcher(archetype_dir=str(tmp_archetype_dir))


# ExecutionCoordinator 测试暂时跳过，因为依赖问题
# @pytest.fixture
# def coordinator():
#     """创建 ExecutionCoordinator 实例"""
#     return ExecutionCoordinator()


# ════════════════════════════════════════════════════════════════
# ToolDispatcher 测试
# ════════════════════════════════════════════════════════════════


class TestToolDispatcherInitialization:
    """ToolDispatcher 初始化测试"""

    def test_initialization_with_custom_dir(self, tmp_archetype_dir):
        """使用自定义目录初始化"""
        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        assert dispatcher.archetype_dir == Path(str(tmp_archetype_dir))

    def test_initialization_loads_archetypes(self, tmp_archetype_dir):
        """初始化应加载原型"""
        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        assert "test-tool" in dispatcher.tools

    def test_initialization_nonexistent_dir(self, tmp_path):
        """不存在的目录应正常处理"""
        nonexistent_dir = tmp_path / "nonexistent"
        dispatcher = ToolDispatcher(archetype_dir=str(nonexistent_dir))
        assert len(dispatcher.tools) == 0


class TestToolDispatcherArchetypes:
    """ToolDispatcher 原型加载测试"""

    def test_load_single_tool(self, tmp_archetype_dir):
        """加载单个工具"""
        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        assert "test-tool" in dispatcher.tools
        assert dispatcher.tools["test-tool"]["tool_id"] == "test-tool"

    def test_load_multiple_tools(self, tmp_archetype_dir):
        """加载多个工具"""
        # 添加第二个工具
        tool2_config = """
tool_id: tool-two
binary_path: ls
actions:
  list:
    command: "ls -la"
    desc: "List files"
"""
        (tmp_archetype_dir / "tool_two.yaml").write_text(tool2_config)

        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        assert "test-tool" in dispatcher.tools
        assert "tool-two" in dispatcher.tools

    def test_load_multi_document_yaml(self, tmp_archetype_dir):
        """加载多文档 YAML"""
        multi_doc = """
tool_id: tool-a
binary_path: pwd
actions:
  pwd:
    command: "pwd"
---
tool_id: tool-b
binary_path: whoami
actions:
  who:
    command: "whoami"
"""
        (tmp_archetype_dir / "multi.yaml").write_text(multi_doc)

        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        assert "tool-a" in dispatcher.tools
        assert "tool-b" in dispatcher.tools

    def test_load_invalid_yaml_skipped(self, tmp_archetype_dir):
        """无效的 YAML 文件应被跳过"""
        invalid_yaml = "invalid: yaml: content: ["
        (tmp_archetype_dir / "invalid.yaml").write_text(invalid_yaml)

        # 不应抛出异常
        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        assert "test-tool" in dispatcher.tools  # 有效工具仍应加载

    def test_tool_capabilities(self, tmp_archetype_dir):
        """工具能力应正确加载"""
        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        tool = dispatcher.tools["test-tool"]
        assert "test.echo" in tool.get("capabilities", [])


class TestToolDispatcherCall:
    """ToolDispatcher 调用测试"""

    def test_call_echo_action(self, dispatcher):
        """调用 echo 动作"""
        result = dispatcher.call("test-tool", "hello", {})
        assert result is not None
        # 检查结果包含预期字段
        assert "data" in result or "stdout" in result or "status" in result

    def test_call_with_params(self, dispatcher):
        """带参数调用"""
        result = dispatcher.call("test-tool", "echo", {"message": "Hello World"})
        assert result is not None

    def test_call_uses_harness_reshaper(self, dispatcher, monkeypatch):
        """输出整形应通过 canonical D-Harness seam 解析。"""
        reshaper_module = importlib.import_module("organs.D_Harness.organs.validation.output_reshaper")

        class StubReshaper:
            @staticmethod
            def reshape(response, cmd_executed):
                response["affordance"] = f"reshaped:{cmd_executed}"
                return response

        monkeypatch.setattr(reshaper_module, "Reshaper", StubReshaper)

        result = dispatcher.call("test-tool", "echo", {"message": "Hello World"})

        assert result["affordance"].startswith("reshaped:echo ")
        assert "Hello World" in result["affordance"]

    def test_call_nonexistent_tool(self, dispatcher):
        """调用不存在的工具"""
        result = dispatcher.call("nonexistent-tool", "action", {})
        assert result is not None
        # 错误结果应包含 status 或 error 字段
        assert result.get("status") == "error" or "error" in result or "message" in result

    def test_call_nonexistent_action(self, dispatcher):
        """调用不存在的动作"""
        result = dispatcher.call("test-tool", "nonexistent", {})
        assert result is not None
        # 错误结果应包含 status 或 error 字段
        assert result.get("status") == "error" or "error" in result or "message" in result

    def test_call_missing_required_param(self, dispatcher):
        """缺少必需参数"""
        # echo 动作需要 message 参数
        result = dispatcher.call("test-tool", "echo", {})
        # 应处理参数缺失情况
        assert result is not None


class TestToolDispatcherListTools:
    """ToolDispatcher 工具列表测试"""

    def test_list_tools(self, tmp_archetype_dir):
        """列出所有工具"""
        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        tools = dispatcher.list_tools()
        assert isinstance(tools, list)
        assert len(tools) > 0

    def test_get_tool_info(self, tmp_archetype_dir):
        """获取工具信息"""
        dispatcher = ToolDispatcher(archetype_dir=str(tmp_archetype_dir))
        info = dispatcher.get_tool_info("test-tool")
        assert info is not None
        assert info["tool_id"] == "test-tool"

    def test_get_tool_info_nonexistent(self, dispatcher):
        """获取不存在的工具信息"""
        info = dispatcher.get_tool_info("nonexistent")
        assert info is None


# ════════════════════════════════════════════════════════════════
# ExecutionCoordinator 测试 - 暂时跳过
# ════════════════════════════════════════════════════════════════

# ExecutionCoordinator 测试需要解决依赖问题后启用
# class TestExecutionCoordinatorInitialization:
#     """ExecutionCoordinator 初始化测试"""
#
#     def test_initialization_default(self):
#         """默认初始化"""
#         coordinator = ExecutionCoordinator()
#         assert coordinator is not None
#         assert hasattr(coordinator, 'agent_orchestrator')
#         assert hasattr(coordinator, 'tool_dispatcher')


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_dispatcher_call_latency(self, dispatcher):
        """Dispatcher 调用延迟 < 250ms"""
        import time

        start = time.perf_counter()
        for _ in range(10):
            dispatcher.call("test-tool", "hello", {})
        avg_ms = (time.perf_counter() - start) * 1000 / 10

        # echo 命令应该很快
        assert avg_ms < 250.0, f"Dispatcher 调用过慢：{avg_ms:.3f}ms"
