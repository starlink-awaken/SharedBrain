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
# Test Bos Plugin Sdk Cli ≡ Test
# 内涵 ≝ {Test, Bos, Plugin, Sdk, Cli}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestBosPluginSdkCli)}
# 功能 ⊢ {Test_Bos, Bos_Plugin, Plugin_Init}
# =============================================================================

# ---
# domain: sdk
# layer: test
# status: active
# ---

from pathlib import Path

from click.testing import CliRunner

from tests.unit.bootstrap import load_module_from_path

PROJECT_ROOT = Path(__file__).resolve().parents[3]
CLI_PATH = PROJECT_ROOT / "sdk" / "bos-plugin-sdk" / "bos_plugin_sdk" / "cli.py"


def _load_cli_module():
    return load_module_from_path("bos_plugin_sdk_cli_test", CLI_PATH)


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
