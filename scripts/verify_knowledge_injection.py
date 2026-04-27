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
    
    topics = ["Telomeres", "Senolytics", "NMN/NAD+", "Trends"]
    found_all = True
    
    print(f"Verifying knowledge in {db_path}...")
    for topic in topics:
        results = fg.query(sub=topic, pred="is_breakthrough")
        if results:
            print(f"✅ Found fact for {topic}: {results[0]['obj'][:60]}...")
        else:
            print(f"❌ Missing fact for {topic}")
            found_all = False
            
    if found_all:
        print("Success: Physical evidence of knowledge injection verified.")
    else:
        print("Failure: One or more facts are missing.")
        sys.exit(1)

if __name__ == "__main__":
    main()
