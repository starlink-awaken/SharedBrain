from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@quickstart-architect'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L2
Constraint: "[!!] HEADLESS_MODE - NO DAEMON REQUIRED"
Summary: 'QuickExec - 无头模式快速执行器。无需启动 daemon 即可执行简单任务。'
Tags:
  - headless
  - quick-exec
  - no-daemon
  - fast-start
---

Quick executor — fast-start mode that bypasses full daemon startup.
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# QuickExec ≡ Module
# 内涵 ≝ {QuickExec, HeadlessExecutor}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, HeadlessExecution)}
# 功能 ⊢ {Exec_Quick, Classify_Intent, Route_Local, Complete_In_5s}
# =============================================================================
import importlib
import logging
import os
import sys
import time
import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Any

# 路径hack - 确保能导入项目模块
PROJECT_ROOT = Path(__file__).resolve().parents[4]
# Note: sys.path manipulation removed per ADR-010. Use proper imports.

_log = logging.getLogger(__name__)


def _create_intent_classifier() -> Any | None:
    """Resolve the optional execution-domain intent classifier lazily."""
    try:
        module = importlib.import_module("organs.D_Execution.organs.intent_classifier")
    except ImportError:
        return None

    classifier_cls = getattr(module, "IntentClassifier", None)
    if classifier_cls is None:
        return None
    return classifier_cls(llm_enhance=False)


# ---------------------------------------------------------------------------
# Enums & Data Classes
# ---------------------------------------------------------------------------


class ExecutionMode(Enum):
    """执行模式"""

    HEADLESS = "headless"  # 无头模式，直接执行
    DAEMON = "daemon"  # 守护进程模式
    HYBRID = "hybrid"  # 混合模式


@dataclass
class ExecutionContext:
    """执行上下文"""

    intent: str
    task_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    mode: ExecutionMode = ExecutionMode.HEADLESS
    timeout: float = 5.0  # 5秒超时 - 验收标准！
    start_time: float = field(default_factory=time.monotonic)

    @property
    def elapsed(self) -> float:
        return time.monotonic() - self.start_time


@dataclass
class ExecutionResult:
    """执行结果"""

    status: str  # "success", "error", "timeout"
    data: dict[str, Any] = field(default_factory=dict)
    error: str | None = None
    execution_time: float = 0.0
    mode: ExecutionMode = ExecutionMode.HEADLESS

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "data": self.data,
            "error": self.error,
            "execution_time": self.execution_time,
            "mode": self.mode.value,
        }


# ---------------------------------------------------------------------------
# Capability Registry - 本地能力注册表
# ---------------------------------------------------------------------------


