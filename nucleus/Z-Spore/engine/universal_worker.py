from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Z_Spore_Component ≡ System_Core
# 内涵 ≝ {Bootstrap, Genesis, DNA_Management}
# 外延 ≝ {c | c ∈ Z-Spore ∧ essential(c, System)}
# 功能 ⊢ {InitializeSystem, ManageDNA, BootstrapArchitecture}
# =============================================================================

"""
---
Type: Framework
Status: ACTIVE
Version: 2.0.0
Owner: '@Kiro'
Authority: nucleus/Z-Spore/dna/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L2
Constraint: "[!!] CONFIGURATION_DRIVEN"
---
"""
# 🌐 通用 Worker 引擎 (Universal Worker Engine)
# 职责: 基于配置文件动态创建和管理 worker 实例
# 集成: worker_profile.py + agent_daemon_base.py

import logging
import os
import sys
import threading
import time
from pathlib import Path
from typing import Any

import yaml

_log = logging.getLogger(__name__)
# 自动挂载微内核路径
def _auto_ignite():
    pass


# 自动挂载微内核路径
def _auto_ignite():
    root = os.environ.get("BOS_ROOT", ".")
    # 如果当前在 Z-Microkernel 目录下，使用相对路径
    if os.path.basename(os.getcwd()) == "Z-Microkernel":
        sys.path.insert(0, os.path.join(os.getcwd(), "organs"))
    else:
        sys.path.insert(0, os.path.join(root, "Z-Microkernel/organs"))


_auto_ignite()

from agent_daemon_base import AgentDaemonBase

# 导入 Worker Profile 模型
try:
    from worker_profile import WORKER_REGISTRY, get_worker_profile

    HAS_WORKER_PROFILE = True
except ImportError:
    _log.info("⚠️ [UniversalWorker] worker_profile.py not found, using simplified mode")
    HAS_WORKER_PROFILE = False


