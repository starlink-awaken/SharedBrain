from __future__ import annotations

# ---
# domain: tests
# layer: unit
# status: active
# ---
from pathlib import Path

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODULE_PATH = PROJECT_ROOT / "scripts" / "governance" / "check_graphify_tool_env.py"


def _load_module():
    return load_module_from_path("check_graphify_tool_env_under_test", MODULE_PATH)


def test_parse_tool_python_from_shebang_returns_uv_tool_python_path() -> None:
    module = _load_module()

    shebang = "#!/Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3\n"

    assert (
        module.parse_tool_python_from_shebang(shebang)
        == "/Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3"
    )


def test_inspect_graphify_tool_env_reports_missing_openai_with_remediation(tmp_path) -> None:
    module = _load_module()
    graphify_bin = tmp_path / "graphify"
    graphify_bin.write_text(
        "#!/Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3\n",
        encoding="utf-8",
    )

    report = module.inspect_graphify_tool_env(
        graphify_bin=graphify_bin,
        probe_result={"graphify": True, "openai": False},
    )

    assert report.exit_code == 2
    assert report.tool_python == "/Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3"
    assert report.missing_modules == ("openai",)
    assert (
        report.remediation_command
        == "uv pip install --python /Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3 openai"
    )


def test_main_returns_2_and_prints_remediation_when_openai_missing(tmp_path, capsys) -> None:
    module = _load_module()
    graphify_bin = tmp_path / "graphify"
    graphify_bin.write_text(
        "#!/Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3\n",
        encoding="utf-8",
    )

    exit_code = module.main(
        [
            "--graphify-bin",
            str(graphify_bin),
            "--probe-result",
            "graphify=1,openai=0",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 2
    assert "openai" in captured.out
    assert "uv pip install --python /Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3 openai" in captured.out


def test_main_returns_0_when_tool_env_is_healthy(tmp_path, capsys) -> None:
    module = _load_module()
    graphify_bin = tmp_path / "graphify"
    graphify_bin.write_text(
        "#!/Users/xiamingxing/.local/share/uv/tools/graphifyy/bin/python3\n",
        encoding="utf-8",
    )

    exit_code = module.main(
        [
            "--graphify-bin",
            str(graphify_bin),
            "--probe-result",
            "graphify=1,openai=1",
        ]
    )

    captured = capsys.readouterr()

    assert exit_code == 0
    assert "healthy" in captured.out.lower()
