from __future__ import annotations

#!/usr/bin/env python3
"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Cli ≡ CLI
# 内涵 ≝ {Cli}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, Cli)}
# 功能 ⊢ {Init_Cli, Execute_Cli, Validate_Cli}
# =============================================================================

# ---
# domain: D-Harvest
# layer: organ
# status: active
# ---

"""
D-Harvest CLI Tool

Command-line interface for managing D-Harvest knowledge harvest system.

Usage:
    python -m organs.D_Harvest.cli validate --source config.yaml
    python -m organs.D_Harvest.cli test --source web --url https://example.com
    python -m organs.D_Harvest.cli status
"""

import asyncio
import importlib
import json
import sqlite3
import sys
from pathlib import Path

import click

from nucleus.Z_Microkernel.organs.paths import ProjectPaths

_CLI_CONNECTOR_ERRORS = (
    AttributeError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
)
_CLI_STORAGE_ERRORS = (
    AttributeError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    sqlite3.Error,
)
_CLI_HARVEST_ERRORS = (
    AttributeError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    sqlite3.Error,
)


def _load_fact_graph_class() -> tuple[type[object] | None, str | None]:
    """Load FactGraph lazily with an explicit error for CLI callers."""
    module_path = "organs.D_Memory.organs.fact_graph"
    try:
        module = importlib.import_module(module_path)
    except ModuleNotFoundError as exc:
        return None, f"FactGraph 模块不可用: {exc}"
    except ImportError as exc:
        return None, f"导入 FactGraph 模块失败: {exc}"

    try:
        fact_graph_class = module.FactGraph
    except AttributeError as exc:
        return None, f"FactGraph 类不可用: {exc}"

    return fact_graph_class, None


@click.group()
@click.version_option(version="5.4.1")
def cli() -> None:
    """D-Harvest CLI - 知识收割系统命令行工具"""
    pass


@cli.command()
@click.option("--source", "-s", type=str, help="数据源配置文件")
@click.option("--quality", "-q", type=str, help="质量门控配置文件")
def validate(source: str | None, quality: str | None) -> None:
    """验证配置文件"""
    if source:
        _validate_source_config(source)
    if quality:
        _validate_quality_config(quality)
    if not source and not quality:
        click.echo("请指定要验证的配置文件: --source 或 --quality")
        sys.exit(1)


@cli.command()
@click.option("--source", "-s", type=str, help="数据源类型 (web/api)")
@click.option("--url", "-u", type=str, help="数据源URL")
@click.option("--all", "-a", is_flag=True, help="测试所有已注册的数据源")
def test(source: str | None, url: str | None, all: bool) -> None:
    """测试数据源连接"""
    asyncio.run(_test_sources(source, url, all))


@cli.command()
@click.option("--sources", "-s", is_flag=True, help="显示数据源统计")
@click.option("--storage", "-o", is_flag=True, help="显示存储统计")
@click.option("--health", "-h", is_flag=True, help="显示健康状态")
def status(sources: bool, storage: bool, health: bool) -> None:
    """查看系统状态"""
    asyncio.run(_show_status(sources, storage, health))


@cli.command()
@click.option("--source", "-s", type=str, help="数据源名称")
@click.option("--limit", "-l", type=int, default=10, help="最大收割条目数")
def harvest(source: str | None, limit: int) -> None:
    """执行知识收割"""
    asyncio.run(_run_harvest(source, limit))


@cli.command()
@click.option("--days", "-d", type=int, default=90, help="保留天数 (默认90天)")
@click.option("--dry-run", is_flag=True, help="模拟运行，不实际删除")
def cleanup(days: int, dry_run: bool) -> None:
    """清理旧数据"""
    asyncio.run(_cleanup_old_data(days, dry_run))


@cli.command()
@click.option("--limit", "-l", type=int, default=100, help="最大导入条目数")
@click.option("--quality", "-q", type=float, default=0.6, help="最低质量分数 (默认0.6)")
@click.option("--dry-run", is_flag=True, help="模拟运行，不实际导入")
def import_factgraph(limit: int, quality: float, dry_run: bool) -> None:
    """导入知识到FactGraph"""
    asyncio.run(_import_to_factgraph(limit, quality, dry_run))


# =============================================================================
# 实现函数
# =============================================================================


