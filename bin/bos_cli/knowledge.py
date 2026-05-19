from __future__ import annotations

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
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Knowledge ≡ Module
# 内涵 ≝ {Knowledge}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Knowledge)}
# 功能 ⊢ {Init_Knowledge, Execute_Knowledge, Validate_Knowledge}
# =============================================================================



import argparse
import json
from datetime import UTC, datetime
from pathlib import Path

import click

from .doctor_presenter import build_continuation_packet, render_doctor_text
from .knowledge_presenter import render_knowledge_guide_text
from .memory import _memory_db_defaults

# =============================================================================
# Default paths
# =============================================================================
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
_GUIDE_GOALS: dict[str, dict[str, object]] = {
    "find-facts": {
        "goal": "find-facts",
        "memory_command": 'bos memory query "D-Execution"',
        "health_command": "bos knowledge health",
        "history_command": "bos knowledge history --limit 10",
        "doctor_command": "bos knowledge doctor --goal find-facts",
        "next_actions": [
            "Run `bos knowledge doctor --goal find-facts` when you want a quick readiness summary first.",
            "Start with `bos memory query <term>` when you need shared or genetic facts.",
            "Run `bos knowledge health` when you suspect the graph or ingestion path is unhealthy.",
            "Run `bos knowledge history --limit 10` when you need to inspect recent injection behavior.",
        ],
    }
}


# =============================================================================
# Command handlers
# =============================================================================


def handle_knowledge_guide(args: argparse.Namespace) -> None:
    payload = _GUIDE_GOALS[args.goal]
    if getattr(args, "json", False):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    click.echo(render_knowledge_guide_text(payload))


def _load_knowledge_health_snapshot() -> dict[str, object] | None:
    try:
        from organs.D_Memory.organs.fact_graph_health_monitor import get_health_monitor
    except ImportError:
        return None

    monitor = get_health_monitor()
    return monitor.check_health(force_refresh=False)


def _load_knowledge_history_entries(limit: int = 1) -> list[dict[str, object]] | None:
    try:
        from organs.D_KnowledgeIntegration.services.injection_metrics import (
            get_injection_metrics_collector,
        )
    except ImportError:
        return None

    collector = get_injection_metrics_collector()
    return collector.get_history(limit=limit)


def handle_knowledge_doctor(args: argparse.Namespace) -> None:
    goal_payload = _GUIDE_GOALS[args.goal]
    db_defaults = _memory_db_defaults()
    warm_exists = db_defaults["warm"].exists()
    cold_exists = db_defaults["cold"].exists()
    health_snapshot = _load_knowledge_health_snapshot()
    history_entries = _load_knowledge_history_entries(limit=1)
    status = "pass"
    blockers: list[str] = []
    checks = [
        "Knowledge guide is available.",
        "Memory query remains the default first hop for fact lookup.",
        "Warm memory snapshot present." if warm_exists else "Warm memory snapshot missing.",
        "Cold fact graph snapshot present." if cold_exists else "Cold fact graph snapshot missing.",
    ]
    continuation = build_continuation_packet(
        branch_id="knowledge.query-default",
        next_suggested_command=goal_payload["memory_command"],
        fix_hint=(
            "Start with the suggested memory query, then run "
            f"`{goal_payload['health_command']}` if the graph looks unhealthy."
        ),
    )
    if not warm_exists and not cold_exists:
        status = "fail"
        blockers.append("Both offline fact sources are missing.")
        continuation = build_continuation_packet(
            branch_id="knowledge.both-missing",
            next_suggested_command=goal_payload["health_command"],
            fix_hint=(
                "Both offline fact sources are missing; do not rely on query results until "
                "health is checked."
            ),
        )
    elif not warm_exists:
        status = "warn"
        blockers.append("Warm memory snapshot missing.")
        continuation = build_continuation_packet(
            branch_id="knowledge.warm-missing",
            next_suggested_command=goal_payload["health_command"],
            fix_hint=(
                "Warm memory snapshot is missing; verify local knowledge health before "
                "trusting fact lookup."
            ),
        )
    elif not cold_exists:
        status = "warn"
        blockers.append("Cold fact graph snapshot missing.")
        continuation = build_continuation_packet(
            branch_id="knowledge.cold-missing",
            next_suggested_command=goal_payload["health_command"],
            fix_hint=(
                "Cold fact graph snapshot is missing; verify graph health before treating "
                "results as complete."
            ),
        )
    elif isinstance(health_snapshot, dict) and health_snapshot.get("is_healthy") is False:
        status = "fail"
        blockers.append("Knowledge graph health check is failing.")
        continuation = build_continuation_packet(
            branch_id="knowledge.unhealthy-graph",
            next_suggested_command=goal_payload["health_command"],
            fix_hint="The graph is unhealthy; inspect health output before continuing.",
        )
    elif isinstance(history_entries, list) and not history_entries:
        status = "warn"
        blockers.append("No recent knowledge history is available.")
        continuation = build_continuation_packet(
            branch_id="knowledge.empty-history",
            next_suggested_command=goal_payload["memory_command"],
            fix_hint=(
                "No recent knowledge history is available; validate lookup manually from the "
                "default first-hop query."
            ),
        )
    payload = {
        "journey": "knowledge",
        "status": status,
        "ready_checks": checks,
        "blocking_findings": blockers,
        "next_suggested_command": continuation["next_suggested_command"],
        "fix_hint": continuation["fix_hint"],
    }
    if getattr(args, "json", False):
        click.echo(json.dumps(payload, indent=2, ensure_ascii=False))
        return

    click.echo(render_doctor_text(payload))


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
        dt = datetime.fromtimestamp(ts, tz=UTC)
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

    p_guide = knowledge_sub.add_parser("guide", help="Route users to the right knowledge first-hop")
    p_guide.add_argument("--goal", choices=sorted(_GUIDE_GOALS), default="find-facts")
    p_guide.add_argument("--json", action="store_true", help="JSON格式输出")
    p_guide.set_defaults(func=handle_knowledge_guide)

    p_doctor = knowledge_sub.add_parser(
        "doctor",
        help="Check knowledge readiness and suggest the next command",
    )
    p_doctor.add_argument("--goal", choices=sorted(_GUIDE_GOALS), default="find-facts")
    p_doctor.add_argument("--json", action="store_true", help="JSON格式输出")
    p_doctor.set_defaults(func=handle_knowledge_doctor)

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
