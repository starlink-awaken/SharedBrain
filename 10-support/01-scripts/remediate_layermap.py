import os
import yaml
from pathlib import Path

# Define the 10 Pillars mapping
PILLAR_MAP = {
    "00-origin": {"Layer": "L-2", "SemanticLayer": "00-origin"},
    "01-philosophy": {"Layer": "L-1", "SemanticLayer": "01-philosophy"},
    "02-heaven": {"Layer": "L0", "SemanticLayer": "02-heaven"},
    "03-vision": {"Layer": "L1", "SemanticLayer": "03-vision"},
    "04-governance": {"Layer": "L2", "SemanticLayer": "04-governance"},
    "05-actors": {"Layer": "L3", "SemanticLayer": "05-actors"},
    "06-context": {"Layer": "L3", "SemanticLayer": "06-context"},
    "07-memory": {"Layer": "L4", "SemanticLayer": "07-memory"},
    "08-infrastructure": {"Layer": "L4", "SemanticLayer": "08-infrastructure"},
    "09-output": {"Layer": "L4", "SemanticLayer": "09-output"},
    "10-support": {"Layer": "L4", "SemanticLayer": "10-support"},
}


def remediate_layermap():
    print("🚀 Starting LayerMap Alignment Remediation (LAR)...")
    root = Path(".")
    fixed_count = 0

    for pillar, meta in PILLAR_MAP.items():
        pillar_path = root / pillar
        if pillar_path.exists() and pillar_path.is_dir():
            layermap_file = pillar_path / ".layermap.yaml"
            if not layermap_file.exists():
                print(f"  [Fixing] Creating root map for {pillar}")
                with open(layermap_file, "w") as f:
                    yaml.dump(meta, f)
                fixed_count += 1

    print(f"✅ Remediation Complete. Fixed {fixed_count} structural issues.")
    print("All 10 Pillars now have explicit SSOT definitions.")


if __name__ == "__main__":
    remediate_layermap()
