import os
import sys
import time
from pathlib import Path

# 环境接驳
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))

from bos_agent_router_bridge import agent_send

def start_total_phagocytosis():
    print("🔥 [Leviathan] 启动全员吞噬行动...")
    
    # 1. 扫描待消化资产
    trash_dir = Path(BOS_ROOT) / "support/trash/digested"
    legacy_dir = Path("/Users/xiamingxing/Workspace/Agent/MetaSharedBrain")
    
    targets = []
    if trash_dir.exists():
        targets.extend(list(trash_dir.rglob("*.py")))
    if legacy_dir.exists():
        # 仅取顶级目录以防止任务瞬间过载
        targets.extend(list(legacy_dir.glob("00-origin/*.md")))
        targets.extend(list(legacy_dir.glob("08-infrastructure/*.py")))
    
    print(f"  找到 {len(targets)} 个逻辑碎片。")
    
    # 2. 并行分派
    batch_size = 3
    for i in range(0, len(targets), batch_size):
        batch = targets[i:i+batch_size]
        file_list = "\n".join([str(f) for f in batch])
        
        content = f"# 🍽️ 批量吞噬指令\n目标列表:\n{file_list}\n\n请执行重构并平移至 nucleus/ 或 organs/ 的对应槽位。"
        agent_send('Prime', 'Claude-Worker-01', 3, f'【全球吞噬】批量处理 {i}', content)
        
    print(f"✅ 已向算力集群分发了处理批次。")

if __name__ == "__main__":
    start_total_phagocytosis()
