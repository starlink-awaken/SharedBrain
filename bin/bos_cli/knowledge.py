"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: "bos knowledge — CLI for knowledge flow monitoring and health checks."
Tags:
  - cli
  - knowledge
  - monitoring
  - health
Authority: bin/bos_cli/knowledge.py
---
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import click

# =============================================================================
# Default paths
# =============================================================================
_PROJECT_ROOT = Path(__file__).resolve().parents[2]


# =============================================================================
# Command handlers
# =============================================================================


def handle_knowledge_stats(args: argparse.Namespace) -> None:
    """显示知识注入统计

    展示：
    - 总注入次数
    - 成功/失败计数
    - 平均注入耗时
    - 缓存命中率
    """
    as_json = getattr(args, "json", False)

    try:
        # 导入指标收集器
        from organs.D_KnowledgeIntegration.services.injection_metrics import (
            get_injection_metrics_collector,
        )

        collector = get_injection_metrics_collector()
        metrics = collector.get_metrics()

    except ImportError as exc:
        click.echo(f"[错误] 无法导入指标收集器: {exc}")
        click.echo("  提示: 确保 D_KnowledgeIntegration 模块可用")
        return

    if as_json:
        click.echo(json.dumps(metrics, indent=2, ensure_ascii=False))
        return

    # 表格输出
    click.echo("知识注入统计")
    click.echo("=" * 40)
    click.echo(f"  总注入次数   : {metrics['total_injections']}")
    click.echo(f"  成功次数     : {metrics['successful_injections']}")
    click.echo(f"  失败次数     : {metrics['failed_injections']}")
    click.echo(f"  成功率       : {metrics['success_rate']:.1%}")
    click.echo(f"  平均耗时     : {metrics['avg_injection_time_ms']:.1f} ms")
    click.echo(f"  缓存命中率   : {metrics['cache_hit_rate']:.1%}")

    # 显示FactGraph缓存统计
    fg_cache = metrics.get("factgraph_cache_stats", {})
    if fg_cache:
        click.echo()
        click.echo("FactGraph 缓存统计:")
        for k, v in fg_cache.items():
            if isinstance(v, float):
                click.echo(f"  {k}: {v:.2f}")
            else:
                click.echo(f"  {k}: {v}")


def handle_knowledge_health(args: argparse.Namespace) -> None:
    """显示FactGraph健康状态

    展示：
    - 健康状态
    - 三元组总数
    - 查询延迟
    - 写入延迟
    """
    as_json = getattr(args, "json", False)
    force = getattr(args, "force", False)

    try:
        # 导入健康监控器
        from organs.D_Memory.organs.fact_graph_health_monitor import get_health_monitor

        monitor = get_health_monitor()
        health = monitor.check_health(force_refresh=force)

    except ImportError as exc:
        click.echo(f"[错误] 无法导入健康监控器: {exc}")
        click.echo("  提示: 确保 D_Memory 模块可用")
        return

    if as_json:
        click.echo(json.dumps(health, indent=2, ensure_ascii=False))
        return

    # 表格输出
    status_color = "green" if health["is_healthy"] else "red"
    status_text = "健康" if health["is_healthy"] else "异常"

    click.echo("FactGraph 健康状态")
    click.echo("=" * 40)

    # 使用rich输出彩色状态
    try:
        from rich.console import Console

        console = Console()
        console.print(
            f"  状态       : [{status_color}]{status_text}[/{status_color}]"
        )
    except ImportError:
        click.echo(f"  状态       : {status_text}")

    click.echo(f"  三元组总数   : {health['total_triples']}")
    click.echo(f"  查询延迟    : {health['query_latency_ms']:.1f} ms")
    click.echo(f"  写入延迟    : {health['write_latency_ms']:.1f} ms")
    click.echo(f"  数据库路径   : {health['db_path']}")
    click.echo(f"  数据库大小   : {health['db_size_bytes']:,} bytes")

    if health.get("error"):
        click.echo()
        click.echo(f"[错误] {health['error']}")

    # 显示缓存统计
    cache_stats = health.get("cache_stats", {})
    if cache_stats:
        click.echo()
        click.echo("缓存统计:")
        for k, v in cache_stats.items():
            if isinstance(v, float):
                click.echo(f"  {k}: {v:.2f}")
            elif isinstance(v, dict):
                click.echo(f"  {k}:")
                for sk, sv in v.items():
                    click.echo(f"    {sk}: {sv}")
            else:
                click.echo(f"  {k}: {v}")