class UniversalWorker(AgentDaemonBase):
    """配置驱动的通用 Worker 实现"""

    def __init__(self, config: dict[str, Any]):
        """
        从配置字典初始化 worker

        Args:
            config: worker 配置字典（从 workers.yaml 加载）
        """
        # 如果有 WorkerProfile，优先使用
        worker_id = config.get("id", config.get("worker_id", "unknown"))

        if HAS_WORKER_PROFILE and worker_id in WORKER_REGISTRY:
            profile = get_worker_profile(worker_id, overrides=config)
            profile_dict = profile.to_dict()
            # 合并配置
            config = {**profile_dict, **config}

        # 提取能力列表
        capabilities = self._extract_capabilities(config)

        super().__init__(
            agent_id=worker_id,
            persona=config.get("persona", config.get("archetype", "Generic Worker")),
            capabilities=capabilities,
            heartbeat_interval=config.get("heartbeat_interval", 10.0),
            poll_interval=config.get("poll_interval", 2.0),
        )

        self.config = config
        self.max_concurrency = config.get("max_concurrency", config.get("max_parallel_tasks", 1))
        self.trust_score = config.get("trust_score", 50)
        self.handler_type = config.get("handler", {}).get("type", "mcp_bridge")
        self.endpoint = config.get("handler", {}).get("endpoint", self.agent_id)

        _log.info("[*] {self.agent_id} initialized (trust_score: {self.trust_score})")
        _log.info("    Persona: {self.persona}")
        _log.info("    Capabilities: {', '.join(self.capabilities)}")
        _log.info("    Handler: {self.handler_type} -> {self.endpoint}")

    def _extract_capabilities(self, config: dict) -> list[str]:
        """从配置中提取能力列表"""
        caps = config.get("capabilities", {})
        if isinstance(caps, dict):
            # 格式: {"能力名": 等级} → 转换为通配符模式
            return [f"{name}" if "*" in name else f"{name}.*" for name in caps.keys()]
        elif isinstance(caps, list):
            # 格式: ["能力1", "能力2"]
            return caps
        return ["generic.*"]

    def process_task(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        处理任务的通用逻辑

        MCP 桥接模式：将任务转发到实际的 IDE/CLI 实例
        """
        _log.info("[>] {self.agent_id} processing task")
        _log.info("    Summary: {payload.get('summary', 'N/A')}")
        _log.info("    Phase: {payload.get('phase', 'N/A')}")

        if self.handler_type == "mcp_bridge":
            return self._handle_mcp_bridge(payload)
        else:
            raise ValueError(f"Unknown handler type: {self.handler_type}")

    def _handle_mcp_bridge(self, payload: dict[str, Any]) -> dict[str, Any]:
        """
        MCP 桥接模式：将任务转发到实际的 IDE/CLI 实例

        在这个模式下，daemon 只是一个"代理"
        实际的任务处理由 IDE/CLI 实例完成
        """
        _log.info("[→] Task forwarded to {self.endpoint}")

        # 返回成功，表示任务已接收
        return {
            "status": "FORWARDED",
            "endpoint": self.endpoint,
            "agent_id": self.agent_id,
            "timestamp": time.time(),
        }


class WorkerManager:
    """Worker 管理器：加载配置并启动所有 workers"""

    def __init__(self, config_path: str = "Z-Microkernel/config/workers.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.workers: list[UniversalWorker] = []
        self.threads: list[threading.Thread] = []

    def _load_config(self) -> dict[str, Any]:
        """加载 YAML 配置文件"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, encoding="utf-8") as f:
            return yaml.safe_load(f)

    def start_all(self):
        """启动所有配置的 workers"""
        _log.info("[*] Loading workers from {self.config_path}")
        _log.info("[*] Registry DB: {self.config.get('registry_db', 'N/A')}")
        _log.info("[*] MCP DB: {self.config.get('mcp_db', 'N/A')}")
        # (blank line removed)

        for worker_config in self.config.get("workers", []):
            worker = UniversalWorker(worker_config)
            self.workers.append(worker)

            # 在独立线程中启动每个 worker
            thread = threading.Thread(
                target=worker.run, daemon=True, name=f"Worker-{worker.agent_id}"
            )
            thread.start()
            self.threads.append(thread)
            _log.info("[+] {worker.agent_id} started in background thread")
            # (blank line removed)

        _log.info("[*] All {len(self.workers)} workers started")
        _log.info("[*] Press Ctrl+C to stop all workers")
        # (blank line removed)

        # 主线程保持运行
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            _log.info("\n[*] Shutting down all workers...")
            self.stop_all()

    def start_worker(self, worker_id: str):
        """启动单个 worker"""
        worker_config = next(
            (w for w in self.config.get("workers", []) if w.get("id") == worker_id), None
        )

        if not worker_config:
            _log.info("[!] Worker '{worker_id}' not found in config")
            return None

        worker = UniversalWorker(worker_config)
        self.workers.append(worker)

        # 在独立线程中启动
        thread = threading.Thread(target=worker.run, daemon=True, name=f"Worker-{worker.agent_id}")
        thread.start()
        self.threads.append(thread)

        _log.info("[+] {worker.agent_id} started")
        return worker

    def stop_all(self):
        """停止所有 workers"""
        for worker in self.workers:
            worker.stop()
        _log.info("[*] All workers stopped")

    def get_status(self) -> dict[str, Any]:
        """获取所有 workers 的状态"""
        status = {"total_workers": len(self.workers), "workers": []}

        for worker in self.workers:
            status["workers"].append(
                {
                    "id": worker.agent_id,
                    "persona": worker.persona,
                    "running": worker.running,
                    "current_load": worker.current_load,
                    "max_concurrency": worker.max_concurrency,
                    "instance_id": worker.instance_id,
                }
            )

        return status


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Universal Worker Manager")
    parser.add_argument(
        "--config",
        default="Z-Microkernel/config/workers.yaml",
        help="Path to workers.yaml config file",
    )
    parser.add_argument("--worker", help="Start only specific worker by ID")
    parser.add_argument("--status", action="store_true", help="Show worker status")

    args = parser.parse_args()

    manager = WorkerManager(args.config)

    if args.status:
        # 显示状态
        status = manager.get_status()
        _log.info("\n{'='*60}")
        _log.info("Worker Status")
        _log.info("{'='*60}")
        _log.info("Total Workers: {status['total_workers']}")
        # (blank line removed)
        for _w in status["workers"]:
            _log.info("  {w['id']}")
            _log.info("    Persona: {w['persona']}")
            _log.info("    Running: {w['running']}")
            _log.info("    Load: {w['current_load']}/{w['max_concurrency']}")
            # (blank line removed)
    elif args.worker:
        # 启动单个 worker
        worker = manager.start_worker(args.worker)
        if worker:
            try:
                while True:
                    time.sleep(1)
            except KeyboardInterrupt:
                _log.info("\n[*] Stopping worker...")
                worker.stop()
    else:
        # 启动所有 workers
        manager.start_all()
