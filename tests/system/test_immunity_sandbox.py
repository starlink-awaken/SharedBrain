# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

import os
import sys
from pathlib import Path

# Setup paths
BOS_ROOT = Path(os.getcwd())
os.environ["BOS_ROOT"] = str(BOS_ROOT)

sys.path.insert(0, str(BOS_ROOT / "organs/D-Immunity/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

# Ensure we load workspace_sandbox from the correct path (organs/D-Execution/organs),
# not a cached version from another test module.
sys.modules.pop("workspace_sandbox", None)

from syntax_auditor import SyntaxAuditor
from workspace_sandbox import WorkspaceSandbox


def test_immunity():
    print("--- [B-OS Immunity Sandbox Test] ---")
    auditor = SyntaxAuditor()
    sandbox = WorkspaceSandbox(source_path=".", workspace_id="task_test_001")

    # 1. Test Naming Convention (Rule-A)
    print("\n[Test 1] Naming Aesthetics (L0 Law)")
    bad_name = "src/bad_module_name.py"
    good_name = "src/good-module-name.py"

    res1 = auditor.audit_file_naming(bad_name)
    print(f"File: {bad_name} -> Valid: {res1.is_valid}, Error: {res1.error_msg}")

    res2 = auditor.audit_file_naming(good_name)
    print(f"File: {good_name} -> Valid: {res2.is_valid}, Error: {res2.error_msg}")

    # 2. Test Syntax Auditor (AST)
    print("\n[Test 2] Python AST Syntax Check")
    bad_code = "def foo():\nprint('Missing indent')"
    good_code = "def foo():\n    print('Good indent')"

    res3 = auditor.audit_python_syntax(bad_code)
    print(f"Bad Code Valid: {res3.is_valid}, Error: {res3.error_msg}")

    res4 = auditor.audit_python_syntax(good_code)
    print(f"Good Code Valid: {res4.is_valid}, Error: {res4.error_msg}")

    # 3. Test Sandbox Isolation
    print("\n[Test 3] Workspace Sandbox Lifecycle")
    # Clean up old sandbox if exists
    if Path(sandbox.workspace_path).exists():
        import shutil

        shutil.rmtree(Path(sandbox.workspace_path))

    with sandbox:
        print(f"Entered Sandbox: {Path(sandbox.workspace_path)}")
        # Simulate worker writing a file in the sandbox
        test_file = Path(sandbox.workspace_path) / "test-output.txt"
        test_file.write_text("Hello from the isolated sandbox")
        print(f"Worker wrote to: {test_file}")

    # Check if sandbox captured the diffs after exit
    diffs = sandbox.get_diffs()
    print(f"\nSandbox Exit Diffs Captured: {list(diffs.keys())}")

    print("------------------------------------")


if __name__ == "__main__":
    test_immunity()
