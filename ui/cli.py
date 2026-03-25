#!/usr/bin/env python3
"""
SharedBrain 命令行工具

提供知识库管理的命令行接口。
"""

import argparse
import sys
from pathlib import Path

# 添加项目路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.search_service import SearchService
from services.storage_service import StorageService


def cmd_add(args):
    """添加文章到知识库"""
    storage = StorageService(args.knowledge_dir)

    # 从文件或标准输入读取
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            content = f.read()
    else:
        content = sys.stdin.read()

    # 保存文章
    filepath = storage.save_article(
        content=content,
        title=args.title,
        source=args.source,
        source_type=args.source_type,
        category=args.category,
        tags=args.tags.split(",") if args.tags else [],
        author=args.author or ""
    )

    print(f"✅ 文章已保存: {filepath}")


def cmd_search(args):
    """搜索知识库"""
    search = SearchService(args.knowledge_dir)

    results = search.search(
        query=args.query,
        top_k=args.top_k,
        search_type=args.method
    )

    print(f"\n🔍 找到 {len(results)} 个结果:\n")

    for i, result in enumerate(results, 1):
        print(f"{i}. {result.get('path', 'N/A')}")
        print(f"   相关度: {result.get('score', 0):.2f}")
        if 'metadata' in result:
            meta = result['metadata']
            if 'title' in meta:
                print(f"   标题: {meta['title']}")
            if 'tags' in meta:
                print(f"   标签: {', '.join(meta['tags'])}")
        print()


def cmd_stats(args):
    """显示知识库统计"""
    storage = StorageService(args.knowledge_dir)
    stats = storage.get_stats()

    print("\n📊 SharedBrain 知识库统计\n")
    print(f"总文章数: {stats['total_articles']}")
    print("\n按来源:")
    for source, count in stats['by_source'].items():
        print(f"  {source}: {count}")

    print("\n按标签:")
    tag_items = sorted(stats['by_tag'].items(), key=lambda x: x[1], reverse=True)
    for tag, count in tag_items[:10]:
        print(f"  #{tag}: {count}")

    print(f"\n最后更新: {stats['last_updated']}")


def cmd_init(args):
    """初始化知识库"""
    knowledge_dir = Path(args.knowledge_dir)

    # 创建目录结构
    dirs = [
        knowledge_dir / "zhihu",
        knowledge_dir / "wechat",
        knowledge_dir / "github",
        knowledge_dir / "_meta",
        knowledge_dir / "_raw"
    ]

    for d in dirs:
        d.mkdir(parents=True, exist_ok=True)
        print(f"✅ 创建目录: {d}")

    # 创建初始索引
    (knowledge_dir / "_meta" / "index.json").write_text("{}")
    (knowledge_dir / "_meta" / "stats.json").write_text("{}")

    print(f"\n🎉 知识库初始化完成: {knowledge_dir}")


def main():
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
        """
    )

    parser.add_argument(
        "--knowledge-dir",
        default="knowledge",
        help="知识库目录路径"
    )

    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    # init 命令
    subparsers.add_parser("init", help="初始化知识库").set_defaults(func=cmd_init)

    # add 命令
    add_parser = subparsers.add_parser("add", help="添加文章")
    add_parser.add_argument("--title", required=True, help="文章标题")
    add_parser.add_argument("--source", required=True, help="来源URL")
    add_parser.add_argument("--source-type", required=True, choices=["zhihu", "wechat", "github"])
    add_parser.add_argument("--category", required=True, help="分类")
    add_parser.add_argument("--tags", help="标签（逗号分隔）")
    add_parser.add_argument("--author", help="作者")
    add_parser.add_argument("--file", help="从文件读取内容")
    add_parser.set_defaults(func=cmd_add)

    # search 命令
    search_parser = subparsers.add_parser("search", help="搜索知识库")
    search_parser.add_argument("query", help="搜索查询")
    search_parser.add_argument("--top-k", type=int, default=5, help="返回结果数量")
    search_parser.add_argument("--method", choices=["vector", "bm25", "hybrid"], default="hybrid")
    search_parser.set_defaults(func=cmd_search)

    # stats 命令
    subparsers.add_parser("stats", help="显示统计信息").set_defaults(func=cmd_stats)

    args = parser.parse_args()

    if args.command:
        args.func(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
