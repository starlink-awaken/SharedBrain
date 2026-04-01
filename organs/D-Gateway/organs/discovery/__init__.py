# ---
# domain: D-Gateway
# layer: organ
# status: active
# ---
from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Copilot"
Layer: L3
Summary: "Public API for the D-Gateway discovery sub-package."
Authority: organs/D-Gateway/AGENTS.md
---
"""

from .dht_routing import DHTRoutingTable, xor_distance
from .peer_discovery import PeerDiscovery

__all__ = [
    "DHTRoutingTable",
    "PeerDiscovery",
    "xor_distance",
]
