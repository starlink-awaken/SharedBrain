import os
import sys
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))

from intent_digestor import Digestor


def run_test():
    print("🧪 [Test] 启动代谢循环冒烟测试...")

    # 1. 摄入
    intent_text = "对系统进行一次全量架构重构"
    root = Digestor.ingest(intent_text)
    print(f"✅ [1/3] 意图已摄入: {root.id}")

    # 2. 消化
    sub_particles = Digestor.digest(root)
    print(f"✅ [2/3] 意图已消化，生成粒子数: {len(sub_particles)}")

    # 3. 物理校验
    import sqlite3
    conn = sqlite3.connect("organs/D-Execution/data/tasks.db")
    rows = conn.execute("SELECT id, intent, stage, dependencies FROM metabolic_particles WHERE root_id = ?", (root.id,)).fetchall()
    conn.close()

    print("✅ [3/3] 物理账本校验:")
    for row in rows:
        print(f"  - [{row[2]}] {row[0]}: {row[1]} (Deps: {row[3]})")

if __name__ == "__main__":
    run_test()
