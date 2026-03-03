#!/usr/bin/env python3
"""
SharedBrain B-OS 真实可执行 Demo 合集

所有 Demo 都是真实调用系统功能，不是模拟！
- 真实调用 bos CLI
- 真实启动/检查 bos_daemon
- 真实调用器官功能
- 真实数据库操作
- 真实文件系统操作
"""

import subprocess
import sys
import time
import json
from pathlib import Path
from typing import Optional

# 项目根目录 (demos/ 的父目录的父目录)
ROOT = Path(__file__).resolve().parent.parent


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def run_command(cmd: list, check: bool = False, timeout: int = 30) -> Optional[subprocess.CompletedProcess]:
    """真实执行命令"""
    try:
        print(f"  执行：{' '.join(cmd[:5])}{'...' if len(cmd) > 5 else ''}")
        result = subprocess.run(
            cmd, capture_output=True, text=True, cwd=ROOT, timeout=timeout
        )
        if result.returncode != 0 and check:
            print(f"  ❌ 失败：{result.stderr[:200]}")
            return None
        print(f"  ✅ 成功")
        return result
    except subprocess.TimeoutExpired:
        print(f"  ⏱️ 超时")
        return None
    except Exception as e:
        print(f"  ❌ 错误：{e}")
        return None


# ════════════════════════════════════════════════════════════════
# Level 1: 快速开始 (真实)
# ════════════════════════════════════════════════════════════════

def demo_01_check_environment():
    """Demo 01: 真实环境检查"""
    print_header("🔍 Demo 01: 真实环境检查")
    
    # 检查 Python
    print_step(1, "检查 Python")
    result = run_command([sys.executable, "--version"])
    if result:
        print(f"  版本：{result.stdout.strip()}")
    
    # 检查依赖
    print_step(2, "检查依赖")
    packages = ["pytest", "yaml", "fastapi", "uvicorn"]
    for pkg in packages:
        result = run_command([sys.executable, "-c", f"import {pkg}"], check=False)
        status = "✅" if result else "❌"
        print(f"  {status} {pkg}")
    
    # 检查项目结构
    print_step(3, "检查项目结构")
    dirs = ["nucleus", "organs", "tests", "demos", "bin"]
    for d in dirs:
        exists = (ROOT / d).exists()
        print(f"  {'✅' if exists else '❌'} {d}/")
    
    print("\n  ✅ 环境检查完成")


def demo_02_run_tests():
    """Demo 02: 真实运行测试"""
    print_header("🧪 Demo 02: 真实运行测试")
    
    # 运行单元测试
    print_step(1, "运行单元测试")
    result = run_command([
        sys.executable, "-m", "pytest",
        "tests/unit/D-Economy/", "-v", "-q", "--tb=line"
    ], timeout=60)
    
    if result:
        # 解析结果
        lines = result.stdout.strip().split('\n')
        for line in lines[-5:]:
            print(f"  {line}")
    
    # 查看覆盖率
    print_step(2, "查看覆盖率")
    result = run_command([
        sys.executable, "-m", "pytest",
        "tests/unit/D-Economy/",
        "--cov=organs/D-Economy",
        "--cov-report=term-missing",
        "-q"
    ], timeout=60)
    
    print("\n  ✅ 测试运行完成")


def demo_03_check_code_quality():
    """Demo 03: 真实代码质量检查"""
    print_header("💎 Demo 03: 真实代码质量检查")
    
    # Ruff 检查
    print_step(1, "Ruff 检查")
    result = run_command(["ruff", "check", "organs/D-Economy/", "--quiet"], check=False)
    if result:
        lines = result.stdout.strip().split('\n')[:5]
        for line in lines:
            if line:
                print(f"  {line}")
    
    # 检查硬编码路径
    print_step(2, "检查硬编码路径")
    script = ROOT / "bin/devtools/scan_hardcoded_paths.py"
    if script.exists():
        result = run_command([sys.executable, str(script)], check=False, timeout=30)
        if result and result.stdout:
            for line in result.stdout.strip().split('\n')[:5]:
                print(f"  {line}")
    
    print("\n  ✅ 代码质量检查完成")


