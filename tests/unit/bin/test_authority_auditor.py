# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

from pathlib import Path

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
