import subprocess
import pytest
import os

def test_no_eval_usages():
    """Verify zero eval() usages in nucleus and organs."""
    result = subprocess.run(
        ["grep", "-rn", "eval(", "nucleus/", "organs/", "--include=*.py"],
        capture_output=True,
        text=True
    )
    # We expect this to fail initially based on the audit report
    assert "eval(" not in result.stdout, f"Found eval() usages:\n{result.stdout}"

def test_no_exec_usages():
    """Verify zero exec() usages in nucleus and organs."""
    result = subprocess.run(
        ["grep", "-rn", "exec(", "nucleus/", "organs/", "--include=*.py"],
        capture_output=True,
        text=True
    )
    # We expect this to fail initially
    assert "exec(" not in result.stdout, f"Found exec() usages:\n{result.stdout}"

def test_no_layer_violations():
    """Verify zero layer isolation violations."""
    script_path = "bin/validate_layer_isolation.py"
    if not os.path.exists(script_path):
        pytest.skip("validate_layer_isolation.py not found")
        
    result = subprocess.run(
        ["python3", script_path],
        capture_output=True,
        text=True
    )
    # We expect this to fail initially (audit reported 46 violations)
    assert "violations: 0" in result.stdout or "No violations found" in result.stdout, \
        f"Layer violations detected:\n{result.stdout}"
