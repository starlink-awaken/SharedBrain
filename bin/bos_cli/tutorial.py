from __future__ import annotations

"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L0
Summary: bos learn — 交互式教程系统，帮助新用户快速上手B-OS
Tags:
  - cli
  - tutorial
  - onboarding
  - learning
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-ST01-01_architecture_standard.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Tutorial ≡ Module
# 内涵 ≝ {Tutorial}
# 外延 ≝ {e | e ∈ Bin ∧ implements(e, Tutorial)}
# 功能 ⊢ {Init_Tutorial, Execute_Tutorial, Validate_Tutorial}
# =============================================================================



import argparse
import json
import subprocess
from typing import Any

from . import ui
from .bootstrap import PROJECT_ROOT
from .questions import (
    TutorialStep,
    get_tutorial,
    list_tutorials,
)

# ============================================================================
# Progress Tracker - 简单的JSON持久化
# ============================================================================

_TUTORIAL_STEP_OPERATIONAL_ERRORS = (
    AttributeError,
    ImportError,
    LookupError,
    OSError,
    RuntimeError,
    TypeError,
    ValueError,
    subprocess.SubprocessError,
)
_TUTORIAL_STEP_SUPPORTED_ERROR_MODULE_PREFIXES = (
    "bin.bos_cli.questions",
    "builtins",
    "subprocess",
)


def _is_supported_tutorial_step_error(exc: BaseException) -> bool:
    module_name = type(exc).__module__
    return any(
        module_name == prefix or module_name.startswith(f"{prefix}.")
        for prefix in _TUTORIAL_STEP_SUPPORTED_ERROR_MODULE_PREFIXES
    )


class ProgressTracker:
    """教程进度跟踪器"""

    def __init__(self, tutorial_id: str = "basic") -> None:
        self.tutorial_id = tutorial_id
        self.progress_file = PROJECT_ROOT / "config" / "tutorial_progress.json"
        self.progress_file.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> dict[str, Any]:
        """加载进度"""
        if not self.progress_file.exists():
            return {
                "current_step": 0,
                "completed_steps": [],
                "tutorial_id": self.tutorial_id,
                "last_updated": None,
            }

        try:
            with open(self.progress_file, encoding="utf-8") as f:
                data = json.load(f)
                # 如果教程ID不匹配，重置进度
                if data.get("tutorial_id") != self.tutorial_id:
                    return self._get_empty_state()
                return data
        except (OSError, json.JSONDecodeError):
            return self._get_empty_state()

    def _get_empty_state(self) -> dict[str, Any]:
        """返回空进度状态"""
        return {
            "current_step": 0,
            "completed_steps": [],
            "tutorial_id": self.tutorial_id,
            "last_updated": None,
        }

    def save(self, progress: dict[str, Any]) -> bool:
        """原子性保存进度"""
        from datetime import datetime

        progress["last_updated"] = datetime.now().isoformat()

        # 原子写入：先写临时文件，再重命名
        temp_file = self.progress_file.with_suffix(".tmp")
        try:
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(progress, f, indent=2, ensure_ascii=False)

            # 原子重命名（在POSIX系统上是原子的）
            temp_file.replace(self.progress_file)
            return True
        except OSError as e:
            ui.print_error(f"保存进度失败: {e}")
            return False

    def reset(self) -> bool:
        """重置进度"""
        try:
            if self.progress_file.exists():
                self.progress_file.unlink()
            return True
        except OSError as e:
            ui.print_error(f"重置进度失败: {e}")
            return False


# ============================================================================
# Tutorial Engine - 状态机管理教程流程
# ============================================================================


