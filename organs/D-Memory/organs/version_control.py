"""
---
Type: Organ
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: D-Memory
Constraint: "[!!] VERSION_CONTROL"
Summary: '知识版本控制 - 支持版本化、差异计算和回滚'
Tags:
- knowledge
- version
- diff
- rollback
"""
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import json
import time

# 注入路径
sys.path.insert(0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs"))
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane

@dataclass
class KnowledgeVersion:
    """知识版本"""
    version_id: str
    entity_id: str
    version: int
    content: Dict[str, Any]
    parent_version: Optional[int]
    created_by: str
    created_at: float
    metadata: Dict[str, Any]

@dataclass
class Branch:
    """分支"""
    branch_id: str
    name: str
    parent_branch_id: Optional[str]
    created_at: float
    is_active: bool

@dataclass
class DiffResult:
    """差异结果"""
    entity_id: str
    version_a: int
    version_b: int
    added: List[str]
    removed: List[str]
    modified: List[Dict[str, Any]]

class VersionControl(BaseMembrane):
    """知识版本控制"""
    
    def __init__(self, metadata_path: str):
        super().__init__(metadata_path=metadata_path)
        
        # 版本索引
        self.versions: Dict[str, List[KnowledgeVersion]] = {}  # {entity_id: [versions]}
        
        # 分支索引
        self.branches: Dict[str, Branch] = {}
        
        # 当前版本指针
        self.current_versions: Dict[str, int] = {}  # {entity_id: version}
        
        # 统计
        self.total_versions = 0
        self.total_branches = 0
        
        # 初始化数据库
        self._init_db()
        
    def _init_db(self):
        """初始化数据库"""
        import sqlite3
        db_path = str(Path(self._metadata_path).parent.parent / "data" / (Path(self._metadata_path).stem + ".db"))
        
        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")
        
        # 版本表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS knowledge_versions (
                version_id TEXT PRIMARY KEY,
                entity_id TEXT NOT NULL,
                version INTEGER NOT NULL,
                content TEXT NOT NULL,
                parent_version INTEGER,
                created_by TEXT NOT NULL,
                created_at REAL NOT NULL,
                metadata TEXT NOT NULL
            )
        """)
        
        # 分支表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS branches (
                branch_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                parent_branch_id TEXT,
                created_at REAL NOT NULL,
                is_active BOOLEAN NOT NULL
            )
        """)
        
        # 当前版本表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS current_versions (
                entity_id TEXT PRIMARY KEY,
                version INTEGER NOT NULL,
                updated_at REAL NOT NULL
            )
        """)
        
        # 创建索引
        conn.execute("CREATE INDEX IF NOT EXISTS idx_versions_entity ON knowledge_versions(entity_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_versions_version ON knowledge_versions(entity_id, version)")
        
        conn.commit()
        conn.close()
        
    def create_version(
        self,
        entity_id: str,
        content: Dict[str, Any],
        created_by: str = "system",
        metadata: Dict[str, Any] = None
    ) -> str:
        """
        创建新版本
        
        Args:
            entity_id: 实体ID
            content: 实体内容
            created_by: 创建者
            metadata: 元数据
            
        Returns:
            版本ID
        """
        import uuid
        
        # 获取当前最新版本号
        latest_version = self.current_versions.get(entity_id, 0)
        new_version = latest_version + 1
        
        version_id = str(uuid.uuid4())
        
        version = KnowledgeVersion(
            version_id=version_id,
            entity_id=entity_id,
            version=new_version,
            content=content,
            parent_version=latest_version if latest_version > 0 else None,
            created_by=created_by,
            created_at=time.time(),
            metadata=metadata or {}
        )
        
        # 添加到索引
        if entity_id not in self.versions:
            self.versions[entity_id] = []
        self.versions[entity_id].append(version)
        
        # 更新当前版本指针
        self.current_versions[entity_id] = new_version
        
        # 更新统计
        self.total_versions += 1
        
        # 保存到数据库
        self._save_version(version)
        self._update_current_version(entity_id, new_version)
        
        self._log(f"Version created: {version_id} (entity: {entity_id}, version: {new_version})")
        
        return version_id
        
    def get_version(
        self,
        entity_id: str,
        version: int
    ) -> Optional[KnowledgeVersion]:
        """
        获取指定版本
        
        Args:
            entity_id: 实体ID
            version: 版本号
            
        Returns:
            版本对象
        """
        if entity_id not in self.versions:
            return None
            
        for v in self.versions[entity_id]:
            if v.version == version:
                return v
                
        return None
        
    def get_current_version(self, entity_id: str) -> Optional[KnowledgeVersion]:
        """
        获取当前版本
        
        Args:
            entity_id: 实体ID
            
        Returns:
            版本对象
        """
        current_version = self.current_versions.get(entity_id)
        if current_version is None:
            return None
            
        return self.get_version(entity_id, current_version)
        
    def get_all_versions(self, entity_id: str) -> List[KnowledgeVersion]:
        """
        获取实体所有版本
        
        Args:
            entity_id: 实体ID
            
        Returns:
            版本列表
        """
        return self.versions.get(entity_id, [])
        
    def rollback(
        self,
        entity_id: str,
        target_version: int,
        created_by: str = "system"
    ) -> bool:
        """
        回滚到指定版本
        
        Args:
            entity_id: 实体ID
            target_version: 目标版本
            created_by: 创建者
            
        Returns:
            是否成功
        """
        # 获取目标版本内容
        version_data = self.get_version(entity_id, target_version)
        if not version_data:
            self._log(f"Rollback failed: version {target_version} not found for entity {entity_id}")
            return False
            
        # 创建新版本（作为回滚的副本）
        self.create_version(
            entity_id,
            version_data.content,
            created_by=f"rollback_v{target_version}",
            metadata={
                "rollback_from": target_version,
                "created_by": created_by
            }
        )
        
        self._log(f"Rolled back: {entity_id} to version {target_version}")
        
        return True
        
    def calculate_diff(
        self,
        entity_id: str,
        version_a: int,
        version_b: int
    ) -> DiffResult:
        """
        计算两个版本之间的差异
        
        Args:
            entity_id: 实体ID
            version_a: 版本A
            version_b: 版本B
            
        Returns:
            差异结果
        """
        content_a = self.get_version(entity_id, version_a)
        content_b = self.get_version(entity_id, version_b)
        
        if not content_a or not content_b:
            return None
            
        # 计算差异
        dict_a = content_a.content
        dict_b = content_b.content
        
        diff = self._dict_diff(dict_a, dict_b)
        
        return DiffResult(
            entity_id=entity_id,
            version_a=version_a,
            version_b=version_b,
            added=diff["added"],
            removed=diff["removed"],
            modified=diff["modified"]
        )
        
    def _dict_diff(
        self,
        dict_a: Dict[str, Any],
        dict_b: Dict[str, Any]
    ) -> Dict[str, List]:
        """计算字典差异"""
        diff = {
            "added": [],
            "removed": [],
            "modified": []
        }
        
        all_keys = set(dict_a.keys()) | set(dict_b.keys())
        
        for key in all_keys:
            if key not in dict_a:
                diff["added"].append(key)
            elif key not in dict_b:
                diff["removed"].append(key)
            elif dict_a[key] != dict_b[key]:
                diff["modified"].append({
                    "key": key,
                    "old": dict_a[key],
                    "new": dict_b[key]
                })
                
        return diff
        
    def create_branch(
        self,
        name: str,
        parent_branch_id: str = None
    ) -> str:
        """
        创建分支
        
        Args:
            name: 分支名称
            parent_branch_id: 父分支ID
            
        Returns:
            分支ID
        """
        import uuid
        
        branch_id = str(uuid.uuid4())
        
        branch = Branch(
            branch_id=branch_id,
            name=name,
            parent_branch_id=parent_branch_id,
            created_at=time.time(),
            is_active=True
        )
        
        self.branches[branch_id] = branch
        self.total_branches += 1
        
        # 保存到数据库
        self._save_branch(branch)
        
        self._log(f"Branch created: {branch_id} (name: {name})")
        
        return branch_id
        
    def get_statistics(self) -> Dict[str, Any]:
        """获取统计信息"""
        return {
            "total_versions": self.total_versions,
            "total_branches": self.total_branches,
            "total_entities": len(self.versions),
            "average_versions_per_entity": self.total_versions / len(self.versions) if self.versions else 0
        }
        
    def _save_version(self, version: KnowledgeVersion):
        """保存版本到数据库"""
        import sqlite3
        db_path = str(Path(self._metadata_path).parent.parent / "data" / (Path(self._metadata_path).stem + ".db"))
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT INTO knowledge_versions
            (version_id, entity_id, version, content, parent_version, created_by, created_at, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            version.version_id,
            version.entity_id,
            version.version,
            json.dumps(version.content),
            version.parent_version,
            version.created_by,
            version.created_at,
            json.dumps(version.metadata)
        ))
        
        conn.commit()
        conn.close()
        
    def _update_current_version(self, entity_id: str, version: int):
        """更新当前版本指针"""
        import sqlite3
        db_path = str(Path(self._metadata_path).parent.parent / "data" / (Path(self._metadata_path).stem + ".db"))
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT OR REPLACE INTO current_versions
            (entity_id, version, updated_at)
            VALUES (?, ?, ?)
        """, (
            entity_id,
            version,
            time.time()
        ))
        
        conn.commit()
        conn.close()
        
    def _save_branch(self, branch: Branch):
        """保存分支到数据库"""
        import sqlite3
        db_path = str(Path(self._metadata_path).parent.parent / "data" / (Path(self._metadata_path).stem + ".db"))
        
        conn = sqlite3.connect(db_path)
        
        conn.execute("""
            INSERT OR REPLACE INTO branches
            (branch_id, name, parent_branch_id, created_at, is_active)
            VALUES (?, ?, ?, ?, ?)
        """, (
            branch.branch_id,
            branch.name,
            branch.parent_branch_id,
            branch.created_at,
            branch.is_active
        ))
        
        conn.commit()
        conn.close()
        
    def _log(self, message: str):
        """记录日志"""
        print(f"[VersionControl] {message}")
        
    def ping(self) -> bool:
        """健康检查"""
        return True
        
    def validate_internal_state(self) -> None:
        """验证内部状态"""
        pass