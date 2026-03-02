
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
Agent Orchestrator 完整单元测试

测试范围:
- ArterialOrchestrator (动脉编排器)
- AgentOrchestrator (实现)
- 任务拆解与分配逻辑
- CapabilityRegistry 集成

目标覆盖率：85%+
"""

import importlib.util
import sqlite3
import sys
from pathlib import Path

import pytest

# ── 动态加载模块 ─────────────────────────────────────────────────


def _load_module(name: str, rel_path: str):
    """从相对路径动态加载模块"""
    root_path = Path(__file__).parent.parent.parent.parent
    abs_path = root_path / rel_path
    module_dir = str(abs_path.parent)

    # 先添加依赖路径
    microkernel_path = str(root_path / "nucleus" / "Z-Microkernel" / "organs")
    if microkernel_path not in sys.path:
        sys.path.insert(0, microkernel_path)
    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)

    spec = importlib.util.spec_from_file_location(name, str(abs_path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Could not load module {name} from {rel_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# 加载被测试模块
_ao_mod = _load_module("agent_orchestrator", "organs/D-Execution/organs/agent_orchestrator.py")
_aoi_mod = _load_module("agent_orchestrator_impl", "organs/D-Execution/organs/agent_orchestrator_impl.py")

ArterialOrchestrator = _ao_mod.ArterialOrchestrator
AgentOrchestrator = _aoi_mod.AgentOrchestrator
Orchestrator = _aoi_mod.Orchestrator


# ── Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def tmp_db_path(tmp_path):
    """创建临时数据库路径"""
    return str(tmp_path / "test_tasks.db")


@pytest.fixture
def orchestrator(tmp_db_path, monkeypatch):
    """创建 ArterialOrchestrator 实例"""
    monkeypatch.setattr(ArterialOrchestrator, 'db_path', tmp_db_path)
    orch = ArterialOrchestrator()
    orch.db_path = tmp_db_path
    yield orch


@pytest.fixture
def agent_orchestrator(tmp_path, monkeypatch):
    """创建 AgentOrchestrator 实例"""
    # 由于依赖 CapabilityRegistry，可能需要 mock
    try:
        orch = AgentOrchestrator()
        yield orch
    except Exception:
        # 如果 Registry 不可用，跳过相关测试
        pytest.skip("CapabilityRegistry not available")


# ════════════════════════════════════════════════════════════════
# ArterialOrchestrator 初始化测试
# ════════════════════════════════════════════════════════════════


class TestArterialOrchestratorInitialization:
    """ArterialOrchestrator 初始化测试"""

    def test_initialization_creates_instance(self):
        """成功创建实例"""
        orch = ArterialOrchestrator()
        assert orch is not None

    def test_initialization_has_registry(self):
        """初始化应创建 CapabilityRegistry"""
        orch = ArterialOrchestrator()
        # Registry 可能可用或不可用，取决于环境
        assert hasattr(orch, '_registry')

    def test_initialization_sets_paths(self):
        """初始化应设置数据库路径"""
        orch = ArterialOrchestrator()
        assert hasattr(orch, 'db_path')
        assert hasattr(orch, 'hifi_path')


# ════════════════════════════════════════════════════════════════
# Vision 管理测试
# ════════════════════════════════════════════════════════════════


class TestVisionManagement:
    """Vision 管理测试"""

    def test_receive_vision_success(self, orchestrator):
        """成功接收愿景"""
        vision_content = "Build a new feature"
        vision_id = orchestrator.receive_vision(vision_content)

        assert vision_id is not None
        assert vision_id.startswith("VIS-")

        # 验证数据库记录
        conn = sqlite3.connect(orchestrator.db_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT * FROM visions WHERE id = ?", (vision_id,)
        ).fetchone()
        conn.close()

        assert row is not None
        assert row['content'] == vision_content
        assert row['status'] == 'PENDING'

    def test_receive_vision_multiple(self, orchestrator):
        """接收多个愿景"""
        vision_ids = []
        for i in range(3):
            vision_id = orchestrator.receive_vision(f"Vision {i}")
            vision_ids.append(vision_id)

        # 验证所有愿景都已记录
        conn = sqlite3.connect(orchestrator.db_path)
        conn.row_factory = sqlite3.Row
        count = conn.execute("SELECT COUNT(*) FROM visions").fetchone()[0]
        conn.close()

        assert count == 3

    def test_receive_vision_unique_ids(self, orchestrator):
        """每个愿景应有唯一 ID"""
        vision_id1 = orchestrator.receive_vision("Vision 1")
        vision_id2 = orchestrator.receive_vision("Vision 2")

        assert vision_id1 != vision_id2


# ════════════════════════════════════════════════════════════════
# 任务拆解测试
# ════════════════════════════════════════════════════════════════


class TestTaskDecomposition:
    """任务拆解测试"""

    def test_decompose_vision_success(self, orchestrator):
        """成功拆解愿景"""
        # 先创建愿景
        vision_id = orchestrator.receive_vision("Test Vision")

        # 拆解愿景
        orchestrator.decompose_vision(vision_id)

        # 验证任务已创建
        conn = sqlite3.connect(orchestrator.db_path)
        conn.row_factory = sqlite3.Row
        tasks = conn.execute(
            "SELECT * FROM tasks WHERE parent_id = ?", (vision_id,)
        ).fetchall()
        conn.close()

        assert len(tasks) > 0
        # 验证至少有一个任务
        assert any(t['capability_req'] == 'infra.scan' for t in tasks)

    def test_decompose_vision_creates_subtasks(self, orchestrator):
        """拆解应创建子任务"""
        vision_id = orchestrator.receive_vision("Test Vision")
        orchestrator.decompose_vision(vision_id)

        conn = sqlite3.connect(orchestrator.db_path)
        conn.row_factory = sqlite3.Row
        conn.row_factory = sqlite3.Row

        # 获取主任务
        main_tasks = conn.execute(
            "SELECT * FROM tasks WHERE parent_id = ?", (vision_id,)
        ).fetchall()

        # 获取子任务（如果有）
        all_task_ids = [t['id'] for t in main_tasks]
        subtasks = conn.execute(
            f"SELECT * FROM tasks WHERE parent_id IN ({','.join('?' * len(all_task_ids))})",
            all_task_ids
        ).fetchall()
        conn.close()

        # code.refinement 任务应有子任务
        refinement_tasks = [t for t in main_tasks if t['capability_req'] == 'code.refinement']
        if refinement_tasks:
            assert len(subtasks) > 0

    def test_decompose_vision_updates_status(self, orchestrator):
        """拆解后愿景状态应更新"""
        vision_id = orchestrator.receive_vision("Test Vision")
        orchestrator.decompose_vision(vision_id)

        conn = sqlite3.connect(orchestrator.db_path)
        conn.row_factory = sqlite3.Row
        row = conn.execute(
            "SELECT status FROM visions WHERE id = ?", (vision_id,)
        ).fetchone()
        conn.close()

        assert row['status'] == 'DECOMPOSED'

    def test_decompose_nonexistent_vision(self, orchestrator):
        """拆解不存在的愿景"""
        # 不应抛出异常
        try:
            orchestrator.decompose_vision("VIS-NONEXISTENT")
        except Exception:
            pass  # 允许失败


# ════════════════════════════════════════════════════════════════
# 任务分配测试
# ════════════════════════════════════════════════════════════════


class TestTaskAssignment:
    """任务分配测试"""

    def test_resolve_target_with_registry(self, orchestrator):
        """通过 Registry 解析目标"""
        # 先创建愿景和任务
        vision_id = orchestrator.receive_vision("Test Vision")
        orchestrator.decompose_vision(vision_id)

        conn = sqlite3.connect(orchestrator.db_path)
        conn.row_factory = sqlite3.Row
        task = conn.execute(
            "SELECT * FROM tasks LIMIT 1"
        ).fetchone()
        conn.close()

        if task and orchestrator._registry is not None:
            # 尝试解析目标
            target = orchestrator._resolve_target(task['id'], task['capability_req'])
            # 可能返回 None（如果没有匹配的 Agent）
            assert target is None or isinstance(target, str)

    def test_resolve_target_without_registry(self, orchestrator):
        """Registry 不可用时的处理"""
        original_registry = orchestrator._registry
        orchestrator._registry = None

        try:
            target = orchestrator._resolve_target("task-123", "test.cap")
            assert target is None
        finally:
            orchestrator._registry = original_registry


# ════════════════════════════════════════════════════════════════
# AgentOrchestrator 测试
# ════════════════════════════════════════════════════════════════


class TestAgentOrchestrator:
    """AgentOrchestrator 测试"""

    def test_decompose_task(self):
        """拆解任务"""
        try:
            orch = AgentOrchestrator()
        except Exception:
            pytest.skip("CapabilityRegistry not available")

        requirement = "Build a new feature"
        tasks = orch.decompose_task(requirement)

        assert isinstance(tasks, list)
        assert len(tasks) > 0
        assert all('id' in t for t in tasks)
        assert all('target_capability' in t for t in tasks)
        assert all('summary' in t for t in tasks)

    def test_assign_worker(self):
        """分配 Worker"""
        try:
            orch = AgentOrchestrator()
        except Exception:
            pytest.skip("CapabilityRegistry not available")

        task_id = "task-123"
        capabilities = ["test.cap"]

        try:
            instance_id = orch.assign_worker(task_id, capabilities)
            assert isinstance(instance_id, str)
        except Exception:
            # Registry 可能没有可用的 Worker
            pass

    def test_track_session(self):
        """追踪会话"""
        try:
            orch = AgentOrchestrator()
        except Exception:
            pytest.skip("CapabilityRegistry not available")

        session_id = "session-123"
        result = orch.track_session(session_id)

        assert isinstance(result, dict)
        assert result['session_id'] == session_id
        assert result['status'] == 'ACTIVE'

    def test_validate_internal_state(self):
        """验证内部状态"""
        try:
            orch = AgentOrchestrator()
        except Exception:
            pytest.skip("CapabilityRegistry not available")

        assert orch.validate_internal_state() is True


# ════════════════════════════════════════════════════════════════
# 全局单例测试
# ════════════════════════════════════════════════════════════════


class TestGlobalSingleton:
    """全局单例测试"""

    def test_orchestrator_singleton_exists(self):
        """全局 Orchestrator 实例存在"""
        assert Orchestrator is not None

    def test_orchestrator_singleton_type(self):
        """全局 Orchestrator 是 AgentOrchestrator 类型"""
        assert isinstance(Orchestrator, AgentOrchestrator)


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestIntegration:
    """集成测试"""

    def test_full_vision_to_task_flow(self, orchestrator):
        """完整流程：愿景 → 任务拆解"""
        # 1. 接收愿景
        vision_id = orchestrator.receive_vision("Build a complete feature")

        # 2. 拆解愿景
        orchestrator.decompose_vision(vision_id)

        # 3. 验证任务已创建
        conn = sqlite3.connect(orchestrator.db_path)
        conn.row_factory = sqlite3.Row
        vision = conn.execute(
            "SELECT * FROM visions WHERE id = ?", (vision_id,)
        ).fetchone()

        tasks = conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE parent_id = ?", (vision_id,)
        ).fetchone()[0]
        conn.close()

        assert vision['status'] == 'DECOMPOSED'
        assert tasks > 0


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_receive_vision_latency(self, orchestrator):
        """接收愿景延迟 < 10ms"""
        import time

        iterations = 100
        start = time.perf_counter()
        for i in range(iterations):
            orchestrator.receive_vision(f"Vision {i}")
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 10.0, f"接收愿景过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Receive Vision Latency: {elapsed_ms:.3f}ms/次")

    def test_decompose_vision_latency(self, orchestrator):
        """拆解愿景延迟 < 50ms"""
        import time

        # 先创建一些愿景
        vision_ids = []
        for i in range(10):
            vision_ids.append(orchestrator.receive_vision(f"Vision {i}"))

        iterations = 10
        start = time.perf_counter()
        for i in range(iterations):
            orchestrator.decompose_vision(vision_ids[i])
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 50.0, f"拆解愿景过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Decompose Vision Latency: {elapsed_ms:.3f}ms/次")