class TutorialEngine:
    """教程引擎"""

    def __init__(self, steps: list[TutorialStep], tutorial_id: str = "basic") -> None:
        self.steps = steps
        self.tutorial_id = tutorial_id
        self.tracker = ProgressTracker(tutorial_id)
        self.progress = self.tracker.load()

    def run(self, start_fresh: bool = False) -> bool:
        """运行教程"""
        if start_fresh:
            self.tracker.reset()
            self.progress = self.tracker._get_empty_state()

        current_step_idx = self.progress.get("current_step", 0)

        # 检查是否已完成
        if current_step_idx >= len(self.steps):
            self._show_completion()
            return True

        # 从当前步骤开始执行
        for idx in range(current_step_idx, len(self.steps)):
            step = self.steps[idx]
            success = self._run_step(step, idx)

            if not success:
                # 步骤失败，询问是否继续
                if not self._ask_continue():
                    # 保存进度并退出
                    self.progress["current_step"] = idx
                    self.tracker.save(self.progress)
                    return False

            # 记录完成
            if step.id not in self.progress["completed_steps"]:
                self.progress["completed_steps"].append(step.id)

            # 更新进度
            self.progress["current_step"] = idx + 1
            self.tracker.save(self.progress)

        # 教程完成
        self._show_completion()
        return True

    def _run_step(self, step: TutorialStep, index: int) -> bool:
        """运行单个步骤"""
        ui.console.rule(f"[bold cyan]步骤 {index + 1}/{len(self.steps)}: {step.title}")

        # 显示描述
        ui.print_info(step.description)

        # 询问是否执行（除非不允许跳过）
        if step.skip_allowed or not step.default_accept:
            response = self._ask_proceed(step)
            if response == "skip":
                ui.console.print(step.skip_message)
                return True  # 跳过视为成功
            elif response == "no":
                return False

        # 执行步骤动作
        try:
            success = step.action()
            if success:
                ui.console.print(f"[success]{step.success_message}[/]")
            else:
                ui.print_error("步骤执行失败")
            return success
        except _TUTORIAL_STEP_OPERATIONAL_ERRORS as e:
            if not _is_supported_tutorial_step_error(e):
                raise
            ui.print_error(f"步骤执行出错: {e}")
            return False

    def _ask_proceed(self, step: TutorialStep) -> str:
        """询问是否继续"""
        from rich.prompt import Prompt

        if step.default_accept:
            response = Prompt.ask(
                "按 Enter 继续，输入 'skip' 跳过，'no' 停止",
                default="yes",
                choices=["yes", "skip", "no", ""],
            )
        else:
            response = Prompt.ask(
                "是否继续？",
                default="yes",
                choices=["yes", "no"],
            )

        if response == "" and step.default_accept:
            return "yes"
        return response

    def _ask_continue(self) -> bool:
        """步骤失败后询问是否继续"""
        from rich.prompt import Confirm

        return Confirm.ask("步骤失败，是否继续教程？", default=False)

    def _show_completion(self) -> None:
        """显示完成消息"""
        ui.console.rule("[bold green]🎉 教程完成！")
        ui.print_success("恭喜！你已完成B-OS基础教程。")

        completed = self.progress.get("completed_steps", [])
        ui.console.print(f"\n[dim]完成的步骤: {len(completed)}/{len(self.steps)}[/]")

        # 显示下一步建议
        ui.console.print("\n💡 接下来你可以：")
        ui.console.print("  • 运行 'bos status' 查看系统状态")
        ui.console.print("  • 运行 'bos daemon start' 启动守护进程")
        ui.console.print("  • 运行 'bos learn --list' 查看更多教程")


# ============================================================================
# Command Handlers
# ============================================================================


def handle_tutorial(args: argparse.Namespace) -> None:
    """处理 bos learn 命令"""
    tutorial_id = getattr(args, "tutorial", None)
    reset = getattr(args, "reset", False)
    list_only = getattr(args, "list", False)

    # 列出教程 (default when no tutorial specified)
    if list_only or tutorial_id is None:
        tutorials = list_tutorials()
        ui.console.rule("[bold cyan]可用教程")
        for t in tutorials:
            ui.console.print(
                f"  [bold]{t['id']}[/] - {t['name']} "
                f"([dim]{t['estimated_time']}[/])\n"
                f"    {t['description']}"
            )
        ui.console.print("\n💡 使用 'bos learn <tutorial_id>' 开始指定教程")
        return

    # 获取教程
    tutorial = get_tutorial(tutorial_id)
    if not tutorial:
        ui.print_error(f"未找到教程: {tutorial_id}")
        return

    # 欢迎消息
    ui.console.rule(f"[bold cyan]B-OS 教程: {tutorial['name']}")
    ui.console.print(f"{tutorial['description']}")
    ui.console.print(f"[dim]预计时间: {tutorial['estimated_time']}[/]\n")

    # 运行教程
    engine = TutorialEngine(tutorial["steps"], tutorial_id)
    engine.run(start_fresh=reset)


def register_tutorial_parser(subparsers: argparse._SubParsersAction) -> None:  # type: ignore[type-arg]
    """注册 bos learn 子命令"""
    tutorial_parser = subparsers.add_parser(
        "learn",
        help="交互式教程系统 - 快速上手B-OS",
        description=(
            "通过交互式教程快速学习B-OS的使用方法。\n\n"
            "教程特点：\n"
            "  • 5分钟快速上手基础功能\n"
            "  • 进度自动保存，随时中断恢复\n"
            "  • 实际操作导向，立即获得价值\n"
            "  • 支持跳过和自定义步骤\n\n"
            "示例:\n"
            "  bos learn              # 开始基础教程\n"
            "  bos learn --list       # 列出所有可用教程\n"
            "  bos learn --reset      # 重置进度重新开始\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    tutorial_parser.add_argument(
        "tutorial",
        nargs="?",
        default=None,
        help="教程ID（默认: 列出所有教程）",
    )
    tutorial_parser.add_argument(
        "--reset",
        action="store_true",
        help="重置教程进度",
    )
    tutorial_parser.add_argument(
        "--list",
        action="store_true",
        help="列出所有可用教程",
    )

    tutorial_parser.set_defaults(func=handle_tutorial)
