from __future__ import annotations

import importlib
import os
from pathlib import Path


def test_wave3_stub_module_import_is_side_effect_free(monkeypatch) -> None:
    monkeypatch.delenv("BOS_ROOT", raising=False)

    module = importlib.import_module("tests.integration.conftest_wave3")
    module = importlib.reload(module)

    assert "BOS_ROOT" not in os.environ
    assert module._WAVE3_RUNTIME_ROOT is None


def test_wave3_stub_defaults_bos_root_to_isolated_runtime_dir(monkeypatch) -> None:
    monkeypatch.delenv("BOS_ROOT", raising=False)

    module = importlib.import_module("tests.integration.conftest_wave3")
    module = importlib.reload(module)
    module.inject_base_membrane_stub()

    runtime_root = Path(os.environ["BOS_ROOT"])

    assert runtime_root != module._PROJECT_ROOT
    assert runtime_root.exists()
    assert (runtime_root / "data").is_dir()
    assert (runtime_root / "logs").is_dir()
    assert (runtime_root / "run").is_dir()
    assert (runtime_root / "tmp").is_dir()


def test_wave3_stub_replaces_repo_root_bos_root(monkeypatch) -> None:
    repo_root = Path(__file__).resolve().parents[2]
    monkeypatch.setenv("BOS_ROOT", str(repo_root))

    module = importlib.import_module("tests.integration.conftest_wave3")
    module = importlib.reload(module)
    module.inject_base_membrane_stub()

    runtime_root = Path(os.environ["BOS_ROOT"])

    assert runtime_root != repo_root
    assert runtime_root != module._PROJECT_ROOT


def test_wave3_stub_overrides_preimported_project_paths(monkeypatch) -> None:
    monkeypatch.delenv("BOS_ROOT", raising=False)

    importlib.import_module("nucleus.Z_Microkernel.organs.paths")
    module = importlib.import_module("tests.integration.conftest_wave3")
    module = importlib.reload(module)
    module.inject_base_membrane_stub()

    paths_module = importlib.import_module("nucleus.Z_Microkernel.organs.paths")
    runtime_root = Path(os.environ["BOS_ROOT"])

    assert paths_module.ProjectPaths.get_core_db_path("discovery.db") == runtime_root / "data" / "discovery.db"
