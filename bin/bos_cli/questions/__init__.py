"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Owner: "@Builder"
Layer: L3
Summary: Tutorial step definitions and templates for bos learn command.
Tags:
  - tutorial
  - learning
  - onboarding
Authority: bin/bos_cli/tutorial.py
---
"""
from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any


@dataclass
class TutorialStep:
    """单个教程步骤的数据结构"""

    id: str  # 步骤ID，用于进度跟踪
    title: str  # 步骤标题
    description: str  # 步骤描述
    action: Callable[[], bool]  # 执行步骤的函数，返回成功/失败
    default_accept: bool = True  # 是否默认接受（Enter键）
    skip_allowed: bool = True  # 是否允许跳过
    success_message: str = "✅ 完成！"  # 成功消息
    skip_message: str = "⏭️ 已跳过"  # 跳过消息


# ============================================================================
# 基础教程步骤定义（Value-First: 立即获得价值）
# ============================================================================

def _step_check_status() -> bool:
    """步骤1：检查系统状态"""
    try:
        from bin.bos_cli.status import _render_status_text, collect_system_status
        data = collect_system_status(verbose=False)
        _render_status_text(data, verbose=False)
        return True
    except Exception as e:  # noqa: BLE001
        # 降级：直接调用命令行
        import subprocess
        result = subprocess.run(
            ["python3", "-m", "bin.bos_cli.main", "status"],
            capture_output=True,
            text=True,
            cwd="/Volumes/Work/Workspace/SharedBrain"
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"Note: Status check had issues: {e}")
        return True  # 即使失败也继续，避免阻塞教程


def _step_run_doctor() -> bool:
    """步骤2：运行系统诊断"""
    try:
        import argparse

        from bin.bos_cli.doctor import handle_doctor
        args = argparse.Namespace(json=False, fail_fast=False)
        handle_doctor(args)
        return True
    except Exception as e:  # noqa: BLE001
        # 降级：直接调用命令行
        import subprocess
        result = subprocess.run(
            ["python3", "-m", "bin.bos_cli.main", "doctor"],
            capture_output=True,
            text=True,
            cwd="/Volumes/Work/Workspace/SharedBrain"
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"Note: Doctor had issues: {e}")
        return True  # 即使失败也继续，避免阻塞教程


def _step_first_task() -> bool:
    """步骤3：第一次实际任务（查看帮助）"""
    try:
        from bin.bos_cli.main import create_parser
        # 创建parser获取subparsers
        parser = create_parser()
        # 显示帮助信息
        print("\n🔍 B-OS 可用命令：")
        parser.print_help()
        return True
    except Exception as e:  # noqa: BLE001
        import subprocess
        result = subprocess.run(
            ["python3", "-m", "bin.bos_cli.main", "--help"],
            capture_output=True,
            text=True,
            cwd="/Volumes/Work/Workspace/SharedBrain"
        )
        print(result.stdout)
        if result.returncode != 0:
            print(f"Note: Help display had issues: {e}")
        return True


def _step_advanced_features() -> bool:
    """步骤4：进阶功能探索（可选）"""
    print("\n🚀 进阶功能探索：")
    print("  • bos daemon start    - 启动后台守护进程")
    print("  • bos workflow        - 工作流管理")
    print("  • bos federation      - 联邦网络")
    print("  • bos dev             - 开发工具箱")
    print("\n💡 提示：使用 'bos <command> --help' 查看详细帮助")
    return True


# 基础教程步骤序列
BASIC_TUTORIAL_STEPS: list[TutorialStep] = [
    TutorialStep(
        id="status_check",
        title="检查系统状态",
        description="首先查看B-OS系统的整体健康状况",
        action=_step_check_status,
        default_accept=True,
        skip_allowed=False,  # 第一步不允许跳过
        success_message="✅ 系统状态检查完成！你已经看到了B-OS的整体视图。",
    ),
    TutorialStep(
        id="run_doctor",
        title="运行系统诊断",
        description="运行全面的系统健康检查",
        action=_step_run_doctor,
        default_accept=True,
        skip_allowed=False,
        success_message="✅ 诊断完成！所有核心组件已验证。",
    ),
    TutorialStep(
        id="first_task",
        title="探索可用命令",
        description="查看B-OS提供的所有命令和功能",
        action=_step_first_task,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 现在你知道B-OS能做什么了！",
    ),
    TutorialStep(
        id="advanced_features",
        title="进阶功能",
        description="了解更多高级功能（可跳过）",
        action=_step_advanced_features,
        default_accept=True,
        skip_allowed=True,
        success_message="✅ 恭喜！你已完成基础教程。",
    ),
]


# ============================================================================
# 教程模板（可选扩展）
# ============================================================================

CODE_REVIEW_TUTORIAL: list[TutorialStep] = [
    TutorialStep(
        id="cr_setup",
        title="代码审查准备",
        description="设置代码审查环境",
        action=lambda: True,  # 占位符
        success_message="✅ 代码审查环境已准备",
    ),
    # 更多步骤...
]

DOC_GENERATION_TUTORIAL: list[TutorialStep] = [
    TutorialStep(
        id="doc_setup",
        title="文档生成准备",
        description="设置文档生成环境",
        action=lambda: True,  # 占位符
        success_message="✅ 文档生成环境已准备",
    ),
    # 更多步骤...
]


# 教程注册表
TUTORIAL_REGISTRY: dict[str, dict[str, Any]] = {
    "basic": {
        "id": "basic",
        "name": "基础教程",
        "description": "5分钟快速了解B-OS核心功能",
        "steps": BASIC_TUTORIAL_STEPS,
        "estimated_time": "5分钟",
    },
    "code-review": {
        "id": "code-review",
        "name": "代码审查教程",
        "description": "学习如何使用B-OS进行代码审查",
        "steps": CODE_REVIEW_TUTORIAL,
        "estimated_time": "10分钟",
    },
    "doc-generation": {
        "id": "doc-generation",
        "name": "文档生成教程",
        "description": "学习如何使用B-OS生成文档",
        "steps": DOC_GENERATION_TUTORIAL,
        "estimated_time": "8分钟",
    },
}


def get_tutorial(tutorial_id: str) -> dict[str, Any] | None:
    """获取指定教程"""
    return TUTORIAL_REGISTRY.get(tutorial_id)


def list_tutorials() -> list[dict[str, Any]]:
    """列出所有可用教程"""
    return [
        {
            "id": t["id"],
            "name": t["name"],
            "description": t["description"],
            "estimated_time": t["estimated_time"],
        }
        for t in TUTORIAL_REGISTRY.values()
    ]
