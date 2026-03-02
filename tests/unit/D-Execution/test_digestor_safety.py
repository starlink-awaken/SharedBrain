import unittest
from unittest.mock import MagicMock, patch
import sys
import os
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Execution/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Economy/organs"))

from intent_digestor import IntentDigestor
from intent_particle import IntentParticle, MetabolicStage

class TestDigestorSafety(unittest.TestCase):
    def setUp(self):
        self.test_db = "tests/unit/D-Execution/test_safety_tasks.db"
        if os.path.exists(self.test_db):
            os.remove(self.test_db)
        self.digestor = IntentDigestor(db_path=self.test_db)

    @patch("energy_ledger.EnergyLedger.get_balance")
    def test_digest_fatal_bankruptcy(self, mock_get_balance):
        """测试能量破产导致消化失败 (FATAL)"""
        mock_get_balance.return_value = 10.0 # 只有 10 EU
        
        # 建立一个高能耗意图
        root = self.digestor.ingest("一个昂贵的任务")
        
        # 强制静态拆解为高能耗粒子
        with patch.object(self.digestor, '_static_decomposition') as mock_static:
            mock_static.return_value = [
                IntentParticle(id="P1", estimated_eu=50.0) # 需要 50 EU
            ]
            
            sub_particles = self.digestor.digest(root)
            
            # 应该返回空列表，且根粒子状态为 EXCRETED
            self.assertEqual(len(sub_particles), 0)
            
            import sqlite3
            conn = sqlite3.connect(self.test_db)
            row = conn.execute("SELECT stage FROM metabolic_particles WHERE id = ?", (root.id,)).fetchone()
            conn.close()
            self.assertEqual(row[0], "excreted")

    @patch("energy_ledger.EnergyLedger.get_balance")
    def test_digest_warning_high_cost(self, mock_get_balance):
        """测试高能耗预警但允许执行 (WARNING)"""
        mock_get_balance.return_value = 100.0
        
        root = self.digestor.ingest("高能耗任务")
        
        with patch.object(self.digestor, '_static_decomposition') as mock_static:
            mock_static.return_value = [
                IntentParticle(id="P1", estimated_eu=60.0) # 消耗 > 50%
            ]
            
            # 这里我们通过捕获 print 来验证警告
            with patch('builtins.print') as mock_print:
                sub_particles = self.digestor.digest(root)
                
                # 应该允许执行
                self.assertEqual(len(sub_particles), 1)
                # 应该打印了 WARNING
                any_warning = any("WARNING" in str(args[0]) for args, _ in mock_print.call_args_list)
                self.assertTrue(any_warning)

if __name__ == "__main__":
    unittest.main()
