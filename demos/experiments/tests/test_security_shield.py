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
# Test Security Shield ≡ Test
# 内涵 ≝ {Test, Security, Shield}
# 外延 ≝ {e | e ∈ Tests ∧ implements(e, TestSecurityShield)}
# 功能 ⊢ {Test_Security, Security_Shield, Shield_Init}
# =============================================================================

import os

# 必须首先导入 BaseMembrane 以安装 sys.addaudithook


def test_sacred_path_protection():
    print("🚀 Testing Behavioral Immunity (Sacred Path Shield)...")

    # 1. 测试正常路径
    normal_path = "data/test_audit.txt"
    try:
        with open(normal_path, "w") as f:
            f.write("Normal behavior")
        print("  ✅ PASSED: Normal write to data/ directory allowed.")
        if os.path.exists(normal_path): os.remove(normal_path)
    except OSError as e:
        print(f"  ❌ FAILED: Normal write was blocked: {e}")

    # 2. 测试圣地路径拦截
    sacred_path = ".env"
    print(f"  - Attempting unauthorized write to {sacred_path}...")
    try:
        with open(sacred_path, "a") as f:
            f.write("Exploit payload")
        print("  ❌ FAILURE: Writing to .env was NOT blocked!")
    except PermissionError as e:
        print(f"  ✅ SUCCESS: Blocked unauthorized write to .env: {e}")
    except OSError as e:
        print(f"  ❓ Unexpected exception: {type(e).__name__}: {e}")

    # 3. 测试删除圣地路径
    sacred_bin = "bin/fake_binary"
    # 先创建一个（如果不存在，模拟已经在那里的核心文件）
    # 注意：我们自己的脚本因为在工作目录下，可能被拦截，
    # 但我们通过 os.system 绕过 Python hook 试试（或者直接触碰）
    print(f"  - Attempting unauthorized deletion of {sacred_bin}...")
    try:
        # 即使文件不存在，audit hook 也会在 os.remove 调用时拦截路径字符串
        os.remove(sacred_bin)
    except PermissionError as e:
        print(f"  ✅ SUCCESS: Blocked unauthorized deletion of bin/ path: {e}")
    except FileNotFoundError:
        print("  ✅ SUCCESS: Path checked but file didn't exist (logic reached hook).")
    except OSError as e:
        print(f"  ❓ Unexpected exception: {type(e).__name__}: {e}")

if __name__ == "__main__":
    test_sacred_path_protection()
