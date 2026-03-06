#!/usr/bin/env python3
"""
架构整合验证脚本

验证 SharedBrain B-OS 架构整合的正确性
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))


def test_core_imports():
    """测试核心模块导入"""
    print("🧪 测试核心模块导入...")
    
    tests = [
        ("nucleus.interfaces.storage", ["IBlobProvider", "IRelationalProvider"]),
        ("nucleus.Z_Microkernel.syscall", ["SecurityManager"]),
        ("nucleus.Z_Microkernel.mesh.synapse", ["SynapseRegistry", "SynapseRouter"]),
        ("nucleus.Z_Microkernel.orchestrator", ["AgentDaemonBase"]),
        ("nucleus.Z_Microkernel.infrastructure.storage", ["PersistenceProvider"]),
        ("nucleus.Z_Microkernel.gateways", ["BaseMembrane"]),
    ]
    
    passed = 0
    failed = 0
    
    for module_name, symbols in tests:
        try:
            module = __import__(module_name, fromlist=symbols)
            for symbol in symbols:
                if not hasattr(module, symbol):
                    print(f"  ❌ {module_name}.{symbol} - 不存在")
                    failed += 1
                else:
                    print(f"  ✅ {module_name}.{symbol}")
                    passed += 1
        except ImportError as e:
            print(f"  ❌ {module_name} - 导入失败: {e}")
            failed += len(symbols)
            
    print(f"\n📊 导入测试: {passed} 通过, {failed} 失败")
    return failed == 0


def test_backward_compatibility():
    """测试向后兼容性"""
    print("\n🧪 测试向后兼容性...")
    
    # 测试旧的导入路径是否仍然有效
    tests = [
        "nucleus.Z_Microkernel.organs.synapse_registry",
        "nucleus.Z_Microkernel.organs.synapse_router",
        "nucleus.Z_Microkernel.organs.agent_daemon_base",
    ]
    
    passed = 0
    failed = 0
    
    for module_name in tests:
        try:
            __import__(module_name)
            print(f"  ✅ {module_name} (向后兼容)")
            passed += 1
        except ImportError as e:
            print(f"  ❌ {module_name} - 导入失败: {e}")
            failed += 1
            
    print(f"\n📊 兼容性测试: {passed} 通过, {failed} 失败")
    return failed == 0


def test_directory_structure():
    """测试目录结构"""
    print("\n🧪 测试目录结构...")
    
    required_dirs = [
        "nucleus/interfaces",
        "nucleus/Z-Microkernel/syscall",
        "nucleus/Z-Microkernel/mesh",
        "nucleus/Z-Microkernel/orchestrator",
        "nucleus/Z-Microkernel/infrastructure",
        "nucleus/Z-Microkernel/gateways",
        "nucleus/Z-Microkernel/utilities",
        "organs/D-Economy",
        "organs/D-Excretion",
        "organs/D-Execution",
        "organs/D-Gateway",
        "organs/D-Genesis",
        "organs/D-Immunity",
        "organs/D-Logos",
        "organs/D-Memory",
    ]
    
    passed = 0
    failed = 0
    
    for dir_path in required_dirs:
        full_path = PROJECT_ROOT / dir_path
        if full_path.exists() and full_path.is_dir():
            print(f"  ✅ {dir_path}")
            passed += 1
        else:
            print(f"  ❌ {dir_path} - 不存在")
            failed += 1
            
    print(f"\n📊 目录结构测试: {passed} 通过, {failed} 失败")
    return failed == 0


def test_old_directories_removed():
    """测试旧目录是否已删除"""
    print("\n🧪 测试旧目录清理...")
    
    old_dirs = [
        "nucleus/Z-Microkernel/core",
        "nucleus/Z-Microkernel/engine",
    ]
    
    old_py_dirs = [
        "organs/cognitive_bus.py",
        "organs/synapse_hub.py",
        "organs/node_registry.py",
        "organs/capability_registry.py",
    ]
    
    passed = 0
    failed = 0
    
    for dir_path in old_dirs:
        full_path = PROJECT_ROOT / dir_path
        if not full_path.exists():
            print(f"  ✅ {dir_path} - 已删除")
            passed += 1
        else:
            print(f"  ❌ {dir_path} - 仍然存在")
            failed += 1
            
    for dir_path in old_py_dirs:
        full_path = PROJECT_ROOT / dir_path
        if not full_path.exists():
            print(f"  ✅ {dir_path} - 已删除")
            passed += 1
        else:
            print(f"  ❌ {dir_path} - 仍然存在")
            failed += 1
            
    print(f"\n📊 清理测试: {passed} 通过, {failed} 失败")
    return failed == 0


def main():
    """主函数"""
    print("=" * 60)
    print("SharedBrain B-OS 架构整合验证")
    print("=" * 60)
    
    results = []
    
    # 运行所有测试
    results.append(("核心导入", test_core_imports()))
    results.append(("向后兼容", test_backward_compatibility()))
    results.append(("目录结构", test_directory_structure()))
    results.append(("旧目录清理", test_old_directories_removed()))
    
    # 总结
    print("\n" + "=" * 60)
    print("验证总结")
    print("=" * 60)
    
    all_passed = all(passed for _, passed in results)
    
    for name, passed in results:
        status = "✅ 通过" if passed else "❌ 失败"
        print(f"{name}: {status}")
        
    print("=" * 60)
    
    if all_passed:
        print("🎉 所有验证通过！架构整合成功！")
        return 0
    else:
        print("⚠️ 部分验证失败，请检查上述错误")
        return 1


if __name__ == "__main__":
    sys.exit(main())