class LocalCapabilityRegistry:
    """
    Local capability registry for headless mode routing.

    This component routes simple tasks directly to local handlers
    without requiring daemon communication.
    """

    def __init__(self):
        self._handlers: dict[str, Callable] = {}

        # 注册默认能力处理器
        self._register_defaults()

    def _register_defaults(self):
        """注册默认的本地能力处理器"""
        # 文件操作能力
        self.register("bos://fs/read", self._fs_read)
        self.register("bos://fs/write", self._fs_write)
        self.register("bos://fs/list", self._fs_list)

        # 代码分析能力
        self.register("bos://code/analyze", self._code_analyze)
        self.register("bos://code/search", self._code_search)

        # 系统信息能力
        self.register("bos://sys/info", self._sys_info)
        self.register("bos://sys/health", self._sys_health)

        # 默认fallback
        self.register("bos://*/*", self._default_handler)

    def register(self, pattern: str, handler: Callable) -> None:
        """注册能力处理器"""
        self._handlers[pattern] = handler
        _log.debug(f"[QuickExec] Registered capability: {pattern}")

    def resolve(self, capability_uri: str) -> Callable | None:
        """解析能力URI到处理器"""
        # 精确匹配
        if capability_uri in self._handlers:
            return self._handlers[capability_uri]

        # 通配符匹配
        for pattern, handler in self._handlers.items():
            if "*" in pattern:
                # 简单的通配符匹配
                regex = pattern.replace("*", ".*")
                import re

                if re.match(regex, capability_uri):
                    return handler

        return None

    # ---- 默认处理器 ----

    def _fs_read(self, **params) -> dict:
        """File read handler with path validation"""
        try:
            filepath = params.get("path")
            if not filepath:
                return {"status": "error", "error": "path parameter required"}

            # Security: Validate path is within allowed directory
            resolved_path = (Path.cwd() / filepath).resolve()
            allowed_dir = Path.cwd().resolve()

            try:
                resolved_path.relative_to(allowed_dir)
            except ValueError:
                return {"status": "error", "error": "path outside working directory"}

            with open(resolved_path) as f:
                content = f.read()
            return {"status": "success", "content": content[:1000]}
        except (OSError, TypeError, UnicodeError, ValueError) as e:
            return {"status": "error", "error": str(e)}

    def _fs_write(self, **params) -> dict:
        """File write handler with path validation"""
        try:
            filepath = params.get("path")
            content = params.get("content", "")
            if not filepath:
                return {"status": "error", "error": "path parameter required"}

            # Security: Validate path is within allowed directory
            resolved_path = (Path.cwd() / filepath).resolve()
            allowed_dir = Path.cwd().resolve()

            try:
                resolved_path.relative_to(allowed_dir)
            except ValueError:
                return {"status": "error", "error": "path outside working directory"}

            with open(resolved_path, "w") as f:
                f.write(content)
            return {"status": "success", "path": str(resolved_path)}
        except (OSError, TypeError, UnicodeError, ValueError) as e:
            return {"status": "error", "error": str(e)}

    def _fs_list(self, **params) -> dict:
        """File list handler with path validation"""
        try:
            path = params.get("path", ".")

            # Security: Validate path is within allowed directory
            resolved_path = (Path.cwd() / path).resolve()
            allowed_dir = Path.cwd().resolve()

            try:
                resolved_path.relative_to(allowed_dir)
            except ValueError:
                return {"status": "error", "error": "path outside working directory"}

            entries = os.listdir(resolved_path)
            return {"status": "success", "entries": entries[:20]}
        except (OSError, TypeError, ValueError) as e:
            return {"status": "error", "error": str(e)}

    def _code_analyze(self, **params) -> dict:
        """代码分析处理器"""
        try:
            filepath = params.get("path")
            if not filepath:
                return {"status": "error", "error": "path parameter required"}
            # 简单的代码统计
            with open(filepath) as f:
                lines = f.readlines()
            return {
                "status": "success",
                "analysis": {
                    "total_lines": len(lines),
                    "code_lines": len(
                        [ln for ln in lines if ln.strip() and not ln.strip().startswith("#")]
                    ),
                    "file": filepath,
                },
            }
        except (OSError, TypeError, UnicodeError, ValueError) as e:
            return {"status": "error", "error": str(e)}

    def _code_search(self, **params) -> dict:
        """代码搜索处理器"""
        try:
            pattern = params.get("pattern", "")
            path = params.get("path", ".")
            import os

            results = []
            for root, _dirs, files in os.walk(path):
                for file in files:
                    if file.endswith(".py"):
                        try:
                            with open(os.path.join(root, file)) as f:
                                for i, line in enumerate(f, 1):
                                    if pattern in line:
                                        results.append(
                                            {
                                                "file": os.path.join(root, file),
                                                "line": i,
                                                "text": line.strip()[:100],
                                            }
                                        )
                                        if len(results) >= 10:
                                            break
                        except (OSError, UnicodeError):
                            continue
                if len(results) >= 10:
                    break
            return {"status": "success", "results": results}
        except (OSError, TypeError, UnicodeError, ValueError) as e:
            return {"status": "error", "error": str(e)}

    def _sys_info(self, **params) -> dict:
        """系统信息处理器"""
        import platform

        return {
            "status": "success",
            "info": {
                "platform": platform.platform(),
                "python": platform.python_version(),
                "cwd": os.getcwd(),
            },
        }

    def _sys_health(self, **params) -> dict:
        """系统健康检查处理器"""
        return {
            "status": "success",
            "health": {"status": "healthy", "mode": "headless", "daemon_required": False},
        }

    def _default_handler(self, **params) -> dict:
        """默认fallback处理器"""
        return {
            "status": "error",
            "error": "Capability not available in headless mode. Try: bos daemon start",
            "hint": "Some capabilities require the daemon. Use --daemon flag for full features.",
        }


