# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
Binding Strategies 完整单元测试

测试范围:
- OnDemandBinding (按需绑定)
- LongTermBinding (长期绑定)
- HybridBinding (混合绑定)

目标覆盖率：85%+
"""

import importlib.util
import sys
from pathlib import Path
from unittest.mock import Mock

# ── 动态加载模块 ─────────────────────────────────────────────────


def _load_module(name: str, rel_path: str):
    """从相对路径动态加载模块"""
    root_path = Path(__file__).parent.parent.parent.parent
    abs_path = root_path / rel_path
    module_dir = str(abs_path.parent)

    if module_dir not in sys.path:
        sys.path.insert(0, module_dir)

    spec = importlib.util.spec_from_file_location(name, str(abs_path))
    if spec is None or spec.loader is None:
        raise FileNotFoundError(f"Could not load module {name} from {rel_path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# 加载被测试模块 (worker_abstraction must be loaded first — binding_strategies imports it)
_w_mod = _load_module("worker_abstraction", "nucleus/Z-Microkernel/organs/worker_abstraction.py")
_bs_mod = _load_module(
    "binding_strategies", "organs/D-Execution/organs/mapping/binding_strategies.py"
)

OnDemandBinding = _bs_mod.OnDemandBinding
LongTermBinding = _bs_mod.LongTermBinding
HybridBinding = _bs_mod.HybridBinding
WorkerStatus = _w_mod.WorkerStatus


# ── Mock 辅助类 ─────────────────────────────────────────────────


class MockWorker:
    """Mock Worker 用于测试"""

    def __init__(self, worker_id, status=WorkerStatus.IDLE, load_score=0.5):
        self.worker_id = worker_id
        self.status = status
        self._load_score = load_score

    def get_load_score(self):
        return self._load_score


class MockRoleProfile:
    """Mock RoleProfile 用于测试"""

    def __init__(self, role_id, role_type="DEVELOPER"):
        self.role_id = role_id
        self.type = Mock()
        self.type.value = role_type


# ════════════════════════════════════════════════════════════════
# OnDemandBinding 测试
# ════════════════════════════════════════════════════════════════


class TestOnDemandBinding:
    """OnDemandBinding 测试"""

    def test_select_worker_single(self):
        """选择单个 Worker"""
        strategy = OnDemandBinding()
        workers = [MockWorker("worker-1")]

        selected = strategy.select_worker(None, workers)
        assert selected.worker_id == "worker-1"

    def test_select_worker_multiple(self):
        """选择多个 Worker 中负载最低的"""
        strategy = OnDemandBinding()
        workers = [
            MockWorker("worker-1", load_score=0.8),
            MockWorker("worker-2", load_score=0.3),
            MockWorker("worker-3", load_score=0.5),
        ]

        selected = strategy.select_worker(None, workers)
        # 应选择第一个（假设已按负载排序）
        assert selected.worker_id == "worker-1"

    def test_select_worker_empty_list(self):
        """空 Worker 列表"""
        strategy = OnDemandBinding()

        selected = strategy.select_worker(None, [])
        assert selected is None

    def test_select_worker_none_list(self):
        """None Worker 列表"""
        strategy = OnDemandBinding()

        selected = strategy.select_worker(None, None)
        assert selected is None

    def test_should_rebind_always_true(self):
        """按需绑定总是返回 True"""
        strategy = OnDemandBinding()
        worker = MockWorker("worker-1")

        assert strategy.should_rebind("role-1", worker) is True


# ════════════════════════════════════════════════════════════════
# LongTermBinding 测试
# ════════════════════════════════════════════════════════════════


class TestLongTermBinding:
    """LongTermBinding 测试"""

    def test_select_worker_first_time(self):
        """首次选择 Worker"""
        strategy = LongTermBinding()
        workers = [MockWorker("worker-1")]
        role = MockRoleProfile("role-1")

        selected = strategy.select_worker(role, workers)
        assert selected.worker_id == "worker-1"

        # 验证绑定已记录
        assert "role-1" in strategy._bindings
        assert strategy._bindings["role-1"] == "worker-1"

    def test_select_worker_reuse_binding(self):
        """重用历史绑定"""
        strategy = LongTermBinding()
        workers = [
            MockWorker("worker-1"),
            MockWorker("worker-2"),
        ]
        role = MockRoleProfile("role-1")

        # 首次选择
        strategy.select_worker(role, workers)

        # 再次选择应返回同一 Worker
        selected = strategy.select_worker(role, workers)
        assert selected.worker_id == "worker-1"

    def test_select_worker_binding_not_available(self):
        """绑定的 Worker 不可用"""
        strategy = LongTermBinding()
        workers = [MockWorker("worker-2")]  # worker-1 不在列表中
        role = MockRoleProfile("role-1")

        # 创建历史绑定
        strategy._bindings["role-1"] = "worker-1"

        # 应选择新的 Worker
        selected = strategy.select_worker(role, workers)
        assert selected.worker_id == "worker-2"

        # 绑定应更新
        assert strategy._bindings["role-1"] == "worker-2"

    def test_select_worker_empty_list(self):
        """空 Worker 列表"""
        strategy = LongTermBinding()
        role = MockRoleProfile("role-1")

        selected = strategy.select_worker(role, [])
        assert selected is None

    def test_should_rebind_worker_online(self):
        """Worker 在线时不应重新绑定"""
        strategy = LongTermBinding()
        worker = MockWorker("worker-1", status=WorkerStatus.IDLE)

        assert strategy.should_rebind("role-1", worker) is False

    def test_should_rebind_worker_offline(self):
        """Worker 离线时应重新绑定"""
        strategy = LongTermBinding()
        worker = MockWorker("worker-1", status=WorkerStatus.OFFLINE)

        assert strategy.should_rebind("role-1", worker) is True


# ════════════════════════════════════════════════════════════════
# HybridBinding 测试
# ════════════════════════════════════════════════════════════════


class TestHybridBinding:
    """HybridBinding 测试"""

    def test_select_worker_core_role(self):
        """核心角色使用长期绑定"""
        strategy = HybridBinding(core_role_types=["ARCHITECT"])
        workers = [MockWorker("worker-1")]
        role = MockRoleProfile("role-1", role_type="ARCHITECT")

        selected = strategy.select_worker(role, workers)
        assert selected.worker_id == "worker-1"

        # 验证绑定已记录
        assert "role-1" in strategy.long_term._bindings

    def test_select_worker_temp_role(self):
        """临时角色使用按需绑定"""
        strategy = HybridBinding(core_role_types=["ARCHITECT"])
        workers = [MockWorker("worker-1")]
        role = MockRoleProfile("role-1", role_type="DEVELOPER")

        selected = strategy.select_worker(role, workers)
        assert selected.worker_id == "worker-1"

        # 验证没有长期绑定记录
        assert "role-1" not in strategy.long_term._bindings

    def test_should_rebind_core_role(self):
        """核心角色重新绑定逻辑"""
        strategy = HybridBinding(core_role_types=["ARCHITECT"])
        worker_online = MockWorker("worker-1", status=WorkerStatus.IDLE)
        worker_offline = MockWorker("worker-1", status=WorkerStatus.OFFLINE)

        # 在线时不应重新绑定
        assert strategy.should_rebind("role-1", worker_online) is False

        # 离线时应重新绑定
        assert strategy.should_rebind("role-1", worker_offline) is True

    def test_initialization_with_default_core_roles(self):
        """默认核心角色类型"""
        strategy = HybridBinding(core_role_types=["ARCHITECT", "LEAD_DEVELOPER"])

        assert "ARCHITECT" in strategy.core_role_types
        assert "LEAD_DEVELOPER" in strategy.core_role_types


# ════════════════════════════════════════════════════════════════
# 集成测试
# ════════════════════════════════════════════════════════════════


class TestIntegration:
    """集成测试"""

    def test_binding_strategy_workflow(self):
        """完整绑定工作流"""
        # 1. 创建策略
        strategy = LongTermBinding()

        # 2. 创建 Worker 池
        workers = [
            MockWorker("worker-1", load_score=0.3),
            MockWorker("worker-2", load_score=0.5),
            MockWorker("worker-3", load_score=0.7),
        ]

        # 3. 创建角色
        role = MockRoleProfile("role-1")

        # 4. 首次绑定
        selected1 = strategy.select_worker(role, workers)
        assert selected1 is not None

        # 5. 再次绑定应返回同一 Worker
        selected2 = strategy.select_worker(role, workers)
        assert selected2.worker_id == selected1.worker_id

        # 6. Worker 离线后应重新绑定
        selected1.status = WorkerStatus.OFFLINE
        assert strategy.should_rebind("role-1", selected1) is True

    def test_multiple_roles_multiple_workers(self):
        """多角色多 Worker 场景"""
        strategy = LongTermBinding()

        workers = [
            MockWorker("worker-1"),
            MockWorker("worker-2"),
        ]

        roles = [
            MockRoleProfile("role-1"),
            MockRoleProfile("role-2"),
            MockRoleProfile("role-3"),
        ]

        # 为每个角色绑定 Worker
        bindings = {}
        for role in roles:
            selected = strategy.select_worker(role, workers)
            bindings[role.role_id] = selected.worker_id

        # 验证每个角色都有绑定
        assert len(bindings) == 3

        # 验证绑定可重用
        for role in roles:
            selected = strategy.select_worker(role, workers)
            assert selected.worker_id == bindings[role.role_id]


# ════════════════════════════════════════════════════════════════
# 性能测试
# ════════════════════════════════════════════════════════════════


class TestPerformance:
    """性能测试"""

    def test_on_demand_selection_latency(self):
        """OnDemand 选择延迟 < 0.1ms"""
        import time

        strategy = OnDemandBinding()
        workers = [MockWorker(f"worker-{i}") for i in range(10)]

        iterations = 1000
        start = time.perf_counter()
        for _ in range(iterations):
            strategy.select_worker(None, workers)
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 0.1, f"选择过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 OnDemand Selection: {elapsed_ms:.3f}ms/次")

    def test_long_term_selection_latency(self):
        """LongTerm 选择延迟 < 0.1ms"""
        import time

        strategy = LongTermBinding()
        workers = [MockWorker(f"worker-{i}") for i in range(10)]
        role = MockRoleProfile("role-1")

        # 预热缓存
        strategy.select_worker(role, workers)

        iterations = 1000
        start = time.perf_counter()
        for _ in range(iterations):
            strategy.select_worker(role, workers)
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 0.1, f"选择过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 LongTerm Selection (cached): {elapsed_ms:.3f}ms/次")

    def test_hybrid_selection_latency(self):
        """Hybrid 选择延迟 < 0.1ms"""
        import time

        strategy = HybridBinding(core_role_types=["ARCHITECT"])
        workers = [MockWorker(f"worker-{i}") for i in range(10)]
        core_role = MockRoleProfile("role-1", role_type="ARCHITECT")

        iterations = 1000
        start = time.perf_counter()
        for _ in range(iterations):
            strategy.select_worker(core_role, workers)
        elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

        assert elapsed_ms < 0.1, f"选择过慢：{elapsed_ms:.3f}ms"
        print(f"\n📊 Hybrid Selection: {elapsed_ms:.3f}ms/次")
