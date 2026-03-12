from __future__ import annotations

"""
---
Type: Test
Status: ACTIVE
Layer: L2
Version: 1.0.0
Owner: '@Codex'
Authority: AGENTS.md
Created: 2026-03-10
Updated: 2026-03-10
Summary: ProjectPaths tests — ensure BOS root resolves to repository root by default
Tags:
  - test
  - paths
  - project-root
  - td-012
---
"""

import importlib
from pathlib import Path


def _load_project_paths_class():
    module = importlib.import_module("nucleus.Z_Microkernel.organs.paths")
    return module.ProjectPaths


def test_project_paths_root_defaults_to_repository_root(monkeypatch):
    monkeypatch.delenv("BOS_ROOT", raising=False)
    expected_root = Path(__file__).resolve().parents[3]
    ProjectPaths = _load_project_paths_class()
    assert ProjectPaths.root() == expected_root


def test_project_paths_root_respects_bos_root_override(monkeypatch, tmp_path):
    monkeypatch.setenv("BOS_ROOT", str(tmp_path))
    ProjectPaths = _load_project_paths_class()
    assert ProjectPaths.root() == tmp_path
