import sqlite3
import json

def merge_nodes():
    db_path = "data/db/organs/memory/fact_graph.db"
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # 1. Update NMN efficiency importance and add muscle context
    cursor.execute("""
        UPDATE fact_triples 
        SET importance = 0.82, 
            metadata = ?
        WHERE sub = 'NMN' AND pred = 'efficiency_vs_NR' AND source_node_id = 'conflict_scenario'
    """, (json.dumps({"source": "Council-2026-0427", "context": "performance_peak", "tissue": "muscle"}),))
    
    # 2. Update NR efficiency importance and add liver context
    cursor.execute("""
        UPDATE fact_triples 
        SET importance = 0.74, 
            metadata = ?
        WHERE sub = 'NR' AND pred = 'efficiency_vs_NMN' AND source_node_id = 'conflict_scenario'
    """, (json.dumps({"source": "Council-2026-0427", "context": "metabolic_maintenance", "tissue": "liver"}),))
    
    conn.commit()
    conn.close()
    print("Task 11: Node weights merged in D-Memory based on Council deliberation.")

if __name__ == "__main__":
    merge_nodes()
