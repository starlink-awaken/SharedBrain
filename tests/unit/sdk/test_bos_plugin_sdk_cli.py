# ---
# domain: sdk
# layer: test
# status: active
# ---
from __future__ import annotations

import importlib.util
from pathlib import Path

from click.testing import CliRunner

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CLI_PATH = PROJECT_ROOT / "sdk" / "bos-plugin-sdk" / "bos_plugin_sdk" / "cli.py"


def _load_cli_module():
    spec = importlib.util.spec_from_file_location("bos_plugin_sdk_cli_test", CLI_PATH)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_init_writes_readme_with_empty_capabilities_placeholder(tmp_path: Path) -> None:
    runner = CliRunner()
    cli_module = _load_cli_module()

    with runner.isolated_filesystem(temp_dir=str(tmp_path)):
        result = runner.invoke(cli_module.main, ["init", "demo-plugin"])

        assert result.exit_code == 0
        readme = Path("demo-plugin/README.md").read_text(encoding="utf-8")
        assert "## Capabilities" in readme
        assert "- (none)" in readme
        assert "{cap}" not in readme
