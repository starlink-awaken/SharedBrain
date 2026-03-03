# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
SharedBrain B-OS 全局测试 Fixtures 和配置

此文件定义全局 pytest fixtures 和配置，供所有测试模块使用。
"""

import os
import shutil
import sqlite3
import tempfile
import time
from pathlib import Path
from unittest.mock import Mock

import pytest

# ── 全局配置 ─────────────────────────────────────────────────


@pytest.fixture(scope="session")
def project_root():
    """项目根目录"""
    return Path(__file__).parent.parent


@pytest.fixture(scope="session")
def tests_root():
    """测试根目录"""
    return Path(__file__).parent


@pytest.fixture(autouse=True)
def setup_test_environment(tmp_path):
    """自动设置测试环境变量"""
    # 保存原始环境变量
    original_env = {
        "BOS_ROOT": os.environ.get("BOS_ROOT"),
        "BOS_AUDIT_DB": os.environ.get("BOS_AUDIT_DB"),
        "BOS_QUARANTINE_DIR": os.environ.get("BOS_QUARANTINE_DIR"),
        "BOS_ECONOMY_DB": os.environ.get("BOS_ECONOMY_DB"),
    }

    # 设置测试环境变量
    os.environ["BOS_ROOT"] = str(tmp_path)
    os.environ["BOS_AUDIT_DB"] = str(tmp_path / "test_audit.db")
    os.environ["BOS_QUARANTINE_DIR"] = str(tmp_path / "quarantine")
    os.environ["BOS_ECONOMY_DB"] = str(tmp_path / "test_economy.db")

    yield

    # 恢复原始环境变量
    for key, value in original_env.items():
        if value is None:
            os.environ.pop(key, None)
        else:
            os.environ[key] = value


# ── 数据库 Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def sqlite_db(tmp_path):
    """创建临时 SQLite 数据库"""
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()


@pytest.fixture
def memory_db():
    """创建内存 SQLite 数据库"""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    yield conn
    conn.close()


# ── 临时目录 Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def temp_dir():
    """创建临时目录"""
    dir_path = tempfile.mkdtemp()
    yield Path(dir_path)
    shutil.rmtree(dir_path, ignore_errors=True)


@pytest.fixture
def temp_file(tmp_path):
    """创建临时文件"""
    file_path = tmp_path / "temp.txt"
    file_path.write_text("temporary content")
    yield file_path
    file_path.unlink(missing_ok=True)


# ── Mock Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def mock_logger():
    """Mock 日志器"""
    logger = Mock()
    logger.info = Mock()
    logger.debug = Mock()
    logger.warning = Mock()
    logger.error = Mock()
    logger.exception = Mock()
    return logger


@pytest.fixture
def mock_time():
    """Mock 时间"""
    with patch("time.time") as mock_time:
        mock_time.return_value = 1000000.0
        yield mock_time


@pytest.fixture
def mock_uuid():
    """Mock UUID"""
    with patch("uuid.uuid4") as mock_uuid:
        mock_uuid.return_value = "test-uuid-12345"
        yield mock_uuid


# ── 性能测试 Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def performance_thresholds():
    """性能阈值配置"""
    return {
        "transient_write_ms": 1.0,
        "transient_read_ms": 1.0,
        "private_write_ms": 50.0,
        "private_read_ms": 10.0,
        "shared_write_ms": 50.0,
        "consensus_write_ms": 100.0,
        "call_latency_ms": 10.0,
    }


@pytest.fixture
def benchmark_iterations():
    """基准测试迭代次数"""
    return {
        "fast": 1000,
        "medium": 100,
        "slow": 10,
    }


# ── 测试数据 Fixtures ─────────────────────────────────────────────────


@pytest.fixture
def sample_agent_config():
    """示例 Agent 配置"""
    return {
        "id": "test-agent",
        "persona": "Test Agent",
        "capabilities": ["test.*", "mock.*"],
        "priority_affinity": [1, 2, 3],
        "max_concurrency": 1,
    }


@pytest.fixture
def sample_tool_config():
    """示例 Tool 配置"""
    return {
        "tool_id": "test-tool",
        "binary_path": "echo",
        "capabilities": ["test.run"],
        "actions": {
            "hello": {"command": "echo 'Hello'", "desc": "Say hello"},
            "echo": {
                "command": "echo {{message}}",
                "desc": "Echo message",
                "params": [{"name": "message", "type": "string", "required": True}],
            },
        },
    }


@pytest.fixture
def sample_vision():
    """示例 Vision"""
    return {
        "id": "VIS-123456",
        "content": "Build a new feature",
        "status": "PENDING",
        "created_at": time.time(),
    }


@pytest.fixture
def sample_tasks():
    """示例任务列表"""
    return [
        {
            "id": "task-1",
            "parent_id": "VIS-123456",
            "summary": "执行域逻辑扫描",
            "capability_req": "infra.scan",
            "status": "PENDING",
        },
        {
            "id": "task-2",
            "parent_id": "VIS-123456",
            "summary": "物理资产重构",
            "capability_req": "code.refinement",
            "status": "PENDING",
        },
    ]


# ── 断言辅助函数 ─────────────────────────────────────────────────


def assert_response_success(response):
    """断言响应成功"""
    assert response is not None
    assert response.get("status") == "success" or "error" not in response


def assert_response_error(response):
    """断言响应错误"""
    assert response is not None
    assert response.get("status") == "error" or "error" in response or "message" in response


def measure_execution_time(func, iterations=100, *args, **kwargs):
    """测量执行时间"""
    import time

    start = time.perf_counter()
    for _ in range(iterations):
        func(*args, **kwargs)
    elapsed_ms = (time.perf_counter() - start) * 1000 / iterations

    return elapsed_ms


# ── 导入 patch ─────────────────────────────────────────────────


# 延迟导入 patch 以避免循环依赖
def patch(module_path, **kwargs):
    """动态 patch 模块"""
    import importlib
    from unittest.mock import patch as _patch

    module = importlib.import_module(module_path)
    patches = {}

    for name, value in kwargs.items():
        patches[name] = _patch.object(module, name, return_value=value)
        patches[name].start()

    yield module

    for patcher in patches.values():
        patcher.stop()


collect_ignore_glob = [
    "scripts/test_dag_orchestrator.py",
    "scripts/test_ai_information_enhancement.py",
    "scripts/test_vector_memory.py",
    "scripts/test_api_clients.py",
]


# 注册自定义标记
def pytest_configure(config):
    """配置 pytest 标记"""
    config.addinivalue_line("markers", "benchmark: marks tests as benchmark tests")
    config.addinivalue_line("markers", "integration: marks tests as integration tests")
    config.addinivalue_line("markers", "slow: marks tests as slow tests")
    config.addinivalue_line(
        "markers",
        "ollama: marks tests that require a running Ollama instance (skip in CI by default)",
    )
    config.addinivalue_line(
        "markers",
        "requires_daemon: marks tests that require a running B-OS daemon (skip in CI by default)",
    )


def pytest_collection_modifyitems(config, items):
    """Skip ollama and requires_daemon tests unless explicitly requested."""
    import urllib.request

    # Check Ollama availability once
    _ollama_available = False
    try:
        urllib.request.urlopen("http://localhost:11434", timeout=1)
        _ollama_available = True
    except Exception:
        pass

    # Check daemon availability once
    _daemon_available = False
    try:
        urllib.request.urlopen("http://localhost:7420/health", timeout=1)
        _daemon_available = True
    except Exception:
        pass

    skip_ollama = pytest.mark.skip(reason="Requires Ollama (not running); use -m ollama to run")
    skip_daemon = pytest.mark.skip(reason="Requires B-OS daemon; use -m requires_daemon to run")

    for item in items:
        if "ollama" in item.keywords and not _ollama_available:
            item.add_marker(skip_ollama)
        if "requires_daemon" in item.keywords and not _daemon_available:
            item.add_marker(skip_daemon)
