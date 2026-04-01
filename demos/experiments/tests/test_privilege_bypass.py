import os
import sys

# 必须在导入任何内核模块之前设置环境变量
os.environ["BOS_PRIME_TOKEN"] = "deterministic-prime-token-999"

# 必须首先导入 BaseMembrane 以激活 Audit Hook 和获取 _PRIME_TOKEN
from nucleus.Z_Spore.init.base_membrane import BaseMembrane, _PRIME_TOKEN
from nucleus.Z_Spore.interfaces.bos_uri import _TRACE_CONTEXT

def test_privilege_bypass():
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
    except Exception as e:
        print(f"  ❌ FAILURE: Prime request blocked or failed: {type(e).__name__} - {e}")
    finally:
        _TRACE_CONTEXT.reset(token3)

if __name__ == "__main__":
    test_privilege_bypass()