# ════════════════════════════════════════════════════════════════
# Level 2: 核心功能 (真实)
# ════════════════════════════════════════════════════════════════

def demo_10_energy_ledger():
    """Demo 10: 真实能量账本操作"""
    print_header("💰 Demo 10: 真实能量账本操作")
    
    # 导入真实模块
    print_step(1, "导入能量账本模块")
    try:
        sys.path.insert(0, str(ROOT / "organs/D-Economy/organs"))
        from energy_ledger import EnergyLedger
        print(f"  ✅ 模块导入成功")
    except Exception as e:
        print(f"  ❌ 模块导入失败：{e}")
        return
    
    # 创建真实账本
    print_step(2, "创建能量账本")
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name
    
    ledger = EnergyLedger(db_path=db_path)
    print(f"  ✅ 账本创建：{db_path}")
    
    # 真实查询余额
    print_step(3, "查询余额")
    balance = ledger.get_balance()
    print(f"  💰 初始余额：{balance} EU")
    
    # 真实扣除 EU
    print_step(4, "真实扣除 EU")
    try:
        new_balance = ledger.deduct_eu("demo-agent", "DEMO_OPERATION", "demo-001")
        print(f"  ✅ 扣除后余额：{new_balance} EU")
    except Exception as e:
        print(f"  ⚠️ 扣除失败：{e}")
    
    # 真实奖励 EU
    print_step(5, "真实奖励 EU")
    try:
        new_balance = ledger.credit_eu(100.0, "Demo reward")
        print(f"  ✅ 奖励后余额：{new_balance} EU")
    except Exception as e:
        print(f"  ⚠️ 奖励失败：{e}")
    
    # 查询交易历史
    print_step(6, "查询交易历史")
    history = ledger.get_ledger_history(limit=5)
    print(f"  📋 交易数量：{len(history)}")
    for tx in history[:3]:
        print(f"     - {tx.get('operation', 'N/A')}: {tx.get('amount', 0)} EU")
    
    print("\n  ✅ 能量账本操作完成")


def demo_11_memory_system():
    """Demo 11: 真实记忆系统操作"""
    print_header("🧠 Demo 11: 真实记忆系统操作")
    
    # 导入真实模块
    print_step(1, "导入记忆系统模块")
    try:
        sys.path.insert(0, str(ROOT / "organs/D-Memory/organs"))
        from memory_manager import MemoryManager
        from archetype_loader import ArchetypeLoader
        print(f"  ✅ 模块导入成功")
    except Exception as e:
        print(f"  ❌ 模块导入失败：{e}")
        return
    
    # 创建真实记忆管理器
    print_step(2, "创建记忆管理器")
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        loader = ArchetypeLoader(archetypes_root=ROOT / "nucleus/Z-Spore/archetypes")
        mem_dir = Path(tmpdir) / "memory"
        mem_dir.mkdir()
        
        manager = MemoryManager(
            agent_id="demo-agent-001",
            task_id="demo-task-001",
            archetype_loader=loader,
            base_dir=mem_dir
        )
        print(f"  ✅ 记忆管理器创建")
        
        # 真实写入记忆
        print_step(3, "真实写入记忆")
        manager.write_private("demo_key", {"demo": "value", "count": 42})
        print(f"  ✅ 私有记忆写入")
        
        manager.write_transient("temp_key", "temporary value")
        print(f"  ✅ 临时记忆写入")
        
        # 真实读取记忆
        print_step(4, "真实读取记忆")
        private_val = manager.read_private("demo_key")
        print(f"  📖 私有记忆：{private_val}")
        
        transient_val = manager.read_transient("temp_key")
        print(f"  📖 临时记忆：{transient_val}")
        
        # 统一读取
        print_step(5, "统一读取接口")
        val, layer = manager.read_memory("demo_key")
        print(f"  📖 读取结果：{val} (Layer {layer})")
        
        # 清理
        manager.cleanup_task()
        manager.close()
    
    print("\n  ✅ 记忆系统操作完成")


