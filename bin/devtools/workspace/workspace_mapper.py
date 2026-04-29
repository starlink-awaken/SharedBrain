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
Type: Infrastructure
Status: ACTIVE
Version: 1.0.1
Owner: '@Sage'
Summary: 全域工作空间映射器 - 扫描 ~/Workspace 下的所有项目，建立认知图谱。
Constraint: READ_ONLY_SOURCE
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""

import json
import os
import time
from pathlib import Path

import click


class WorkspaceMapper:
    def __init__(self, root_dir="~/Workspace"):
        from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver

        self.root = Path(os.path.expanduser(root_dir))
        self.map_file_md = PathResolver.get_root() / "docs" / "WORKSPACE_COGNITIVE_MAP.md"
        self.map_file_json = Path(PathResolver.resolve_core_data("workspace_graph.json"))
        self.projects = []

    def scan(self):
        click.echo(f"🔍 [Mapper] 正在扫描工作空间: {self.root}")
        if not self.root.exists():
            click.echo(f"❌ 路径不存在: {self.root}")
            return

        for item in self.root.iterdir():
            if item.is_dir() and not item.name.startswith("."):
                # 第一层检查
                if self._is_project(item):
                    self._probe_project(item)
                else:
                    # 探测第二层
                    try:
                        for sub_item in item.iterdir():
                            if sub_item.is_dir() and not sub_item.name.startswith("."):
                                if self._is_project(sub_item):
                                    self._probe_project(sub_item)
                    except OSError:
                        pass

        self._save_results()

    def _is_project(self, p: Path):
        markers = [
            "package.json",
            "Cargo.toml",
            "requirements.txt",
            "pyproject.toml",
            ".git",
            "README.md",
            "Makefile",
            "docs/archive/root_cleanup_20260428/SOUL.md",
            "INDEX.md",
        ]
        return any((p / m).exists() for m in markers)

    def _probe_project(self, p: Path):
        file_count = 0
        languages = set()
        marker = None
        markers = [
            "package.json",
            "Cargo.toml",
            "requirements.txt",
            "pyproject.toml",
            ".git",
            "README.md",
            "Makefile",
        ]
        for m in markers:
            if (p / m).exists():
                marker = m
                break

        try:
            for root, _dirs, files in os.walk(p):
                if any(
                    x in root
                    for x in [".git", "node_modules", "__pycache__", "dist", "build", ".venv"]
                ):
                    continue
                for f in files:
                    file_count += 1
                    ext = Path(f).suffix
                    if ext in [".py", ".ts", ".js", ".go", ".rs", ".md", ".json", ".yaml"]:
                        languages.add(ext)
        except OSError:
            pass

        self.projects.append(
            {
                "name": p.name,
                "path": str(p),
                "marker": marker or "dir",
                "file_count": file_count,
                "languages": list(languages),
                "last_modified": time.ctime(p.stat().st_mtime),
                "status": "QUEUED",
            }
        )
        click.echo(f"  [+] 识别项目: {p.name}")

    def _save_results(self):
        with open(self.map_file_json, "w", encoding="utf-8") as f:
            json.dump(
                {"projects": self.projects, "updated_at": time.time()},
                f,
                ensure_ascii=False,
                indent=2,
            )

        with open(self.map_file_md, "w", encoding="utf-8") as f:
            f.write("# 🗺️ 全域工作空间认知图谱 (Workspace Cognitive Map)\n\n")
            f.write(f"最后更新: {time.strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write("| 项目名称 | 核心标识 | 文件数 | 语言 | 状态 |\n")
            f.write("| :--- | :--- | :--- | :--- | :--- |\n")
            for p in self.projects:
                langs = ",".join(p["languages"][:3])
                f.write(
                    f"| {p['name']} | {p['marker']} | {p['file_count']} | {langs} | {p['status']} |\n"
                )

        click.echo(f"✅ [Mapper] 扫描完成。识别到 {len(self.projects)} 个项目。")


def main(argv=None):
    """CLI entry point for WorkspaceMapper."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Global workspace mapper — scans ~/Workspace projects and builds a cognitive graph.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python bin/devtools/workspace_mapper.py
  python bin/devtools/workspace_mapper.py --root ~/Projects
  python bin/devtools/workspace_mapper.py --root /Volumes/Model/Workspace
""",
    )
    parser.add_argument(
        "--root",
        "-r",
        default="~/Workspace",
        metavar="DIR",
        help="Root directory to scan for projects (default: ~/Workspace)",
    )
    args = parser.parse_args(argv)

    mapper = WorkspaceMapper(root_dir=args.root)
    mapper.scan()


if __name__ == "__main__":
    main()
