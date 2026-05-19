from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Harvest Cmd ≡ Module
# 内涵 ≝ {Harvest, Cmd}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, HarvestCmd)}
# 功能 ⊢ {Harvest_Cmd, Init_Harvest, Validate_Cmd}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# -*-
"""
知识收割 CLI 命令
"""

import argparse
import time as _time
from collections.abc import Mapping
from datetime import datetime
from pathlib import Path
from typing import Protocol

import click
from rich.console import Console
from rich.table import Table

console = Console()
_HARVEST_RUNTIME_ERRORS = (
    AttributeError,
    OSError,
    RuntimeError,
    ValueError,
)


class _HarvestSourceLike(Protocol):
    type: str
    enabled: bool
    schedule: str
    source_id: str
    config: dict


class _SingleSourceRegistryLike(Protocol):
    def get_source(self, source_id: str) -> _HarvestSourceLike | None: ...


class _AllSourcesRegistryLike(Protocol):
    @property
    def sources(self) -> Mapping[str, _HarvestSourceLike]: ...
    def get_source(self, source_id: str) -> _HarvestSourceLike | None: ...


def _safe_source_label(source: _HarvestSourceLike) -> str:
    """Return a stable source label for error reporting."""
    try:
        return str(source.source_id)
    except _HARVEST_RUNTIME_ERRORS as exc:
        return str(exc) or "<unknown source>"


def handle_harvest_run(args: argparse.Namespace) -> None:
    """运行知识收割任务

    Args:
        args: 命令行参数
            - source: 指定数据源 ID
            - all: 收割所有启用的数据源
            - interval: 定时收割间隔(分钟)
    """
    source = getattr(args, "source", None)
    all_sources = getattr(args, "all", False)
    interval = getattr(args, "interval", None)

    try:
        from organs.D_Harvest.sources.registry import SourceRegistry
        from organs.D_Harvest.storage.markdown_file_adapter import (
            get_markdown_storage_adapter,
        )

        # 初始化组件
        registry = SourceRegistry()
        knowledge_root = Path("docs/docs/knowledge/")
        markdown_storage = get_markdown_storage_adapter(knowledge_root)

        if interval:
            # 定时模式
            click.echo(f"启动定时收割，间隔: {interval} 分钟 (按 Ctrl+C 停止)")
            try:
                while True:
                    click.echo(f"[收割中] {datetime.now().strftime('%H:%M:%S')}")
                    _run_harvest_all(registry, markdown_storage)
                    click.echo(f"[完成] 等待 {interval} 分钟...")
                    _time.sleep(interval * 60)
            except KeyboardInterrupt:
                click.echo("\n[停止] 定时收割已停止")
        elif all_sources:
            # 手动触发所有源
            click.echo("收割所有启用的数据源...")
            # 使用orchestrator进行收割
            _run_harvest_all(registry, markdown_storage)
        elif source:
            # 手动触发单个源
            click.echo(f"收割数据源: {source}")
            _run_harvest_single(source, registry, markdown_storage)
        else:
            click.echo("错误: 必须指定 --source 或 --all")
            return

    except ImportError as exc:
        click.echo(f"[错误] 无法导入D-Harvest模块: {exc}")
    except _HARVEST_RUNTIME_ERRORS as exc:
        click.echo(f"[错误] 收割失败: {exc}")


def _run_harvest_single(
    source_id: str,
    registry: _SingleSourceRegistryLike,
    markdown_storage: object,
) -> None:
    """运行单个数据源的收割

    Args:
        source_id: 数据源ID
        registry: SourceRegistry实例
        markdown_storage: MarkdownFileStorageAdapter实例
    """
    try:
        # 获取数据源配置
        source = registry.get_source(source_id)
        if not source:
            click.echo(f"[错误] 数据源不存在: {source_id}")
            return

        click.echo(f"收割数据源: {source_id}")
        click.echo(f"  类型: {source.type}")
        click.echo(f"  状态: {'启用' if source.enabled else '禁用'}")
        click.echo(f"  调度: {source.schedule}")

        if not source.enabled:
            click.echo(f"[!] {source_id} 已禁用，跳过")
            return

        from organs.D_Harvest.organs.extractors.code_extractor import CodeExtractor
        from organs.D_Harvest.organs.extractors.doc_extractor import DocExtractor
        from organs.D_Harvest.organs.harvest_pipeline import HarvestPipeline

        pipeline = HarvestPipeline()
        pipeline.register_extractor(DocExtractor())
        pipeline.register_extractor(CodeExtractor())

        source_path = source.config.get("path") or source.config.get("url", source_id)
        facts = pipeline.harvest_path(source_path)
        click.echo(f"[✓] {source_id}: 提取了 {len(facts)} 条知识事实")

    except _HARVEST_RUNTIME_ERRORS as exc:
        click.echo(f"[错误] 收割 {source_id} 失败: {exc}")


def _run_harvest_all(registry: _AllSourcesRegistryLike, markdown_storage: object) -> None:
    """运行所有启用数据源的收割

    Args:
        registry: SourceRegistry实例
        markdown_storage: MarkdownFileStorageAdapter实例
    """
    sources = registry.sources
    enabled_sources = [s for s in sources.values() if s.enabled]

    if not enabled_sources:
        click.echo("没有启用的数据源")
        return

    click.echo(f"找到 {len(enabled_sources)} 个启用的数据源")

    success_count = 0
    for source in enabled_sources:
        try:
            _run_harvest_single(source.source_id, registry, markdown_storage)
            success_count += 1
        except _HARVEST_RUNTIME_ERRORS as exc:
            click.echo(f"  [错误] {_safe_source_label(source)}: {exc}")

    click.echo(f"\n收割完成: {success_count}/{len(enabled_sources)} 成功")


def handle_harvest_status(args: argparse.Namespace) -> None:
    """显示收割状态

    Args:
        args: 命令行参数
    """
    try:
        from organs.D_Harvest.sources.registry import SourceRegistry

        registry = SourceRegistry()
        sources = registry.sources

        if not sources:
            click.echo("没有配置的数据源")
            return

        # 创建表格
        table = Table(title="收割任务状态")
        table.add_column("数据源", style="cyan")
        table.add_column("类型", style="magenta")
        table.add_column("调度", style="green")
        table.add_column("状态", style="yellow")

        for source_id, source in sources.items():
            status = "✓ 启用" if source.enabled else "✗ 禁用"
            table.add_row(source_id, source.type, source.schedule, status)

        console.print(table)

    except ImportError as exc:
        click.echo(f"[错误] 无法导入D-Harvest模块: {exc}")


def register_harvest_parser(
    subparsers: argparse._SubParsersAction,
) -> None:
    """Register `bos harvest` subcommand group."""
    harvest = subparsers.add_parser(
        "harvest",
        help="知识收割命令 - 运行和管理知识收割任务",
    )
    harvest_sub = harvest.add_subparsers(dest="harvest_cmd", metavar="<command>")
    harvest_sub.required = True

    # bos harvest run
    p_run = harvest_sub.add_parser("run", help="运行知识收割任务")
    p_run.add_argument("--source", "-s", help="指定数据源 ID")
    p_run.add_argument("--all", "-a", action="store_true", help="收割所有启用的数据源")
    p_run.add_argument("--interval", "-i", type=int, help="定时收割间隔(分钟)")
    p_run.set_defaults(func=handle_harvest_run)

    # bos harvest status
    p_status = harvest_sub.add_parser("status", help="显示收割任务状态")
    p_status.set_defaults(func=handle_harvest_status)
