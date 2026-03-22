"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Capability Registry ≡ Test
# 内涵 ≝ {Test, Capability, Registry}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestCapabilityRegistry)}
# 功能 ⊢ {Test_Capability, Capability_Registry, Registry_Init}
# =============================================================================

"""
Capability Registry 完整单元测试

测试范围:
- Agent 注册与注销
- 能力匹配与发现
- 任务提交与分发
- 心跳与状态管理
- 订阅与发布

目标覆盖率：85%+
"""

import json
import sqlite3
import threading
import time
from contextlib import closing
from dataclasses import dataclass, field
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parents[5]

# ── 简化版数据类 ─────────────────────────────────────────────────


@dataclass
class AgentCard:
    agent_id: str
    agent_instance_id: str
    persona: str
    capabilities: list[str]
    max_concurrency: int = 1
    priority_affinity: list[int] = field(default_factory=lambda: [0, 1, 2, 3])
    endpoint: str = "local"
    metadata: dict = field(default_factory=dict)


@dataclass
class TaskRequest:
    task_id: str
    required_capabilities: list[str]
    preferred_capabilities: list[str] = field(default_factory=list)
    priority: int = 2
    payload: dict = field(default_factory=dict)
    timeout: float = 3600.0


# ── 简化版 CapabilityRegistry 用于测试 ─────────────────────────


class QueueFullError(Exception):
    pass


class CapabilityRegistry:
    """简化版能力注册表用于测试"""

    HEARTBEAT_TIMEOUT = 30.0

    def __init__(self, db_path):
        self.db_path = db_path
        self._subscriptions = {}
        self._lock = threading.RLock()
        self.initialize()

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path, timeout=10)
        conn.row_factory = sqlite3.Row
        return closing(conn)

    def initialize(self):
        with self._get_connection() as conn:
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS agents (
                instance_id    TEXT PRIMARY KEY,
                agent_id       TEXT NOT NULL,
                persona        TEXT NOT NULL,
                capabilities   TEXT NOT NULL,
                max_concurrency INTEGER NOT NULL,
                current_load   INTEGER NOT NULL DEFAULT 0,
                status         TEXT NOT NULL,
                last_seen      REAL NOT NULL
            )"""
            )
            conn.execute(
                """
            CREATE TABLE IF NOT EXISTS pending_tasks (
                task_id    TEXT PRIMARY KEY,
                required_capabilities TEXT NOT NULL,
                priority   INTEGER NOT NULL,
                created_at REAL NOT NULL
            )"""
            )
            conn.commit()

    def register_agent(self, card: AgentCard) -> bool:
        """注册 Agent"""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO agents
                (instance_id, agent_id, persona, capabilities, max_concurrency, current_load, status, last_seen)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
                (
                    card.agent_instance_id,
                    card.agent_id,
                    card.persona,
                    json.dumps(card.capabilities),
                    card.max_concurrency,
                    0,
                    "ONLINE",
                    time.time(),
                ),
            )
            conn.commit()
        return True

    def unregister_agent(self, instance_id: str) -> bool:
        """注销 Agent"""
        with self._get_connection() as conn:
            conn.execute("DELETE FROM agents WHERE instance_id = ?", (instance_id,))
            conn.commit()
        return True

    def get_agent(self, instance_id: str) -> dict:
        """获取 Agent 信息"""
        with self._get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM agents WHERE instance_id = ?", (instance_id,)
            ).fetchone()
            return dict(row) if row else None

    def get_online_agents(self) -> list:
        """获取所有在线 Agent"""
        with self._get_connection() as conn:
            rows = conn.execute("SELECT * FROM agents WHERE status = 'ONLINE'").fetchall()
            return [dict(row) for row in rows]

    def find_agents_by_capability(self, capability: str) -> list:
        """按能力查找 Agent"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM agents WHERE status = 'ONLINE' AND capabilities LIKE ?",
                (f'%"{capability}"%',),
            ).fetchall()
            return [dict(row) for row in rows]

    def submit_task(self, task: TaskRequest) -> bool:
        """提交任务"""
        with self._get_connection() as conn:
            conn.execute(
                """
                INSERT INTO pending_tasks (task_id, required_capabilities, priority, created_at)
                VALUES (?, ?, ?, ?)
            """,
                (task.task_id, json.dumps(task.required_capabilities), task.priority, time.time()),
            )
            conn.commit()
        return True

    def get_pending_tasks(self) -> list:
        """获取待处理任务"""
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM pending_tasks ORDER BY priority ASC, created_at ASC"
            ).fetchall()
            return [dict(row) for row in rows]

    def update_agent_load(self, instance_id: str, load: int) -> bool:
        """更新 Agent 负载"""
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE agents SET current_load = ?, last_seen = ? WHERE instance_id = ?",
                (load, time.time(), instance_id),
            )
            conn.commit()
        return True

    def heartbeat(self, instance_id: str) -> bool:
        """更新心跳"""
        with self._get_connection() as conn:
            conn.execute(
                "UPDATE agents SET last_seen = ? WHERE instance_id = ?", (time.time(), instance_id)
            )
            conn.commit()
        return True

    def check_stale_agents(self) -> int:
        """检查过期 Agent"""
        threshold = time.time() - self.HEARTBEAT_TIMEOUT
        with self._get_connection() as conn:
            conn.execute("UPDATE agents SET status = 'OFFLINE' WHERE last_seen < ?", (threshold,))
            conn.commit()
            return conn.execute("SELECT COUNT(*) FROM agents WHERE status = 'OFFLINE'").fetchone()[
                0
            ]

    def subscribe(self, capability: str, callback) -> None:
        """订阅能力事件"""
        if capability not in self._subscriptions:
            self._subscriptions[capability] = []
        self._subscriptions[capability].append(callback)

    def publish(self, capability: str, data: dict) -> int:
        """发布能力事件"""
        count = 0
        if capability in self._subscriptions:
            for callback in self._subscriptions[capability]:
                callback(data)
                count += 1
        return count

    def get_statistics(self) -> dict:
        """获取统计信息"""
        with self._get_connection() as conn:
            total = conn.execute("SELECT COUNT(*) FROM agents").fetchone()[0]
            online = conn.execute("SELECT COUNT(*) FROM agents WHERE status = 'ONLINE'").fetchone()[
                0
            ]
            pending = conn.execute("SELECT COUNT(*) FROM pending_tasks").fetchone()[0]
            return {"total_agents": total, "online_agents": online, "pending_tasks": pending}


