# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from bin.devtools.docs_alignment import cli


def test_run_verify_supports_package_relative_imports(tmp_path: Path) -> None:
    """run_verify should work when the CLI is executed via python -m package.module."""
    input_path = tmp_path / "diff-report.json"
    output_path = tmp_path / "verify-result.json"
    input_path.write_text(
        json.dumps(
            {
                "summary": {
                    "alignment_rate": "100.0%",
                    "total_declarations": 1,
                    "total_entities": 1,
                    "matched": 1,
                    "unmatched_doc": 0,
                    "diff_type_a": 0,
                    "diff_type_b": 0,
                    "diff_type_c": 0,
                    "diff_type_d": 0,
                    "total_diffs": 0,
                }
            }
        ),
        encoding="utf-8",
    )

    args = SimpleNamespace(
        input=str(input_path),
        threshold=90,
        fail_on="type_b",
        output=str(output_path),
    )

    cli.run_verify(args)

    payload = json.loads(output_path.read_text(encoding="utf-8"))
    assert payload["alignment_rate"] == "100.0%"
