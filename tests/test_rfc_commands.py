"""Tests for commands/tasks.py — RFC CLI handlers."""

import sys
from pathlib import Path
from unittest.mock import MagicMock, patch

# Bootstrap sys.path
_ROOT = Path(__file__).resolve().parents[1]
_SCRIPTS = _ROOT / "10-support/01-scripts"
_COMMANDS = _ROOT / "10-support/03-bridge/commands"
sys.path.insert(0, str(_SCRIPTS))
sys.path.insert(0, str(_COMMANDS))
sys.path.insert(0, str(_ROOT / "10-support/03-bridge"))


RFC_MINIMAL_CONTENT = """---
ID: RFC-TEST-001
Type: RFC
Status: DRAFT
Title: "Test RFC"
Owner: '@Prime'
Layer: L3
Authority: 04-governance/INDEX.md
Created: '2026-01-01'
Updated: '2026-01-02'
---

# RFC-TEST-001: Test RFC
"""


def _make_mock_record(rfc_id="RFC-TEST-001", status="DRAFT"):
    return {
        "id": rfc_id,
        "title": "Test RFC",
        "status": status,
        "owner": "@Prime",
        "layer": "L3",
        "strategy": "Evolution",
        "pack": None,
        "file_path": "06-context/30-areas/rfc/active/RFC-TEST-001.md",
        "depends_on": "[]",
        "blocks": "[]",
        "cost_ecu": 0.0,
        "created_at": "2026-01-01",
        "updated_at": "2026-01-02",
        "promoted_at": None,
        "completed_at": None,
    }


# ── Import tasks module ───────────────────────────────────────────────────────

def test_tasks_module_imports():
    from tasks import TASKS_COMMANDS
    assert "rfc" in TASKS_COMMANDS
    assert "tasks" in TASKS_COMMANDS
    assert "提案" in TASKS_COMMANDS


def test_tasks_commands_are_callable():
    from tasks import TASKS_COMMANDS
    for key, handler in TASKS_COMMANDS.items():
        assert callable(handler), f"Command {key!r} is not callable"


# ── RFC dashboard ─────────────────────────────────────────────────────────────

def test_rfc_dashboard_returns_string():
    import rfc_scanner
    from tasks import _rfc_dashboard
    mock_rec = MagicMock()
    mock_rec.id = "RFC-001"
    mock_rec.title = "Test"
    mock_rec.status = "DRAFT"
    mock_rec.strategy = "Evolution"
    mock_rec.depends_on = []
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_dashboard([], {})
    assert isinstance(result, str)
    assert "RFC-001" in result


def test_rfc_dashboard_empty():
    import rfc_scanner
    from tasks import _rfc_dashboard
    with patch.object(rfc_scanner, "scan_all", return_value=[]):
        result = _rfc_dashboard([], {})
    assert "No RFC" in result


# ── RFC list ──────────────────────────────────────────────────────────────────

def test_rfc_list_no_filter():
    import rfc_scanner
    from tasks import _rfc_list
    mock_rec = MagicMock()
    mock_rec.id = "RFC-002"
    mock_rec.title = "Another RFC"
    mock_rec.status = "REVIEW"
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_list([], {})
    assert "RFC-002" in result


def test_rfc_list_with_status_filter():
    import rfc_scanner
    from tasks import _rfc_list
    mock_rec = MagicMock()
    mock_rec.id = "RFC-003"
    mock_rec.title = "Active RFC"
    mock_rec.status = "ACTIVE"
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_list(["--status", "ACTIVE"], {})
    assert "RFC-003" in result


def test_rfc_list_status_filter_excludes():
    import rfc_scanner
    from tasks import _rfc_list
    mock_rec = MagicMock()
    mock_rec.id = "RFC-003"
    mock_rec.title = "Active RFC"
    mock_rec.status = "ACTIVE"
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]):
        result = _rfc_list(["--status", "DRAFT"], {})
    assert "No RFCs found" in result


# ── RFC stats ─────────────────────────────────────────────────────────────────

def test_rfc_stats_returns_total():
    import rfc_scanner
    from tasks import _rfc_stats
    mock_rec = MagicMock()
    mock_rec.status = "DRAFT"
    mock_rec.cost_ecu = 0.0
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]), \
         patch.object(rfc_scanner, "refresh_index", return_value=None), \
         patch.object(rfc_scanner, "stats_by_status", return_value={"DRAFT": 1}), \
         patch.object(rfc_scanner, "stats_by_strategy", return_value={"Evolution": 1}):
        result = _rfc_stats([], {})
    assert "Total" in result or "1" in result


def test_rfc_stats_by_strategy():
    import rfc_scanner
    from tasks import _rfc_stats
    with patch.object(rfc_scanner, "scan_all", return_value=[]), \
         patch.object(rfc_scanner, "refresh_index", return_value=None), \
         patch.object(rfc_scanner, "stats_by_status", return_value={}), \
         patch.object(rfc_scanner, "stats_by_strategy", return_value={"Evolution": 2}):
        result = _rfc_stats(["--by-strategy"], {})
    assert "Evolution" in result


# ── RFC refresh ───────────────────────────────────────────────────────────────

def test_rfc_refresh_success():
    import rfc_scanner
    from tasks import _rfc_refresh
    mock_rec = MagicMock()
    with patch.object(rfc_scanner, "scan_all", return_value=[mock_rec]), \
         patch.object(rfc_scanner, "refresh_index", return_value=None):
        result = _rfc_refresh([], {})
    assert "1" in result or "refresh" in result.lower()


# ── RFC deps ──────────────────────────────────────────────────────────────────

def test_rfc_deps_no_args():
    from tasks import _rfc_deps
    result = _rfc_deps([], {})
    assert "Usage" in result


def test_rfc_deps_empty_tree():
    import rfc_scanner
    from tasks import _rfc_deps
    with patch.object(rfc_scanner, "get_deps_tree", return_value={}):
        result = _rfc_deps(["RFC-001"], {})
    assert "no dependencies" in result


def test_rfc_deps_with_tree():
    import rfc_scanner
    from tasks import _rfc_deps
    tree = {"RFC-000": {}}
    with patch.object(rfc_scanner, "get_deps_tree", return_value=tree):
        result = _rfc_deps(["RFC-001"], {})
    assert "RFC-000" in result


# ── TASKS_COMMANDS registration ───────────────────────────────────────────────

def test_get_dispatcher_includes_rfc():
    """Verify TASKS_COMMANDS are in the global command dispatcher."""
    sys.path.insert(0, str(_ROOT / "10-support/03-bridge"))
    from commands import get_dispatcher
    dispatcher = get_dispatcher()
    assert "rfc" in dispatcher
    assert "tasks" in dispatcher
    assert "提案" in dispatcher