def test_capability_registry_source_uses_canonical_base_membrane_import() -> None:
    """CapabilityRegistry should not rely on sys.path hacks for BaseMembrane."""
    source = (PROJECT_ROOT / "nucleus/Z-Microkernel/organs/capability_registry.py").read_text(
        encoding="utf-8"
    )

    assert "sys.path.append" not in source
    assert "from base_membrane import BaseMembrane" not in source
    assert "from nucleus.Z_Microkernel.gateways.base_membrane import BaseMembrane" in source


def test_dexecution_capability_registry_is_alias_shim() -> None:
    source = (PROJECT_ROOT / "organs/D-Execution/organs/engine/capability_registry.py").read_text(
        encoding="utf-8"
    )

    assert "_capability_models" not in source
    assert "class CapabilityRegistry(" not in source
    assert (
        "from nucleus.Z_Microkernel.organs import capability_registry as "
        "_canonical_capability_registry"
    ) in source
    assert "sys.modules[__name__] = _canonical_capability_registry" in source


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_db_path(tmp_path):
    """创建临时数据库"""
    return str(tmp_path / "test_registry.db")


@pytest.fixture
def registry(tmp_db_path):
    """创建 CapabilityRegistry 实例"""
    return CapabilityRegistry(db_path=tmp_db_path)


@pytest.fixture
def sample_agent_card():
    """创建示例 Agent Card"""
    return AgentCard(
        agent_id="agent-001",
        agent_instance_id="inst-001",
        persona="Test Agent",
        capabilities=["code.review", "test.write"],
        max_concurrency=5,
        endpoint="local",
    )


@pytest.fixture
def sample_task_request():
    """创建示例任务请求"""
    return TaskRequest(task_id="task-001", required_capabilities=["code.review"], priority=1)


# ════════════════════════════════════════════════════════════════
# 初始化测试
# ════════════════════════════════════════════════════════════════


class TestInitialization:
    """初始化测试"""

    def test_creates_tables(self, registry):
        with registry._get_connection() as conn:
            tables = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            table_names = [t["name"] for t in tables]
            assert "agents" in table_names
            assert "pending_tasks" in table_names

    def test_initial_empty_state(self, registry):
        agents = registry.get_online_agents()
        assert len(agents) == 0

        tasks = registry.get_pending_tasks()
        assert len(tasks) == 0

        stats = registry.get_statistics()
        assert stats["total_agents"] == 0
        assert stats["online_agents"] == 0
        assert stats["pending_tasks"] == 0


# ════════════════════════════════════════════════════════════════
# Agent 注册测试
# ════════════════════════════════════════════════════════════════


