#!/usr/bin/env python3

from __future__ import annotations

# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Executable ≡ CLI_Command
# 内涵 ≝ {Command, Arguments, Actions}
# 外延 ≝ {e | e ∈ bin ∧ executes(e, CLI_Task)}
# 功能 ⊢ {ExecuteCommand, ParseArgs, SystemOperation}
# =============================================================================

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L4
---
"""
# 🖥️ B-OS 监控和诊断 CLI 工具 (B-OS Monitor CLI)
# 目的: 提供命令行界面来查看指标、运行健康检查和性能基准测试

import argparse
import sys
import time
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

import click

from nucleus.Z_Spore.engine.health_check import (
    get_health_checker,
    print_health_report,
    register_default_checks,
)
from nucleus.Z_Spore.engine.metrics import get_registry, print_metrics
from nucleus.Z_Spore.engine.performance_benchmark import PerformanceBenchmark, benchmark


def cmd_metrics(args):
    """显示当前指标"""
    print_metrics()


def cmd_health(args):
    """运行健康检查"""
    register_default_checks()
    checker = get_health_checker()

    if args.watch:
        # 持续监控模式
        try:
            while True:
                report = checker.run_all_checks()
                print_health_report(report)
                time.sleep(args.interval)
        except KeyboardInterrupt:
            click.echo("\n\n监控已停止")
    else:
        # 单次检查
        report = checker.run_all_checks()
        print_health_report(report)


def cmd_benchmark(args):
    """运行性能基准测试"""
    suite = PerformanceBenchmark()

    import tempfile

    from nucleus.Z_Spore.bootstrap import LinkManager
    from nucleus.Z_Spore.engine.env_resolver import EnvResolver
    from nucleus.Z_Spore.init.base_membrane import _SandboxManager

    # 创建临时工作区
    with tempfile.TemporaryDirectory() as tmpdir:
        tmpdir_path = Path(tmpdir)
        workspace = tmpdir_path / "workspace"
        spore_root = tmpdir_path / "spore"
        workspace.mkdir()
        spore_root.mkdir()

        # 创建测试文件
        test_file = spore_root / "test.py"
        test_file.write_text("# test file")

        # 1. 测试 EnvResolver 路径解析
        @benchmark("env_resolve_cached", iterations=10000)
        def bench_env_resolve_cached():
            resolver = EnvResolver()
            return resolver.resolve("BOS_ROOT")

        @benchmark("env_resolve_uncached", iterations=10000)
        def bench_env_resolve_uncached():
            resolver = EnvResolver()
            resolver.clear_cache()
            return resolver.resolve("BOS_ROOT")

        # 2. 测试 LinkManager 链接操作
        manager = LinkManager(workspace, spore_root)

        @benchmark("link_create", iterations=1000)
        def bench_link_create():
            return manager.create_or_update_link("test.py", "target/test.py")

        @benchmark("link_verify", iterations=10000)
        def bench_link_verify():
            dst = workspace / "target/test.py"
            src = spore_root / "test.py"
            return manager.verify_symlink(dst, src)

        # 3. 测试 _SandboxManager 操作
        @benchmark("sandbox_activate", iterations=10000)
        def bench_sandbox_activate():
            _SandboxManager.activate()
            return True

        @benchmark("sandbox_is_active", iterations=100000)
        def bench_sandbox_is_active():
            return _SandboxManager.is_active()

        @benchmark("sandbox_deactivate", iterations=10000)
        def bench_sandbox_deactivate():
            _SandboxManager.deactivate()
            return True

        # 运行所有基准测试
        suite.add_result(bench_env_resolve_cached())
        suite.add_result(bench_env_resolve_uncached())
        suite.add_result(bench_link_create())
        suite.add_result(bench_link_verify())
        suite.add_result(bench_sandbox_activate())
        suite.add_result(bench_sandbox_is_active())
        suite.add_result(bench_sandbox_deactivate())

        # 打印结果
        suite.print_summary()


def cmd_clear(args):
    """清除指标和缓存"""
    registry = get_registry()
    registry.clear()

    try:
        from nucleus.Z_Spore.engine.env_resolver import EnvResolver

        resolver = EnvResolver()
        resolver.clear_cache()
        click.echo("✅ EnvResolver 缓存已清除")
    except Exception as e:  # noqa: BLE001
        click.echo(f"⚠️  清除 EnvResolver 缓存失败: {e}")

    try:
        import tempfile
        from pathlib import Path

        from nucleus.Z_Spore.bootstrap import LinkManager

        with tempfile.TemporaryDirectory() as tmpdir:
            manager = LinkManager(Path(tmpdir), Path(tmpdir))
            manager.clear_cache()
            click.echo("✅ LinkManager 缓存已清除")
    except Exception as e:  # noqa: BLE001
        click.echo(f"⚠️  清除 LinkManager 缓存失败: {e}")


def cmd_stats(args):
    """显示统计信息"""
    click.echo("\n" + "=" * 80)
    click.echo("📊 B-OS 统计信息")
    click.echo("=" * 80)

    # EnvResolver 统计
    try:
        from nucleus.Z_Spore.engine.env_resolver import EnvResolver

        resolver = EnvResolver()

        click.echo("\n📁 EnvResolver 统计:")
        click.echo("-" * 80)
        click.echo(f"  根目录: {resolver.get_root()}")

        if hasattr(resolver, "get_cache_stats"):
            cache_stats = resolver.get_cache_stats()
            click.echo(f"  缓存大小: {cache_stats['size']} 项")
            click.echo(f"  缓存键: {', '.join(cache_stats.get('keys', []))}")

    except Exception as e:  # noqa: BLE001
        click.echo(f"\n⚠️  EnvResolver 统计获取失败: {e}")

    # _SandboxManager 统计
    try:
        from nucleus.Z_Spore.init.base_membrane import _SandboxManager

        sandbox_stats = _SandboxManager.get_stats()

        click.echo("\n🧱 SandboxManager 统计:")
        click.echo("-" * 80)
        click.echo(f"  激活状态: {sandbox_stats['active']}")
        click.echo(f"  引用计数: {sandbox_stats['ref_count']}")
        click.echo(f"  总激活次数: {sandbox_stats['activate_count']}")
        click.echo(f"  总停用次数: {sandbox_stats['deactivate_count']}")

        idle_time = sandbox_stats.get("idle_time", 0)
        if idle_time > 0:
            click.echo(f"  空闲时间: {idle_time:.1f} 秒")

    except Exception as e:  # noqa: BLE001
        click.echo(f"\n⚠️  SandboxManager 统计获取失败: {e}")

    click.echo("\n" + "=" * 80 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="B-OS 监控和诊断工具",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s metrics              # 显示当前指标
  %(prog)s health               # 运行健康检查
  %(prog)s health --watch       # 持续监控健康状态
  %(prog)s benchmark            # 运行性能基准测试
  %(prog)s clear                # 清除指标和缓存
  %(prog)s stats                # 显示统计信息
        """,
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # metrics 命令
    subparsers.add_parser("metrics", help="显示当前指标")

    # health 命令
    health_parser = subparsers.add_parser("health", help="运行健康检查")
    health_parser.add_argument("--watch", "-w", action="store_true", help="持续监控模式")
    health_parser.add_argument(
        "--interval", "-i", type=int, default=60, help="检查间隔（秒，默认60）"
    )

    # benchmark 命令
    subparsers.add_parser("benchmark", help="运行性能基准测试")

    # clear 命令
    subparsers.add_parser("clear", help="清除指标和缓存")

    # stats 命令
    subparsers.add_parser("stats", help="显示统计信息")

    # 解析参数
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # 执行对应命令
    command_map = {
        "metrics": cmd_metrics,
        "health": cmd_health,
        "benchmark": cmd_benchmark,
        "clear": cmd_clear,
        "stats": cmd_stats,
    }

    command_func = command_map.get(args.command)
    if command_func:
        command_func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
