# ---
# Type: Logic
# Status: Active
# Version: 1.0
# Owner: '@Worker-Antigravity'
# Created: '2026-02-20'
# Layer: L4
# ---

import os
import json
import time
from pathlib import Path
from typing import Dict, Any

# 🎯 Mandatory Infrastructure Imports
from system_loader import SystemLoader, ModuleLoaders
from unified_models import ActionIntent


class HealthMetricsConnector:
    """
    RFC-016 Implementation: The Bridge to Visualization.
    Connects the logic-heavy Radar to the user-facing Hologram Dashboard.
    """

    def __init__(self, root_dir: str = "/Volumes/Model/Workspace/SharedBrain"):
        self.root_dir = Path(root_dir)
        self.radar_class = ModuleLoaders.load_health_radar()
        self.radar = self.radar_class(root_dir) if self.radar_class else None
        self.output_path = self.root_dir / "09-output/04-visuals/metrics-v2.json"

        # Load Governor for IO verification

        self.GovernorClass = ModuleLoaders.load_governor()
        self.governor = self.GovernorClass() if self.GovernorClass else None

    def sync_to_dashboard(self) -> bool:
        """Triggers a scan and pushes data to the dashboard JSON."""
        if not self.radar:
            print("[Connector] ERROR: HealthRadar not loaded.")
            return False

        print("🔄 [Connector] Syncing 12-dim metrics to Hologram Dashboard...")
        metrics = self.radar.scan_all_dimensions()

        # 🛡️ Governance Check before write
        # Use relative path for Matrix mapping
        try:
            rel_target = str(self.output_path.relative_to(self.root_dir))
        except ValueError:
            rel_target = str(self.output_path)

        intent = ActionIntent(
            actor="@Worker-Antigravity",
            operation="write",
            target_path=rel_target,
            target_layer=4,  # Output layer
            actor_layer=4,
        )

        if self.governor and not self.governor.pre_action_intercept(intent, actor_layer=4):
            print("[Connector] PERMISSION DENIED by In-situ Governor.")
            return False

        try:
            os.makedirs(self.output_path.parent, exist_ok=True)
            with open(self.output_path, "w") as f:
                json.dump(metrics, f, indent=2)
            print(f"✅ [Connector] Dashboard updated: {self.output_path}")
            return True
        except Exception as e:
            print(f"[Connector] Sync failed: {e}")
            return False


if __name__ == "__main__":
    connector = HealthMetricsConnector()
    connector.sync_to_dashboard()
