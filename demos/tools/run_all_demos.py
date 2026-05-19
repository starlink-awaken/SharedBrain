from __future__ import annotations
#!/usr/bin/env python3
"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
Summary: Unified demo runner — exercises all major B-OS subsystems.
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run All Demos ≡ Module
# 内涵 ≝ {Run, All, Demos}
# 外延 ≝ {e | e ∈ Demos ∧ implements(e, RunAllDemos)}
# 功能 ⊢ {Run_All, All_Demos, Demos_Init}
# =============================================================================


import importlib
import json
import os
import sys
import tempfile
import time
import traceback
from dataclasses import dataclass
from pathlib import Path

# ---------------------------------------------------------------------------
# Bootstrap
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ["BOS_ENV"] = "test"
os.environ["BOS_ROOT"] = str(PROJECT_ROOT)

_tmpdir = os.environ.get("BOS_DEMO_TMPDIR") or tempfile.mkdtemp(prefix="bos_demo_")
os.makedirs(_tmpdir, exist_ok=True)
os.environ.setdefault("BOS_REGISTRY_DB", os.path.join(_tmpdir, "registry.db"))
os.environ.setdefault("BOS_ROUTER_DB", os.path.join(_tmpdir, "messages.db"))

from demos.tools import governance_cockpit_demo_runner


# ---------------------------------------------------------------------------
# Result tracking (mirrors tests/integration/test_e2e_fullchain_scenarios.py)
# ---------------------------------------------------------------------------
@dataclass
class StepResult:
    category: str
    module: str
    status: str  # PASS / FAIL / SKIP
    duration_ms: float
    error: str = ""


def run_step(category: str, module_path: str, results: list[StepResult]) -> bool:
    """Import *module_path*, call its ``main()``, record timing."""
    t0 = time.monotonic()
    try:
        mod = importlib.import_module(module_path)
        main_fn = getattr(mod, "main", None)
        if main_fn is None:
            results.append(StepResult(category, module_path, "SKIP", 0.0, "no main()"))
            return False
        main_fn()
        elapsed = (time.monotonic() - t0) * 1000
        results.append(StepResult(category, module_path, "PASS", round(elapsed, 1)))
        return True
    except Exception as exc:  # noqa: BLE001
        elapsed = (time.monotonic() - t0) * 1000
        tb = traceback.format_exc()
        results.append(
            StepResult(
                category,
                module_path,
                "FAIL",
                round(elapsed, 1),
                f"{type(exc).__name__}: {exc}\n{tb[-300:]}",
            )
        )
        return False


def run_callable_step(
    category: str,
    label: str,
    func,
    results: list[StepResult],
) -> bool:
    """Run a plain callable step and record timing like module-backed demos."""
    t0 = time.monotonic()
    try:
        func()
        elapsed = (time.monotonic() - t0) * 1000
        results.append(StepResult(category, label, "PASS", round(elapsed, 1)))
        return True
    except Exception as exc:  # noqa: BLE001
        elapsed = (time.monotonic() - t0) * 1000
        tb = traceback.format_exc()
        results.append(
            StepResult(
                category,
                label,
                "FAIL",
                round(elapsed, 1),
                f"{type(exc).__name__}: {exc}\n{tb[-300:]}",
            )
        )
        return False


# ---------------------------------------------------------------------------
# Demo registry — one canonical module per category
# ---------------------------------------------------------------------------
DEMOS: list[tuple[str, str]] = [
    ("01-quickstart",          "demos.01-quickstart.demo_01_system_boot"),
    ("02-core-scenarios",      "demos.02-core-scenarios.demo_11_14_core_scenarios"),
    ("03-advanced",            "demos.03-advanced.demo_20_23_advanced"),
    ("04-integration",         "demos.04-integration.demo_30_31_integration"),
    ("05-benchmark",           "demos.05-benchmark.demo_40_41_benchmark"),
    ("06-business-scenarios",  "demos.06-business-scenarios.demo_50_54_business"),
    ("07-industry-solutions",  "demos.07-industry-solutions.demo_60_64_industry"),
    ("08-troubleshooting",     "demos.08-troubleshooting.demo_70_74_troubleshooting"),
    ("09-integrations",        "demos.09-integrations.demo_80_84_integrations"),
    ("10-enterprise",          "demos.10-enterprise-solutions.demo_90_94_enterprise"),
    ("11-startup",             "demos.11-startup-solutions.demo_100_104_startup"),
    ("12-research",            "demos.12-research-solutions.demo_110_114_research"),
    ("13-government",          "demos.13-government-solutions.demo_120_124_government"),
    ("14-education",           "demos.14-education-solutions.demo_130_134_education"),
]
GOVERNANCE_COCKPIT_CATEGORY = "governance-cockpit"


def _available_categories() -> list[str]:
    """Return the full list of runnable categories in unified demo order."""
    return [category for category, _ in DEMOS] + [GOVERNANCE_COCKPIT_CATEGORY]


