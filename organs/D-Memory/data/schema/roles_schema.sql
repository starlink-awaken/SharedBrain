-- 角色档案主表
CREATE TABLE IF NOT EXISTS role_profiles (
    role_id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    type TEXT NOT NULL,
    version TEXT NOT NULL DEFAULT '1.0.0',
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    
    -- 人格特征 (JSON)
    personality TEXT NOT NULL,
    
    -- 权限配置 (JSON)
    permissions TEXT NOT NULL,
    
    -- 状态信息 (JSON)
    state TEXT NOT NULL,
    
    -- 元数据 (JSON)
    metadata TEXT,
    
    -- 索引字段
    status TEXT NOT NULL DEFAULT 'active',
    last_active REAL NOT NULL
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_role_type ON role_profiles(type);
CREATE INDEX IF NOT EXISTS idx_role_status ON role_profiles(status);
CREATE INDEX IF NOT EXISTS idx_role_last_active ON role_profiles(last_active);
CREATE INDEX IF NOT EXISTS idx_role_name ON role_profiles(name);

-- 角色关系表（预留，Phase 5 使用）
CREATE TABLE IF NOT EXISTS role_relationships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    from_role TEXT NOT NULL,
    to_role TEXT NOT NULL,
    relationship_type TEXT NOT NULL,
    trust_level REAL DEFAULT 0.5,
    interaction_count INTEGER DEFAULT 0,
    created_at REAL NOT NULL,
    updated_at REAL NOT NULL,
    
    FOREIGN KEY (from_role) REFERENCES role_profiles(role_id),
    FOREIGN KEY (to_role) REFERENCES role_profiles(role_id),
    UNIQUE(from_role, to_role, relationship_type)
);

CREATE INDEX IF NOT EXISTS idx_relationship_from ON role_relationships(from_role);
CREATE INDEX IF NOT EXISTS idx_relationship_to ON role_relationships(to_role);

-- 角色操作日志表
CREATE TABLE IF NOT EXISTS role_audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id TEXT NOT NULL,
    operation TEXT NOT NULL,
    details TEXT,
    timestamp REAL NOT NULL,
    worker_id TEXT,
    
    FOREIGN KEY (role_id) REFERENCES role_profiles(role_id)
);

CREATE INDEX IF NOT EXISTS idx_audit_role ON role_audit_log(role_id);
CREATE INDEX IF NOT EXISTS idx_audit_timestamp ON role_audit_log(timestamp);
