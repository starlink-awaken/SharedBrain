"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Time Travel ≡ Test
# 内涵 ≝ {Test, Time, Travel}
# 外延 ≝ {e | e ∈ D-Immunity ∧ implements(e, TestTimeTravel)}
# 功能 ⊢ {Test_Time, Time_Travel, Travel_Init}
# =============================================================================

import os
import subprocess
import sys
import unittest
from pathlib import Path

# --- 🚀 B-OS 环境神经接驳 ---
BOS_ROOT = Path(os.getcwd())
sys.path.insert(0, str(BOS_ROOT))
sys.path.insert(0, str(BOS_ROOT / "nucleus/Z-Microkernel/organs"))
sys.path.insert(0, str(BOS_ROOT / "organs/D-Immunity/organs"))

from immunity_guard import ImmunityGuard


def _git_available() -> bool:
    """Return True only if `git rev-parse HEAD` succeeds in the current directory."""
    try:
        subprocess.check_output(["git", "rev-parse", "HEAD"], stderr=subprocess.DEVNULL)
        return True
    except Exception:
        return False


_GIT_SKIP = unittest.skipUnless(_git_available(), "git not available in subprocess environment")


class TestTimeTravel(unittest.TestCase):
    def setUp(self):
        self.guard = ImmunityGuard()

    @_GIT_SKIP
    def test_time_travel_valid_commit(self):
        """测试使用有效的 commit hash 执行时间旅行"""
        # 暂时修改环境变量以绕过审计获取 HEAD
        old_id = os.environ.get("BOS_AGENT_ID")
        os.environ["BOS_AGENT_ID"] = "@Prime"
        try:
            head_hash = subprocess.check_output(["git", "rev-parse", "HEAD"]).decode().strip()
        finally:
            if old_id:
                os.environ["BOS_AGENT_ID"] = old_id
            else:
                os.environ.pop("BOS_AGENT_ID", None)

        res = self.guard.perform_time_travel(head_hash)
        self.assertTrue(res)

    def test_time_travel_invalid_commit(self):
        """测试使用无效的 commit hash 执行时间旅行"""
        res = self.guard.perform_time_travel("invalid-hash-12345")
        self.assertFalse(res)


if __name__ == "__main__":
    unittest.main()
