from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: L3
Summary: Knowledge Integration command-line interface.
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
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



import argparse
import importlib
import sys
from pathlib import Path


def _get_memory_service_class(service_name: str) -> type[object]:
    try:
        memory_services = importlib.import_module("organs.D_Memory.organs")
    except (ImportError, ModuleNotFoundError, AttributeError) as exc:
        raise RuntimeError("D-Memory services are unavailable") from exc
    return getattr(memory_services, service_name)


def _get_search_service_class() -> type[object]:
    return _get_memory_service_class("SearchService")


def _get_storage_service_class() -> type[object]:
    return _get_memory_service_class("StorageService")


def cmd_add(args: argparse.Namespace) -> None:
    """Add an article to the knowledge base."""
    storage = _get_storage_service_class()(args.knowledge_dir)

    if args.file:
        content = Path(args.file).read_text(encoding="utf-8")
    else:
        content = sys.stdin.read()

    filepath = storage.save_article(
        content=content,
        title=args.title,
        source=args.source,
        source_type=args.source_type,
        category=args.category,
        tags=args.tags.split(",") if args.tags else [],
        author=args.author or "",
    )

    print(f"✅ 文章已保存: {filepath}")


def cmd_search(args: argparse.Namespace) -> None:
    """Search the knowledge base."""
    search = _get_search_service_class()(args.knowledge_dir)
    results = search.search(
        query=args.query,
        top_k=args.top_k,
        search_type=args.method,
    )

    print(f"\n🔍 找到 {len(results)} 个结果:\n")
    for i, result in enumerate(results, 1):
        print(f"{i}. {result.get('path', 'N/A')}")
        print(f"   相关度: {result.get('score', 0):.2f}")
        metadata = result.get("metadata")
        if isinstance(metadata, dict):
            if "title" in metadata:
                print(f"   标题: {metadata['title']}")
            if "tags" in metadata:
                print(f"   标签: {', '.join(metadata['tags'])}")
        print()


def cmd_stats(args: argparse.Namespace) -> None:
    """Show knowledge base statistics."""
    storage = _get_storage_service_class()(args.knowledge_dir)
    stats = storage.get_stats()

    print("\n📊 SharedBrain 知识库统计\n")
    print(f"总文章数: {stats['total_articles']}")
    print("\n按来源:")
    for source, count in stats["by_source"].items():
        print(f"  {source}: {count}")

    print("\n按标签:")
    tag_items = sorted(stats["by_tag"].items(), key=lambda x: x[1], reverse=True)
    for tag, count in tag_items[:10]:
        print(f"  #{tag}: {count}")

    print(f"\n最后更新: {stats['last_updated']}")


def cmd_init(args: argparse.Namespace) -> None:
    """Initialize the knowledge base directory structure."""
    knowledge_dir = Path(args.knowledge_dir)

    dirs = [
        knowledge_dir / "zhihu",
        knowledge_dir / "wechat",
        knowledge_dir / "github",
        knowledge_dir / "_meta",
        knowledge_dir / "_raw",
    ]

    for directory in dirs:
        directory.mkdir(parents=True, exist_ok=True)
        print(f"✅ 创建目录: {directory}")

    (knowledge_dir / "_meta" / "index.json").write_text("{}", encoding="utf-8")
    (knowledge_dir / "_meta" / "stats.json").write_text("{}", encoding="utf-8")

    print(f"\n🎉 知识库初始化完成: {knowledge_dir}")


def build_parser() -> argparse.ArgumentParser:
    """Build the CLI parser."""
    parser = argparse.ArgumentParser(
        description="SharedBrain - AI知识管理系统",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  # 初始化知识库
  sb init

  # 添加文章
  sb add --title "文章标题" --source "https://..." --source-type zhihu --category agent

  # 搜索
  sb search "多智能体协调"

  # 查看统计
  sb stats
        """,
    )

    parser.add_argument(
        "--knowledge-dir",
        default="knowledge",
        help="知识库目录路径",
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    subparsers.add_parser("init", help="初始化知识库").set_defaults(func=cmd_init)

    add_parser = subparsers.add_parser("add", help="添加文章")
    add_parser.add_argument("--title", required=True, help="文章标题")
    add_parser.add_argument("--source", required=True, help="来源URL")
    add_parser.add_argument("--source-type", required=True, choices=["zhihu", "wechat", "github"])
    add_parser.add_argument("--category", required=True, help="分类")
    add_parser.add_argument("--tags", help="标签（逗号分隔）")
    add_parser.add_argument("--author", help="作者")
    add_parser.add_argument("--file", help="从文件读取内容")
    add_parser.set_defaults(func=cmd_add)

    search_parser = subparsers.add_parser("search", help="搜索知识库")
    search_parser.add_argument("query", help="搜索查询")
    search_parser.add_argument("--top-k", type=int, default=5, help="返回结果数量")
    search_parser.add_argument("--method", choices=["vector", "bm25", "hybrid"], default="hybrid")
    search_parser.set_defaults(func=cmd_search)

    subparsers.add_parser("stats", help="显示统计信息").set_defaults(func=cmd_stats)
    return parser


def main(argv: list[str] | None = None) -> None:
    """CLI entry point."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if getattr(args, "command", None):
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
