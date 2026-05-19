from __future__ import annotations

"""
---
Type: Script
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: L3
Summary: "End-to-End Swarm Demo: Scraper -> LLM -> HITL -> Notifier"
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""


if __name__ == "__main__" and __package__ is None:
    import runpy as _runpy

    from bootstrap import ensure_project_root_on_sys_path as _ensure_project_root_on_sys_path

    _ensure_project_root_on_sys_path()
    _runpy.run_module("bin.examples.run_e2e_synapse_swarm", run_name="__main__", alter_sys=True)
    raise SystemExit(0)

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Run E2e Synapse Swarm ≡ Module
# 内涵 ≝ {Run, E2e, Synapse, Swarm}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, RunE2eSynapseSwarm)}
# 功能 ⊢ {Run_E2e, E2e_Synapse, Synapse_Init}
# =============================================================================
import builtins
import os
import threading
import time

from bin.examples.bootstrap import ensure_project_root_on_sys_path
from nucleus.Z_Microkernel.mesh.protocols.bos_agent_router_bridge import (
    _ensure_db,
    agent_receive_envelopes,
    agent_send_envelope,
)
from nucleus.Z_Microkernel.organs.capability_registry import CapabilityRegistry
from nucleus.Z_Microkernel.organs.paths import ProjectPaths
from nucleus.Z_Spore.interfaces.synapse import MessageEnvelope
from organs.D_Execution.organs.engine.hitl_worker import HitlWorker
from organs.D_Execution.organs.engine.internal_llm_worker import InternalLlmWorker
from organs.D_Execution.organs.engine.notifier_worker import NotifierWorker
from organs.D_Execution.organs.engine.web_scraper_worker import WebScraperWorker


def _configure_runtime_env() -> None:
    bos_root = str(ensure_project_root_on_sys_path())
    os.environ["BOS_ROOT"] = bos_root
    os.environ["BOS_REGISTRY_DB"] = str(ProjectPaths.get_core_db_path("registry.db"))
    os.environ["BOS_ROUTER_DB"] = str(ProjectPaths.get_core_db_path("messages.db"))
    os.environ["BOS_AGENT_QUOTA_BYTES"] = str(100 * 1024 * 1024 * 1024)


def start_workers():
    # 1. Scraper Worker
    scraper = WebScraperWorker(
        agent_id="scraper_01", persona="You extract data from URLs.", capabilities=["web.scrape"]
    )
    threading.Thread(target=scraper.run, daemon=True).start()

    # 2. LLM Worker
    llm = InternalLlmWorker(
        agent_id="llm_reviewer_01",
        persona="You are a senior code reviewer.",
        capabilities=["code.review"],
    )
    threading.Thread(target=llm.run, daemon=True).start()

    # 3. HITL Worker
    hitl = HitlWorker(
        agent_id="hitl_gate_01", persona="You get human approval.", capabilities=["human.approval"]
    )
    # Mock input for automated testing
    builtins.input = lambda prompt="": "approve"
    threading.Thread(target=hitl.run, daemon=True).start()

    # 4. Notifier Worker
    notifier = NotifierWorker(
        agent_id="notifier_01",
        persona="You send notifications.",
        capabilities=["notify.slack"],
        webhook_url=None,  # Mock mode
    )
    threading.Thread(target=notifier.run, daemon=True).start()


def run_orchestrator():
    print("\n[Orchestrator] 🚀 Starting E2E Swarm Flow...")

    # STEP 1: Send URL to Scraper
    print("\n[Orchestrator] ➡️ Step 1: Sending URL to Scraper...")
    env1 = MessageEnvelope(
        source="orchestrator",
        target="scraper_01",
        type="COMMAND",
        payload={
            "summary": "Fetch PR Diff",
            "url": "https://example.com",  # Mock PR diff URL
        },
        eu_budget=10.0,
    )
    agent_send_envelope(env1)

    scraped_content = wait_for_reply("scraper_01")
    if not scraped_content:
        return

    # STEP 2: Send Scraped Content to LLM
    print("\n[Orchestrator] ➡️ Step 2: Sending Content to LLM for Review...")
    env2 = MessageEnvelope(
        source="orchestrator",
        target="llm_reviewer_01",
        type="COMMAND",
        payload={
            "summary": "Review this code",
            "content": f"Please review this PR content:\n\n{scraped_content}",
        },
        eu_budget=20.0,
    )
    agent_send_envelope(env2)

    llm_review = wait_for_reply("llm_reviewer_01")
    if not llm_review:
        return

    # STEP 3: Send LLM Review to HITL for Approval
    print("\n[Orchestrator] ➡️ Step 3: Requesting Human Approval...")
    env3 = MessageEnvelope(
        source="orchestrator",
        target="hitl_gate_01",
        type="COMMAND",
        payload={
            "summary": "Approve PR Merge",
            "content": f"LLM Review Result:\n{llm_review}\n\nDo you approve merging this PR?",
        },
        eu_budget=10.0,
    )
    agent_send_envelope(env3)

    approval_status = wait_for_reply("hitl_gate_01")
    if not approval_status:
        return

    # STEP 4: Send Final Status to Notifier
    print("\n[Orchestrator] ➡️ Step 4: Sending Notification...")
    final_msg = f"PR Merge Status: {approval_status}. Flow completed successfully!"
    env4 = MessageEnvelope(
        source="orchestrator",
        target="notifier_01",
        type="COMMAND",
        payload={"summary": "Send Final Notification", "message": final_msg},
        eu_budget=5.0,
    )
    agent_send_envelope(env4)

    wait_for_reply("notifier_01")

    print("\n[Orchestrator] 🎉 E2E Swarm Flow Completed Successfully!")


def wait_for_reply(expected_source, timeout=60):
    start_time = time.time()
    while time.time() - start_time < timeout:
        messages = agent_receive_envelopes(target="orchestrator")
        for msg in messages:
            if msg.source == expected_source:
                print(f"[Orchestrator] ⬅️ Received reply from {msg.source}")
                return msg.payload.get("content", str(msg.payload))
        time.sleep(1)
    print(f"[Orchestrator] ❌ Timeout waiting for {expected_source}")
    return None


if __name__ == "__main__":
    _configure_runtime_env()
    print("Initializing DBs...")
    _ensure_db()

    registry = CapabilityRegistry()
    registry.initialize()

    start_workers()

    # Wait for workers to register
    time.sleep(3)

    run_orchestrator()
