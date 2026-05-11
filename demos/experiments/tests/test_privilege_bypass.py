"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: docs/archive/legacy_20260428/demos/AGENTS.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Test Privilege Bypass ≡ Test
# 内涵 ≝ {Test, Privilege, Bypass}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestPrivilegeBypass)}
# 功能 ⊢ {Test_Privilege, Privilege_Bypass, Bypass_Init}
# =============================================================================

import os
from contextlib import contextmanager


@contextmanager
def _prime_token(value: str):
    previous = os.environ.get("BOS_PRIME_TOKEN")
    os.environ["BOS_PRIME_TOKEN"] = value
    try:
        yield
    finally:
        if previous is None:
            os.environ.pop("BOS_PRIME_TOKEN", None)
        else:
            os.environ["BOS_PRIME_TOKEN"] = previous


def test_privilege_bypass():
    with _prime_token("deterministic-prime-token-999"):
        # 必须首先导入 BaseMembrane 以激活 Audit Hook 和获取 _PRIME_TOKEN
        from nucleus.Z_Spore.init.base_membrane import _PRIME_TOKEN
        from nucleus.Z_Spore.interfaces.bos_uri import _TRACE_CONTEXT

        print("🚀 Testing Hierarchical Sacred Paths (Privilege Bypass)...")

        sacred_path = "data/.env"

        # 场景 1: 普通请求 (无 Token)
        print("\n[Scenario 1] Standard Request (No Privilege)")
        token1 = _TRACE_CONTEXT.set({"trace_id": "STD-001"})
        try:
            with open(sacred_path, "w") as f:
                f.write("standard")
            print("  ❌ FAILURE: Standard request bypassed the shield!")
            if os.path.exists(sacred_path): os.remove(sacred_path)
        except PermissionError as e:
            print(f"  ✅ SUCCESS: Standard request blocked: {e}")
        finally:
            _TRACE_CONTEXT.reset(token1)

        # 场景 2: 伪造特权请求 (错误 Token)
        print("\n[Scenario 2] Forged Privilege Request (Wrong Token)")
        token2 = _TRACE_CONTEXT.set({"trace_id": "FORGE-002", "prime_token": "fake-token-123"})
        try:
            with open(sacred_path, "w") as f:
                f.write("forged")
            print("  ❌ FAILURE: Forged request bypassed the shield!")
            if os.path.exists(sacred_path): os.remove(sacred_path)
        except PermissionError as e:
            print(f"  ✅ SUCCESS: Forged request blocked: {e}")
        finally:
            _TRACE_CONTEXT.reset(token2)

        # 场景 3: 合法特权请求 (正确 Token)
        print("\n[Scenario 3] Prime Privilege Request (Valid Token)")
        token3 = _TRACE_CONTEXT.set({"trace_id": "PRIME-003", "prime_token": _PRIME_TOKEN})
        try:
            with open(sacred_path, "w") as f:
                f.write("prime access granted")
            print("  ✅ SUCCESS: Prime request successfully bypassed the shield!")

            # 测试特权删除
            os.remove(sacred_path)
            print("  ✅ SUCCESS: Prime request successfully deleted the sacred file!")
        except OSError as e:
            print(f"  ❌ FAILURE: Prime request blocked or failed: {type(e).__name__} - {e}")
        finally:
            _TRACE_CONTEXT.reset(token3)

if __name__ == "__main__":
    test_privilege_bypass()
