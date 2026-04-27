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
    
    # 1. Store the reconciled consensus facts
    fact1 = fg.add_fact(
        "Coffee_Moderate", 
        "impact_on_mitochondria", 
        "stabilizes mitochondrial DNA (positive)", 
        metadata={"consensus": "Council-2026-0427", "threshold": "< 3 cups/day"}
    )
    print(f"Stored Consensus Fact 1: {fact1}")
    
    fact2 = fg.add_fact(
        "Coffee_Heavy", 
        "impact_on_telomeres", 
        "accelerates telomere decay (negative)", 
        metadata={"consensus": "Council-2026-0427", "threshold": "> 5 cups/day"}
    )
    print(f"Stored Consensus Fact 2: {fact2}")
    
    # 2. Add the relationship between the root entity and the dosage nodes
    fg.add_fact("Coffee", "has_dosage_variant", "Coffee_Moderate")
    fg.add_fact("Coffee", "has_dosage_variant", "Coffee_Heavy")

    print("Success: Council synthesis extracted and stored in FactGraph.")

if __name__ == "__main__":
    main()
