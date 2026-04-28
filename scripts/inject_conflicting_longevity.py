import sqlite3
import uuid
import json

def inject_conflicts():
    db_path = "data/db/organs/memory/fact_graph.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Fact A: NMN muscle advantage
    f1 = (
        str(uuid.uuid4()), 
        "NMN", 
        "efficiency_vs_NR", 
        "+40% muscle NAD+ levels", 
        json.dumps({"source": "Journal of Bio-Energy 2026", "context": "muscle tissue"}), 
        "conflict_scenario"
    )
    
    # Fact B: NR liver advantage
    f2 = (
        str(uuid.uuid4()), 
        "NR", 
        "efficiency_vs_NMN", 
        "Superior absorption in liver markers", 
        json.dumps({"source": "Liver Health Review 2026", "context": "liver samples"}), 
        "conflict_scenario"
    )
    
    try:
        cursor.execute("INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id) VALUES (?,?,?,?,?,?)", f1)
        cursor.execute("INSERT INTO fact_triples (id, sub, pred, obj, metadata, source_node_id) VALUES (?,?,?,?,?,?)", f2)
        print("Injected conflicting facts for NR vs NMN.")
    except sqlite3.IntegrityError:
        print("Conflict facts already exist.")
        
    conn.commit()
    conn.close()

if __name__ == "__main__":
    inject_conflicts()