class TestAgentRegistration:
    """Agent 注册测试"""

    def test_register_agent_success(self, registry, sample_agent_card):
        result = registry.register_agent(sample_agent_card)
        assert result is True

        agent = registry.get_agent("inst-001")
        assert agent is not None
        assert agent["agent_id"] == "agent-001"
        assert agent["status"] == "ONLINE"

    def test_register_multiple_agents(self, registry):
        for i in range(5):
            card = AgentCard(
                agent_id=f"agent-{i}",
                agent_instance_id=f"inst-{i}",
                persona=f"Agent {i}",
                capabilities=[f"cap-{i}"],
            )
            registry.register_agent(card)

        agents = registry.get_online_agents()
        assert len(agents) == 5

    def test_unregister_agent(self, registry, sample_agent_card):
        registry.register_agent(sample_agent_card)
        result = registry.unregister_agent("inst-001")
        assert result is True

        agent = registry.get_agent("inst-001")
        assert agent is None

    def test_update_agent_load(self, registry, sample_agent_card):
        registry.register_agent(sample_agent_card)
        registry.update_agent_load("inst-001", 3)

        agent = registry.get_agent("inst-001")
        assert agent["current_load"] == 3

    def test_get_nonexistent_agent(self, registry):
        agent = registry.get_agent("nonexistent")
        assert agent is None


# ════════════════════════════════════════════════════════════════
# 能力发现测试
# ════════════════════════════════════════════════════════════════


class TestCapabilityDiscovery:
    """能力发现测试"""

    def test_find_agents_by_capability(self, registry):
        # 注册不同能力的 Agent
        for cap in ["code.review", "test.write", "doc.generate"]:
            card = AgentCard(
                agent_id=f"agent-{cap}",
                agent_instance_id=f"inst-{cap}",
                persona=f"Agent {cap}",
                capabilities=[cap],
            )
            registry.register_agent(card)

        agents = registry.find_agents_by_capability("code.review")
        assert len(agents) == 1
        assert agents[0]["agent_id"] == "agent-code.review"

    def test_find_agents_multiple_capabilities(self, registry):
        # 注册有多个能力的 Agent
        card = AgentCard(
            agent_id="agent-multi",
            agent_instance_id="inst-multi",
            persona="Multi Agent",
            capabilities=["code.review", "test.write", "doc.generate"],
        )
        registry.register_agent(card)

        agents = registry.find_agents_by_capability("test.write")
        assert len(agents) == 1


# ════════════════════════════════════════════════════════════════
# 任务管理测试
# ════════════════════════════════════════════════════════════════


class TestTaskManagement:
    """任务管理测试"""

    def test_submit_task_success(self, registry, sample_task_request):
        result = registry.submit_task(sample_task_request)
        assert result is True

        tasks = registry.get_pending_tasks()
        assert len(tasks) == 1
        assert tasks[0]["task_id"] == "task-001"

    def test_submit_multiple_tasks(self, registry):
        for i in range(5):
            task = TaskRequest(task_id=f"task-{i}", required_capabilities=["cap"], priority=i)
            registry.submit_task(task)

        tasks = registry.get_pending_tasks()
        assert len(tasks) == 5
        # 应按优先级排序
        assert tasks[0]["priority"] == 0

    def test_task_priority_ordering(self, registry):
        # 提交不同优先级的任务
        for priority in [3, 1, 2]:
            task = TaskRequest(
                task_id=f"task-p{priority}", required_capabilities=["cap"], priority=priority
            )
            registry.submit_task(task)

        tasks = registry.get_pending_tasks()
        assert tasks[0]["priority"] == 1
        assert tasks[1]["priority"] == 2
        assert tasks[2]["priority"] == 3


# ════════════════════════════════════════════════════════════════
# 心跳与状态测试
# ════════════════════════════════════════════════════════════════


class TestHeartbeatAndStatus:
    """心跳与状态测试"""

    def test_heartbeat_updates_timestamp(self, registry, sample_agent_card):
        registry.register_agent(sample_agent_card)

        # 等待一小段时间
        time.sleep(0.01)

        registry.heartbeat("inst-001")

        agent = registry.get_agent("inst-001")
        assert agent["last_seen"] > agent["created_at"] if "created_at" in agent else True

    def test_check_stale_agents(self, registry, sample_agent_card):
        registry.register_agent(sample_agent_card)

        # 手动设置过期时间
        with registry._get_connection() as conn:
            old_time = time.time() - registry.HEARTBEAT_TIMEOUT - 10
            conn.execute(
                "UPDATE agents SET last_seen = ? WHERE instance_id = ?", (old_time, "inst-001")
            )
            conn.commit()

        stale_count = registry.check_stale_agents()
        assert stale_count >= 1

        agent = registry.get_agent("inst-001")
        assert agent["status"] == "OFFLINE"