# ---------------------------------------------------------------------------
# QuickExec - 主执行器
# ---------------------------------------------------------------------------


class QuickExec:
    """
    无头模式快速执行器

    核心特性：
    - 无需启动 daemon
    - 5秒内完成简单任务
    - 意图分类自动路由
    - 本地能力注册表
    """

    def __init__(self, timeout: float = 5.0):
        """
        初始化快速执行器

        Args:
            timeout: 超时时间（秒），默认5秒 - 验收标准！
        """
        self.timeout = timeout
        self._registry = LocalCapabilityRegistry()

        # 延迟导入 - 只在需要时加载
        self._intent_classifier = None
        self._capability_matcher = None

    @property
    def intent_classifier(self):
        """延迟加载意图分类器"""
        if self._intent_classifier is None:
            classifier = _create_intent_classifier()
            if classifier is not None:
                self._intent_classifier = classifier
            else:
                _log.warning("[QuickExec] IntentClassifier unavailable")
                # 创建一个简单的fallback
                from dataclasses import dataclass
                from enum import Enum

                class SimpleLevel(Enum):
                    SIMPLE = "SIMPLE"

                @dataclass
                class SimpleResult:
                    level: SimpleLevel
                    confidence: float
                    rationale: str
                    suggested_swarm_size: int
                    suggested_roles: list = None

                    def __post_init__(self):
                        if self.suggested_roles is None:
                            self.suggested_roles = []

                class SimpleClassifier:
                    def classify(self, text: str) -> SimpleResult:
                        return SimpleResult(
                            level=SimpleLevel.SIMPLE,
                            confidence=0.8,
                            rationale="All tasks treated as SIMPLE in fallback mode",
                            suggested_swarm_size=1,
                            suggested_roles=["executor"],
                        )
                self._intent_classifier = SimpleClassifier()

        return self._intent_classifier

    def execute(self, intent: str, params: dict | None = None) -> ExecutionResult:
        """
        执行意图 - 主入口点

        Args:
            intent: 自然语言意图描述
            params: 额外参数

        Returns:
            ExecutionResult: 执行结果
        """
        ctx = ExecutionContext(intent=intent, timeout=self.timeout)
        params = params or {}

        _log.info(f"[QuickExec] Executing intent: {intent[:50]}...")
        _log.info(f"[QuickExec] Task ID: {ctx.task_id}")

        try:
            # 1. 意图分类
            classification = self.intent_classifier.classify(intent)
            _log.info(
                f"[QuickExec] Classification: {classification.level.value} "
                f"(confidence: {classification.confidence})"
            )

            # 2. 检查是否适合无头模式
            if classification.level.value != "SIMPLE":
                return ExecutionResult(
                    status="error",
                    error=f"Task complexity is {classification.level.value}. "
                    f"Headless mode only supports SIMPLE tasks. "
                    f"Use 'bos daemon start' for complex tasks.",
                    execution_time=ctx.elapsed,
                    mode=ExecutionMode.HEADLESS,
                )

            # 3. 解析能力URI
            capability_uri = self._parse_capability(intent, params)
            _log.info(f"[QuickExec] Capability URI: {capability_uri}")

            # 4. 获取处理器
            handler = self._registry.resolve(capability_uri)
            if handler is None:
                return ExecutionResult(
                    status="error",
                    error=f"No handler found for capability: {capability_uri}",
                    execution_time=ctx.elapsed,
                    mode=ExecutionMode.HEADLESS,
                )

            # 5. 执行（带超时检查）
            start = time.monotonic()
            result = handler(**params)
            elapsed = time.monotonic() - start

            # 6. 检查超时
            if elapsed > ctx.timeout:
                _log.warning(f"[QuickExec] Task exceeded timeout: {elapsed:.2f}s > {ctx.timeout}s")

            return ExecutionResult(
                status=result.get("status", "unknown"),
                data=result.get("data", result),
                error=result.get("error"),
                execution_time=elapsed,
                mode=ExecutionMode.HEADLESS,
            )

        except TimeoutError:
            return ExecutionResult(
                status="timeout",
                error=f"Task exceeded {ctx.timeout}s timeout",
                execution_time=ctx.elapsed,
                mode=ExecutionMode.HEADLESS,
            )
        except (
            AttributeError,
            KeyError,
            OSError,
            RuntimeError,
            TypeError,
            UnicodeError,
            ValueError,
        ) as e:
            _log.error(f"[QuickExec] Execution failed: {e}")
            return ExecutionResult(
                status="error",
                error=str(e),
                execution_time=ctx.elapsed,
                mode=ExecutionMode.HEADLESS,
            )

    def _parse_capability(self, intent: str, params: dict) -> str:
        """
        从意图解析能力URI

        简单的关键词匹配，后续可用 LLM 增强
        """
        intent_lower = intent.lower()

        # 显式指定的URI
        if "capability" in params:
            return params["capability"]

        # 关键词映射
        if any(kw in intent_lower for kw in ["read", "cat", "show file"]):
            return "bos://fs/read"
        elif any(kw in intent_lower for kw in ["write", "create file", "save"]):
            return "bos://fs/write"
        elif any(kw in intent_lower for kw in ["list", "ls", "dir"]):
            return "bos://fs/list"
        elif any(kw in intent_lower for kw in ["analyze", "stats", "count"]):
            return "bos://code/analyze"
        elif any(kw in intent_lower for kw in ["search", "find", "grep"]):
            return "bos://code/search"
        elif any(kw in intent_lower for kw in ["info", "version", "platform"]):
            return "bos://sys/info"
        elif any(kw in intent_lower for kw in ["health", "status", "check"]):
            return "bos://sys/health"

        # 默认fallback
        return "bos://*/*"

    def register_capability(self, pattern: str, handler: Callable) -> None:
        """注册自定义能力处理器"""
        self._registry.register(pattern, handler)


