from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Summary: Unified developer commands for SharedBrain B-OS.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Dev Cmd ≡ Module
# 内涵 ≝ {Dev, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, DevCmd)}
# 功能 ⊢ {Dev_Cmd, Init_Dev, Validate_Cmd}
# =============================================================================


import argparse
import subprocess
import sys
from pathlib import Path

# Resolve paths relative to this file
BOS_CLI_DIR = Path(__file__).resolve().parent
REPO_ROOT = BOS_CLI_DIR.parent.parent
DEVTOOLS = REPO_ROOT / "bin" / "devtools"
CATALOG = REPO_ROOT / "docs" / "50-reference" / "52-devtools-catalog.md"


def run(
    cmd: list[str],
    *,
    cwd: str | Path | None = None,
    check: bool = False,
    capture_output: bool = False,
    text: bool = True,
) -> int:
    """Run a command and return its exit code."""
    print(f"▶  {' '.join(str(c) for c in cmd)}\n", flush=True)
    result = subprocess.run(
        cmd,
        cwd=cwd,
        check=check,
        capture_output=capture_output,
        text=text,
    )
    return result.returncode


def python(script: str | Path, extra_args: list[str] | None = None) -> int:
    """Run a Python devtools script with optional extra args."""
    return run([sys.executable, str(script)] + (extra_args or []))


# Command handlers
def cmd_lint(args: argparse.Namespace) -> int:
    flags = ["--fix"]
    if getattr(args, "unsafe", False):
        flags.append("--unsafe-fixes")
    return run([sys.executable, "-m", "ruff", "check", str(REPO_ROOT)] + flags, cwd=REPO_ROOT)


def cmd_test(args: argparse.Namespace) -> int:
    test_path = str(args.path) if getattr(args, "path", None) else str(REPO_ROOT / "tests" / "unit")
    pytest_args = [sys.executable, "-m", "pytest", test_path, "-v"]
    if getattr(args, "k", None):
        pytest_args += ["-k", args.k]
    return run(pytest_args, cwd=REPO_ROOT)


def cmd_check(args: argparse.Namespace) -> int:
    gov_script = DEVTOOLS / "governance" / "governance.py"
    arch_script = DEVTOOLS / "architecture_review.py"
    script = gov_script if gov_script.exists() else arch_script
    return python(script, getattr(args, "extra", []))


def cmd_health(args: argparse.Namespace) -> int:
    script = DEVTOOLS / "health_dashboard.py"
    return python(script)


def cmd_audit(args: argparse.Namespace) -> int:
    script = DEVTOOLS / "governance" / "auditors" / "authority_auditor.py"
    return python(script, getattr(args, "extra", []))


def cmd_scan(args: argparse.Namespace) -> int:
    script = DEVTOOLS / "scan_hardcoded_paths.py"
    return python(script, getattr(args, "extra", []))


def cmd_validate(args: argparse.Namespace) -> int:
    script = DEVTOOLS / "rule_validator.py"
    return python(script, getattr(args, "extra", []))


def cmd_contexts(args: argparse.Namespace) -> int:
    compiler = REPO_ROOT / "organs" / "D_Logos" / "organs" / "context_compiler.py"
    if getattr(args, "validate", None):
        return python(compiler, ["--validate", args.validate])
    if getattr(args, "find_missing", False):
        return python(compiler, ["--find-missing"])
    return python(compiler, ["--check-all"])


def cmd_authority(args: argparse.Namespace) -> int:
    enforcer = DEVTOOLS / "governance" / "authority_chain_enforcer.py"
    action = getattr(args, "action", "audit")
    extra = [action]
    if getattr(args, "dry_run", False):
        extra.append("--dry-run")
    if getattr(args, "path", None):
        extra += ["--path", str(args.path)]
    if getattr(args, "format", None):
        extra += ["--format", args.format]
    if getattr(args, "domain", None):
        extra += ["--domain", args.domain]
    return python(enforcer, extra)


def cmd_catalog(args: argparse.Namespace) -> int:
    if CATALOG.exists():
        print(f"📖  Devtools catalog: {CATALOG}")
        try:
            if sys.platform == "darwin":
                subprocess.run(["open", str(CATALOG)], check=False)
            elif sys.platform.startswith("linux"):
                subprocess.run(["xdg-open", str(CATALOG)], check=False)
        except OSError:
            return 0
        return 0
    return 1


def register_dev_parser(
    subparsers: argparse._SubParsersAction[argparse.ArgumentParser],
) -> None:
    dev_p = subparsers.add_parser("dev", help="B-OS Developer Toolbox")
    dev_sub = dev_p.add_subparsers(dest="dev_cmd", required=True)

    # lint
    p_lint = dev_sub.add_parser("lint", help="Ruff lint + auto-fix")
    p_lint.add_argument("--unsafe", action="store_true")
    p_lint.set_defaults(func=cmd_lint)

    # test
    p_test = dev_sub.add_parser("test", help="Run unit tests with pytest")
    p_test.add_argument("--path", type=Path)
    p_test.add_argument("-k", metavar="EXPR")
    p_test.set_defaults(func=cmd_test)

    # check
    p_check = dev_sub.add_parser("check", help="Architecture + governance review")
    p_check.add_argument("extra", nargs="*")
    p_check.set_defaults(func=cmd_check)

    # health (dev-specific TUI)
    p_health = dev_sub.add_parser("health", help="Live TUI health dashboard")
    p_health.set_defaults(func=cmd_health)

    # audit
    p_audit = dev_sub.add_parser("audit", help="Authority-chain audit")
    p_audit.add_argument("extra", nargs="*")
    p_audit.set_defaults(func=cmd_audit)

    # scan
    p_scan = dev_sub.add_parser("scan", help="Scan for hardcoded absolute paths")
    p_scan.add_argument("extra", nargs="*")
    p_scan.set_defaults(func=cmd_scan)

    # validate
    p_validate = dev_sub.add_parser("validate", help="Validate rules")
    p_validate.add_argument("extra", nargs="*")
    p_validate.set_defaults(func=cmd_validate)

    # authority
    p_auth = dev_sub.add_parser("authority", help="Authority chain audit / fix / report")
    p_auth.add_argument("action", choices=["audit", "fix", "report"])
    p_auth.add_argument("--dry-run", action="store_true")
    p_auth.add_argument("--path", type=Path)
    p_auth.add_argument("--format", choices=["text", "json"])
    p_auth.add_argument("--domain")
    p_auth.set_defaults(func=cmd_authority)

    # catalog
    dev_sub.add_parser("catalog", help="Show devtools catalog").set_defaults(func=cmd_catalog)

    # contexts
    p_ctx = dev_sub.add_parser("contexts", help="Validate AGENTS.md context files")
    p_ctx.add_argument("--validate")
    p_ctx.add_argument("--find-missing", action="store_true")
    p_ctx.add_argument("--check-all", action="store_true")
    p_ctx.set_defaults(func=cmd_contexts)


def handle_dev(args: argparse.Namespace) -> None:
    if hasattr(args, "func"):
        sys.exit(args.func(args))
