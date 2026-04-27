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
    
    print(f"Verifying coffee consensus in {db_path}...")
    
    # 1. Check dosage nodes
    mod_results = fg.query(sub="Coffee_Moderate", pred="impact_on_mitochondria")
    heavy_results = fg.query(sub="Coffee_Heavy", pred="impact_on_telomeres")
    
    found_all = True
    if mod_results and "stabilizes" in mod_results[0]["obj"]:
        print("✅ Verified: Coffee_Moderate -> stabilizing impact found.")
    else:
        print("❌ Missing or incorrect: Coffee_Moderate impact.")
        found_all = False
        
    if heavy_results and "accelerates" in heavy_results[0]["obj"]:
        print("✅ Verified: Coffee_Heavy -> accelerating decay impact found.")
    else:
        print("❌ Missing or incorrect: Coffee_Heavy impact.")
        found_all = False
        
    # 2. Check relationship
    links = fg.query(sub="Coffee", pred="has_dosage_variant")
    if len(links) >= 2:
        print(f"✅ Verified: Root 'Coffee' has {len(links)} dosage variants linked.")
        for link in links:
            print(f"   - Linked to: {link['obj']}")
    else:
        print(f"❌ Missing: Dosage variant links (found {len(links)}).")
        found_all = False
        
    if found_all:
        print("Success: Consensus logic output verified in FactGraph.")
    else:
        print("Failure: Consensus verification failed.")
        sys.exit(1)

if __name__ == "__main__":
    main()
