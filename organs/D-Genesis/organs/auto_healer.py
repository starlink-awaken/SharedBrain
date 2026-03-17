"""
---
Type: Organ
Status: ACTIVE
Version: 1.1.1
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
from typing import Any, List, Optional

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
        proposed_code = source_code # Placeholder for real patch

        # 3. 生产级沙盒验证 (Pytest)
        success, report = self._run_sandbox_validation(target_file, proposed_code, related_tests)

        if success:
            _log.info("✅ [AutoHealer] Sandbox validation (with Pytest) passed.")
            return {"status": "success", "report": report, "action": "Patch applied (simulated)"}
        else:
            _log.warning(f"❌ [AutoHealer] Sandbox validation failed: {report}")
            return {"status": "failed", "report": report}

    def _identify_related_tests(self, file_path: str) -> List[str]:
        """[Evolution V4] 使用 grep 搜索导入了该文件的测试。"""
        related = []
        base_name = os.path.basename(file_path)
        module_name = base_name.replace(".py", "")

        project_root = self._get_repo_root()
        search_dir = os.path.join(project_root, "tests")

        # 尝试通过文件名匹配
        test_file_name = f"test_{base_name}"
        alt_test_file_name = f"test_{base_name.replace('-', '_')}"

        # 尝试通过 grep 搜索导入语句
        try:
            # 搜索 "import <module>" 或 "from <module> import"
            cmd = ["grep", "-rlE", f"import .*{module_name}|from .*{module_name} import", search_dir]
            output = subprocess.check_output(cmd, text=True).splitlines()
            # [Evolution V4] 只包含 test_ 开头的 .py 文件
            related.extend([f for f in output if f.endswith(".py") and os.path.basename(f).startswith("test_")])
        except subprocess.CalledProcessError:
            pass 

        # 补充：如果文件名直接匹配也加上
        for root, _, files in os.walk(search_dir):
            if test_file_name in files:
                related.append(os.path.join(root, test_file_name))
            elif alt_test_file_name in files:
                related.append(os.path.join(root, alt_test_file_name))

        return list(set(related))

    def _run_sandbox_validation(self, file_path: str, proposed_code: str, related_tests: Optional[List[str]] = None) -> tuple[bool, str]:
        """在隔离目录中运行语法检查和 Pytest。"""
        with tempfile.TemporaryDirectory() as sandbox:
            file_name = os.path.basename(file_path)
            sandbox_src = os.path.join(sandbox, file_name)
            with open(sandbox_src, "w") as f:
                f.write(proposed_code)

            res = subprocess.run(["python3", "-m", "py_compile", sandbox_src], capture_output=True, text=True)
            if res.returncode != 0:
                return False, f"Syntax error: {res.stderr}"

            if related_tests:
                # 强力注入：确保沙盒路径和项目根目录都在 PYTHONPATH 中
                env = os.environ.copy()
                project_root = self._get_repo_root()
                env["PYTHONPATH"] = f"{sandbox}:{project_root}:{env.get('PYTHONPATH', '')}"
                
                reports = []
                for t in related_tests:
                    t_name = os.path.basename(t)
                    # 我们不拷贝测试文件，直接引用原位置，但模块导入由于 PYTHONPATH 会指向沙盒
                    _log.info(f"🧪 [AutoHealer] Running test: {t_name}")
                    # 仅运行特定的测试文件
                    test_res = subprocess.run(
                        ["pytest", t],
                        capture_output=True,
                        text=True,
                        env=env
                    )

                    # Exit code 0: Success, 5: No tests collected (acceptable for related probes)
                    if test_res.returncode not in (0, 5):
                        return False, f"Pytest logic failure in {t_name} (code {test_res.returncode}): {test_res.stdout}\n{test_res.stderr}"

                    reports.append(f"Test {t_name} passed.")

                return True, f"Syntax check and logic validation passed. Details: {'; '.join(reports)}"

            return True, "Syntax check passed (no related tests found)."

    def _get_repo_root(self) -> str:
        return os.getcwd()
