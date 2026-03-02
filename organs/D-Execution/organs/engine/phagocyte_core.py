"""
---
Type: Engine
Status: ACTIVE
Version: 1.0.0
Owner: '@Gemini-CLI'
Authority: Z-Spore/dna/R0-ACT-SYS-GN01-05_phagocytosis_protocol.md
Layer: L3
Constraint: "[!!] PHAGOCYTOSIS_LOOP_ACTIVE"
---
"""
# 🦠 吞噬者核心 (The Phagocyte Core - PC-01)
# 职责: 自动化驱动 [扫描 -> 提取 -> 重构 -> 归档] 的大动脉循环。

import os
import sys

# 环境接驳
BOS_ROOT = os.environ.get("BOS_ROOT", ".")
sys.path.append(os.path.join(BOS_ROOT, "nucleus/Z-Microkernel/organs"))
sys.path.append(os.path.join(BOS_ROOT, "organs/D-Execution/organs"))
sys.path.append(os.path.join(BOS_ROOT, "organs/D-Economy/organs"))

from energy_ledger import EnergyLedger

# 注入意图代谢组件 (Surgery 4: Phagocytosis Automation)
try:
    from intent_digestor import Digestor
except ImportError:
    Digestor = None


class PhagocyteCore:
    def __init__(self):
        self.ledger = EnergyLedger()
        self.digestor = Digestor

    def scan_trash(self, trash_dir: str = "support/trash"):
        """扫描 legacy 目录并自动创建吞噬意图粒子"""
        print(f"🦠 [Phagocyte] 开始扫描待吞噬目录: {trash_dir}")
        
        if not os.path.exists(trash_dir):
            print(f"⚠️ [Phagocyte] 目录不存在: {trash_dir}")
            return

        files = [f for f in os.listdir(trash_dir) if f.endswith(".py") or f.endswith(".md")]
        
        for f in files:
            file_path = os.path.join(trash_dir, f)
            print(f"  🍴 发现待消化资产: {f}")
            
            if self.digestor:
                intent = f"吞噬并重构遗留资产: {file_path}"
                root = self.digestor.ingest(intent)
                self.digestor.digest(root)
                print(f"  ✅ [Phagocyte] 已为 {f} 创建代谢粒子 {root.id}")
            else:
                print(f"  ⚠️ [Phagocyte] Digestor 不可用，跳过 {f}")

    def digest_target(self, file_path: str):
        """执行单体逻辑吞噬循环"""
        print(f"\n🦠 [Phagocyte] 启动对 {file_path} 的吞噬循环...")

        if self.digestor:
            intent = f"吞噬并重构单一目标: {file_path}"
            root = self.digestor.ingest(intent)
            sub_particles = self.digestor.digest(root)
            
            print(f"  ✅ [Phagocyte] 已为 {file_path} 孵化 {len(sub_particles)} 个代谢粒子")
            return root.id
        else:
            print(f"  ⚠️ [Phagocyte] Digestor 不可用，无法消化 {file_path}")
            return None

if __name__ == "__main__":
    pc = PhagocyteCore()
    # 执行实战验证
    pc.digest_target("support/trash/ancient_assets/economy_simulation_rfc015.py")
