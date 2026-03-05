import os
import sqlite3
import json
from typing import Any, Dict, List, Optional
import uuid

# Handle BaseMembrane import correctly
import sys
if "BOS_ROOT" in os.environ:
    sys.path.insert(0, os.environ["BOS_ROOT"])
try:
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane
except ImportError:
    # Ensure it works when run from root
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../../..")))
    from nucleus.Z_Microkernel.organs.base_membrane import BaseMembrane

class FactGraph(BaseMembrane):
    """
    结构化事实图谱 (Fact Graph)
    利用 SQLite 实现轻量级 RDF (Triple) 存储与递归查询，提供大模型深度逻辑推理的知识图谱支持。
    """
    
    def __init__(self, db_path: str = None):
        super().__init__(metadata_path="organs/D-Memory/organs/fact_graph.py")
        root = os.environ.get("BOS_ROOT", os.getcwd())
        self.db_path = db_path or os.path.join(root, "organs/D-Memory/data/fact_graph.db")
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_db()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        """初始化三元组存储表"""
        schema = """
        CREATE TABLE IF NOT EXISTS fact_triples (
            id TEXT PRIMARY KEY,
            sub TEXT NOT NULL,
            pred TEXT NOT NULL,
            obj TEXT NOT NULL,
            metadata TEXT,
            timestamp REAL DEFAULT (unixepoch('now', 'subsec')),
            UNIQUE(sub, pred, obj) ON CONFLICT REPLACE
        );
        CREATE INDEX IF NOT EXISTS idx_sub ON fact_triples(sub);
        CREATE INDEX IF NOT EXISTS idx_pred ON fact_triples(pred);
        CREATE INDEX IF NOT EXISTS idx_obj ON fact_triples(obj);
        """
        with self._get_connection() as conn:
            conn.executescript(schema)
            conn.commit()

    def add_fact(self, sub: str, pred: str, obj: str, metadata: Dict[str, Any] = None) -> str:
        """添加一条事实三元组"""
        fact_id = str(uuid.uuid4())
        meta_str = json.dumps(metadata) if metadata else "{}"
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO fact_triples (id, sub, pred, obj, metadata)
                VALUES (?, ?, ?, ?, ?)
                """,
                (fact_id, sub, pred, obj, meta_str)
            )
            conn.commit()
        return fact_id
        
    def query(self, sub: Optional[str] = None, pred: Optional[str] = None, obj: Optional[str] = None) -> List[Dict[str, Any]]:
        """基础查询：通过模式匹配获取三元组"""
        conditions = []
        params = []
        if sub:
            conditions.append("sub = ?")
            params.append(sub)
        if pred:
            conditions.append("pred = ?")
            params.append(pred)
        if obj:
            conditions.append("obj = ?")
            params.append(obj)
            
        where_clause = " AND ".join(conditions) if conditions else "1=1"
        query = f"SELECT * FROM fact_triples WHERE {where_clause}"
        
        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def recursive_query(self, start_entity: str, max_depth: int = 3, direction: str = "forward") -> List[Dict[str, Any]]:
        """
        利用 CTE 执行递归图查询，获取实体的深层依赖网络。
        direction: "forward" (找对象), "backward" (找主体), "both" (双向)
        """
        if direction not in ("forward", "backward", "both"):
            raise ValueError("Direction must be 'forward', 'backward', or 'both'")

        # SQLite Recursive CTE (Common Table Expression)
        cte_base = f"""
        WITH RECURSIVE
        graph_search(depth, sub, pred, obj, path) AS (
            -- 初始节点
            SELECT 1, sub, pred, obj, sub || '->' || obj
            FROM fact_triples
            WHERE {'sub' if direction in ('forward', 'both') else 'obj'} = ?
            {f"UNION SELECT 1, sub, pred, obj, obj || '<-' || sub FROM fact_triples WHERE obj = '{start_entity}'" if direction == 'both' else ""}
            
            UNION ALL
            
            -- 递归步
            SELECT gs.depth + 1, ft.sub, ft.pred, ft.obj, gs.path || '->' || ft.obj
            FROM fact_triples ft
            JOIN graph_search gs ON ft.sub = gs.obj
            WHERE gs.depth < ?
        )
        SELECT * FROM graph_search ORDER BY depth;
        """
        
        # 针对 backward 调整 CTE (简化的反向)
        if direction == "backward":
            cte_base = """
            WITH RECURSIVE
            graph_search(depth, sub, pred, obj, path) AS (
                SELECT 1, sub, pred, obj, obj || '<-' || sub
                FROM fact_triples WHERE obj = ?
                
                UNION ALL
                
                SELECT gs.depth + 1, ft.sub, ft.pred, ft.obj, gs.path || '<-' || ft.sub
                FROM fact_triples ft
                JOIN graph_search gs ON ft.obj = gs.sub
                WHERE gs.depth < ?
            )
            SELECT * FROM graph_search ORDER BY depth;
            """
            
        with self._get_connection() as conn:
            rows = conn.execute(cte_base, (start_entity, max_depth)).fetchall()
            return [dict(row) for row in rows]

    def validate_internal_state(self) -> bool:
        return os.path.exists(self.db_path)

# 全局单例
Graph = FactGraph()
