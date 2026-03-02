#!/usr/bin/env python3
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# 内涵: 数字生命体生态系统集成测试
# 外延: 经济系统、记忆系统、进化系统、综合验证
# 功能: 测试D-Economy能量管理、D-Memory持久化、D-Genesis进化机制
# =============================================================================
"""
B-OS Comprehensive Digital Lifeform Ecosystem Verification
Tests D-Economy, D-Memory, and D-Genesis simultaneously.
"""
import logging
import os
import sys

logging.basicConfig(level=logging.INFO)

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
sys.path.insert(0, project_root)
sys.path.insert(0, os.path.join(project_root, 'nucleus'))

# 1. Reset Environment
print("\n[INIT] Purging old ecosystem states...")
db_path = os.path.expanduser('~/.bos-mcp/messages.db')
if os.path.exists(db_path): os.remove(db_path)
import importlib

bridge = importlib.import_module('Z-Microkernel.organs.bos_agent_router_bridge')
bridge._ensure_db()
import sqlite3

# Ensure economy columns exist for tests
conn = sqlite3.connect(db_path)
try:
    conn.execute("ALTER TABLE nodes ADD COLUMN lifetime_energy REAL DEFAULT 0.0")
    conn.execute("ALTER TABLE nodes ADD COLUMN average_roi REAL DEFAULT 0.0")
except Exception:
    pass
conn.commit()
conn.close()

# 2. Test D-Memory (Cryptographic Isolation)
print("\n=== [TEST 1] D-Memory Cryptographic Isolation ===")
import sys

sys.path.insert(0, os.path.join(project_root, 'organs'))
from D_Memory.organs.memory_gateway import global_memory_gateway  # noqa: E402

uri, token = global_memory_gateway.issue_access_pass("worker_001", "TestRole")
print(f"🔑 Issued URI: {uri} | Token: {token[:15]}...")

# Valid Write
mem_id = global_memory_gateway.write_memory(uri, token, "I learned how to write SQL today.")
print(f"✅ Write successful. Memory ID: {mem_id}")

# Valid Read
mems = global_memory_gateway.read_memory(uri, token)
print(f"✅ Read successful. Retrieved {len(mems)} memory.")

# Invalid Token Read
try:
    global_memory_gateway.read_memory(uri, "fake_token_123")
    print("❌ FAILED: D-Memory allowed forged token!")
except PermissionError as e:
    print(f"✅ Blocked forged token: {e}")

# Scope Escape Attempt
try:
    global_memory_gateway.write_memory("bos://memory/admin", token, "Injecting malicious memory")
    print("❌ FAILED: D-Memory allowed scope escape!")
except PermissionError as e:
    print(f"✅ Blocked scope escape: {e}")

# 3. Test D-Economy & D-Genesis (Evolutionary Crucible)
print("\n=== [TEST 2] D-Economy & D-Genesis Evolution ===")
from D_Genesis.organs.evolution_forge import global_forge

role_name = "On-Demand Hyper Coder"
bridge.register_node(role_name, role_name, "passive")

# Simulate a fast, successful CLI task execution multiple times to force crystallization
iterations = 5
base_eu_per_task = 5.0 # Low EU cost + High Quality = High ROI

for i in range(1, iterations + 1):
    print(f"\n🔄 Simulating Task Iteration {i}...")

    # 1. Orchestrator sends task
    msg_id = bridge.agent_send(
        source="Orchestrator", target=role_name, phase=i,
        summary=f"Solve hard problem {i}", content="Code successfully generated and tests passed.",
        constraints="{'budget': 100}"
    )

    # 2. Worker acks it, reporting consumed EU.
    # NOTE: Our FastMCP server's agent_ack was modified to take consumed_eu and final_content.
    # We directly trigger the D-Genesis evaluator to simulate what the MCP tool would do.

    # Simulate high value return string
    return_str = f"Execution successful in iteration {i}. No Starvation."
    global_forge.evaluate_and_update_roster(msg_id, role_name, return_str, consumed_eu=base_eu_per_task)

print("\n=== [EVALUATION] Final Z-Spore Check ===")
safe_name = role_name.lower().replace(' ', '_').replace('-', '_')
roles_dir = os.path.abspath(os.path.join(project_root, 'nucleus', 'Z-Spore', 'archetypes', 'roles'))
crystallized_path = os.path.join(roles_dir, f"{safe_name}.md")

if os.path.exists(crystallized_path):
    print("✅ SUCCESS: High-ROI temporary role was successfully crystallized into Z-Spore!")
    with open(crystallized_path) as f:
        print("--- File Content ---")
        print(f.read())
else:
    print(f"❌ FAILED: Evolution did not trigger crystallization. File not found at {crystallized_path}")

print("\nVerification Complete.")
