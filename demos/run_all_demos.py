#!/usr/bin/env python3
"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Authority: demos/AGENTS.md
Layer: L3
Summary: Unified demo runner — exercises all major B-OS subsystems.
---
"""
from __future__ import annotations

import importlib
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
PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

os.environ["BOS_ENV"] = "test"
os.environ["BOS_ROOT"] = str(PROJECT_ROOT)

_tmpdir = tempfile.mkdtemp(prefix="bos_demo_")
os.environ.setdefault("BOS_REGISTRY_DB", os.path.join(_tmpdir, "registry.db"))
os.environ.setdefault("BOS_ROUTER_DB", os.path.join(_tmpdir, "messages.db"))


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


def _importable(module_path: str) -> str:
    """Convert hyphenated module paths to valid Python identifiers for importlib."""
    # Directories use hyphens but Python needs dots/underscores for importlib,
    # so we resolve the file on disk and use spec_from_file_location instead.
    return module_path


def _import_from_path(category: str, dotted: str, results: list[StepResult]) -> bool:
    """Import a demo module that lives under a hyphen-named directory."""
    parts = dotted.split(".")
    # Reconstruct file path: demos/01-quickstart/demo_01_system_boot.py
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
    print("=" * 60)
    print("  🚀 SharedBrain B-OS — Unified Demo Runner")
    print(f"  Temp dir: {_tmpdir}")
    print("=" * 60)

    results: list[StepResult] = []
    t_start = time.monotonic()

    for category, module_path in DEMOS:
        print(f"\n{'─' * 60}")
        print(f"▶ {category}")
        print(f"{'─' * 60}")
        _import_from_path(category, module_path, results)

    total_ms = (time.monotonic() - t_start) * 1000
    print_summary(results, total_ms)


if __name__ == "__main__":
    main()
