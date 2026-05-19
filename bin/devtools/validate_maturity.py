from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Validate Maturity ≡ Module
# 内涵 ≝ {Validate, Maturity}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ValidateMaturity)}
# 功能 ⊢ {Validate_Maturity, Init_Validate, Validate_Maturity}
# =============================================================================

# ---
# domain: devtools
# layer: tooling
# status: active
# ---
"""SharedBrain B-OS maturity validation gate.

Runs unit tests, topology audit, and lint checks, then reports a
module-count summary.  Exit 0 = all critical gates pass.
"""

import glob
import subprocess
import sys


def run_cmd(cmd: list[str], timeout: int = 600) -> tuple[int, str]:
    """Run *cmd* and return (returncode, merged stdout+stderr)."""
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        return 1, f"Command timed out after {timeout}s"


def check_tests() -> tuple[bool, str]:
    """Run unit tests and check pass rate."""
    code, output = run_cmd([
        "python3", "-m", "pytest", "tests/unit/", "-q",
        "--timeout=60", "--override-ini=addopts=",
        "--continue-on-collection-errors", "--tb=no",
    ])
    passed = code == 0
    return passed, f"Tests: {'PASS' if passed else 'FAIL'}"


def check_topology() -> tuple[bool, str]:
    """Run metadata audit for topology violations."""
    code, output = run_cmd(["python3", "bin/metadata_audit.py", "--strict"])
    passed = "violations total: 0" in output
    return passed, f"Topology: {'PASS' if passed else 'FAIL'}"


def check_lint() -> tuple[bool, str]:
    """Run ruff check and summarise findings."""
    _code, output = run_cmd(["ruff", "check", ".", "--statistics"])
    lines = [
        ln for ln in output.split("\n")
        if ln.strip() and "E902" not in ln
    ]
    return True, f"Lint: {len(lines)} rule categories with findings"


def count_modules() -> dict[str, int]:
    """Count production .py modules per domain (excluding __init__)."""
    domains: dict[str, int] = {}
    patterns = [
        "organs/D-*/organs/*.py",
        "nucleus/Z-*/organs/*.py",
    ]
    for pattern in patterns:
        for filepath in glob.glob(pattern):
            if "__init__" in filepath or "__pycache__" in filepath:
                continue
            domain = filepath.split("/")[1]
            domains[domain] = domains.get(domain, 0) + 1
    return domains


def main() -> None:
    print("=" * 60)
    print("SharedBrain B-OS Maturity Validation")
    print("=" * 60)

    results: list[bool] = []

    # Check tests
    passed, msg = check_tests()
    results.append(passed)
    print(f"  {'✅' if passed else '❌'} {msg}")

    # Check topology
    passed, msg = check_topology()
    results.append(passed)
    print(f"  {'✅' if passed else '❌'} {msg}")

    # Check lint (informational — does not gate)
    _passed, msg = check_lint()
    print(f"  ℹ️  {msg}")

    # Module count
    modules = count_modules()
    total = sum(modules.values())
    print(f"\n  📦 Total production modules: {total}")
    for domain, count in sorted(modules.items()):
        print(f"     {domain}: {count}")

    print("\n" + "=" * 60)
    all_pass = all(results)
    print(f"  {'✅ ALL CHECKS PASSED' if all_pass else '❌ SOME CHECKS FAILED'}")
    print("=" * 60)

    sys.exit(0 if all_pass else 1)


if __name__ == "__main__":
    main()
