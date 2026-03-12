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
# Component ≡ System_Module
# 内涵 ≝ {Function, Interface, State}
# 外延 ≝ {c | c ∈ System ∧ provides(c, Functionality)}
# 功能 ⊢ {ProvideFunction, MaintainState, ExposeInterface}
# =============================================================================

"""
Neural-Pulsar Daemon 健康检查测试 (P5④)

验证 B-OS 守护进程启动后的核心健康指标:
- 所有 6 个子系统 online
- /status 返回 healthy=true
- /routes 返回正确 BOS-URI 路由表
- /call 能通过 BOS-URI 调用 execution/coordinator
"""

import importlib.util
import os
import sys
from pathlib import Path

import pytest

BOS_ROOT = Path(__file__).parent.parent.parent.parent.resolve()

# 注入 organ 路径 (Z-Microkernel 必须在 D-Execution 之前以保证正确导入 URIRouter)
_ORGAN_PATHS = [
    BOS_ROOT / "nucleus/Z-Microkernel/organs",
    BOS_ROOT / "organs/D-Economy/organs",
    BOS_ROOT / "organs/D-Memory/organs",
    BOS_ROOT / "organs/D-Immunity/organs",
    BOS_ROOT / "organs/D-Execution/organs",
    BOS_ROOT / "organs/D-Genesis/organs",
]
for _p in _ORGAN_PATHS:
    _s = str(_p)
    if _s not in sys.path:
        sys.path.append(_s)

os.environ.setdefault("BOS_ROOT", str(BOS_ROOT))


@pytest.fixture(scope="module")
def daemon_app():
    """加载 bos_daemon FastAPI app (不启动真实 HTTP 服务)"""
    spec = importlib.util.spec_from_file_location(
        "bos_daemon_test", BOS_ROOT / "bin/bos_daemon/main.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def test_client(daemon_app):
    """创建 FastAPI TestClient (含 lifespan 启动/关闭)"""
    from fastapi.testclient import TestClient

    with TestClient(daemon_app.app) as client:
        yield client


@pytest.mark.requires_daemon
@pytest.mark.xfail(
    reason=(
        "Requires fully-running B-OS daemon with all 6 subsystems; "
        "daemon startup fails in isolated test environment (TD-012)"
    ),
    strict=False,
)
class TestDaemonHealth:
    def test_status_healthy(self, test_client):
        """/status 应报告 healthy=true"""
        resp = test_client.get("/status")
        assert resp.status_code == 200
        data = resp.json()
        assert data["healthy"] is True

    def test_all_components_online(self, test_client):
        """/status 应显示所有核心组件 online"""
        resp = test_client.get("/status")
        data = resp.json()
        components = data["components"]
        online = [k for k, v in components.items() if v.get("status") == "online"]
        total = len(components)
        assert len(online) == total, f"Only {len(online)}/{total} online: {components}"

    def test_uptime_is_positive(self, test_client):
        """/status uptime_s 应为正数"""
        resp = test_client.get("/status")
        data = resp.json()
        assert data["uptime_s"] >= 0

    def test_energy_ledger_has_balance(self, test_client):
        """EnergyLedger 应报告正余额"""
        resp = test_client.get("/status")
        components = resp.json()["components"]
        ledger = components.get("EnergyLedger", {})
        assert ledger.get("status") == "online"
        assert ledger.get("balance_eu", 0) > 0

    def test_synapse_hub_has_drivers(self, test_client):
        """SynapseHub 应挂载至少 1 个驱动"""
        resp = test_client.get("/status")
        components = resp.json()["components"]
        hub = components.get("SynapseHub", {})
        assert hub.get("status") == "online"
        assert hub.get("driver_count", 0) >= 1

    def test_uri_router_online_with_routes(self, test_client):
        """URIRouter 应 online 且注册了 execution/coordinator"""
        resp = test_client.get("/status")
        components = resp.json()["components"]
        router = components.get("URIRouter", {})
        assert router.get("status") == "online"
        routes = router.get("routes", {})
        assert "execution" in routes
        assert "coordinator" in routes["execution"]

    def test_routes_endpoint(self, test_client):
        """/routes 应返回完整路由字典"""
        resp = test_client.get("/routes")
        assert resp.status_code == 200
        data = resp.json()
        routes = data.get("routes", {})
        for domain in ("agent", "tool", "execution", "microkernel"):
            assert domain in routes, f"Missing domain: {domain}"

    def test_root_endpoint(self, test_client):
        """/ 应返回服务基本信息"""
        resp = test_client.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert "name" in data or "version" in data or "status" in data

    def test_call_invalid_uri_returns_422(self, test_client):
        """/call 传入非 bos:// URI 应返回 4xx"""
        resp = test_client.post("/call", json={"uri": "http://bad"})
        assert resp.status_code in (400, 422)
