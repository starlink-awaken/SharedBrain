# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from bin.devtools.governance.auditors import authority_auditor
from bin.devtools.governance.auditors.authority_auditor import AuthorityAuditor


def test_authority_auditor_scans_files_inside_hidden_root_directory(tmp_path: Path) -> None:
    """A hidden parent path should not make the entire audit root invisible."""
    hidden_root = tmp_path / ".shadow-root"
    hidden_root.mkdir()
    md_file = hidden_root / "README.md"
    md_file.write_text("---\nAuthority: SELF\n---\nBody\n", encoding="utf-8")

    auditor = AuthorityAuditor(str(hidden_root))

    auditor.scan_files()

    assert "README.md" in auditor.files


def test_authority_auditor_json_mode_keeps_machine_output_on_stdout(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    """JSON mode should emit parseable JSON to stdout and route progress logs elsewhere."""
    md_file = tmp_path / "README.md"
    md_file.write_text("---\nAuthority: SELF\n---\nBody\n", encoding="utf-8")

    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    monkeypatch.setattr(sys, "argv", ["authority_auditor.py", "--format", "json"])

    with pytest.raises(SystemExit) as excinfo:
        authority_auditor.main()

    captured = capsys.readouterr()

    assert excinfo.value.code == 0
    payload = json.loads(captured.out)
    assert payload["total_files"] == 1
    assert "Scanning files" in captured.err
    assert "Scanning files" not in captured.out
