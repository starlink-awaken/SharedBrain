import json
import os
import sys
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from organs.D_Memory.organs.fact_graph import FactGraph

def main():
    json_path = Path("data/deepsearch_longevity_2026.json")
    if not json_path.exists():
        print(f"Error: {json_path} not found.")
        return

    with open(json_path, "r") as f:
        data = json.load(f)

    db_path = "data/db/organs/memory/fact_graph.db"
    fg = FactGraph(db_path=db_path)
    
    # Inject facts
    for fact in data["facts"]:
        sub = fact["topic"]
        pred = "is_breakthrough"
        obj = fact["content"]
        fact_id = fg.add_fact(sub, pred, obj, metadata={"source": data["source"]})
        print(f"Added fact: {sub} -> {pred} -> {obj} (ID: {fact_id})")

    print(f"Success: All longevity facts stored in {db_path}.")

if __name__ == "__main__":
    main()
