"""Module for updating the metabolic ledger schema with resilience columns."""
import os
import sqlite3

def migrate():
    """Adds retry columns to the metabolic_particles table."""
    db_path = "organs/D-Execution/data/tasks.db"
    
    conn = sqlite3.connect(db_path)
    try:
        print(f"Applying migration (resilience) to {db_path}...")
        # SQLite ALTER TABLE doesn't support multiple columns in one statement easily
        # or IF NOT EXISTS for columns in older versions.
        # We'll try each one.
        columns = [
            ("retry_count", "INTEGER DEFAULT 0"),
            ("max_retries", "INTEGER DEFAULT 3"),
            ("failure_reason", "TEXT")
        ]
        
        for col_name, col_type in columns:
            try:
                conn.execute(f"ALTER TABLE metabolic_particles ADD COLUMN {col_name} {col_type}")
                print(f"  Added column: {col_name}")
            except sqlite3.OperationalError as e:
                if "duplicate column name" in str(e):
                    print(f"  Column already exists: {col_name}")
                else:
                    raise
        
        conn.commit()
        print("Migration successful.")
    except Exception as e:
        print(f"Migration failed: {e}")
    finally:
        conn.close()

if __name__ == "__main__":
    migrate()
