-- Role Memory Schema

CREATE TABLE IF NOT EXISTS role_memories (
    memory_id TEXT PRIMARY KEY,
    role_id TEXT NOT NULL,
    type TEXT NOT NULL,
    content TEXT NOT NULL, -- JSON or string
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    metadata TEXT, -- JSON
    
    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX IF NOT EXISTS idx_mem_role ON role_memories(role_id);
CREATE INDEX IF NOT EXISTS idx_mem_type ON role_memories(type);
CREATE INDEX IF NOT EXISTS idx_mem_updated ON role_memories(updated_at);
