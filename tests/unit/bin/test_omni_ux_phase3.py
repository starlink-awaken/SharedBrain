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
# Test Omni Ux Phase3 ≡ Test
# 内涵 ≝ {Test, Omni, Ux, Phase3}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestOmniUxPhase3)}
# 功能 ⊢ {Test_Omni, Omni_Ux, Ux_Init}
# =============================================================================

import json
from unittest.mock import MagicMock, patch

from bin.bos_cli.mcp_cmd import handle_mcp
from bin.bos_cli.plugin import handle_plugin_list


class TestHybridUXPhase3:
    def test_mcp_status_json_offline(self, capsys):
        args = MagicMock(mcp_cmd="status", json=True)
        with (
            patch("os.path.exists", return_value=False),
            patch("urllib.request.urlopen", side_effect=OSError("offline")),
        ):
            handle_mcp(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data["online"] is False
        assert data["pid"] is None

    def test_plugin_list_json_empty(self, capsys):
        args = MagicMock(json=True)
        with patch("nucleus.Z_Spore.interfaces.plugin_loader.PluginLoader.discover", return_value=[]):
            handle_plugin_list(args)

        captured = capsys.readouterr()
        data = json.loads(captured.out)
        assert data == []
