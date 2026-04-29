# ---
# domain: scripts
# layer: test
# status: compatibility
# ---
"""Compatibility tests for :mod:`scripts.personal_ingest` facades."""
from __future__ import annotations

import importlib


def test_parser_modules_delegate_to_workflows() -> None:
    bindings = [
        ("parse_wechat", "parse_line"),
        ("parse_wechat", "parse_file"),
        ("parse_wechat", "to_jsonld"),
        ("parse_notes", "parse_markdown"),
        ("parse_notes", "parse_file"),
        ("parse_notes", "to_jsonld"),
        ("parse_bookmarks", "parse_file"),
        ("parse_bookmarks", "to_jsonld"),
        ("ingest_to_factgraph", "inject_jsonld"),
        ("tracker", "needs_sync"),
        ("tracker", "mark_synced"),
        ("tracker", "get_changed_files"),
        ("run_pipeline", "phase1_extract"),
        ("run_pipeline", "phase2_ingest"),
        ("run_pipeline", "phase3_verify"),
    ]

    for module_name, binding_name in bindings:
        script_module = importlib.import_module(f"scripts.personal_ingest.{module_name}")
        workflow_module = importlib.import_module(f"workflows.personal_ingest.{module_name}")
        assert getattr(script_module, binding_name) is getattr(workflow_module, binding_name)
