import os
import sys
from datetime import datetime, timedelta

# Add path for matrix
sys.path.append(os.path.join(os.getcwd(), "08-infrastructure/02-systems/matrix"))

from graph_db import MatrixGraphDB

class MatrixGardener:
    """
    Maintains the Matrix Graph by pruning low-utility or stale episodic nodes.
    Reduces system entropy.
    """
    def __init__(self, db: MatrixGraphDB):
        self.db = db

    def prune_low_utility(self, threshold: float = 0.2):
        """Move low utility episodic nodes to archives or delete."""
        with self.db.connect() as conn: # Assuming I add a connect method or use internal path
            pass 
        # For prototype, we'll use the existing API if possible or direct SQL
        print(f"Gardening: Scanning for nodes with utility < {threshold}...")
        # Direct SQL for pruning
        import sqlite3
        with sqlite3.connect(self.db.db_path) as conn:
            cursor = conn.cursor()
            # Find episodic nodes older than 7 days with low utility
            seven_days_ago = (datetime.now() - timedelta(days=7)).isoformat()
            
            cursor.execute("""
                DELETE FROM edges 
                WHERE source_id IN (SELECT id FROM nodes WHERE type='episodic' AND utility_q < ? AND created_at < ?)
                OR target_id IN (SELECT id FROM nodes WHERE type='episodic' AND utility_q < ? AND created_at < ?)
            """, (threshold, seven_days_ago, threshold, seven_days_ago))
            
            cursor.execute("""
                DELETE FROM nodes 
                WHERE type='episodic' AND utility_q < ? AND created_at < ?
            """, (threshold, seven_days_ago))
            
            deleted = conn.total_changes
            conn.commit()
            print(f"Gardening Complete: Pruned {deleted} stale/low-utility relations and nodes.")

if __name__ == "__main__":
    from graph_db import MatrixGraphDB
    db = MatrixGraphDB()
    gardener = MatrixGardener(db)
    gardener.prune_low_utility()
