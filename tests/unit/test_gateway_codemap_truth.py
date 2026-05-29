# ---
# domain: D-Gateway
# layer: test
# status: active
# ---
from __future__ import annotations

from pathlib import Path


def test_gateway_codemap_tracks_current_p2p_entrypoints() -> None:
    codemap = Path("docs/CODEMAPS/D-Gateway.md").read_text(encoding="utf-8")

    assert "p2p_manager.py" not in codemap
    assert "### P2PManager" not in codemap
    assert "p2p_discovery.py" in codemap
    assert "### P2PDiscovery" in codemap
