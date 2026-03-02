
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Claude-Code'
Authority: Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] ADAPTER_SANDBOX_STRICT"
---
"""
# 🔌 Kiro CLI 适配器守护进程 (Kiro Adapter Daemon)
# 职责: 将 Kiro CLI 接入 B-OS A2A 网络，通过 subprocess 包装调用 kiro-cli。
#
# -------------------------------------------------------------
# 实装者: Claude-Code (重型施工机)
# 依据: Gemini-CLI 任务指令 + Kiro《A2A 群体通信协议 v1.0》
# -------------------------------------------------------------

# 导入基类
import importlib.util
import json
import os
import subprocess
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


def load_module(name: str, path: str):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Cannot load module {name} from {path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

# 加载依赖
base_membrane_mod = load_module("base_membrane", "Z-Microkernel/organs/base_membrane.py")
BaseMembrane = base_membrane_mod.BaseMembrane

agent_daemon_mod = load_module("agent_daemon_base", "Z-Microkernel/organs/agent_daemon_base.py")
AgentDaemonBase = agent_daemon_mod.AgentDaemonBase


@dataclass
class KiroTaskResult:
    """Kiro 任务结果数据结构"""
    task_id: str
    success: bool
    content: str
    error: str | None = None
    timestamp: float = 0.0


class KiroAdapterDaemon(AgentDaemonBase):
    """Kiro CLI 适配器守护进程

    通过 subprocess 调用 kiro-cli，实现 A2A JSON-RPC 任务转发。
    继承 AgentDaemonBase 以获得注册、心跳、任务轮询等基础能力。
    """

    def __init__(
        self,
        kiro_cli_path: str = "kiro",
        timeout: int = 300,
        sandbox_env: bool = True,
        **kwargs
    ):
        """
        初始化 Kiro 适配器。

        Args:
            kiro_cli_path: kiro-cli 可执行文件路径（默认从 PATH 查找）
            timeout: 单次 CLI 调用的超时时间（秒）
            sandbox_env: 是否启用沙盒环境变量隔离
        """
        # 调用父类初始化
        super().__init__(
            agent_id="Kiro",
            persona="理论模型师/立法者",
            capabilities=[
                "theoretical.modeling",
                "mathematical.proof",
                "edge.case.analysis",
                "protocol.design"
            ],
            **kwargs
        )

        self.kiro_cli_path = kiro_cli_path
        self.timeout = timeout
        self.sandbox_env = sandbox_env

        # 任务结果缓存
        self._results: dict[str, KiroTaskResult] = {}
        self._results_lock = threading.Lock()

        # 响应目录（用于轮询模式）
        self.response_dir = Path(os.environ.get("BOS_RESPONSE_DIR", ".agent/responses/"))
        self.response_dir.mkdir(parents=True, exist_ok=True)

    def process_task(self, task_payload: dict[str, Any]) -> dict[str, Any]:
        """
        处理来自 A2A 协议的任务。

        流程:
        1. 解析任务 payload
        2. 构造 CLI 调用参数
        3. 执行 kiro-cli
        4. 解析输出并返回结果

        Args:
            task_payload: A2A 任务载荷，包含 method, params, id 等字段

        Returns:
            处理结果字典
        """
        if not task_payload:
            return {"success": False, "error": "Empty payload"}

        task_id = task_payload.get("id", f"task-{time.time()}")
        method = task_payload.get("method", "query")
        params = task_payload.get("params", {})

        try:
            # 构造 CLI 调用
            result = self._invoke_kiro_cli(method, params)

            with self._results_lock:
                self._results[task_id] = KiroTaskResult(
                    task_id=task_id,
                    success=True,
                    content=result,
                    timestamp=time.time()
                )

            return {
                "success": True,
                "task_id": task_id,
                "result": result,
                "timestamp": time.time()
            }

        except subprocess.TimeoutExpired:
            error_msg = f"Kiro CLI timeout after {self.timeout}s"
            with self._results_lock:
                self._results[task_id] = KiroTaskResult(
                    task_id=task_id,
                    success=False,
                    content="",
                    error=error_msg,
                    timestamp=time.time()
                )
            return {"success": False, "error": error_msg, "task_id": task_id}

        except Exception as e:
            error_msg = str(e)
            with self._results_lock:
                self._results[task_id] = KiroTaskResult(
                    task_id=task_id,
                    success=False,
                    content="",
                    error=error_msg,
                    timestamp=time.time()
                )
            return {"success": False, "error": error_msg, "task_id": task_id}

    def _invoke_kiro_cli(self, method: str, params: dict[str, Any]) -> str:
        """
        调用 kiro-cli 执行任务。

        Args:
            method: A2A 方法名
            params: 方法参数

        Returns:
            CLI 标准输出内容
        """
        # 构造输入 JSON
        input_data = {
            "jsonrpc": "2.0",
            "method": method,
            "params": params,
            "id": int(time.time() * 1000)
        }
        input_json = json.dumps(input_data)

        # 构造沙盒环境
        env = self._build_sandbox_env() if self.sandbox_env else os.environ.copy()

        # 执行 CLI
        result = subprocess.run(
            [self.kiro_cli_path, "--json"],
            input=input_json,
            capture_output=True,
            text=True,
            timeout=self.timeout,
            env=env,
            cwd=os.getcwd()
        )

        if result.returncode != 0:
            raise RuntimeError(f"Kiro CLI error: {result.stderr}")

        return self._parse_cli_output(result.stdout)

    def _build_sandbox_env(self) -> dict[str, str]:
        """
        构造沙盒环境变量。

        限制敏感变量的访问，注入 B-OS 上下文。
        """
        # 白名单环境变量
        allowed_vars = {
            "PATH",
            "HOME",
            "USER",
            "LANG",
            "LC_ALL",
            "TERM",
            "BOS_AGENT_ID",
            "BOS_NETWORK_ALLOWED",
        }

        env = {}
        for key in allowed_vars:
            if key in os.environ:
                env[key] = os.environ[key]

        # 注入 B-OS 上下文
        env["BOS_AGENT_ID"] = self.agent_id
        env["BOS_INSTANCE_ID"] = self.instance_id or "unknown"

        return env

    def _parse_cli_output(self, stdout: str) -> str:
        """
        解析 CLI 输出，提取有效内容。

        支持两种格式：
        1. JSON-RPC 响应格式
        2. 纯文本格式

        Args:
            stdout: CLI 标准输出

        Returns:
            解析后的内容字符串
        """
        stdout = stdout.strip()

        # 尝试解析为 JSON
        try:
            data = json.loads(stdout)
            if isinstance(data, dict):
                # JSON-RPC 格式
                if "result" in data:
                    result = data["result"]
                    if isinstance(result, str):
                        return result
                    return json.dumps(result, ensure_ascii=False, indent=2)
                elif "error" in data:
                    return f"[ERROR] {data['error']}"
        except json.JSONDecodeError:
            pass

        # 纯文本格式
        return stdout

    def deliver_task(self, task: dict[str, Any]) -> str:
        """
        投递任务给 Kiro（写入信箱）。

        Args:
            task: 任务字典

        Returns:
            任务 ID
        """
        task_id = task.get("id", f"kiro-{int(time.time())}")

        # 写入信箱文件
        inbox_file = self.response_dir / f"kiro_inbox_{task_id}.json"
        with open(inbox_file, "w", encoding="utf-8") as f:
            json.dump(task, f, ensure_ascii=False, indent=2)

        return task_id

    def poll_response(self, task_id: str, timeout: int = 3600) -> dict[str, Any]:
        """
        轮询 Kiro 响应。

        Args:
            task_id: 任务 ID
            timeout: 超时时间（秒）

        Returns:
            响应字典
        """
        start_time = time.time()

        while time.time() - start_time < timeout:
            # 检查内存缓存
            with self._results_lock:
                if task_id in self._results:
                    result = self._results.pop(task_id)
                    return {
                        "success": result.success,
                        "content": result.content,
                        "error": result.error,
                        "task_id": task_id
                    }

            # 检查响应文件
            response_file = self.response_dir / f"kiro_response_{task_id}.json"
            if response_file.exists():
                try:
                    with open(response_file, encoding="utf-8") as f:
                        data = json.load(f)
                    # 清理文件
                    response_file.unlink()
                    return data
                except Exception:
                    pass

            # 等待并重试
            time.sleep(self.poll_interval)

        # 超时
        return {
            "success": False,
            "error": f"Poll timeout after {timeout}s",
            "task_id": task_id
        }

    def get_result(self, task_id: str) -> KiroTaskResult | None:
        """获取缓存的任务结果"""
        with self._results_lock:
            return self._results.get(task_id)

    def validate_internal_state(self) -> bool:
        """
        校验适配器内部状态。

        检查:
        1. CLI 可执行文件是否可访问
        2. 响应目录是否可写
        """
        # 检查 CLI
        try:
            subprocess.run(
                [self.kiro_cli_path, "--version"],
                capture_output=True,
                timeout=5
            )
            # 即使返回非零，只要能执行就算通过
            cli_ok = True
        except (subprocess.TimeoutExpired, FileNotFoundError):
            cli_ok = False

        # 检查目录
        dir_ok = self.response_dir.exists() and os.access(self.response_dir, os.W_OK)

        return cli_ok and dir_ok


# ─────────────────────────────────────────────────────────────
# 兼容旧版 BaseAdapterDaemon 接口
# ─────────────────────────────────────────────────────────────

class BaseAdapterDaemon:
    """兼容层：旧版适配器基类接口"""

    @staticmethod
    def deliver_task(task: dict[str, Any]) -> None:
        """将任务投递给目标 Agent"""
        raise NotImplementedError("deliver_task is waiting for implementation.")

    @staticmethod
    def poll_response(task_id: str, timeout: int) -> dict[str, Any]:
        """轮询目标 Agent 的响应"""
        raise NotImplementedError("poll_response is waiting for implementation.")


if __name__ == "__main__":
    # 自检测试
    daemon = KiroAdapterDaemon()
    print("KiroAdapterDaemon initialized")
    print(f"Agent ID: {daemon.agent_id}")
    print(f"Capabilities: {daemon.capabilities}")
    print(f"Validate: {daemon.validate_internal_state()}")
