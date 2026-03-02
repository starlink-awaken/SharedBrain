import sqlite3
import os
import sys

def migrate(db_path):
    """
    Apply the roles schema to the database.
    """
    print(f"Migrating database at {db_path}...")
    
    # Read schema file
    schema_path = os.path.join(os.path.dirname(__file__), '../data/schema/roles_schema.sql')
    with open(schema_path, 'r') as f:
        schema_sql = f.read()
    
    # Connect to DB and execute schema
    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.executescript(schema_sql)
        conn.commit()
        print("Migration successful.")
    except Exception as e:
        conn.rollback()
        print(f"Migration failed: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python 001_create_roles_tables.py <db_path>")
        sys.exit(1)
    
    migrate(sys.argv[1])
