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
# ---
# domain: D-Extension
# layer: organ
# status: active
# version: 2.0.0
# owner: "@Kiro"
# summary: "Tool Dispatcher — archetype-driven CLI tool invocation with injection protection"
# authority: organs/D-Extension/AGENTS.md
# created: "2026-03-01"
# ---

import json
import logging
import os
import shlex
import subprocess
import sys
from importlib import import_module
from pathlib import Path
from typing import Any, Protocol

import yaml

from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Extension ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

_log = logging.getLogger(__name__)

# Shell metacharacters that indicate injection attempts
_SHELL_METACHARACTERS: frozenset[str] = frozenset(";|&><$`\\!()")


class _OutputReshaperProtocol(Protocol):
    @staticmethod
    def reshape(response: dict[str, object], final_cmd: str) -> dict[str, object]:
        ...


def _load_reshaper() -> type[_OutputReshaperProtocol]:
    module = import_module("organs.D_Harness.organs.validation.output_reshaper")
    return module.Reshaper


class ToolDispatcher(BaseMembrane):
    """工具调度器 - 管理所有 CLI 工具的调用"""

    def __init__(self, archetype_dir: str | None = None) -> None:
        """
        初始化工具调度器

        Args:
            archetype_dir: Synapse 原型库目录路径 (默认: nucleus/Z-Spore/archetypes/synapses/)
        """
        super().__init__(metadata_path="D-Extension/organs/tool/tool_dispatcher.py")
        self.archetype_dir = Path(
            archetype_dir
            or os.environ.get("BOS_ARCHETYPE_DIR", "nucleus/Z-Spore/archetypes/synapses/")
        )
        self.tools: dict[str, dict] = {}
        self.load_archetypes()

    def load_archetypes(self) -> None:
        """
        从原型库加载所有 Synapse 配置

        扫描 archetype_dir 下的所有 YAML 文件，解析工具定义
        支持多文档 YAML 格式 (使用 --- 分隔)
        """
        if not self.archetype_dir.exists():
            _log.info("⚠️ [ToolDispatcher] Archetype directory not found: {self.archetype_dir}")
            return

        loaded_count = 0
        for yaml_file in self.archetype_dir.glob("*.yaml"):
            try:
                with open(yaml_file, encoding="utf-8") as stream:
                    # 支持多文档 YAML
                    docs = yaml.safe_load_all(stream)
                    for spec in docs:
                        if not spec:
                            continue

                        tool_id = spec.get("tool_id")
                        if tool_id:
                            self.tools[tool_id] = spec
                            loaded_count += 1
                            _log.info("✅ [ToolDispatcher] Loaded tool: {tool_id}")
            except (yaml.YAMLError, OSError):
                _log.info("❌ [ToolDispatcher] Failed to load {yaml_file.name}: {e}")

        _log.info("[*] ToolDispatcher initialized with {loaded_count} tools")

    def call(
        self,
        tool_id: str,
        action: str,
        params: dict[str, Any] = None,
        context: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """
        调用指定的工具

        Args:
            tool_id: 工具 ID (如 'docker', 'gh', 'ollama')
            action: 动作名称 (如 'ps', 'run', 'chat')
            params: 参数字典 (用于模板替换)

        Returns:
            result: {
                'status': 'success' | 'error',
                'data': Any,
                'stderr': str,
                'exit_code': int
            }
        """
        # 验证工具存在
        if tool_id not in self.tools:
            return {
                "status": "error",
                "message": f"Tool '{tool_id}' not registered",
                "exit_code": 1,
            }

        spec = self.tools[tool_id]
        actions = spec.get("actions", {})

        # 验证动作存在
        if action not in actions:
            return {
                "status": "error",
                "message": f"Action '{action}' not defined for tool '{tool_id}'",
                "exit_code": 1,
            }

        # 执行代谢检查 (跨膜税)
        self._constraint_check(f"tool_call: {tool_id}::{action}")

        # 获取命令模板
        cmd_template = actions[action].get("command")
        if not cmd_template:
            return {
                "status": "error",
                "message": f"No command template for {tool_id}::{action}",
                "exit_code": 1,
            }

        # 参数校验：拒绝含 shell metacharacters 的用户参数（命令注入防护）
        user_params = {k: v for k, v in (params or {}).items() if not k.startswith("_")}
        validation_error = self._validate_params(user_params)
        if validation_error:
            _log.warning("[ToolDispatcher] Rejected unsafe params: %s", validation_error)
            return {"status": "error", "message": validation_error, "exit_code": 1}

        # 参数替换（使用 shlex.quote 防止命令注入）
        final_cmd = cmd_template
        for key, value in (params or {}).items():
            if key.startswith("_"):
                # 内部参数（如 _sandbox_dir）：不替换进命令模板
                continue
            safe_val = shlex.quote(str(value))
            final_cmd = final_cmd.replace(f"{{{{{key}}}}}", safe_val)

        _log.info("⚙️ [ToolDispatcher] Executing (Restricted): {final_cmd}")

        # 执行命令 (Restricted Subprocess)
        try:
            # 1. 设置工作目录隔离
            sandbox_dir = params.get("_sandbox_dir") if params else None

            # 2. 进程限制 (Unix only)
            def preexec_limits() -> None:
                import os

                try:
                    os.nice(10)  # 降低优先级
                    # 若需极致安全，可使用 resource 模块限制内存 (需注意跨平台兼容性)
                except (TypeError, ValueError, AttributeError) as e:
                    _log.error("%s: %s", type(e).__name__, e)
                    pass

            preexec_fn = preexec_limits if sys.platform != "win32" else None
            try:
                result = subprocess.run(
                    final_cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=spec.get("timeout", 60),  # 默认缩短超时至 60s
                    cwd=sandbox_dir,
                    preexec_fn=preexec_fn,
                )
            except subprocess.SubprocessError:
                result = subprocess.run(
                    final_cmd,
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=spec.get("timeout", 60),
                    cwd=sandbox_dir,
                    preexec_fn=None,
                )

            # 构建初始返回对象
            raw_data = self._parse_output(result.stdout)
            response = {
                "status": "success" if result.returncode == 0 else "error",
                "data": raw_data,
                "stderr": result.stderr,
                "exit_code": result.returncode,
                "affordance": "",
            }
            if context:
                response["context"] = dict(context)

            # 引入输出整形器 (Cognitive Guardrails)
            try:
                response = _load_reshaper().reshape(response, final_cmd)
            except (ImportError, ModuleNotFoundError, AttributeError) as exc:
                _log.info("⚠️ [ToolDispatcher] OutputReshaper not available: %s", exc)

            return response

        except subprocess.TimeoutExpired:
            return {
                "status": "error",
                "data": "",
                "stderr": "",
                "message": f"Command timeout after {spec.get('timeout', 60)}s. Prevented potential hang.",
                "exit_code": 124,
                "affordance": "The command took too long and was killed. Consider simplifying the command, processing smaller batches, or increasing the timeout if this is a known long-running task.",
            }
        except (subprocess.CalledProcessError, OSError) as e:
            _log.error("%s: %s", type(e).__name__, e)
            return {
                "status": "error",
                "message": str(e),
                "exit_code": 1,
                "data": "",
                "stderr": "",
                "affordance": "Check system environment or syntax.",
            }

    def _validate_params(self, params: dict[str, Any]) -> str | None:
        """验证参数，拒绝含 shell metacharacters 的值（防止命令注入）。

        Args:
            params: 用户提供的参数字典（不含 _ 前缀的内部参数）

        Returns:
            错误消息字符串，若无问题则返回 None
        """
        for key, value in params.items():
            str_val = str(value)
            found = _SHELL_METACHARACTERS & set(str_val)
            if found:
                return (
                    f"Parameter '{key}' contains unsafe shell characters: "
                    f"{sorted(found)!r}. Potential injection attempt blocked."
                )
        return None

    def _parse_output(self, stdout: str) -> object:
        """尝试解析 JSON 输出，否则返回原始文本"""
        try:
            return json.loads(stdout)
        except (json.JSONDecodeError, OSError):
            return stdout.strip()

    def list_tools(self) -> list[str]:
        """
        列出所有可用的工具

        Returns:
            tool_ids: 工具 ID 列表
        """
        return list(self.tools.keys())

    def get_tool_info(self, tool_id: str) -> dict[str, Any] | None:
        """
        获取工具的详细信息

        Args:
            tool_id: 工具 ID

        Returns:
            info: {
                'tool_id': str,
                'binary_path': str,
                'capabilities': List[str],
                'actions': Dict[str, Any],
                'description': str
            }
        """
        if tool_id not in self.tools:
            return None

        spec = self.tools[tool_id]
        return {
            "tool_id": spec.get("tool_id"),
            "binary_path": spec.get("binary_path"),
            "capabilities": spec.get("capabilities", []),
            "actions": spec.get("actions", {}),
            "description": spec.get("description", ""),
        }

    def validate_internal_state(self) -> bool:
        """验证内部状态"""
        return len(self.tools) > 0


# 全局单例
Dispatcher = ToolDispatcher()
