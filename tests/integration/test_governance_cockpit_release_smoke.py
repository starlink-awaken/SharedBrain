# ---
# domain: D-Governance
# layer: integration-test
# status: active
# ---
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_run_all_demos_governance_cockpit_honors_bos_demo_tmpdir(tmp_path: Path) -> None:
    env = os.environ.copy()
    env["BOS_DEMO_TMPDIR"] = str(tmp_path / "release-smoke")
    env["BOS_ENV"] = "test"
    env["PYTHONPATH"] = str(PROJECT_ROOT)
    env["TERM"] = "dumb"
    env["NO_COLOR"] = "1"

    result = subprocess.run(
        [sys.executable, "docs/archive/legacy_20260428/demos/tools/run_all_demos.py", "--only", "governance-cockpit"],
        cwd=PROJECT_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )

    artifacts_dir = Path(env["BOS_DEMO_TMPDIR"]) / "governance-cockpit-demo" / "consumer-artifacts"

    assert result.returncode == 0, result.stderr
    assert f"Temp dir: {env['BOS_DEMO_TMPDIR']}" in result.stdout
    assert (artifacts_dir / "consumer-summary.html").exists()
    assert (artifacts_dir / "consumer-summary.json").exists()