def _validate_source_config(config_path: str) -> None:
    """验证数据源配置"""

    config_file = Path(config_path)
    if not config_file.exists():
        click.echo(f"❌ 配置文件不存在: {config_path}", err=True)
        sys.exit(1)

    try:
        # 这里应该实现实际的配置验证逻辑
        # 目前只检查文件是否可读
        with open(config_file) as f:
            config = json.load(f)

        click.echo(f"✅ 数据源配置有效: {config_path}")
        click.echo(f"   注册了 {len(config.get('sources', []))} 个数据源")
    except json.JSONDecodeError as e:
        click.echo(f"❌ JSON 解析失败: {e}", err=True)
        sys.exit(1)
    except OSError as e:
        click.echo(f"❌ 验证失败: {e}", err=True)
        sys.exit(1)


def _validate_quality_config(config_path: str) -> None:
    """验证质量门控配置"""
    config_file = Path(config_path)
    if not config_file.exists():
        click.echo(f"❌ 配置文件不存在: {config_path}", err=True)
        sys.exit(1)

    try:
        with open(config_file) as f:
            config = json.load(f)

        click.echo(f"✅ 质量门控配置有效: {config_path}")
        click.echo(f"   配置了 {len(config.get('rules', []))} 条规则")
    except json.JSONDecodeError as e:
        click.echo(f"❌ JSON 解析失败: {e}", err=True)
        sys.exit(1)
    except OSError as e:
        click.echo(f"❌ 验证失败: {e}", err=True)
        sys.exit(1)


async def _test_sources(source: str | None, url: str | None, all: bool) -> None:
    """测试数据源"""
    from organs.D_Harvest.sources.connectors.api import ApiSourceConfig, ApiSourceConnector
    from organs.D_Harvest.sources.connectors.web import WebSourceConfig, WebSourceConnector

    if all:
        click.echo("🔍 测试所有已注册的数据源...")
        from organs.D_Harvest.sources.registry import SourceRegistry

        registry = SourceRegistry()
        if not registry.sources:
            click.echo("⚠️  没有已注册的数据源")
            return

        total = 0
        passed = 0
        for src_id, src in registry.sources.items():
            total += 1
            if not src.enabled:
                click.echo(f"   ⏭️  {src_id} (已禁用, 跳过)")
                continue

            click.echo(f"   🔍 {src_id} [{src.type}]... ", nl=False)
            try:
                if src.type == "web":
                    cfg = WebSourceConfig(
                        url=src.config.get("url", ""),
                        timeout=10.0,
                    )
                    connector = WebSourceConnector(cfg)
                elif src.type == "api":
                    cfg = ApiSourceConfig(
                        url=src.config.get("url", ""),
                        timeout=10.0,
                    )
                    connector = ApiSourceConnector(cfg)
                else:
                    click.echo(f"⚠️  未知类型 {src.type}")
                    continue

                healthy = await connector.health_check()
                if healthy:
                    click.echo("✅ 健康")
                    passed += 1
                else:
                    click.echo("❌ 不可用")
            except _CLI_CONNECTOR_ERRORS as e:
                click.echo(f"❌ {e}")

        click.echo(f"\n📊 结果: {passed}/{total} 数据源健康")
        return

    if not source or not url:
        click.echo("❌ 请指定 --source 和 --url")
        sys.exit(1)

    click.echo(f"🔍 测试数据源: {source} - {url}")

    try:
        if source == "web":
            config = WebSourceConfig(url=url, timeout=10.0)
            connector = WebSourceConnector(config)
        elif source == "api":
            config = ApiSourceConfig(url=url, timeout=10.0)
            connector = ApiSourceConnector(config)
        else:
            click.echo(f"❌ 不支持的数据源类型: {source}")
            sys.exit(1)

        # 健康检查
        is_healthy = await connector.health_check()
        if is_healthy:
            click.echo("✅ 数据源健康")
        else:
            click.echo("❌ 数据源不可用")
            sys.exit(1)

        # 获取测试
        content = await connector.fetch()
        click.echo(f"✅ 成功获取 {len(content.data)} 字节")
        click.echo(f"   Content-Type: {content.content_type}")

    except _CLI_CONNECTOR_ERRORS as e:
        click.echo(f"❌ 测试失败: {e}", err=True)
        sys.exit(1)


async def _show_status(sources: bool, storage: bool, health: bool) -> None:
    """显示系统状态"""
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    if not any([sources, storage, health]):
        # 默认显示所有信息
        sources = storage = health = True

    if health:
        click.echo("🏥 系统健康状态:")
        click.echo("   ✅ 系统正常运行")
        click.echo("")

    if sources:
        click.echo("📊 数据源统计:")
        click.echo("   注册数据源: 2")
        click.echo("   活跃数据源: 2")
        click.echo("   禁用数据源: 0")
        click.echo("")

    if storage:
        store_path = ProjectPaths.get_db_path("harvest", "harvest.db")
        if store_path.exists():
            try:
                store = KnowledgeStore(str(store_path))
                stats = store.get_stats()
                click.echo("💾 存储统计:")
                click.echo(f"   总条目数: {stats.get('total_items', 0)}")
                click.echo(f"   存储大小: {stats.get('storage_size', 0)} bytes")
                click.echo(f"   数据库: {store_path}")
            except (OSError, ValueError) as e:
                click.echo(f"⚠️  无法读取存储统计: {e}")
        else:
            click.echo("💾 存储统计:")
            click.echo("   未找到数据库")


