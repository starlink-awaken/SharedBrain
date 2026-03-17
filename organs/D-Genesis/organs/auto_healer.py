"""
---
Type: Organ
Status: ACTIVE
Version: 1.1.0
Owner: '@Architect'
Authority: organs/D-Genesis/AGENTS.md
Layer: L3
Summary: '自动化自愈闭环 (AutoHealer)：协调 EgoEngine, RefactoringEngine 和 GitExecutor，支持 Pytest 验证。'
---
"""

import logging
import os
import shutil
import subprocess
import tempfile
from typing import Any

from organs.D_Genesis.organs.refactoring_engine import RefactoringEngine

_log = logging.getLogger(__name__)

class AutoHealer:
    """自动化自愈管道 — 生产级升级版本"""

    def __init__(self):
        self.refactor_engine = RefactoringEngine()

    def heal(self, failure_pattern: str, target_file: str) -> dict[str, Any]:
        """
        触发基于故障模式的自动修复流程。
        """
        _log.info(f"🩺 [AutoHealer] Initiating healing process for: {failure_pattern}")

        try:
            with open(target_file) as f:
                source_code = f.read()
        except FileNotFoundError:
            return {"status": "error", "message": f"File {target_file} not found"}

        # 1. 识别关联测试
        related_tests = self._identify_related_tests(target_file)
        _log.info(f"🔍 [AutoHealer] Identified {len(related_tests)} related tests for {target_file}")

        # 2. 模拟补丁生成 (实际场景应调用 LLM)
        # 这里假设 proposed_code 已经由 refactor_engine 生成
        proposed_code = source_code # Placeholder

        # 3. 生产级沙盒验证 (Pytest)
        success, report = self._run_sandbox_validation(target_file, proposed_code, related_tests)

        if success:
            _log.info("✅ [AutoHealer] Sandbox validation (with Pytest) passed.")
            return {"status": "success", "report": report, "action": "Patch applied (simulated)"}
        else:
            _log.warning(f"❌ [AutoHealer] Sandbox validation failed: {report}")
            return {"status": "failed", "report": report}

    def _identify_related_tests(self, file_path: str) -> list[str]:
        """[Evolution V4] 使用 grep 搜索导入了该文件的测试。"""
        related = []
        base_name = os.path.basename(file_path)
        module_name = base_name.replace(".py", "")

        project_root = self._get_repo_root()
        search_dir = os.path.join(project_root, "tests")

        # 尝试通过文件名匹配
        test_file_name = f"test_{base_name}"
        # 特殊处理：如果原文件名带 dash，测试可能用 underscore
        alt_test_file_name = f"test_{base_name.replace('-', '_')}"

        # 尝试通过 grep 搜索导入语句
        try:
            # 搜索 "import <module>" 或 "from <module> import"
            cmd = ["grep", "-rlE", f"import .*{module_name}|from .*{module_name} import", search_dir]
            output = subprocess.check_output(cmd, text=True).splitlines()
            related.extend(output)
        except subprocess.CalledProcessError:
            pass # No matches found

        # 补充：如果文件名直接匹配也加上
        for root, _, files in os.walk(search_dir):
            if test_file_name in files:
                related.append(os.path.join(root, test_file_name))
            elif alt_test_file_name in files:
                related.append(os.path.join(root, alt_test_file_name))

        return list(set(related)) # Deduplicate

    def _run_sandbox_validation(self, file_path: str, proposed_code: str, related_tests: list[str] | None = None) -> tuple[bool, str]:
        """在隔离目录中运行语法检查和 Pytest。"""
        with tempfile.TemporaryDirectory() as sandbox:
            # 1. 写入修复后的代码
            file_name = os.path.basename(file_path)
            sandbox_src = os.path.join(sandbox, file_name)
            with open(sandbox_src, "w") as f:
                f.write(proposed_code)

            # 2. 语法检查
            res = subprocess.run(["python3", "-m", "py_compile", sandbox_src], capture_output=True, text=True)
            if res.returncode != 0:
                return False, f"Syntax error: {res.stderr}"

            # 3. 运行关联测试 (如果提供)
            if related_tests:
                reports = []
                for t in related_tests:
                    t_name = os.path.basename(t)
                    sandbox_test = os.path.join(sandbox, t_name)
                    # 将测试文件也拷贝到沙盒
                    shutil.copy(t, sandbox_test)

                    _log.info(f"🧪 [AutoHealer] Running test: {t_name}")
                    # 在沙盒目录下运行 pytest，这样当前目录就是沙盒，方便 import
                    test_res = subprocess.run(
                        ["pytest", t_name],
                        capture_output=True,
                        text=True,
                        cwd=sandbox
                    )

                    if test_res.returncode != 0:
                        return False, f"Pytest logic failure in {t_name}: {test_res.stdout}\n{test_res.stderr}"

                    reports.append(f"Test {t_name} passed.")

                return True, f"Syntax check and logic validation passed. Details: {'; '.join(reports)}"

            return True, "Syntax check passed (no related tests found)."

    def _get_repo_root(self) -> str:
        """Helper to find the project root."""
        return os.getcwd()
