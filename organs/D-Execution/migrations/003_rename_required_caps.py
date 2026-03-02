"""Module for renaming required_caps to required_capabilities in metabolic ledger."""
import os
import sqlite3

def migrate():
    """Renames required_caps to required_capabilities."""
    db_path = "organs/D-Execution/data/tasks.db"
    
    conn = sqlite3.connect(db_path)
    try:
        print(f"Renaming column in {db_path}...")
        conn.execute("ALTER TABLE metabolic_particles RENAME COLUMN required_caps TO required_capabilities")
        conn.commit()
        print("Migration successful.")
    except sqlite3.OperationalError as e:
        if "no such column" in str(e):
            print("  Column already renamed or doesn't exist.")
        else:
            raise
    except Exception as e:
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
