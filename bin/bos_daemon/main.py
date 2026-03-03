# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
---
Type: Daemon
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-01_prime_axiom.md
Layer: L0
---

B-OS Daemon - 微内核守护进程

职责:
- 托管 B-OS 微内核 (URIRouter, EnergyLedger, CognitiveGateway, SynapseHub)
- 暴露 HTTP API 供 CLI 客户端调用
- 提供系统健康状态查询

入口: uvicorn bin.bos_daemon.main:app --port 7420
      或直接运行: python bin/bos_daemon/main.py
"""

import asyncio
import logging
import os
import sys
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# ──────────────────────────────────────────────────────────────────────────────
# 路径设置
# daemon 位于 bin/bos_daemon/main.py，故 BOS_ROOT = ../../
# ──────────────────────────────────────────────────────────────────────────────
BOS_ROOT = Path(__file__).parent.parent.parent.resolve()

# 确保其他模块能通过 BOS_ROOT 环境变量定位自身
os.environ.setdefault("BOS_ROOT", str(BOS_ROOT))

# 镜像 run_bos.py 的 sys.path 设置，注入所有 organ 神经路径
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

# ──────────────────────────────────────────────────────────────────────────────
# 日志配置
# ──────────────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [BOS-Daemon] %(levelname)s  %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger("bos_daemon")

# ──────────────────────────────────────────────────────────────────────────────
# 全局 OS 状态 (点火后填充)
# ──────────────────────────────────────────────────────────────────────────────
_os_state: dict[str, Any] = {
    "started_at": None,
    "components": {},
    "healthy": False,
}


def _boot_os() -> None:
    """
    点火 B-OS 微内核。

    按顺序初始化各子系统，单个组件失败不阻断整体启动。
    镜像 run_bos.py 的 ignite_system() 逻辑，以守护进程方式运行。
    """
    logger.info("🔥 B-OS Daemon 开始点火 (L4 Ignition v1.0)...")
    _os_state["started_at"] = time.time()
    _os_state["components"] = {}

    # ── 1. 代谢层 (D-Economy / EnergyLedger) ──────────────────────────────────
    try:
        from energy_ledger import EnergyLedger  # type: ignore[import]

        ledger = EnergyLedger()
        balance = ledger.get_balance()
        _os_state["components"]["EnergyLedger"] = {
            "status": "online",
            "balance_eu": balance,
        }
        logger.info(f"  ✅ [D-Economy] EnergyLedger 在线。可用能量: {balance} EU")
    except Exception as exc:
        _os_state["components"]["EnergyLedger"] = {
            "status": "error",
            "error": str(exc),
        }
        logger.warning(f"  ⚠️  EnergyLedger 唤醒失败: {exc}")

    # ── 2. 通用突触中枢 (SynapseHub) ──────────────────────────────────────────
    try:
        from synapse_hub import Hub  # type: ignore[import]

        driver_count = len(Hub.drivers)
        _os_state["components"]["SynapseHub"] = {
            "status": "online",
            "driver_count": driver_count,
            "driver_ids": list(Hub.drivers.keys()),
        }
        logger.info(f"  ✅ [SynapseHub] 在线。已挂载 {driver_count} 个物理突触。")
    except Exception as exc:
        _os_state["components"]["SynapseHub"] = {
            "status": "error",
            "error": str(exc),
        }
        logger.warning(f"  ⚠️  SynapseHub 唤醒失败: {exc}")

    # ── 3. 认知网关 (CognitiveGateway) ────────────────────────────────────────
    try:
        from cognitive_gateway import Gateway  # noqa: F401  type: ignore[import]

        _os_state["components"]["CognitiveGateway"] = {"status": "online"}
        logger.info("  ✅ [CognitiveGateway] 在线。动态套利已激活。")
    except Exception as exc:
        _os_state["components"]["CognitiveGateway"] = {
            "status": "error",
            "error": str(exc),
        }
        logger.warning(f"  ⚠️  CognitiveGateway 唤醒失败: {exc}")

    # ── 4. URI 路由器 (URIRouter) ──────────────────────────────────────────────
    try:
        from uri_router import Router  # type: ignore[import]

        routes = Router.list_routes()
        _os_state["components"]["URIRouter"] = {
            "status": "online",
            "routes": routes,
        }
        logger.info(f"  ✅ [URIRouter] 在线。已注册域: {list(routes.keys())}")
    except Exception as exc:
        _os_state["components"]["URIRouter"] = {
            "status": "error",
            "error": str(exc),
        }
        logger.warning(f"  ⚠️  URIRouter 唤醒失败: {exc}")

    # ── 5. 能力注册表 (CapabilityRegistry) ────────────────────────────────────
    try:
        from capability_registry import AgentCard, CapabilityRegistry  # type: ignore[import]
        from synapse_hub import Hub  # type: ignore[import]  # noqa: F811

        registry = CapabilityRegistry()
        for tool_id, spec in Hub.drivers.items():
            card = AgentCard(
                agent_id=f"synapse-{tool_id}",
                agent_instance_id=f"inst-{tool_id}",
                persona=f"B-OS Synapse Driver for {tool_id}",
                capabilities=spec.get("capabilities", []),
            )
            registry.register(card)

        _os_state["components"]["CapabilityRegistry"] = {
            "status": "online",
            "registered_agents": len(Hub.drivers),
        }
        logger.info("  ✅ [CapabilityRegistry] 在线。物理资产已并网。")
    except Exception as exc:
        _os_state["components"]["CapabilityRegistry"] = {
            "status": "error",
            "error": str(exc),
        }
        logger.warning(f"  ⚠️  CapabilityRegistry 唤醒失败: {exc}")

    # ── 6. 群体系统待命 (Swarm Standby) ───────────────────────────────────────
    try:
        import os
        import sys

        sys.path.insert(0, os.path.dirname(__file__))
        from swarm_standby import start_swarm_standby_workers

        start_swarm_standby_workers()
        _os_state["components"]["SwarmStandby"] = {"status": "online"}
        logger.info("  ✅ [SwarmStandby] 在线。被动群体 Worker 矩阵已上线。")
    except Exception as exc:
        _os_state["components"]["SwarmStandby"] = {"status": "error", "error": str(exc)}
        logger.warning(f"  ⚠️  Swarm Standby 唤醒失败: {exc}")

    _os_state["healthy"] = True
    logger.info("🌟 B-OS Daemon 点火完成。系统进入全息运行态。")


# ──────────────────────────────────────────────────────────────────────────────
# FastAPI 生命周期
# ──────────────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """启动时在线程池中执行阻塞的点火操作，不阻塞事件循环。"""
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, _boot_os)
    yield
    logger.info("🌙 B-OS Daemon 正常关闭。")


app = FastAPI(
    title="B-OS Daemon",
    description=(
        "SharedBrain B-OS 微内核守护进程。\n\n托管 URIRouter，为 CLI 客户端提供 BOS-URI 调用接口。"
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# ──────────────────────────────────────────────────────────────────────────────
# 请求 / 响应模型
# ──────────────────────────────────────────────────────────────────────────────
class CallRequest(BaseModel):
    uri: str = Field(
        ...,
        description="BOS-URI，格式: bos://{domain}/{resource}",
        examples=["bos://execution/coordinator"],
    )
    payload: dict[str, Any] | None = Field(
        default=None,
        description="传递给目标 organ 的参数字典",
    )


class CallResponse(BaseModel):
    status: str
    result: Any
    uri: str
    duration_ms: float


# ──────────────────────────────────────────────────────────────────────────────
# 路由端点
# ──────────────────────────────────────────────────────────────────────────────
@app.get("/", summary="服务根信息")
async def root() -> dict[str, Any]:
    """返回守护进程基本信息和运行时长。"""
    uptime = round(time.time() - _os_state["started_at"], 2) if _os_state["started_at"] else 0
    return {
        "service": "B-OS Daemon",
        "version": "1.0.0",
        "healthy": _os_state["healthy"],
        "uptime_s": uptime,
        "bos_root": str(BOS_ROOT),
    }


@app.get("/status", summary="OS 健康状态")
async def status() -> dict[str, Any]:
    """
    返回 B-OS 各子系统的健康状态。

    - **healthy**: 整体是否就绪
    - **uptime_s**: 运行时长（秒）
    - **components_online**: 在线组件数/总数
    - **components**: 各组件详细状态
    """
    uptime = round(time.time() - _os_state["started_at"], 2) if _os_state["started_at"] else 0
    online_count = sum(1 for v in _os_state["components"].values() if v.get("status") == "online")
    total_count = len(_os_state["components"])

    return {
        "healthy": _os_state["healthy"],
        "uptime_s": uptime,
        "components_online": f"{online_count}/{total_count}",
        "components": _os_state["components"],
    }


@app.get("/routes", summary="已注册的 BOS-URI 路由")
async def list_routes() -> dict[str, Any]:
    """列出 URIRouter 中所有已注册的域和资源。"""
    try:
        from uri_router import Router  # type: ignore[import]

        return {"routes": Router.list_routes()}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/call", response_model=CallResponse, summary="调用 BOS-URI 资源")
async def call_uri(req: CallRequest) -> CallResponse:
    """
    通过 BOS-URI 调用 B-OS 内核资源。

    **请求示例:**
    ```json
    {
        "uri": "bos://execution/coordinator",
        "payload": { "task": "..." }
    }
    ```

    **URI 格式:** `bos://{domain}/{resource}`

    支持的 domain: `agent` | `tool` | `execution` | `microkernel`
    """
    if not _os_state["healthy"]:
        raise HTTPException(
            status_code=503,
            detail="B-OS 尚未完成点火，请稍后重试。",
        )

    if not req.uri.startswith("bos://"):
        raise HTTPException(
            status_code=400,
            detail=f"URI 格式错误: 必须以 'bos://' 开头，收到: '{req.uri}'",
        )

    try:
        from uri_router import Router  # type: ignore[import]
    except ImportError as exc:
        raise HTTPException(status_code=500, detail=f"URIRouter 不可用: {exc}") from exc

    t0 = time.monotonic()
    try:
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, lambda: Router.call(req.uri, req.payload))
        duration_ms = round((time.monotonic() - t0) * 1000, 2)
        return CallResponse(
            status="success",
            result=result,
            uri=req.uri,
            duration_ms=duration_ms,
        )
    except (ValueError, KeyError) as exc:
        duration_ms = round((time.monotonic() - t0) * 1000, 2)
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        duration_ms = round((time.monotonic() - t0) * 1000, 2)
        logger.error(f"[/call] 调用失败 uri={req.uri}: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(exc)) from exc


# /execute 作为 /call 的别名，满足 [GOAL] 中的端点描述
@app.post("/execute", response_model=CallResponse, summary="调用 BOS-URI 资源 (别名)")
async def execute_uri(req: CallRequest) -> CallResponse:
    """`/call` 的别名端点，行为完全相同。"""
    return await call_uri(req)


# ──────────────────────────────────────────────────────────────────────────────
# 直接运行入口
# ──────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=os.environ.get("BOS_DAEMON_HOST", "127.0.0.1"),
        port=int(os.environ.get("BOS_DAEMON_PORT", "7420")),
        reload=False,
        log_level="info",
    )
