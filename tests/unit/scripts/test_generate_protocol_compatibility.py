# ---
# domain: tests
# layer: unit
# status: active
# ---
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "scripts/generate_protocol_compatibility.py"


def _load_module():
    module_name = "generate_protocol_compatibility_under_test"
    spec = importlib.util.spec_from_file_location(module_name, MODULE_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def test_generate_report_contains_runtime_negotiation_and_profile_surfaces() -> None:
    module = _load_module()
    report = module._generate_report({})

    assert report.runtime_negotiation
    minimal = next(item for item in report.profile_surfaces if item.profile == "minimal")
    full = next(item for item in report.profile_surfaces if item.profile == "full")
    assert full.command_count >= minimal.command_count
    assert "status" in minimal.commands


def test_main_generates_json_and_markdown(tmp_path, monkeypatch) -> None:
    module = _load_module()
    output_dir = tmp_path / "out"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "generate_protocol_compatibility.py",
            "--output-dir",
            str(output_dir),
            "--runtime-version",
            "langgraph=0.2.1",
        ],
    )

    rc = module.main()
    assert rc == 0
    json_path = output_dir / "protocol-compatibility.json"
    md_path = output_dir / "protocol-compatibility.md"
    assert json_path.exists()
    assert md_path.exists()
    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["runtime_negotiation"][0]["runtime"] == "langgraph"
    assert payload["runtime_negotiation"][0]["supported"] is True
