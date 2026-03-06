with open("organs/D-Economy/organs/metabolic_lock.py", "r") as f:
    content = f.read()

if "SQLiteRelationalPlugin" not in content:
    import_stmt = "from nucleus.Z_Microkernel.engine.sqlite_provider import SQLiteRelationalPlugin\n"
    content = content.replace("import sqlite3\n", import_stmt)
    
    old_init = """        self._init_db()

    def _init_db(self):
        schema = \"\"\"
        CREATE TABLE IF NOT EXISTS global_locks (
            lock_key TEXT PRIMARY KEY,
            locked_by TEXT,
            expires_at REAL
        );
        \"\"\"
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(schema)
            conn.commit()"""
            
    new_init = """        self.db = SQLiteRelationalPlugin(self.db_path)
        self.db.connect()
        self._init_db()

    def _init_db(self):
        self.db.execute(\"\"\"
        CREATE TABLE IF NOT EXISTS global_locks (
            lock_key TEXT PRIMARY KEY,
            locked_by TEXT,
            expires_at REAL
        )\"\"\")"""
    content = content.replace(old_init, new_init)
    
    old_acquire = """        with sqlite3.connect(self.db_path) as conn:
            conn.execute("BEGIN EXCLUSIVE")
            try:
                # 清理过期锁
                conn.execute("DELETE FROM global_locks WHERE expires_at < ?", (time.time(),))
                
                # 检查锁是否存在
                cursor = conn.execute("SELECT locked_by FROM global_locks WHERE lock_key=?", (lock_key,))
                if cursor.fetchone():
                    return False
                    
                # 写入新锁
                expires_at = time.time() + ttl
                conn.execute("INSERT INTO global_locks (lock_key, locked_by, expires_at) VALUES (?, ?, ?)",
                             (lock_key, self.owner_id, expires_at))
                conn.commit()
                return True
            except Exception:
                conn.rollback()
                return False"""
                
    new_acquire = """        try:
            with self.db.begin_transaction() as conn:
                # 清理过期锁
                conn.execute("DELETE FROM global_locks WHERE expires_at < ?", (time.time(),))
                
                # 检查锁是否存在
                cursor = conn.execute("SELECT locked_by FROM global_locks WHERE lock_key=?", (lock_key,))
                if cursor.fetchone():
                    return False
                    
                # 写入新锁
                expires_at = time.time() + ttl
                conn.execute("INSERT INTO global_locks (lock_key, locked_by, expires_at) VALUES (?, ?, ?)",
                             (lock_key, self.owner_id, expires_at))
                return True
        except Exception:
            return False"""
    content = content.replace(old_acquire, new_acquire)

    old_release = """        with sqlite3.connect(self.db_path) as conn:
            conn.execute("DELETE FROM global_locks WHERE lock_key=? AND locked_by=?", (lock_key, self.owner_id))
            conn.commit()"""
            
    new_release = """        self.db.execute("DELETE FROM global_locks WHERE lock_key=? AND locked_by=?", (lock_key, self.owner_id))"""
    content = content.replace(old_release, new_release)
    
    with open("organs/D-Economy/organs/metabolic_lock.py", "w") as f:
        f.write(content)
