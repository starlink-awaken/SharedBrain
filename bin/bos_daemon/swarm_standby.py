import logging
import threading
import time

logger = logging.getLogger("bos_daemon.swarm")

def start_swarm_standby_workers():
    """
    启动并挂起默认的群体被动 Worker (Passive Workers)。
    它们将注册到 CapabilityRegistry 并在后台轮询 bos_agent_router_bridge 的信箱。
    """
    try:
        from bos_agent_router_bridge import agent_ack, agent_receive, agent_send
        from capability_registry import AgentCard, CapabilityRegistry
    except ImportError as e:
        logger.error(f"Failed to import Swarm dependencies: {e}")
        return

    registry = CapabilityRegistry()

    def _run_passive_worker(worker_id: str, persona: str, capabilities: list[str]):
        logger.info(f"[{worker_id}] (Swarm) Passive worker online as persona: {persona}")

        # 1. Register in CapabilityRegistry
        card = AgentCard(
            agent_id=worker_id,
            agent_instance_id=worker_id,
            persona=persona,
            capabilities=capabilities,
            max_concurrency=5,
            endpoint="sqlite_bus"
        )
        registry.register(card)

        while True:
            try:
                # 2. Heartbeat to CapabilityRegistry
                registry.heartbeat(worker_id, {"current_load": 0})

                # 3. Check inbox on the Message Bus
                messages = agent_receive(target=worker_id)
                for msg in messages:
                    logger.info(f"[{worker_id}] Received Task from {msg['source']}: {msg['summary']}")
                    time.sleep(1) # Simulate execution

                    # Acknowledge receipt
                    agent_ack(msg['id'])

                    # Reply
                    agent_send(
                        source=worker_id,
                        target=msg['source'],
                        phase=msg['phase'],
                        summary=f"Result: {msg['summary']}",
                        content=f"{worker_id} successfully executed the task."
                    )
                    logger.info(f"[{worker_id}] Replied to {msg['source']}.")

                time.sleep(3)
            except Exception as e:
                logger.error(f"[{worker_id}] Error in standby loop: {e}")
                time.sleep(3)

    # 默认的内置被动 Worker 矩阵
    workforce = [
        {"id": "builtin_architect", "persona": "B-OS Architect", "caps": ["infra.scan", "architecture.design"]},
        {"id": "builtin_coder", "persona": "B-OS Coder", "caps": ["code.refinement", "code.write"]}
    ]

    for w in workforce:
        t = threading.Thread(
            target=_run_passive_worker,
            args=(w["id"], w["persona"], w["caps"]),
            daemon=True,
            name=f"SwarmThread-{w['id']}"
        )
        t.start()

    logger.info("🌟 Swarm Standby Workforce successfully initialized.")

