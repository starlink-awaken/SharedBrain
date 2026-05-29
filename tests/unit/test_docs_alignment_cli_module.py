# ---
# domain: D-Logos
# layer: test
# status: active
# ---
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]


def test_docs_alignment_cli_verify_runs_as_module_with_input_file(tmp_path: Path) -> None:
    input_path = tmp_path / "diff-report.json"
    output_path = tmp_path / "verify-result.json"
    input_path.write_text(
        json.dumps(
            {
                "summary": {
                    "alignment_rate": "100.0%",
                    "total_diffs": 0,
                    "diff_type_b": 0,
                    "diff_type_d": 0,
                }
            }
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "bin.devtools.docs_alignment.cli",
            "verify",
            "--input",
            str(input_path),
            "--threshold",
            "90",
            "--output",
            str(output_path),
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 0, result.stderr or result.stdout
    assert output_path.exists()
