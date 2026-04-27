import sys
import os
from pathlib import Path

# Add project root to sys.path
sys.path.append(str(Path(__file__).parent.parent))

from organs.D_Memory.organs.fact_graph import FactGraph

def main():
    db_path = "data/db/organs/memory/fact_graph.db"
    if not os.path.exists(db_path):
        print(f"Error: {db_path} not found.")
        sys.exit(1)

    fg = FactGraph(db_path=db_path)
    
    # Conflict 1: Positive view
    fact_a_id = fg.add_fact("Coffee", "impact_on_aging", "slows aging by stabilizing mitochondrial DNA", metadata={"source": "Journal of Longevity (2026)"})
    print(f"Added Fact A: {fact_a_id}")
    
    # Conflict 2: Negative view
    fact_b_id = fg.add_fact("Coffee", "impact_on_telomeres", "accelerates telomere decay in heavy consumers", metadata={"source": "Telomere Research Review (2026)"})
    print(f"Added Fact B: {fact_b_id}")

    print("Success: Conflicting knowledge 'Coffee slows aging' vs 'Coffee accelerates telomere decay' injected.")

if __name__ == "__main__":
    main()