# ---------------------------------------------------------------------------
# Singleton management via DI container
# ---------------------------------------------------------------------------


def get_quick_exec() -> QuickExec:
    """Return the QuickExec singleton via DI container."""
    # 延迟导入避免循环依赖
    from nucleus.Z_Microkernel.infrastructure.di_container import (
        register_singleton_service,
        resolve_service,
    )

    try:
        return resolve_service(QuickExec)
    except ValueError:
        # 首次调用时注册到DI容器
        exec = QuickExec()
        register_singleton_service(QuickExec, lambda: exec)
        _log.info("QuickExec registered to DI container")
        return exec


def execute_intent(intent: str, params: dict | None = None) -> ExecutionResult:
    """
    便捷函数：执行意图

    Args:
        intent: 自然语言意图
        params: 额外参数

    Returns:
        ExecutionResult: 执行结果

    Example:
        result = execute_intent("read file main.py", {"path": "main.py"})
        if result.status == "success":
            print(result.data)
    """
    exec = get_quick_exec()
    return exec.execute(intent, params)


# ---------------------------------------------------------------------------
# CLI 集成辅助函数
# ---------------------------------------------------------------------------


def print_result(result: ExecutionResult, json_output: bool = False) -> None:
    """格式化输出执行结果"""
    if json_output:
        import json

        print(json.dumps(result.to_dict(), indent=2))
    else:
        if result.status == "success":
            print(f"✅ Success ({result.execution_time:.2f}s)")
            if result.data:
                print(f"📦 {result.data}")
        elif result.status == "timeout":
            print(f"⏱️  Timeout after {result.execution_time:.2f}s")
        else:
            print(f"❌ Error: {result.error}")


# ---------------------------------------------------------------------------
# 主入口 - 用于直接执行
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="QuickExec - 无头模式快速执行器")
    parser.add_argument("intent", help="自然语言意图描述")
    parser.add_argument("--json", action="store_true", help="JSON输出")
    parser.add_argument("--timeout", type=float, default=5.0, help="超时时间（秒）")
    args = parser.parse_args()

    exec = QuickExec(timeout=args.timeout)
    result = exec.execute(args.intent)

    print_result(result, args.json)

    # 返回码
    sys.exit(0 if result.status == "success" else 1)
