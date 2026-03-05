#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for arena_runner.py'
Tags:
- auto-metadata
---
"""

# arena_runner.py
import os
import sqlite3
import sys
import time
import uuid
from pathlib import Path

# Ensure BOS_ROOT is in path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../")))
from nucleus.Z_Microkernel.engine.workspace_manager import Manager as ws_manager
from organs.D_Execution.organs.execution_coordinator import Coordinator


class ArenaEngine:
    """
    B-OS 演习场引擎 (Arena Engine)
    用于在全隔离的 Git Worktree 中自动化评估大模型或 Agent 的修复能力。
    """

    STATIC_CORPUS = {
        "math_bug_001": {
            "description": "修复 calculator.py 中的除法 by zero 逻辑错误。",
            "files": {
                "calculator.py": "def divide(a, b):\n    return a / b\n",
                "test_calculator.py": "from calculator import divide\nassert divide(10, 2) == 5\nassert divide(10, 0) == 0 # Spec says return 0 on div by zero",
            },
            "test_cmd": "python3 test_calculator.py",
        }
    }

    def __init__(self):
        self.root = Path(os.environ.get("BOS_ROOT", os.getcwd())).absolute()

    def run_benchmark(self, case_id: str, model_id: str = "default_agent"):
        """运行单次 Benchmark"""
        print(f"\n🏟️ [Arena] Starting benchmark '{case_id}' for agent '{model_id}'...")

        if case_id not in self.STATIC_CORPUS:
            print(f"❌ Unknown case: {case_id}")
            return

        case = self.STATIC_CORPUS[case_id]
        task_id = f"arena_{case_id}_{uuid.uuid4().hex[:8]}"

        # 1. 创建隔离 Worktree
        ws_res = ws_manager.create_workspace(task_id)
        if ws_res["status"] != "success":
            print(f"❌ Failed to setup arena workspace: {ws_res.get('message')}")
            return

        workspace_path = Path(ws_res["path"])

        # 2. 注入缺陷代码 (Static Corpus)
        print(f"💉 [Arena] Injecting static corpus to {workspace_path}...")
        for filename, content in case["files"].items():
            (workspace_path / filename).write_text(content)

        start_time = time.time()

        # 3. 呼叫 Agent (在此我们使用 Coordinator 模拟调用, 实际应接入 D-Genesis 或外网 Agent)
        print(f"🤖 [Arena] Dispatching agent '{model_id}' to fix the bug...")

        # [Simulated Agent Action] -> Agent reads task, sees test fail, edits file.
        # We mock the successful repair here for testing the Harness pipeline.
        fixed_code = "def divide(a, b):\n    if b == 0: return 0\n    return a / b\n"
        (workspace_path / "calculator.py").write_text(fixed_code)

        # Agent calls test via ToolDispatcher
        res = Coordinator.call(
            "bos://tool/sys.shell/execute",
            {
                "command": case["test_cmd"],
                "_task_id": task_id,  # 这会自动触发 cwd chroot
            },
        )

        duration = time.time() - start_time
        success = res.get("status") == "success" and res.get("exit_code") == 0

        # 4. 生成多维评分报告
        self._generate_report(task_id, model_id, case_id, success, duration)

        # 5. 清理战场
        ws_manager.remove_workspace(task_id)
        print("🧹 [Arena] Arena workspace cleaned up.")

    def _generate_report(
        self, task_id: str, model_id: str, case_id: str, success: bool, duration: float
    ):
        """从数据库读取真实数据并生成评分报告"""
        eu_consumed = 0.0
        trace_count = 0

        # 1. 查询 EU 消耗 (从 ACT-metabolic.db)
        try:
            db_path = self.root / "organs/D-Economy/data/ACT-metabolic.db"
            if db_path.exists():
                conn = sqlite3.connect(str(db_path))
                # 模糊匹配 task_id 相关的备注记录
                row = conn.execute(
                    "SELECT SUM(amount) FROM eu_ledger WHERE metadata LIKE ?", (f"%{task_id}%",)
                ).fetchone()
                if row and row[0]:
                    eu_consumed = abs(row[0])
                conn.close()
        except Exception:
            pass

        # 2. 查询 Trace 跨度数 (从 traces.db)
        try:
            db_path = self.root / "organs/D-Memory/data/traces.db"
            if db_path.exists():
                conn = sqlite3.connect(str(db_path))
                row = conn.execute(
                    "SELECT COUNT(*) FROM neural_traces WHERE trace_id LIKE ? OR metadata LIKE ?",
                    (f"%{task_id}%", f"%{task_id}%"),
                ).fetchone()
                if row:
                    trace_count = row[0]
                conn.close()
        except Exception:
            pass

        print("\n📊 --- B-OS ARENA BENCHMARK REPORT ---")
        print(f"Task ID   : {task_id}")
        print(f"Model/Agent: {model_id}")
        print(f"Case ID   : {case_id}")
        print(f"Result    : {'✅ PASS' if success else '❌ FAIL'}")
        print(f"Duration  : {duration:.2f} seconds")
        print(f"Metabolism: -{eu_consumed:.2f} EU consumed")
        print(f"Neural Hops: {trace_count} execution spans")

        # 智力密度 = 100 / (EU * 耗时 * (1 + Trace冗余))
        # 简化版：成功则给分，消耗越低分越高
        if success and duration > 0:
            # 防止除以零
            denominator = (eu_consumed + 0.1) * (duration + 0.1) * (1 + trace_count * 0.05)
            score = 1000 / denominator
        else:
            score = 0

        print(f"🧠 Intelligence Density Score: {score:.2f}")
        print("---------------------------------------\n")


if __name__ == "__main__":
    arena = ArenaEngine()
    arena.run_benchmark("math_bug_001")
