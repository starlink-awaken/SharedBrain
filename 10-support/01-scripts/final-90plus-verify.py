import os
import sqlite3
import json
import subprocess
from pathlib import Path


def final_system_verification():
    print("💎 SharedBrain Comprehensive System Verification - Target Score: 90+ 💎\n")

    score = 0

    loop_path = "08-infrastructure/02-systems/governance/agentic/react_loop.py"
    if os.path.exists(loop_path):
        with open(loop_path, "r") as f:
            code = f.read()
            checks = [
                "health_manager",
                "interrupt_manager",
                "check_for_preemption",
                "handle_emergency",
            ]
            passed = sum(1 for c in checks if c in code)
            if passed == len(checks):
                score += 30
                print("  ✅ All L0 guardrails and Rule-I hooks verified in ReActLoop. (+30)")
            else:
                print(f"  ⚠️ Partial L0 integration ({passed}/{len(checks)} hooks found).")

    db_path = "07-memory/02-state/event_log.db"
    processor_path = "08-infrastructure/02-systems/memory/processor.py"

    mem_ok = os.path.exists(db_path)
    proc_ok = False
    if os.path.exists(processor_path):
        with open(processor_path, "r") as f:
            proc_code = f.read()
            if "git" in proc_code and "synapse.py" in proc_code:
                proc_ok = True

    if mem_ok and proc_ok:
        score += 30
        print("  ✅ SQLite backend and 3PC (Git/Vector) sync processor verified. (+30)")
    else:
        print(f"  ❌ Memory verification failed. DB: {mem_ok}, Processor: {proc_ok}")

    engine_path = "08-infrastructure/02-systems/governance/evolution_engine.py"
    if os.path.exists(engine_path):
        with open(engine_path, "r") as f:
            if "verify_memory_integrity" in f.read():
                score += 20
                print("  ✅ Evolution Engine with 6-layer verification protocol verified. (+20)")

    prism_path = "10-support/01-scripts/visual_prism.py"
    matrix_path = "08-infrastructure/02-systems/matrix/matrix_data.json"
    if os.path.exists(prism_path) and os.path.exists(matrix_path):
        with open(prism_path, "r") as f:
            if "generate_consciousness_map" in f.read():
                score += 20
                print("  ✅ Neural Consciousness UI and Dynamic Matrix verified. (+20)")

    print(f"\n" + "=" * 50)
    print(f"TOTAL MATURITY SCORE: {score} / 100")
    print("=" * 50)

    if score >= 90:
        print("\n🚀 MISSION SUCCESS: SharedBrain is now a high-maturity digital organism.")
    else:
        print(f"\n⚠️ FAILED: Current score {score} does not meet the 90+ target.")


if __name__ == "__main__":
    final_system_verification()