def handle_knowledge_history(args: argparse.Namespace) -> None:
    """显示注入历史记录"""
    as_json = getattr(args, "json", False)
    limit = getattr(args, "limit", 20)

    try:
        from organs.D_KnowledgeIntegration.services.injection_metrics import (
            get_injection_metrics_collector,
        )

        collector = get_injection_metrics_collector()
        history = collector.get_history(limit=limit)

    except ImportError as exc:
        click.echo(f"[错误] 无法导入指标收集器: {exc}")
        return

    if as_json:
        click.echo(json.dumps(history, indent=2, ensure_ascii=False))
        return

    if not history:
        click.echo("暂无注入历史记录")
        return

    click.echo(f"注入历史 (最近 {len(history)} 条)")
    click.echo("=" * 60)
    for i, record in enumerate(reversed(history[-limit:]), 1):
        ts = record.get("timestamp", 0)
        dt = datetime.fromtimestamp(ts, tz=timezone.utc)
        success = "✓" if record.get("success") else "✗"
        cache = "C" if record.get("cache_hit") else "M"
        duration = record.get("duration_ms", 0)
        error = record.get("error", "") or ""

        click.echo(
            f"  [{i:2d}] {dt.strftime('%Y-%m-%d %H:%M:%S')} | {success} | "
            f"{cache} | {duration:6.1f}ms {error}"
        )


def handle_knowledge_reset(args: argparse.Namespace) -> None:
    """重置知识注入指标"""
    try:
        from organs.D_KnowledgeIntegration.services.injection_metrics import (
            get_injection_metrics_collector,
        )

        collector = get_injection_metrics_collector()
        collector.reset_metrics()
        click.echo("✓ 知识注入指标已重置")

    except ImportError as exc:
        click.echo(f"[错误] 无法导入指标收集器: {exc}")
        return


# =============================================================================
# Parser registration
# =============================================================================


def register_knowledge_parser(
    subparsers: argparse._SubParsersAction,
) -> None:
    """Register `bos knowledge` subcommand group."""
    knowledge = subparsers.add_parser(
        "knowledge",
        help="Monitor knowledge flow and check FactGraph health (offline)",
    )
    knowledge_sub = knowledge.add_subparsers(dest="knowledge_cmd", metavar="<command>")
    knowledge_sub.required = True

    # bos knowledge stats
    p_stats = knowledge_sub.add_parser("stats", help="显示知识注入统计")
    p_stats.add_argument("--json", action="store_true", help="JSON格式输出")
    p_stats.set_defaults(func=handle_knowledge_stats)

    # bos knowledge health
    p_health = knowledge_sub.add_parser("health", help="显示FactGraph健康状态")
    p_health.add_argument("--json", action="store_true", help="JSON格式输出")
    p_health.add_argument("--force", action="store_true", help="强制重新检查")
    p_health.set_defaults(func=handle_knowledge_health)

    # bos knowledge history
    p_history = knowledge_sub.add_parser("history", help="显示注入历史记录")
    p_history.add_argument("--json", action="store_true", help="JSON格式输出")
    p_history.add_argument("--limit", type=int, default=20, help="显示记录数量")
    p_history.set_defaults(func=handle_knowledge_history)

    # bos knowledge reset
    p_reset = knowledge_sub.add_parser("reset", help="重置知识注入指标")
    p_reset.set_defaults(func=handle_knowledge_reset)
