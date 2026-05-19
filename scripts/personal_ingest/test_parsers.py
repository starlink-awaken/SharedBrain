from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Parsers ≡ Test
# 内涵 ≝ {Test, Parsers}
# 外延 ≝ {e | e ∈ Scripts ∧ implements(e, TestParsers)}
# 功能 ⊢ {Test_Parsers, Init_Test, Validate_Parsers}
# =============================================================================

# ---
# domain: scripts
# layer: test
# status: compatibility
# ---
"""Compatibility tests for :mod:`scripts.personal_ingest` facades."""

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
