import os
import sys
import time
from pathlib import Path

# 环境接驳
BOS_ROOT = os.environ.get("BOS_ROOT", os.getcwd())
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))

from bos_agent_router_bridge import agent_send

def start_total_phagocytosis():
    print("🔥 [Leviathan] 启动全员吞噬行动 (扩展版)...")
    
    # 扫描待消化资产
    excretion_data_dir = Path(BOS_ROOT) / "organs/D-Excretion/data"
    trash_dir = Path(BOS_ROOT) / "support/trash"
    legacy_dir = Path("/Users/xiamingxing/Workspace/Agent/MetaSharedBrain")
    
    targets = []
    
    if excretion_data_dir.exists():
        targets.extend(list(excretion_data_dir.rglob("*.py")))
        targets.extend(list(excretion_data_dir.rglob("*.md")))
        
    if trash_dir.exists():
        # 排除已处理或不相关的子目录
        for root, dirs, files in os.walk(trash_dir):
            if ".git" in root or "__pycache__" in root:
                continue
            for f in files:
                if f.endswith((".py", ".md", ".json", ".yaml")):
                    targets.append(Path(root) / f)
                    
    if legacy_dir.exists():
        for root, dirs, files in os.walk(legacy_dir):
            if ".git" in root or "__pycache__" in root:
                continue
            for f in files:
                if f.endswith((".py", ".md", ".yaml")):
                    targets.append(Path(root) / f)
    
    print(f"  找到 {len(targets)} 个逻辑碎片。")
    
    # 限制总发送量，防止瞬间过载，只发送前60个作为当前批次
    max_process = 60
    process_targets = targets[:max_process]
    
    # 并行分派
    batch_size = 5
    for i in range(0, len(process_targets), batch_size):
        batch = process_targets[i:i+batch_size]
        file_list = "\n".join([str(f) for f in batch])
        
        content = f"# 🍽️ 批量吞噬指令 (D-Excretion/Trash/MetaSharedBrain)\n目标列表:\n{file_list}\n\n请执行重构并平移至 nucleus/ 或 organs/ 的对应槽位。"
        agent_send('Prime', 'Claude-Worker', 3, f'【全域吞噬】批量处理 {i}', content)
        
    print(f"✅ 已向算力集群分发了 {len(process_targets)} 个处理目标的批次。")

if __name__ == "__main__":
    start_total_phagocytosis()
