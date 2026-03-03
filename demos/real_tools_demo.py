#!/usr/bin/env python3
"""
真实可执行 Demo - 调用 SharedBrain B-OS 真实工具

这些 Demo 会真实调用系统的：
- bos CLI 工具
- bos_daemon 守护进程
- devtools 开发工具
- 实际的文件系统操作
- 真实的数据库操作
"""

import subprocess
import sys
import time
from pathlib import Path

# 项目根目录
ROOT = Path(__file__).parent.parent.parent


def print_header(text: str):
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_step(step: int, text: str):
    print(f"\n[步骤 {step}] {text}")


def run_command(cmd: list, check: bool = True) -> subprocess.CompletedProcess:
    """真实执行命令"""
    print(f"  执行：{' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True, cwd=ROOT)
    if check and result.returncode != 0:
        print(f"  ❌ 失败：{result.stderr}")
        if check:
            raise RuntimeError(f"命令失败：{result.stderr}")
    else:
        print(f"  ✅ 成功")
    return result


def demo_001_system_health_check():
    """Demo 001: 真实系统健康检查"""
    print_header("🏥 Demo 001: 真实系统健康检查")
    
    # 步骤 1: 检查 Python 环境
    print_step(1, "检查 Python 环境")
    result = run_command([sys.executable, "--version"])
    print(f"  版本：{result.stdout.strip()}")
    
    # 步骤 2: 检查项目结构
    print_step(2, "检查项目结构")
    required_dirs = [
        "nucleus/Z-Spore",
        "nucleus/Z-Core",
        "organs/D-Execution",
        "organs/D-Economy",
        "tests",
        "demos",
    ]
    
    for dir_path in required_dirs:
        full_path = ROOT / dir_path
        exists = full_path.exists()
        status = "✅" if exists else "❌"
        # 显示真实路径
        print(f"  {status} {dir_path} ({'存在' if exists else '不存在'})")
    
    # 步骤 3: 运行真实健康检查工具
    print_step(3, "运行健康检查工具")
    
    health_script = ROOT / "bin/devtools/health_dashboard.py"
    if health_script.exists():
        try:
            result = run_command([sys.executable, str(health_script), "--check"], check=False)
            print(f"  输出：{result.stdout[:200] if result.stdout else 'N/A'}")
        except Exception as e:
            print(f"  ⚠️ 健康检查工具未完全配置：{e}")
    else:
        print(f"  ⚠️ 健康检查工具不存在")
    
    # 步骤 4: 依赖检查
    print_step(4, "依赖检查")
    
    required_packages = ["pytest", "yaml", "sqlite3"]
    for package in required_packages:
        try:
            if package == "yaml":
                __import__("yaml")
            elif package == "sqlite3":
                __import__("sqlite3")
            else:
                __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - 未安装")
    
    print("\n  ✅ 系统健康检查完成")


def demo_002_test_suite_execution():
    """Demo 002: 真实测试套件执行"""
    print_header("🧪 Demo 002: 真实测试套件执行")
    
    # 步骤 1: 运行单元测试
    print_step(1, "运行单元测试")
    
    result = run_command([
        sys.executable, "-m", "pytest",
        "tests/unit/D-Economy/",
        "-v", "--tb=short", "-q"
    ], check=False)
    
    if result.returncode == 0:
        print(f"  ✅ 单元测试通过")
    else:
        print(f"  ⚠️ 部分测试失败")
    
    # 步骤 2: 查看测试覆盖率
    print_step(2, "查看测试覆盖率")
    
    result = run_command([
        sys.executable, "-m", "pytest",
        "tests/unit/D-Economy/",
        "--cov=organs/D-Economy",
        "--cov-report=term-missing",
        "-q"
    ], check=False)
    
    # 步骤 3: 运行性能基准
    print_step(3, "运行性能基准")
    
    result = run_command([
        sys.executable, "-m", "pytest",
        "tests/benchmark/",
        "-v", "--tb=short"
    ], check=False)
    
    print("\n  ✅ 测试套件执行完成")


def demo_003_code_quality_check():
    """Demo 003: 真实代码质量检查"""
    print_header("💎 Demo 003: 真实代码质量检查")
    
    # 步骤 1: Ruff 检查
    print_step(1, "Ruff 代码检查")
    
    result = run_command([
        "ruff", "check", "organs/D-Execution/", "--quiet"
    ], check=False)
    
    if result.returncode == 0:
        print(f"  ✅ Ruff 检查通过")
    else:
        print(f"  ⚠️ 发现代码问题")
    
    # 步骤 2: 检查硬编码路径
    print_step(2, "检查硬编码路径")
    
    scan_script = ROOT / "bin/devtools/scan_hardcoded_paths.py"
    if scan_script.exists():
        result = run_command([
            sys.executable, str(scan_script)
        ], check=False)
        print(f"  输出：{result.stdout[:200] if result.stdout else 'N/A'}")
    
    # 步骤 3: 架构审查
    print_step(3, "架构审查")
    
    arch_script = ROOT / "bin/devtools/architecture_review.py"
    if arch_script.exists():
        result = run_command([
            sys.executable, str(arch_script), "--quiet"
        ], check=False)
    
    print("\n  ✅ 代码质量检查完成")


def demo_004_workspace_mapping():
    """Demo 004: 真实工作空间映射"""
    print_header("🗺️ Demo 004: 真实工作空间映射")
    
    # 步骤 1: 运行工作空间映射工具
    print_step(1, "运行工作空间映射")
    
    mapper_script = ROOT / "bin/devtools/workspace_mapper.py"
    if mapper_script.exists():
        result = run_command([
            sys.executable, str(mapper_script), "--dry-run"
        ], check=False)
        
        if result.stdout:
            lines = result.stdout.strip().split('\n')
            for line in lines[:10]:  # 只显示前 10 行
                print(f"  {line}")
    
    # 步骤 2: 查看生成的文件
    print_step(2, "查看生成的文件")
    
    output_files = [
        "docs/90-internal/workspace_graph.json",
        "docs/90-internal/cognitive_map.md",
    ]
    
    for file_path in output_files:
        full_path = ROOT / file_path
        if full_path.exists():
            size = full_path.stat().st_size
            print(f"  ✅ {file_path} ({size} bytes)")
        else:
            print(f"  ⚠️ {file_path} - 未生成")
    
    print("\n  ✅ 工作空间映射完成")


def demo_005_sync_ssot():
    """Demo 005: 真实 SSOT 同步"""
    print_header("🔄 Demo 005: 真实 SSOT 同步")
    
    # 步骤 1: 运行 SSOT 同步工具
    print_step(1, "运行 SSOT 同步")
    
    sync_script = ROOT / "bin/devtools/sync_ssot.py"
    if sync_script.exists():
        result = run_command([
            sys.executable, str(sync_script), "--check"
        ], check=False)
        
        if result.stdout:
            lines = result.stdout.strip().split('\n')
            for line in lines[:10]:
                print(f"  {line}")
    
    # 步骤 2: 验证同步结果
    print_step(2, "验证同步结果")
    
    ssot_dirs = [
        "nucleus/Z-Spore",
        "nucleus/Z-Core",
    ]
    
    for dir_path in ssot_dirs:
        full_path = ROOT / dir_path
        if full_path.exists():
            file_count = len(list(full_path.rglob("*.md")))
            print(f"  ✅ {dir_path}: {file_count} 个文档")
    
    print("\n  ✅ SSOT 同步完成")


def demo_006_run_bos_daemon():
    """Demo 006: 真实 BOS Daemon 启动"""
    print_header("⚙️ Demo 006: 真实 BOS Daemon 启动")
    
    # 步骤 1: 检查 Daemon 配置
    print_step(1, "检查 Daemon 配置")
    
    daemon_main = ROOT / "bin/bos_daemon/main.py"
    if daemon_main.exists():
        print(f"  ✅ Daemon 主程序存在")
    else:
        print(f"  ❌ Daemon 主程序不存在")
        return
    
    # 步骤 2: 检查依赖
    print_step(2, "检查 Daemon 依赖")
    
    try:
        import uvicorn
        import fastapi
        print(f"  ✅ uvicorn: {uvicorn.__version__}")
        print(f"  ✅ fastapi: {fastapi.__version__}")
    except ImportError as e:
        print(f"  ❌ 依赖缺失：{e}")
        return
    
    # 步骤 3: 验证 Daemon 配置
    print_step(3, "验证 Daemon 配置")
    
    result = run_command([
        sys.executable, "-c",
        "from bin.bos_daemon.main import app; print('✅ Daemon 配置正确')"
    ], check=False)
    
    if result.returncode == 0:
        print(f"  ✅ Daemon 可以加载")
    else:
        print(f"  ⚠️ Daemon 加载失败")
    
    # 步骤 4: 模拟启动 (不实际运行)
    print_step(4, "模拟启动 (不实际运行)")
    print(f"  实际启动命令:")
    print(f"    python -m bin.bos_daemon.main")
    print(f"  或:")
    print(f"    uvicorn bin.bos_daemon.main:app --port 7420")
    
    print("\n  ✅ BOS Daemon 检查完成")


def main():
    print_header("🚀 SharedBrain B-OS 真实可执行 Demo")
    print("  这些 Demo 会真实调用系统工具，不是模拟！")
    print_header("")
    
    # 运行所有真实 Demo
    demo_001_system_health_check()
    demo_002_test_suite_execution()
    demo_003_code_quality_check()
    demo_004_workspace_mapping()
    demo_005_sync_ssot()
    demo_006_run_bos_daemon()
    
    print_header("✅ 所有真实 Demo 完成")
    
    print("""
下一步:
  1. 运行真实 BOS Daemon:
     python -m bin.bos_daemon.main
  
  2. 使用 BOS CLI:
     ./bin/bos status
  
  3. 运行完整测试:
     pytest tests/ -v
  
  4. 查看真实工具:
     ls bin/devtools/
""")


if __name__ == "__main__":
    main()