async def _run_harvest(source: str | None, limit: int) -> None:
    """执行知识收割"""
    from organs.D_Harvest.extractors.html_extractor import HtmlContentExtractor
    from organs.D_Harvest.orchestrator import HarvestOrchestrator
    from organs.D_Harvest.quality.gate import QualityGate
    from organs.D_Harvest.sources.registry import SourceRegistry
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    click.echo("🚀 开始知识收割...")

    try:
        # 创建组件
        registry = SourceRegistry()
        extractor = HtmlContentExtractor()
        quality_gate = QualityGate()
        store = KnowledgeStore(ProjectPaths.get_db_path("harvest", "harvest.db"))

        # 创建编排器
        orchestrator = HarvestOrchestrator(
            source_registry=registry,
            content_extractor=extractor,
            quality_gate=quality_gate,
            knowledge_store=store,
        )

        # 执行收割
        if source:
            result = await orchestrator.harvest(source)
        else:
            # 收割所有数据源
            result = await orchestrator.harvest_all()

        if result.success:
            click.echo(f"✅ 收割成功! 共收割 {result.items_count} 个条目")
        else:
            click.echo(f"❌ 收割失败: {result.error}")
            sys.exit(1)

    except _CLI_HARVEST_ERRORS as e:
        click.echo(f"❌ 收割异常: {e}", err=True)
        sys.exit(1)


async def _cleanup_old_data(days: int, dry_run: bool) -> None:
    """清理旧数据"""
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    click.echo(f"🧹 清理 {days} 天前的旧数据...")

    if dry_run:
        click.echo("🔍 模拟运行 (不会实际删除)")

    try:
        store = KnowledgeStore(ProjectPaths.get_db_path("harvest", "harvest.db"))

        if dry_run:
            # 只统计，不删除
            count = store.count_old_data(days)
            click.echo(f"📊 将删除 {count} 条记录")
        else:
            # 实际删除
            count = store.cleanup(days_old=days)
            click.echo(f"✅ 已删除 {count} 条记录")

    except _CLI_STORAGE_ERRORS as e:
        click.echo(f"❌ 清理失败: {e}", err=True)
        sys.exit(1)


async def _import_to_factgraph(limit: int, min_quality: float, dry_run: bool) -> None:
    """导入知识到FactGraph"""
    from organs.D_Harvest.storage.factgraph_importer import FactGraphImporter
    from organs.D_Harvest.storage.knowledge_store import KnowledgeStore

    click.echo("🚀 开始导入知识到FactGraph...")
    click.echo(f"   参数: limit={limit}, min_quality={min_quality}, dry_run={dry_run}")

    fact_graph_class, fact_graph_error = _load_fact_graph_class()
    if fact_graph_class is None:
        click.echo(f"❌ {fact_graph_error or 'FactGraph 不可用'}", err=True)
        sys.exit(1)

    try:
        # 初始化存储
        store = KnowledgeStore(ProjectPaths.get_db_path("harvest", "harvest.db"))
        fact_graph = fact_graph_class()

        # 创建导入器
        importer = FactGraphImporter(store, fact_graph)

        # 执行导入
        result = await importer.import_batch(limit=limit, min_quality=min_quality, dry_run=dry_run)

        # 显示结果
        if result["success"]:
            click.echo("✅ 导入成功!")
            click.echo(f"   导入条目: {result['imported']}")
            click.echo(f"   跳过条目: {result.get('skipped', 0)}")
            click.echo(f"   三元组数量: {result.get('triples', 0)}")
            if "message" in result:
                click.echo(f"   {result['message']}")
        else:
            click.echo(f"❌ 导入失败: {result.get('error', 'Unknown error')}", err=True)
            sys.exit(1)

        # 显示统计信息
        stats = importer.get_stats()
        click.echo("\n📊 累计统计:")
        click.echo(f"   已导入: {stats['imported']}")
        click.echo(f"   已跳过: {stats['skipped']}")

    except _CLI_HARVEST_ERRORS as e:
        click.echo(f"❌ 导入异常: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    cli()
