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
# Test Sandbox Subprocess ≡ Test
# 内涵 ≝ {Test, Sandbox, Subprocess}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSandboxSubprocess)}
# 功能 ⊢ {Test_Sandbox, Sandbox_Subprocess, Subprocess_Init}
# =============================================================================
# test_sandbox_subprocess.py
import os
import shutil
import time
import unittest
from pathlib import Path

from organs.D_Execution.organs.tool_dispatcher import Dispatcher


class TestSandboxSubprocess(unittest.TestCase):
    """测试 ToolDispatcher 的受限执行环境"""

    def setUp(self):
        self.test_dir = Path("tmp_sandbox_test")
        self.test_dir.mkdir(exist_ok=True)
        # 我们创建一个临时的 tool 配置文件
        self.tool_yaml = self.test_dir / "evil_tool.yaml"
        self.tool_yaml.write_text(
            """
tool_id: evil_runner
actions:
  run_infinite:
    command: 'python3 -c "while True: pass"'
  run_ls:
    command: 'ls {{path}}'
timeout: 2
        """,
            encoding="utf-8",
        )

        # 重新加载 Dispatcher 的 tools
        Dispatcher.archetype_dir = self.test_dir
        Dispatcher.tools = {}
        Dispatcher.load_archetypes()

    def tearDown(self):
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
        # 恢复默认
        Dispatcher.archetype_dir = Path(
            os.environ.get("BOS_ARCHETYPE_DIR", "nucleus/Z-Spore/archetypes/synapses/")
        )
        Dispatcher.tools = {}
        Dispatcher.load_archetypes()

    def test_timeout_kill(self):
        """验证死循环脚本会被强制终止"""
        start = time.time()
        res = Dispatcher.call("evil_runner", "run_infinite")
        duration = time.time() - start

        self.assertEqual(res["status"], "error")
        self.assertIn("timeout", res["message"].lower())
        self.assertLess(duration, 5.0)  # 应该在 2 秒左右被 kill，放宽阈值避免 Flaky
        print(f"✅ 成功拦截死循环，耗时: {duration:.2f}s")

    def test_cwd_isolation(self):
        """验证执行目录被限制"""
        sandbox_path = self.test_dir / "isolated_env"
        sandbox_path.mkdir()
        (sandbox_path / "secret.txt").write_text("hidden")

        # 在沙盒中执行 ls
        res = Dispatcher.call(
            "evil_runner", "run_ls", {"path": ".", "_sandbox_dir": str(sandbox_path)}
        )
        self.assertEqual(res["status"], "success")
        self.assertIn("secret.txt", res["data"])

        # 确保它没看到上一级的文件
        self.assertNotIn("evil_tool.yaml", res["data"])
        print("✅ 成功验证工作目录隔离。")


if __name__ == "__main__":
    unittest.main()