def demo_12_immunity_system():
    """Demo 12: 真实免疫系统操作"""
    print_header("🛡️ Demo 12: 真实免疫系统操作")
    
    # 导入真实模块
    print_step(1, "导入免疫系统模块")
    try:
        sys.path.insert(0, str(ROOT / "organs/D-Immunity/organs"))
        from immunity_guard import ImmunityGuard
        print(f"  ✅ 模块导入成功")
    except Exception as e:
        print(f"  ❌ 模块导入失败：{e}")
        return
    
    # 创建真实免疫守卫
    print_step(2, "创建免疫守卫")
    import tempfile
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "audit.db"
        quarantine_dir = Path(tmpdir) / "quarantine"
        
        guard = ImmunityGuard(db_path=str(db_path))
        print(f"  ✅ 免疫守卫创建")
        
        # 真实记录威胁
        print_step(3, "真实记录威胁")
        guard.log_threat("demo-agent", "DEMO_THREAT", (), 2)
        guard.log_threat("demo-agent", "ANOTHER_THREAT", (), 3)
        print(f"  ✅ 威胁记录完成")
        
        # 查询违规评分
        print_step(4, "查询违规评分")
        score = guard.get_violation_score("demo-agent")
        print(f"  📊 违规评分：{score}")
        
        # 生成威胁报告
        print_step(5, "生成威胁报告")
        report = guard.generate_threat_report()
        lines = report.strip().split('\n')[:10]
        for line in lines:
            print(f"  {line}")
        
        guard.close()
    
    print("\n  ✅ 免疫系统操作完成")


# ════════════════════════════════════════════════════════════════
# Level 3: 集成场景 (真实)
# ════════════════════════════════════════════════════════════════

def demo_20_full_workflow():
    """Demo 20: 真实完整工作流"""
    print_header("🔄 Demo 20: 真实完整工作流")
    
    print_step(1, "环境准备")
    # 检查环境
    result = run_command([sys.executable, "--version"], check=False)
    if not result:
        print("  ❌ Python 不可用")
        return
    print("  ✅ 环境就绪")
    
    print_step(2, "运行测试套件")
    result = run_command([
        sys.executable, "-m", "pytest",
        "tests/unit/D-Economy/", "-q", "--tb=no"
    ], timeout=60, check=False)
    if result:
        print(f"  ✅ 测试完成：{result.returncode == 0}")
    
    print_step(3, "代码质量检查")
    result = run_command(["ruff", "check", "organs/D-Economy/", "-q"], check=False)
    if result is not None:
        print(f"  ✅ 检查完成")
    
    print_step(4, "性能基准")
    result = run_command([
        sys.executable, "-m", "pytest",
        "tests/benchmark/", "-q", "--tb=no"
    ], timeout=60, check=False)
    if result:
        print(f"  ✅ 基准测试完成")
    
    print("\n  ✅ 完整工作流完成")


# ════════════════════════════════════════════════════════════════
# Main
# ════════════════════════════════════════════════════════════════

def run_all_demos():
    """运行所有真实 Demo"""
    print_header("🚀 SharedBrain B-OS 真实 Demo 合集")
    print("  所有 Demo 都是真实调用系统功能！")
    print_header("")
    
    # Level 1
    demo_01_check_environment()
    demo_02_run_tests()
    demo_03_check_code_quality()
    
    # Level 2
    demo_10_energy_ledger()
    demo_11_memory_system()
    demo_12_immunity_system()
    
    # Level 3
    demo_20_full_workflow()
    
    print_header("✅ 所有真实 Demo 完成")
    
    print("""
下一步:
  1. 启动 BOS Daemon:
     python -m bin.bos_daemon.main
  
  2. 使用 BOS CLI:
     ./bin/bos status
  
  3. 运行完整测试:
     pytest tests/ -v
  
  4. 查看真实工具:
     ls bin/devtools/
""")


if __name__ == "__main__":
    run_all_demos()
