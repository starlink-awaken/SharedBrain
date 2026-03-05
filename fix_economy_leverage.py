import os
import re

path = 'organs/D-Economy/organs/energy_ledger.py'
if not os.path.exists(path):
    print("EnergyLedger not found, checking alternative paths...")
    path = 'organs/D-Economy/energy_ledger.py'

with open(path, 'r') as f:
    content = f.read()

weight_leverage_code = """
    # --- 权重动态杠杆 (Phase 4 Task 3) ---
    
    def adjust_worker_leverage(self, worker_id: str, delta: float) -> bool:
        \"\"\"
        联动 D-Economy，基于表现自动调整角色的权重参数（Nectar 倍率）。
        delta: 权重变化量 (e.g., +0.1)
        \"\"\"
        print(f"🔋 [Economy] 正在调整 Worker {worker_id} 的经济杠杆 (Delta: {delta})...")
        try:
            with self._get_connection() as conn:
                conn.execute(\"\"\"
                    CREATE TABLE IF NOT EXISTS worker_leverage (
                        worker_id TEXT PRIMARY KEY,
                        leverage_multiplier REAL DEFAULT 1.0,
                        updated_at REAL
                    )
                \"\"\")
                
                # Use current time
                import time
                now = time.time()
                
                conn.execute(\"\"\"
                    INSERT INTO worker_leverage (worker_id, leverage_multiplier, updated_at)
                    VALUES (?, 1.0 + ?, ?)
                    ON CONFLICT(worker_id) DO UPDATE SET
                        leverage_multiplier = leverage_multiplier + ?,
                        updated_at = ?
                \"\"\", (worker_id, delta, now, delta, now))
                conn.commit()
            return True
        except Exception as e:
            print(f"⚠️ [Economy] 杠杆调整失败: {e}")
            return False
"""

if "def adjust_worker_leverage" not in content:
    insertion_point = content.rfind("def")
    content = content[:insertion_point] + weight_leverage_code + "\n    " + content[insertion_point:]
    with open(path, 'w') as f:
        f.write(content)
    print(f"Updated EnergyLedger at {path}")
