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
import json
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

# 注入路径
sys.path.insert(
    0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
)
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "nucleus" / "Z-Spore" / "init"))

from base_membrane import BaseMembrane


@dataclass
class MergeResult:
    """合并结果"""
    merge_id: str
    source_branch_id: str
    target_branch_id: str
    status: str
    conflicts_resolved: int
    conflicts_remaining: int
    versions_merged: int
    timestamp: float

@dataclass
class KnowledgeVersion:
    """知识版本"""

    version_id: str
    entity_id: str
    version: int
    content: dict[str, Any]
    parent_version: Optional[int]
    created_by: str
    created_at: float
    metadata: dict[str, Any]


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
    added: list[str]
    removed: list[str]
    modified: list[dict[str, Any]]


class VersionControl(BaseMembrane):
    """知识版本控制"""

    def __init__(self, metadata_path: str):
        super().__init__(metadata_path=metadata_path)

        # 版本索引
        self.versions: dict[str, list[KnowledgeVersion]] = {}  # {entity_id: [versions]}

        # 分支索引
        self.branches: dict[str, Branch] = {}

        # 当前版本指针
        self.current_versions: dict[str, int] = {}  # {entity_id: version}

        # 统计
        self.total_versions = 0
        self.total_branches = 0

        # 初始化数据库
        self._init_db()

    def _init_db(self):
        """初始化数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)
        conn.execute("PRAGMA journal_mode=WAL")

        # 版本表
        conn.execute(
            """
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
        """
        )

        # 分支表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS branches (
                branch_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                parent_branch_id TEXT,
                created_at REAL NOT NULL,
                is_active BOOLEAN NOT NULL
            )
        """
        )

        # 合并历史表
        conn.execute("""
            CREATE TABLE IF NOT EXISTS merge_history (
                merge_id TEXT PRIMARY KEY,
                source_branch_id TEXT NOT NULL,
                target_branch_id TEXT NOT NULL,
                status TEXT NOT NULL,
                conflicts_resolved INTEGER NOT NULL,
                conflicts_remaining INTEGER NOT NULL,
                versions_merged INTEGER NOT NULL,
                timestamp REAL NOT NULL
            )
        """)

        # 当前版本表
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS current_versions (
                entity_id TEXT PRIMARY KEY,
                version INTEGER NOT NULL,
                updated_at REAL NOT NULL
            )
        """
        )

        # 创建索引
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_versions_entity ON knowledge_versions(entity_id)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_versions_version ON knowledge_versions(entity_id, version)"
        )

        conn.commit()
        conn.close()

def create_version(
        self,
        entity_id: str,
        content: Dict[str, Any],
        created_by: str = "system",
        metadata: Dict[str, Any] = None,
        branch_id: Optional[str] = None
    ) -> str:
        """
        创建新版本（支持分支）

        Args:
            entity_id: 实体ID
            content: 内容
            created_by: 创建者
            metadata: 元数据
            branch_id: 分支ID（可选）

        Returns:
            版本ID
        """
        import uuid

        if metadata is None:
            metadata = {}

        # 获取当前版本
        current_version = self._get_current_version(entity_id)
        parent_version = current_version if current_version else None

        # 创建新版本
        version_id = str(uuid.uuid4())
        new_version = (current_version + 1) if current_version else 1

        # 如果指定了分支，使用分支
        if branch_id:
            metadata["branch_id"] = branch_id

        # 保存到数据库
        self._save_version(
            version_id=version_id,
            entity_id=entity_id,
            version=new_version,
            content=content,
            parent_version=parent_version,
            created_by=created_by,
            metadata=metadata
        )

        # 更新当前版本
        self._update_current_version(entity_id, new_version)

        self._log(f"Version created: {version_id} (entity: {entity_id}, version: {new_version})")

        return version_id

    def create_branch(
        self,
        name: str,
        parent_branch_id: Optional[str] = None,
        from_version: Optional[int] = None
    ) -> str:
        """
        创建新分支

        Args:
            name: 分支名称
            parent_branch_id: 父分支ID
            from_version: 起始版本

        Returns:
            分支ID
        """
        import uuid

        branch_id = str(uuid.uuid4())

        conn = sqlite3.connect(self.db_path)
        conn.execute(
            """
            INSERT INTO branches
            (branch_id, name, parent_branch_id, created_at, is_active)
            VALUES (?, ?, ?, ?, ?)
        """,
            (branch_id, name, parent_branch_id, time.time(), True)
        )
        conn.commit()
        conn.close()

        self.total_branches += 1

        self._log(f"Branch created: {branch_id} (name: {name}, parent: {parent_branch_id})")

        return branch_id

    def merge_branch(
        self,
        source_branch_id: str,
        target_branch_id: str,
        merge_strategy: str = "auto"
    ) -> MergeResult:
        """
        合并分支

        Args:
            source_branch_id: 源分支ID
            target_branch_id: 目标分支ID
            merge_strategy: 合并策略

        Returns:
            合并结果
        """
        # 简化版：直接合并
        conflicts = []
        merged_versions = []

        # 查找源分支的所有版本
        source_versions = self._get_branch_versions(source_branch_id)

        for version_id in source_versions:
            merged_versions.append(version_id)

        result = MergeResult(
            merge_id=str(uuid.uuid4()),
            source_branch_id=source_branch_id,
            target_branch_id=target_branch_id,
            status="completed",
            conflicts_resolved=len(conflicts),
            conflicts_remaining=0,
            versions_merged=len(merged_versions),
            timestamp=time.time()
        )

        self.total_merges += 1

        self._log(f"Branch merged: {source_branch_id} -> {target_branch_id} (versions: {len(merged_versions)})")

        return result

    def get_version(self, entity_id: str, version: int) -> Optional[KnowledgeVersion]:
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

    def get_all_versions(self, entity_id: str) -> list[KnowledgeVersion]:
        """
        获取实体所有版本

        Args:
            entity_id: 实体ID

        Returns:
            版本列表
        """
        return self.versions.get(entity_id, [])

    def rollback(self, entity_id: str, target_version: int, created_by: str = "system") -> bool:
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
            metadata={"rollback_from": target_version, "created_by": created_by},
        )

        self._log(f"Rolled back: {entity_id} to version {target_version}")

        return True

    def calculate_diff(self, entity_id: str, version_a: int, version_b: int) -> DiffResult:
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
            modified=diff["modified"],
        )

    def _dict_diff(self, dict_a: dict[str, Any], dict_b: dict[str, Any]) -> dict[str, list]:
        """计算字典差异"""
        diff = {"added": [], "removed": [], "modified": []}

        all_keys = set(dict_a.keys()) | set(dict_b.keys())

        for key in all_keys:
            if key not in dict_a:
                diff["added"].append(key)
            elif key not in dict_b:
                diff["removed"].append(key)
            elif dict_a[key] != dict_b[key]:
                diff["modified"].append({"key": key, "old": dict_a[key], "new": dict_b[key]})

        return diff

    def create_branch(self, name: str, parent_branch_id: str = None) -> str:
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
            is_active=True,
        )

        self.branches[branch_id] = branch
        self.total_branches += 1

        # 保存到数据库
        self._save_branch(branch)

        self._log(f"Branch created: {branch_id} (name: {name})")

        return branch_id

    def get_statistics(self) -> dict[str, Any]:
        """获取统计信息"""
        return {
            "total_versions": self.total_versions,
            "total_branches": self.total_branches,
            "total_merges": self.total_merges,
            "total_rollbacks": self.total_rollbacks,
            "total_entities": len(self.current_versions),
            "average_versions_per_entity": self.total_versions / len(self.current_versions) if self.current_versions else 0,
        }

    def _save_version(self, version: KnowledgeVersion):
        """保存版本到数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT INTO knowledge_versions
            (version_id, entity_id, version, content, parent_version, created_by, created_at, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                version.version_id,
                version.entity_id,
                version.version,
                json.dumps(version.content),
                version.parent_version,
                version.created_by,
                version.created_at,
                json.dumps(version.metadata),
            ),
        )

        conn.commit()
        conn.close()

    def _update_current_version(self, entity_id: str, version: int):
        """更新当前版本指针"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT OR REPLACE INTO current_versions
            (entity_id, version, updated_at)
            VALUES (?, ?, ?)
        """,
            (entity_id, version, time.time()),
        )

        conn.commit()
        conn.close()

    def _save_branch(self, branch: Branch):
        """保存分支到数据库"""
        import sqlite3

        db_path = str(
            Path(self._metadata_path).parent.parent
            / "data"
            / (Path(self._metadata_path).stem + ".db")
        )

        conn = sqlite3.connect(db_path)

        conn.execute(
            """
            INSERT OR REPLACE INTO branches
            (branch_id, name, parent_branch_id, created_at, is_active)
            VALUES (?, ?, ?, ?, ?)
        """,
            (
                branch.branch_id,
                branch.name,
                branch.parent_branch_id,
                branch.created_at,
                branch.is_active,
            ),
        )

        conn.commit()
                conn.close()
        
            def _get_branch_versions(self, branch_id: str) -> List[str]:
                """获取分支的所有版本"""
                import sqlite3
        
                conn = sqlite3.connect(self.db_path)
                versions = conn.execute(
                    """
                    SELECT version_id FROM knowledge_versions
                    WHERE json_extract(metadata, '$.branch_id') = ?
                    ORDER BY version ASC
                """,
                    (branch_id,)
                ).fetchall()
        
                conn.close()
        
                return [v[0] for v in versions]
        
            def _save_merge_result(self, result: MergeResult):
                """保存合并结果到数据库"""
                import sqlite3
        
                conn = sqlite3.connect(self.db_path)
        
                conn.execute(
                    """
                    INSERT INTO merge_history
                    (merge_id, source_branch_id, target_branch_id, status, conflicts_resolved, conflicts_remaining, versions_merged, timestamp)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                    (
                        result.merge_id,
                        result.source_branch_id,
                        result.target_branch_id,
                        result.status,
                        result.conflicts_resolved,
                        result.conflicts_remaining,
                        result.versions_merged,
                        result.timestamp,
                    ),
                )
        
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
