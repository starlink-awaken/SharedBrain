import sqlite3
import json
import uuid
from pathlib import Path

def inject_facts():
    db_path = "data/db/organs/memory/fact_graph.db"
    jsonld_path = "data/longevity_real_2026.jsonld"
    
    if not Path(jsonld_path).exists():
        print(f"Error: {jsonld_path} not found")
        return

    with open(jsonld_path, "r") as f:
        data = json.load(f)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    for fact in data["facts"]:
        fact_id = str(uuid.uuid4())
        sub = fact["topic"]
        pred = "is_breakthrough"
        obj = fact["content"]
        metadata = json.dumps({"source": fact["source"], "context": "2026 clinical trials"})
        
        try:
            cursor.execute("""
                INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (fact_id, sub, pred, obj, metadata, "local_prime"))
            print(f"Injected fact: {sub}")
        except sqlite3.IntegrityError:
            print(f"Fact already exists: {sub}")
            
    conn.commit()
    conn.close()
    print("Injection complete.")

if __name__ == "__main__":
    inject_facts()
