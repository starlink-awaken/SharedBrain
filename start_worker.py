#!/usr/bin/env python3
"""
Worker启动脚本 - 正确初始化数据库和注册表
"""

import os
import sys

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

# 确保项目根目录在Python路径中
BOS_ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BOS_ROOT)

# 设置环境变量
os.environ["BOS_ROOT"] = BOS_ROOT
os.environ["BOS_REGISTRY_DB"] = str(ProjectPaths.get_core_db_path("registry.db"))
os.environ["BOS_ROUTER_DB"] = str(ProjectPaths.get_core_db_path("messages.db"))

from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import _ensure_db
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry
from organs.D_Execution.organs.engine.claude_worker import ClaudeWorker


def main():
    print("初始化数据库...")
    _ensure_db()

    print("初始化CapabilityRegistry...")
    registry = CapabilityRegistry()
    registry.initialize()

    print("启动ClaudeWorker...")
    worker = ClaudeWorker()
    try:
        worker.run()
    except KeyboardInterrupt:
        print("\n停止Worker...")
        sys.exit(0)


if __name__ == "__main__":
    main()