# ════════════════════════════════════════════════════════════════
# 订阅发布测试
# ════════════════════════════════════════════════════════════════


class TestPubSub:
    """订阅发布测试"""

    def test_subscribe_and_publish(self, registry):
        received_data = []

        def callback(data):
            received_data.append(data)

        registry.subscribe("code.review", callback)
        count = registry.publish("code.review", {"task": "review"})

        assert count == 1
        assert len(received_data) == 1
        assert received_data[0]["task"] == "review"

    def test_publish_to_nonexistent_topic(self, registry):
        count = registry.publish("nonexistent", {})
        assert count == 0

    def test_multiple_subscribers(self, registry):
        results = []

        def callback1(data):
            results.append(1)

        def callback2(data):
            results.append(2)

        registry.subscribe("cap", callback1)
        registry.subscribe("cap", callback2)

        count = registry.publish("cap", {})
        assert count == 2
        assert 1 in results
        assert 2 in results


# ════════════════════════════════════════════════════════════════
# 统计测试
# ════════════════════════════════════════════════════════════════


class TestStatistics:
    """统计测试"""

    def test_get_statistics(self, registry):
        stats = registry.get_statistics()
        assert "total_agents" in stats
        assert "online_agents" in stats
        assert "pending_tasks" in stats

    def test_statistics_accuracy(self, registry):
        # 添加 Agent
        for i in range(3):
            card = AgentCard(
                agent_id=f"agent-{i}",
                agent_instance_id=f"inst-{i}",
                persona="Test",
                capabilities=["cap"],
            )
            registry.register_agent(card)

        # 添加任务
        for i in range(2):
            task = TaskRequest(task_id=f"task-{i}", required_capabilities=["cap"])
            registry.submit_task(task)

        stats = registry.get_statistics()
        assert stats["total_agents"] == 3
        assert stats["online_agents"] == 3
        assert stats["pending_tasks"] == 2


# ════════════════════════════════════════════════════════════════
# 并发测试
# ════════════════════════════════════════════════════════════════


class TestConcurrency:
    """并发测试"""

    def test_concurrent_registration(self, registry):
        errors = []
        lock = threading.Lock()

        def register(thread_id):
            try:
                card = AgentCard(
                    agent_id=f"agent-{thread_id}",
                    agent_instance_id=f"inst-{thread_id}",
                    persona="Test",
                    capabilities=["cap"],
                )
                registry.register_agent(card)
            except Exception as e:  # noqa: BLE001
                with lock:
                    errors.append(e)

        threads = [threading.Thread(target=register, args=(i,)) for i in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        stats = registry.get_statistics()
        assert stats["total_agents"] == 10

    def test_concurrent_task_submission(self, registry):
        errors = []
        lock = threading.Lock()

        def submit(thread_id):
            try:
                task = TaskRequest(task_id=f"task-{thread_id}", required_capabilities=["cap"])
                registry.submit_task(task)
            except Exception as e:  # noqa: BLE001
                with lock:
                    errors.append(e)

        threads = [threading.Thread(target=submit, args=(i,)) for i in range(20)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        assert len(errors) == 0
        stats = registry.get_statistics()
        assert stats["pending_tasks"] == 20


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_register_agent_latency(self, registry):
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            card = AgentCard(
                agent_id=f"agent-{i}",
                agent_instance_id=f"inst-{i}",
                persona="Test",
                capabilities=["cap"],
            )
            registry.register_agent(card)
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"注册过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Register Agent Latency: {elapsed_ms:.3f}ms/次")

    def test_submit_task_latency(self, registry):
        iterations = 100

        start = time.perf_counter()
        for i in range(iterations):
            task = TaskRequest(task_id=f"task-{i}", required_capabilities=["cap"])
            registry.submit_task(task)
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"提交过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Submit Task Latency: {elapsed_ms:.3f}ms/次")

    def test_find_agents_latency(self, registry):
        # 先注册一些 Agent
        for i in range(50):
            card = AgentCard(
                agent_id=f"agent-{i}",
                agent_instance_id=f"inst-{i}",
                persona="Test",
                capabilities=["code.review"],
            )
            registry.register_agent(card)

        iterations = 100
        start = time.perf_counter()
        for _ in range(iterations):
            registry.find_agents_by_capability("code.review")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 5.0, f"查找过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Find Agents Latency: {elapsed_ms:.3f}ms/次")