def _write_governance_cockpit_demo_manifest(bundle_dir: Path) -> Path:
    """Seed a tiny governance cockpit bundle manifest for unified demo validation."""
    bundle_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = bundle_dir / "manifest.json"
    manifest_path.write_text(
        json.dumps(
            {
                "site": {
                    "title": "Hive Sovereignty Cockpit Demo",
                    "kind": "governance-cockpit-demo",
                    "generated_at": "2026-03-26 10:00:00 UTC",
                    "primary_task_id": "task-demo-suite",
                },
                "summary": {
                    "total_tasks": 2,
                    "critical": 0,
                    "attention": 1,
                    "contained": 0,
                    "stable": 1,
                },
                "pages": {
                    "index": "index.html",
                    "primary": "task-demo-suite.html",
                    "tasks": {
                        "task-demo-suite": "task-demo-suite.html",
                        "task-demo-stable": "task-demo-stable.html",
                    },
                },
                "tasks": [
                    {
                        "task_id": "task-demo-suite",
                        "page_name": "task-demo-suite.html",
                        "risk": "medium",
                        "severity": "warning",
                        "concern": "live_degraded_workers",
                        "hero": "Enter Safe Mode",
                        "local_possession": {
                            "role_id": "role-demo-suite",
                            "governance_scope": "cockpit",
                            "owner_id": "@Prime",
                        },
                        "local_command": {
                            "title": "Exit Local Possession",
                            "command": "bos unpossess",
                        },
                    },
                    {
                        "task_id": "task-demo-stable",
                        "page_name": "task-demo-stable.html",
                        "risk": "low",
                        "severity": "success",
                        "concern": "stable",
                        "hero": "Review Audit",
                    },
                ],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    return manifest_path


def _run_governance_cockpit_demo() -> None:
    """Run the governance cockpit manifest demo as part of the unified demo suite."""
    output_dir = Path(_tmpdir) / "governance-cockpit-demo"
    _write_governance_cockpit_demo_manifest(output_dir)
    exit_code = governance_cockpit_demo_runner.main([str(output_dir)])
    if exit_code != 0:
        raise RuntimeError(f"governance cockpit demo runner exited with {exit_code}")


def _importable(module_path: str) -> str:
    """Convert hyphenated module paths to valid Python identifiers for importlib."""
    # Directories use hyphens but Python needs dots/underscores for importlib,
    # so we resolve the file on disk and use spec_from_file_location instead.
    return module_path


def _import_from_path(category: str, dotted: str, results: list[StepResult]) -> bool:
    """Import a demo module that lives under a hyphen-named directory."""
    parts = dotted.split(".")
    # Reconstruct file path: docs/archive/legacy_20260428/demos/01-quickstart/demo_01_system_boot.py
    rel = Path(*parts).with_suffix(".py")
    filepath = PROJECT_ROOT / rel
    if not filepath.exists():
        results.append(StepResult(category, dotted, "SKIP", 0.0, f"file not found: {rel}"))
        return False

    t0 = time.monotonic()
    try:
        spec = importlib.util.spec_from_file_location(dotted, filepath)
        if spec is None or spec.loader is None:
            results.append(StepResult(category, dotted, "SKIP", 0.0, "bad spec"))
            return False
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        main_fn = getattr(mod, "main", None)
        if main_fn is None:
            results.append(StepResult(category, dotted, "SKIP", 0.0, "no main()"))
            return False
        main_fn()
        elapsed = (time.monotonic() - t0) * 1000
        results.append(StepResult(category, dotted, "PASS", round(elapsed, 1)))
        return True
    except Exception as exc:  # noqa: BLE001
        elapsed = (time.monotonic() - t0) * 1000
        tb = traceback.format_exc()
        results.append(
            StepResult(
                category,
                dotted,
                "FAIL",
                round(elapsed, 1),
                f"{type(exc).__name__}: {exc}\n{tb[-300:]}",
            )
        )
        return False


# ---------------------------------------------------------------------------
# Summary printer
# ---------------------------------------------------------------------------
def print_summary(results: list[StepResult], total_ms: float):
    icon = {"PASS": "✅", "FAIL": "❌", "SKIP": "⏭️"}
    hdr = f"{'Category':<25} {'Status':^8} {'Time (ms)':>10}"
    sep = "-" * len(hdr)

    print("\n" + "=" * 60)
    print("  📊 Demo Suite Summary")
    print("=" * 60)
    print(hdr)
    print(sep)
    for r in results:
        sym = icon.get(r.status, "?")
        print(f"{r.category:<25} {sym} {r.status:^6} {r.duration_ms:>10.1f}")
    print(sep)

    passed = sum(1 for r in results if r.status == "PASS")
    failed = sum(1 for r in results if r.status == "FAIL")
    skipped = sum(1 for r in results if r.status == "SKIP")
    print(f"Total: {passed} passed, {failed} failed, {skipped} skipped  ({total_ms / 1000:.1f}s)")

    if failed:
        print("\n❌ Failures:")
        for r in results:
            if r.status == "FAIL":
                print(f"  {r.category}: {r.error[:200]}")
    print()


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    args = list(sys.argv[1:])
    only_category = ""
    if args and args[0] == "--list":
        print("Available demo steps:")
        for category in _available_categories():
            print(f"- {category}")
        return
    if len(args) >= 2 and args[0] == "--only":
        only_category = str(args[1]).strip()

    print("=" * 60)
    print("  🚀 SharedBrain B-OS — Unified Demo Runner")
    print(f"  Temp dir: {_tmpdir}")
    if only_category:
        print(f"  Filter: {only_category}")
    print("=" * 60)

    results: list[StepResult] = []
    t_start = time.monotonic()

    for category, module_path in DEMOS:
        if only_category and category != only_category:
            continue
        print(f"\n{'─' * 60}")
        print(f"▶ {category}")
        print(f"{'─' * 60}")
        _import_from_path(category, module_path, results)

    if not only_category or only_category == GOVERNANCE_COCKPIT_CATEGORY:
        print(f"\n{'─' * 60}")
        print(f"▶ {GOVERNANCE_COCKPIT_CATEGORY}")
        print(f"{'─' * 60}")
        run_callable_step(
            GOVERNANCE_COCKPIT_CATEGORY,
            "demos.tools.governance_cockpit_demo_runner",
            _run_governance_cockpit_demo,
            results,
        )

    total_ms = (time.monotonic() - t_start) * 1000
    print_summary(results, total_ms)


if __name__ == "__main__":
    main()
