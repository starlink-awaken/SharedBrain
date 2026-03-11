import json
import logging
import sqlite3
import sys
from threading import RLock
from typing import Any

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

from .worker_abstraction import WorkerAbstract, WorkerCapability, WorkerStatus

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
Constraint: "[!!] WORKER_REGISTRY_V1"
Summary: 'Worker 注册表，作为 CapabilityRegistry 的适配层，提供 Worker 接口'
Tags:
- worker
- registry
- adapter
---
"""

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Execution_Organ ≡ Task_Executor
# 内涵 ≝ {Execute, Orchestrate, Manage}
# 外延 ≝ {e | e ∈ D-Execution ∧ executes(e, Tasks)}
# 功能 ⊢ {ExecuteTasks, ManageWorkspace, OrchestrateAgents}
# =============================================================================

_log = logging.getLogger(__name__)

# Import base membrane
try:
    from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane
except ImportError:
    from pathlib import Path

    sys.path.insert(
        0, str(Path(__file__).parent.parent.parent.parent / "nucleus" / "Z-Microkernel" / "organs")
    )
    from base_membrane import BaseMembrane

_log = logging.getLogger(__name__)

# Configure logging
logger = logging.getLogger(__name__)


class WorkerRegistry(BaseMembrane):
    """
    Worker 注册表
    适配 CapabilityRegistry，提供 Worker 风格的接口
    """

    HEARTBEAT_TIMEOUT = 30.0  # 30秒无心跳视为离线

    def __init__(self, registry_db_path: str = None):
        super().__init__(metadata_path="D-Execution/organs/mapping/worker_registry.py")
        self.db_path = registry_db_path or str(ProjectPaths.get_core_db_path("registry.db"))
        self._lock = RLock()
        self._ensure_schema()

    def _ensure_schema(self) -> None:
        """确保数据库 schema 存在（幂等）"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA journal_mode=WAL;")

            # 使用 CapabilityRegistry 的 agents 表
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS agents (
                instance_id    TEXT PRIMARY KEY,
                agent_id       TEXT NOT NULL,
                persona        TEXT NOT NULL,
                capabilities   TEXT NOT NULL,
                max_concurrency INTEGER NOT NULL,
                current_load   INTEGER NOT NULL DEFAULT 0,
                priority_affinity TEXT NOT NULL,
                endpoint       TEXT NOT NULL,
                metadata       TEXT NOT NULL,
                status         TEXT NOT NULL,
                last_seen      REAL NOT NULL
            );
            """
            )
            conn.execute("CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_agents_last_seen ON agents(last_seen);")
            conn.commit()

    def _get_connection(self):
        """获取数据库连接（带行工厂）"""
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA busy_timeout=30000")
        conn.isolation_level = None  # Set to None to execute PRAGMA
        try:
            conn.execute("PRAGMA journal_mode=DELETE")
        except sqlite3.OperationalError:
            pass  # Ignore if already in other mode
        conn.isolation_level = ""  # Restore autocommit
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
        return conn

    def register(self, worker: WorkerAbstract) -> str:
        """
        注册 Worker

        Args:
            worker: Worker 实例

        Returns:
            instance_id: Worker 实例 ID
        """
        import time
        import uuid

        if not worker.instance_id:
            worker.instance_id = f"inst_{uuid.uuid4().hex[:8]}"

        with self._lock, self._get_connection() as conn:
            # 序列化 capabilities
            capabilities_list = [
                {"capability": c.capability, "confidence": c.confidence, "metadata": c.metadata}
                for c in worker.capabilities
            ]

            conn.execute(
                """
            INSERT OR REPLACE INTO agents (
                instance_id, agent_id, persona, capabilities,
                max_concurrency, current_load, priority_affinity, endpoint,
                metadata, status, last_seen
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    worker.instance_id,
                    worker.worker_id,
                    worker.persona,
                    json.dumps(capabilities_list),
                    worker.max_concurrency,
                    worker.metrics.current_load,
                    json.dumps([]),  # priority_affinity 占位
                    worker.endpoint,
                    json.dumps({}),  # metadata 占位
                    worker.status.value,
                    time.time(),
                ),
            )
            conn.commit()

        logger.info(f"Worker registered: {worker.worker_id} ({worker.instance_id})")
        return worker.instance_id

    def deregister(self, instance_id: str) -> bool:
        """
        注销 Worker

        Args:
            instance_id: Worker 实例 ID

        Returns:
            True if successfully deregistered
        """
        with self._lock, self._get_connection() as conn:
            cursor = conn.execute("DELETE FROM agents WHERE instance_id = ?", (instance_id,))
            conn.commit()
            if cursor.rowcount > 0:
                logger.info(f"Worker deregistered: {instance_id}")
                return True
        return False

    def get_worker(self, instance_id: str) -> WorkerAbstract | None:
        """
        获取 Worker 实例

        Args:
            instance_id: Worker 实例 ID

        Returns:
            Worker 实例或 None
        """
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM agents WHERE instance_id = ?", (instance_id,)
            ).fetchone()
            if not row:
                return None
            return self._row_to_worker(row)

    def get_all_workers(self, status: WorkerStatus | None = None) -> list[WorkerAbstract]:
        """
        获取所有 Worker

        Args:
            status: 可选的状态过滤

        Returns:
            Worker 列表
        """
        query = "SELECT * FROM agents"
        params = []

        if status:
            query += " WHERE status = ?"
            params.append(status.value)

        query += " ORDER BY last_seen DESC"

        with self._get_connection() as conn:
            rows = conn.execute(query, params).fetchall()
            return [self._row_to_worker(row) for row in rows if row]

    def find_available_workers(
        self, required_capability: str | None = None
    ) -> list[WorkerAbstract]:
        """
        查找可用的 Worker

        Args:
            required_capability: 可选的能力过滤

        Returns:
            可用的 Worker 列表（按负载排序）
        """
        import time

        now = time.time()
        workers = self.get_all_workers(WorkerStatus.IDLE)

        # 过滤心跳超时的 Worker
        workers = [w for w in workers if w.metrics.last_heartbeat > (now - self.HEARTBEAT_TIMEOUT)]

        # 过滤能力匹配
        if required_capability:
            workers = [w for w in workers if w.matches_capability(required_capability)]

        # 按负载排序（空闲时间长的优先）
        workers.sort(key=lambda w: w.metrics.current_load)

        return workers

    def find_best_worker(self, required_capabilities: list[str]) -> WorkerAbstract | None:
        """
        查找最佳的 Worker

        Args:
            required_capabilities: 需要的能力列表

        Returns:
            最佳 Worker 或 None
        """
        available = self.get_all_workers(WorkerStatus.IDLE)

        import time

        now = time.time()
        candidates = []

        for worker in available:
            # 检查心跳
            if worker.metrics.last_heartbeat <= (now - self.HEARTBEAT_TIMEOUT):
                continue

            # 检查负载
            if worker.metrics.current_load >= worker.max_concurrency:
                continue

            # 检查能力匹配
            if not all(worker.matches_capability(req) for req in required_capabilities):
                continue

            # 计算得分
            load_factor = (
                worker.max_concurrency - worker.metrics.current_load
            ) / worker.max_concurrency
            score = load_factor * 100
            candidates.append((score, worker))

        if not candidates:
            return None

        # 选择得分最高的
        candidates.sort(key=lambda x: x[0], reverse=True)
        return candidates[0][1]

    def update_worker_status(self, instance_id: str, status: WorkerStatus) -> bool:
        """
        更新 Worker 状态

        Args:
            instance_id: Worker 实例 ID
            status: 新状态

        Returns:
            True if successfully updated
        """
        import time

        with self._lock, self._get_connection() as conn:
            cursor = conn.execute(
                "UPDATE agents SET status = ?, last_seen = ? WHERE instance_id = ?",
                (status.value, time.time(), instance_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def heartbeat(self, instance_id: str, payload: dict[str, Any] = None) -> bool:
        """
        Worker 心跳更新

        Args:
            instance_id: Worker 实例 ID
            payload: 可选的负载数据

        Returns:
            True if successfully updated
        """
        import time

        load = (payload or {}).get("current_load", 0)
        with self._lock, self._get_connection() as conn:
            cursor = conn.execute(
                "UPDATE agents SET last_seen = ?, current_load = ?, status = 'ONLINE' WHERE instance_id = ?",
                (time.time(), load, instance_id),
            )
            conn.commit()
            return cursor.rowcount > 0

    def _row_to_worker(self, row: sqlite3.Row) -> WorkerAbstract:
        """将数据库行转换为 WorkerAbstract"""
        data = dict(row)

        # 解析 capabilities
        capabilities = []
        try:
            for cap_data in json.loads(data["capabilities"]):
                capabilities.append(
                    WorkerCapability(
                        capability=cap_data["capability"],
                        confidence=cap_data.get("confidence", 1.0),
                        metadata=cap_data.get("metadata", {}),
                    )
                )
        except (json.JSONDecodeError, KeyError) as e:
            logger.error(f"Failed to parse capabilities for {data['instance_id']}: {e}")
            capabilities = []

        # 创建 Worker 实例
        worker = WorkerAbstract(
            worker_id=data["agent_id"],
            instance_id=data["instance_id"],
            persona=data["persona"],
            capabilities=capabilities,
            max_concurrency=data["max_concurrency"],
            endpoint=data["endpoint"],
        )

        # 设置状态
        try:
            worker._status = WorkerStatus(data["status"])
        except ValueError:
            worker._status = WorkerStatus.OFFLINE

        # 设置指标
        worker._metrics.current_load = data["current_load"]
        worker._metrics.last_heartbeat = data["last_seen"]

        return worker

    def get_stats(self) -> dict[str, Any]:
        """获取注册表统计信息"""
        import time

        now = time.time()
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
            online = conn.execute(
                "SELECT COUNT(*) FROM agents WHERE last_seen > ?", (now - self.HEARTBEAT_TIMEOUT,)
            ).fetchone()[0]
            idle = conn.execute("SELECT COUNT(*) FROM agents WHERE status = 'IDLE'").fetchone()[0]
            busy = conn.execute("SELECT COUNT(*) FROM agents WHERE status = 'BUSY'").fetchone()[0]

            return {
                "total": total,
                "online": online,
                "offline": total - online,
                "idle": idle,
                "busy": busy,
                "load_distribution": {"idle": idle, "busy": busy, "other": total - idle - busy},
            }

    def cleanup_stale_workers(self, timeout: float = None) -> int:
        """
        清理过期的 Worker（自动设为 OFFLINE）

        Args:
            timeout: 超时时间（秒），默认使用 HEARTBEAT_TIMEOUT

        Returns:
            清理的 Worker 数量
        """
        import time

        timeout = timeout or self.HEARTBEAT_TIMEOUT
        now = time.time()
        cutoff = now - timeout

        with self._lock, self._get_connection() as conn:
            cursor = conn.execute(
                "UPDATE agents SET status = 'OFFLINE' WHERE last_seen < ? AND status != 'OFFLINE'",
                (cutoff,),
            )
            conn.commit()
            count = cursor.rowcount

        if count > 0:
            logger.info(f"Cleaned up {count} stale workers")

        return count


if __name__ == "__main__":
    # Test
    registry = WorkerRegistry()

    # Create test worker
    worker = WorkerAbstract(
        worker_id="test-worker",
        instance_id="inst_test123",
        persona="Test Worker",
        capabilities=[
            WorkerCapability(capability="code.*", confidence=0.9),
            WorkerCapability(capability="testing.*", confidence=0.8),
        ],
        max_concurrency=2,
    )

    # Register
    registry.register(worker)

    # Find
    available = registry.find_available_workers("code.refinement")
    _log.info("Available workers: {available}")

    # Stats
    _log.info("Registry stats: {registry.get_stats()}")
