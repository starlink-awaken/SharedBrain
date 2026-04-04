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


def test_authority_auditor_resolves_bare_authority_to_nearest_ancestor_file(
    tmp_path: Path,
) -> None:
    """Bare filenames should resolve relative to the referencing file's directory tree."""
    (tmp_path / "AGENTS.md").write_text("---\nAuthority: SELF\n---\nRoot\n", encoding="utf-8")
    docs_dir = tmp_path / "docs"
    guides_dir = docs_dir / "guides"
    guides_dir.mkdir(parents=True)
    (docs_dir / "AGENTS.md").write_text("---\nAuthority: SELF\n---\nDocs\n", encoding="utf-8")
    (
        guides_dir / "topic.md"
    ).write_text("---\nAuthority: AGENTS.md\n---\nTopic\n", encoding="utf-8")

    auditor = AuthorityAuditor(str(tmp_path))
    auditor.scan_files()
    auditor.build_graph()

    assert auditor._resolve_authority_path("AGENTS.md", "docs/guides/topic.md") == "docs/AGENTS.md"
    assert auditor.authority_graph["docs/guides/topic.md"] == ["docs/AGENTS.md"]


def test_authority_auditor_resolves_root_file_when_no_nearer_match_exists(tmp_path: Path) -> None:
    """Bare root authorities like SOUL.md should resolve to the repository root file."""
    (tmp_path / "SOUL.md").write_text("---\nAuthority: SELF\n---\nSoul\n", encoding="utf-8")
    nested_dir = tmp_path / "docs" / "active"
    nested_dir.mkdir(parents=True)
    (nested_dir / "plan.md").write_text("---\nAuthority: SOUL.md\n---\nPlan\n", encoding="utf-8")

    auditor = AuthorityAuditor(str(tmp_path))
    auditor.scan_files()

    assert auditor._resolve_authority_path("SOUL.md", "docs/active/plan.md") == "SOUL.md"


def test_authority_auditor_traces_multi_hop_chain_with_relative_keys(tmp_path: Path) -> None:
    """Authority chains should remain in relative-path key space across multiple hops."""
    (tmp_path / "SOUL.md").write_text("---\nAuthority: SELF\n---\nSoul\n", encoding="utf-8")
    docs_dir = tmp_path / "docs"
    guides_dir = docs_dir / "guides"
    guides_dir.mkdir(parents=True)
    (docs_dir / "AGENTS.md").write_text("---\nAuthority: SOUL.md\n---\nDocs\n", encoding="utf-8")
    (
        guides_dir / "topic.md"
    ).write_text("---\nAuthority: AGENTS.md\n---\nTopic\n", encoding="utf-8")

    auditor = AuthorityAuditor(str(tmp_path))
    auditor.scan_files()

    assert auditor.trace_authority_chain("docs/guides/topic.md") == [
        "docs/guides/topic.md",
        "docs/AGENTS.md",
        "SOUL.md",
    ]


def test_authority_auditor_treats_numeric_authority_as_non_reference_metadata(
    tmp_path: Path,
) -> None:
    """Numeric Authority levels in AGENTS docs should not be audited as markdown references."""
    (tmp_path / "AGENTS.md").write_text("---\nAuthority: 1\n---\nBody\n", encoding="utf-8")

    auditor = AuthorityAuditor(str(tmp_path))
    result = auditor.audit()

    assert result.missing_authority == []
    assert result.broken_references == []
    assert result.circular_dependencies == []
    assert result.orphan_nodes == []


def test_authority_auditor_skips_self_when_resolving_parent_agents_file(tmp_path: Path) -> None:
    """A nested AGENTS.md should resolve bare AGENTS.md to its parent navigator, not itself."""
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "AGENTS.md").write_text("---\nAuthority: SELF\n---\nBin\n", encoding="utf-8")
    (tmp_path / "bin" / "devtools").mkdir()
    (
        tmp_path / "bin" / "devtools" / "AGENTS.md"
    ).write_text("---\nAuthority: AGENTS.md\n---\nDevtools\n", encoding="utf-8")

    auditor = AuthorityAuditor(str(tmp_path))
    result = auditor.audit()

    assert auditor._resolve_authority_path("AGENTS.md", "bin/devtools/AGENTS.md") == "bin/AGENTS.md"
    assert result.circular_dependencies == []


def test_authority_auditor_does_not_fallback_explicit_paths_to_same_filename(
    tmp_path: Path,
) -> None:
    """A broken explicit path should stay broken instead of degrading into a self-cycle."""
    (tmp_path / "docs").mkdir()
    (
        tmp_path / "docs" / "foo.md"
    ).write_text("---\nAuthority: missing/path/foo.md\n---\nFoo\n", encoding="utf-8")

    auditor = AuthorityAuditor(str(tmp_path))
    result = auditor.audit()

    assert result.broken_references == [("docs/foo.md", "missing/path/foo.md")]
    assert result.circular_dependencies == []
