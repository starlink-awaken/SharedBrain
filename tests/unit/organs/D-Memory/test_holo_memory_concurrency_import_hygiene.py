from __future__ import annotations

import importlib.util
import sys
from pathlib import Path


def test_concurrency_module_import_does_not_pollute_sentence_transformers(monkeypatch) -> None:
    module_path = Path(__file__).with_name("test_holo_memory_concurrency.py")
    module_name = "tests.unit.organs.D_Memory.test_holo_memory_concurrency_import_probe"

    monkeypatch.delitem(sys.modules, "sentence_transformers", raising=False)
    monkeypatch.delitem(sys.modules, module_name, raising=False)

    spec = importlib.util.spec_from_file_location(module_name, module_path)
    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module

    spec.loader.exec_module(module)

    assert "sentence_transformers" not in sys.modules
