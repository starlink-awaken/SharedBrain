from __future__ import annotations

#!/usr/bin/env python3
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
# Architecture Consolidation ≡ Module
# 内涵 ≝ {Architecture, Consolidation}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, ArchitectureConsolidation)}
# 功能 ⊢ {Architecture_Consolidation, Init_Architecture, Validate_Consolidation}
# =============================================================================
# 架构整合执行脚本
#
# 执行 SharedBrain B-OS 的全面架构整合
import shutil
from pathlib import Path

import click

# Project root for relative path resolution.  sys.path manipulation was
# removed here (PB-5) — install the project with `pip install -e .` instead.
PROJECT_ROOT = Path(__file__).parent.parent


class ArchitectureConsolidator:
    """架构整合执行器"""

    def __init__(self, dry_run: bool = True) -> None:
        self.dry_run = dry_run
        self.project_root = PROJECT_ROOT
        self.changes = []

    def log(self, message: str, level: str = "INFO") -> None:
        """记录操作"""
        prefix = "🔍 [DRY-RUN]" if self.dry_run else "✅ [EXECUTE]"
        click.echo(f"{prefix} [{level}] {message}")
        self.changes.append((level, message))

    def phase6_cleanup_old_directories(self) -> None:
        """Phase 6.1: 清理 Z-Microkernel 旧目录"""
        self.log("=== Phase 6.1: 清理 Z-Microkernel 旧目录 ===", "PHASE")

        old_dirs = [
            "nucleus/Z-Microkernel/core",
            "nucleus/Z-Microkernel/engine",
            "nucleus/Z-Microkernel/shared",
        ]

        for old_dir in old_dirs:
            dir_path = self.project_root / old_dir
            if dir_path.exists():
                # 检查是否只有 __init__.py 和 __pycache__
                files = list(dir_path.rglob("*.py"))
                py_files = [f for f in files if not f.name.startswith("__")]

                if len(py_files) <= 1:  # 只有 __init__.py 或为空
                    self.log(f"删除旧目录: {old_dir}", "DELETE")
                    if not self.dry_run:
                        shutil.rmtree(dir_path)
                else:
                    self.log(f"保留目录 {old_dir} (包含 {len(py_files)} 个文件)", "KEEP")
                    for f in py_files:
                        self.log(f"  - {f.relative_to(self.project_root)}", "INFO")

    def phase6_cleanup_empty_directories(self) -> None:
        """Phase 6.2: 清理空目录"""
        self.log("=== Phase 6.2: 清理空目录 ===", "PHASE")

        check_dirs = [
            "nucleus/Z-Microkernel/config",
            "nucleus/Z-Microkernel/logging",
            "nucleus/Z-Microkernel/metrics",
            "nucleus/Z-Microkernel/security",
            "nucleus/Z-Microkernel/interfaces",
            "nucleus/Z-Microkernel/rules",
        ]

        for check_dir in check_dirs:
            dir_path = self.project_root / check_dir
            if dir_path.exists():
                # 检查是否为空（忽略 __pycache__）
                contents = [f for f in dir_path.iterdir() if f.name != "__pycache__"]

                if not contents:
                    self.log(f"删除空目录: {check_dir}", "DELETE")
                    if not self.dry_run:
                        shutil.rmtree(dir_path)
                else:
                    self.log(f"保留目录 {check_dir} (包含 {len(contents)} 项)", "KEEP")

    def phase7_cleanup_organs_root(self) -> None:
        """Phase 7.1: 清理 organs 根目录的 .py/ 目录"""
        self.log("=== Phase 7.1: 清理 organs 根目录 .py/ 目录 ===", "PHASE")

        organs_root = self.project_root / "organs"
        if not organs_root.exists():
            self.log("organs 目录不存在", "WARN")
            return

        # 查找所有 .py/ 目录
        py_dirs = [d for d in organs_root.iterdir() if d.is_dir() and d.name.endswith(".py")]

        self.log(f"发现 {len(py_dirs)} 个 .py/ 目录", "INFO")

        for py_dir in py_dirs:
            # 检查内容
            contents = list(py_dir.iterdir())
            data_dirs = [c for c in contents if c.name == "data"]

            if len(contents) == 1 and data_dirs:
                # 只有 data/ 子目录
                data_contents = list(data_dirs[0].iterdir())
                if not data_contents:
                    self.log(f"删除空的 .py/ 目录: {py_dir.name}", "DELETE")
                    if not self.dry_run:
                        shutil.rmtree(py_dir)
                else:
                    self.log(f"保留 {py_dir.name} (data/ 包含 {len(data_contents)} 项)", "KEEP")
            else:
                self.log(f"保留 {py_dir.name} (包含 {len(contents)} 项)", "KEEP")

    def phase7_categorize_root_files(self) -> None:
        """Phase 7.2: 将根目录文件归类到 D-Domain"""
        self.log("=== Phase 7.2: 归类根目录文件到 D-Domain ===", "PHASE")

        # 文件映射关系
        file_mappings = {
            "organs/energy_ledger.py": "organs/D-Economy/organs/energy_ledger.py",
            "organs/immunity_guard.py": "organs/D-Immunity/organs/immunity_guard.py",
            "organs/holo_memory.py": "organs/D-Memory/organs/holo_memory.py",
            "organs/execution_coordinator.py": "organs/D-Execution/organs/execution_coordinator.py",
            "organs/execution_scheduler.py": "organs/D-Execution/organs/execution_scheduler.py",
            "organs/exploration_engine.py": "organs/D-Logos/organs/exploration_engine.py",
            "organs/learning_orchestrator.py": "organs/D-Logos/organs/learning_orchestrator.py",
            "organs/meta_learning_engine.py": "organs/D-Logos/organs/meta_learning_engine.py",
            "organs/reinforcement_learning_engine.py": "organs/D-Logos/organs/reinforcement_learning_engine.py",
            "organs/performance_scorer.py": "organs/D-Economy/organs/performance_scorer.py",
            "organs/metabolic_lock.py": "organs/D-Economy/organs/metabolic_lock.py",
            "organs/resource_lock.py": "organs/D-Economy/organs/resource_lock.py",
            "organs/health_check.py": "organs/D-Immunity/organs/health_check.py",
            "organs/tool_dispatcher.py": "organs/D-Execution/organs/tool_dispatcher.py",
            "organs/crystallization_gate.py": "organs/D-Memory/organs/crystallization_gate.py",
            "organs/capability_matcher.py": "organs/D-Execution/organs/capability_matcher.py",
            "organs/archetype_writer.py": "organs/D-Genesis/organs/archetype_writer.py",
            "organs/arbitrator.py": "organs/D-Execution/organs/arbitrator.py",
        }

        for src, dst in file_mappings.items():
            src_path = self.project_root / src
            dst_path = self.project_root / dst

            if src_path.exists() and src_path.is_file():
                self.log(f"移动: {src} → {dst}", "MOVE")
                if not self.dry_run:
                    dst_path.parent.mkdir(parents=True, exist_ok=True)
                    shutil.move(str(src_path), str(dst_path))
            elif src_path.exists() and src_path.is_dir():
                self.log(f"跳过目录: {src} (应该是文件)", "SKIP")
            else:
                self.log(f"文件不存在: {src}", "SKIP")

    def generate_report(self) -> None:
        """生成整合报告"""
        self.log("=== 整合报告 ===", "PHASE")

        report_path = self.project_root / "CONSOLIDATION_REPORT.md"

        report_content = f"""# 架构整合执行报告

**执行时间**: {__import__("datetime").datetime.now().isoformat()}
**模式**: {"DRY-RUN (预览)" if self.dry_run else "EXECUTE (实际执行)"}

## 执行的操作

"""

        for level, message in self.changes:
            if level == "PHASE":
                report_content += f"\n### {message}\n\n"
            else:
                icon = {
                    "DELETE": "🗑️",
                    "MOVE": "📦",
                    "KEEP": "✅",
                    "SKIP": "⏭️",
                    "INFO": "ℹ️",
                    "WARN": "⚠️",
                }.get(level, "•")
                report_content += f"{icon} {message}\n"

        report_content += f"""
## 统计

- 总操作数: {len(self.changes)}
- 删除操作: {sum(1 for op, _ in self.changes if op == "DELETE")}
- 移动操作: {sum(1 for op, _ in self.changes if op == "MOVE")}
- 保留项目: {sum(1 for op, _ in self.changes if op == "KEEP")}
- 跳过项目: {sum(1 for op, _ in self.changes if op == "SKIP")}

## 下一步

{"✅ 预览完成，使用 --execute 参数执行实际操作" if self.dry_run else "✅ 执行完成，请验证结果"}
"""

        if not self.dry_run:
            with open(report_path, "w", encoding="utf-8") as f:
                f.write(report_content)
            self.log(f"报告已保存到: {report_path}", "INFO")
        else:
            click.echo("\n" + report_content)

    def run(self) -> None:
        """执行整合"""
        self.log("开始架构整合", "INFO")

        # Phase 6: Z-Microkernel 清理
        self.phase6_cleanup_old_directories()
        self.phase6_cleanup_empty_directories()

        # Phase 7: organs 清理
        self.phase7_cleanup_organs_root()
        self.phase7_categorize_root_files()

        # 生成报告
        self.generate_report()

        self.log("架构整合完成", "INFO")


def main() -> None:
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description="SharedBrain B-OS 架构整合")
    parser.add_argument("--execute", action="store_true", help="实际执行操作（默认为预览模式）")

    args = parser.parse_args()

    consolidator = ArchitectureConsolidator(dry_run=not args.execute)
    consolidator.run()


if __name__ == "__main__":
    main()
