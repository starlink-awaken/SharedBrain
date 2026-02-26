import os
import sys
from pathlib import Path

# Add paths for imports
root = Path(os.getcwd())
sys.path.append(str(root / "08-infrastructure/02-systems/memory"))
sys.path.append(str(root / "08-infrastructure/02-systems/sovereign"))
sys.path.append(str(root / "08-infrastructure/02-systems/cortex"))

from hive_memory import HiveMemory  # noqa: E402
from key_manager import SovereignKeyManager  # noqa: E402


def seed_architect_pro_gene():
    print("--- Seeding Pro-GENE for @Architect ---")
    memory = HiveMemory(db_path="07-memory/04-sqlite/hive_memory.db")
    km = SovereignKeyManager(root_dir=root)

    role = "@Architect"
    memory.create_agent(role, 100.0)

    # 1. Ensure Gene exists
    memory.execute_write(
        "INSERT OR REPLACE INTO genes (gene_id, name, type, author) VALUES (?, ?, ?, ?)",
        ("Architect_Hardener", "Architect Hardener Pack", "logic_scaffolding", role)
    )

    # 2. Add Logic Fragments
    fragments = [
        ("intent_penetration_v1", "Logic to deconstruct user goals into 10-pillar primitives."),
        ("verification_v1", "Pre-action axiom check and post-action audit protocol."),
        ("sovereign_sign_v1", "Hardware-level signature enforcement for design docs.")
    ]

    for key, content in fragments:
        sig = km.sign_fragment(content)
        memory.execute_write(
            "INSERT OR REPLACE INTO gene_fragments (gene_id, fragment_key, content, signature, priority) VALUES (?, ?, ?, ?, ?)",
            ("Architect_Hardener", key, content, sig, 100)
        )
        print(f"  ✓ Seeded fragment: {key}")

if __name__ == "__main__":
    seed_architect_pro_gene()
