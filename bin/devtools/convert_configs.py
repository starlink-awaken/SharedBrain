#!/usr/bin/env python3
"""
---
Type: Tool
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L4
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for convert_configs.py'
Tags:
- auto-metadata
---
"""

"""
配置转换脚本 - 将现有的Workers/Synapses配置转换为统一格式
"""

from pathlib import Path
from typing import Any

import yaml


def convert_workers_to_unified():
    """转换Workers配置到统一格式"""

    # 读取现有的Workers配置
    workers_dir = Path("nucleus/Z-Spore/archetypes/workers")
    unified_configs = []

    # 定义需要转换的worker配置文件
    worker_files = [
        "cli_agents.yaml",
        "terminal_agents.yaml",
        "ide_agents.yaml",
        "plugin_agents.yaml",
        "worker-rhodes-dedicated.yaml",
    ]

    for file_name in worker_files:
        file_path = workers_dir / file_name
        if file_path.exists():
            print(f"Processing {file_path}")

            with open(file_path, encoding="utf-8") as f:
                # 使用 --- 分隔符分割多个配置
                content = f.read()
                configs = content.split("---")

                for config_str in configs:
                    if config_str.strip():
                        try:
                            config = yaml.safe_load(config_str)
                            if config:  # 跳过空配置
                                unified_config = transform_worker_to_unified(config)
                                unified_configs.append(unified_config)
                        except yaml.YAMLError as e:
                            print(f"Error parsing YAML in {file_path}: {e}")

    # 保存统一配置
    output_file = Path("nucleus/Z-Spore/archetypes/synapses/unified/converted_workers.yaml")
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8") as f:
        for i, config in enumerate(unified_configs):
            if i > 0:
                f.write("\n---\n")
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

    print(f"Converted {len(unified_configs)} worker configs to unified format in {output_file}")


def transform_worker_to_unified(legacy_config: dict[str, Any]) -> dict[str, Any]:
    """将旧版Worker配置转换为统一格式"""

    # 基础字段映射
    unified = {
        "id": legacy_config["id"],
        "type": "converted_worker",  # 标记为转换来的
        "display_name": legacy_config.get("persona", legacy_config["id"]).split(":")[0],
        "description": f"Converted from legacy worker: {legacy_config['id']}",
        "platform": legacy_config.get("platform", "CLI"),
        "version": "1.0.0",
        "legacy_source": "worker",
    }

    # 转换能力声明
    legacy_caps = legacy_config.get("capabilities", [])
    unified["capabilities"] = convert_legacy_capabilities(legacy_caps)

    # 转换运行时配置
    unified["runtime_config"] = {
        "max_concurrency": legacy_config.get("max_concurrency", 1),
        "timeout_seconds": 300,  # 默认值
        "retry_attempts": 3,  # 默认值
        "priority_affinity": legacy_config.get("priority_affinity", [1]),
        "heartbeat_interval": legacy_config.get("heartbeat_interval", 10.0),
        "poll_interval": legacy_config.get("poll_interval", 2.0),
    }

    # 保持兼容的处理器和元数据
    unified["handler"] = legacy_config.get("handler", {})
    unified["metadata"] = legacy_config.get("metadata", {})

    # 添加MCP配置
    unified["mcp_config"] = {
        "enabled": True,
        "endpoint": legacy_config.get("handler", {}).get("endpoint", ""),
        "supported_actions": ["execute_task"],
    }

    # 添加发现配置
    unified["discovery_config"] = {
        "auto_discovery": True,
        "discovery_tags": ["converted", "legacy"],
    }

    # 保留原始配置用于调试
    unified["legacy_config"] = legacy_config

    return unified


def convert_synapses_to_unified():
    """转换Synapses配置到统一格式"""

    # 读取现有的Synapses配置
    synapses_dir = Path("nucleus/Z-Spore/archetypes/synapses")
    unified_configs = []

    # 定义需要转换的synapse配置文件
    synapse_files = [
        "core_tools.yaml",
        "gh.yaml",
        "sys_shell.yaml",
        "extended_assets.yaml",
        "telemetry.yaml",
        "free_llm.yaml",
        "fs_monitor.yaml",
    ]

    for file_name in synapse_files:
        file_path = synapses_dir / file_name
        if file_path.exists():
            print(f"Processing {file_path}")

            with open(file_path, encoding="utf-8") as f:
                content = f.read()
                configs = content.split("---")

                for config_str in configs:
                    if config_str.strip():
                        try:
                            config = yaml.safe_load(config_str)
                            if config:  # 跳过空配置
                                unified_config = transform_synapse_to_unified(config)
                                unified_configs.append(unified_config)
                        except yaml.YAMLError as e:
                            print(f"Error parsing YAML in {file_path}: {e}")

    # 保存统一配置
    output_file = Path("configs/unified/converted_synapses.yaml")

    with open(output_file, "w", encoding="utf-8") as f:
        for i, config in enumerate(unified_configs):
            if i > 0:
                f.write("\n---\n")
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

    print(f"Converted {len(unified_configs)} synapse configs to unified format in {output_file}")


def transform_synapse_to_unified(legacy_config: dict[str, Any]) -> dict[str, Any]:
    """将旧版Synapse配置转换为统一格式"""

    # 基础字段映射 - 有些配置可能没有binary_path
    unified = {
        "synapse_id": legacy_config["tool_id"],
        "type": "converted_synapse",  # 标记为转换来的
        "display_name": legacy_config["tool_id"].replace("-", " ").title(),
        "description": f"Converted from legacy synapse: {legacy_config['tool_id']}",
        "tool_id": legacy_config["tool_id"],
        "timeout": legacy_config.get("timeout", 300),
        "version": "1.0.0",
        "legacy_source": "synapse",
    }

    # 尝试获取binary_path，如果不存在则从command中推断
    if "binary_path" in legacy_config:
        unified["binary_path"] = legacy_config["binary_path"]
    elif "provider" in legacy_config:
        # 对于API类型的synapse，使用provider名称
        unified["binary_path"] = (
            legacy_config["provider"].lower().replace("-", "").replace(" ", "_")
        )
    else:
        # 从actions中推断可能的binary
        actions = legacy_config.get("actions", {})
        if actions:
            # 提取第一个action的command中可能的第一个binary
            first_action = next(iter(actions.values()), {})
            if "command" in first_action:
                cmd = first_action["command"]
                if isinstance(cmd, str):
                    first_word = cmd.split()[0] if cmd.split() else "unknown"
                    unified["binary_path"] = first_word
                else:
                    unified["binary_path"] = "dynamic_command"
            else:
                unified["binary_path"] = "api_based"
        else:
            unified["binary_path"] = "general_synapse"

    # 转换能力声明
    legacy_caps = legacy_config.get("capabilities", [])
    unified["capabilities"] = convert_legacy_capabilities(legacy_caps, is_synapse=True)

    # 转换动作定义
    legacy_actions = legacy_config.get("actions", {})
    unified["actions"] = convert_legacy_actions(legacy_actions)

    # 详细的配置
    unified["detailed_config"] = {
        "command_template": "",  # 需要用户后续定义
        "default_flags": [],
        "config_file_path": "",
        "cache_dir": "",
        "workspace_isolation": False,
    }

    # 环境配置
    unified["environment"] = {}

    # 资源配置
    unified["resource_config"] = {
        "memory_limit": "1GB",
        "disk_limit": "500MB",
        "network_access": "restricted",
        "cpu_limit": "30%",
    }

    # 监控配置
    unified["monitoring"] = {
        "health_check": {
            "enabled": True,
            "path": "--version",  # 默认健康检查命令
            "timeout": 10,
            "interval": 30,
        }
    }

    # 错误处理
    unified["error_handling"] = {
        "retry_on_failures": True,
        "max_retry_attempts": 3,
        "circuit_breaker": {"enabled": True, "threshold": 5, "timeout": 60},
    }

    # 保留原始配置
    unified["legacy_config"] = legacy_config

    return unified


def convert_legacy_capabilities(legacy_caps: list[str], is_synapse: bool = False) -> dict[str, Any]:
    """将旧版能力声明转换为统一格式"""
    unified_caps = {
        "coding": {},
        "architecture": {},
        "security": {},
        "performance": {},
        "system": {},
    }

    for cap in legacy_caps:
        # 根据能力名称分类
        if any(keyword in cap for keyword in ["impl", "code", "generate", "build"]):
            unified_caps["coding"]["implementation"] = 70
        elif "review" in cap or "quality" in cap:
            unified_caps["coding"]["review"] = 70
        elif "debug" in cap or "fix" in cap:
            unified_caps["coding"]["debugging"] = 70
        elif "arch" in cap or "design" in cap:
            unified_caps["architecture"]["design"] = 70
        elif "security" in cap or "scan" in cap:
            unified_caps["security"]["analysis"] = 70
        elif "perf" in cap or "optimize" in cap:
            unified_caps["performance"]["optimization"] = 70
        elif "shell" in cap or "command" in cap or "sys" in cap:
            unified_caps["system"]["shell"] = 70
        elif "fs" in cap or "file" in cap:
            unified_caps["system"]["fs"] = 70
        elif "net" in cap or "network" in cap:
            unified_caps["system"]["network"] = 70
        elif "git" in cap or "repo" in cap:
            unified_caps["system"]["shell"] = 60  # Git related to shell

    # 移除空的能力类别
    for category in list(unified_caps.keys()):
        if not unified_caps[category]:
            del unified_caps[category]

    return unified_caps


def convert_legacy_actions(legacy_actions: dict[str, Any]) -> dict[str, Any]:
    """将旧版动作定义转换为统一格式"""
    unified_actions = {}

    for action_name, action_def in legacy_actions.items():
        # 确保desc字段存在
        desc = action_def.get("desc", f"Action {action_name}")
        if isinstance(action_def, str):  # 有些可能是直接的命令字符串
            unified_actions[action_name] = {
                "command": action_def,
                "desc": desc,
                "input_schema": {},  # 需要用户后续定义
                "output_schema": {},  # 需要用户后续定义
                "advanced_features": [],  # 需要用户后续定义
            }
        else:  # 是完整的定义
            unified_actions[action_name] = {
                "command": action_def.get("command", ""),
                "desc": desc,
                "input_schema": {},  # 需要用户后续定义
                "output_schema": {},  # 需要用户后续定义
                "advanced_features": [],  # 需要用户后续定义
            }

    return unified_actions


def create_example_ai_configs():
    """创建AI编码工具的示例配置"""

    # Claude Code配置示例
    claude_config = {
        "id": "claude-code-enhanced",
        "type": "ai_coding_tool_worker",
        "display_name": "Claude Code Enhanced",
        "description": "增强版Claude Code实例，支持多种语言和高级特性",
        "platform": "CLI",
        "version": "2.0.0",
        "cli_config": {
            "command": ["claude", "code", "--headless"],
            "headless_flags": ["--batch", "--no-interactive"],
            "config_flags": ["--config", "~/.claude/config.json"],
        },
        "environment": {
            "CLAUDE_HEADLESS_MODE": "true",
            "MCP_SERVER_URL": "bos-mcp-server",
            "CLAUDE_WORKSPACE_PATH": "{{BOS_WORKSPACE}}",
        },
        "capabilities": {
            "coding": {
                "implementation": 95,
                "review": 90,
                "debugging": 85,
                "optimization": 80,
                "documentation": 88,
                "testing": 82,
            },
            "architecture": {"analysis": 70},
        },
        "runtime_config": {
            "max_concurrency": 3,
            "timeout_seconds": 600,
            "retry_attempts": 3,
            "resource_limits": {"memory_mb": 2048, "cpu_percent": 50},
            "priority_affinity": [1, 2, 3],
            "heartbeat_interval": 10.0,
            "poll_interval": 2.0,
        },
        "mcp_config": {
            "enabled": True,
            "endpoint": "claude-code-cli",
            "supported_actions": ["execute_task", "analyze_code", "generate_code", "review_code"],
        },
        "tool_specific": {
            "supported_languages": [
                "python",
                "javascript",
                "typescript",
                "go",
                "rust",
                "java",
                "cpp",
                "c",
                "swift",
                "kotlin",
            ],
            "file_extensions": [
                ".py",
                ".js",
                ".ts",
                ".go",
                ".rs",
                ".java",
                ".cpp",
                ".c",
                ".swift",
                ".kt",
                ".sql",
                ".html",
                ".css",
            ],
            "initialization_commands": ["claude config set default-model claude-3-opus-20240229"],
            "health_check": {"path": "--version", "interval": 60, "timeout": 10},
        },
        "handler": {"type": "mcp_bridge", "endpoint": "claude-code-cli"},
        "metadata": {
            "role": "Phase 3: Implementation",
            "trust_circle": "Circle 4",
            "symphony_phase": 3,
            "enhanced_features": ["multi_language", "context_aware", "batch_processing"],
        },
        "discovery_config": {
            "auto_discovery": True,
            "discovery_tags": ["ai_coding", "claude", "headless"],
        },
    }

    # OpenCode配置示例
    opencode_config = {
        "id": "opencode-enhanced",
        "type": "ai_coding_tool_worker",
        "display_name": "OpenCode Enhanced",
        "description": "增强版OpenCode实例，专注轻量级开发任务",
        "platform": "CLI",
        "version": "2.0.0",
        "cli_config": {
            "command": ["opencode", "--mode", "batch", "--silent"],
            "headless_flags": ["--no-ui", "--auto-confirm"],
        },
        "environment": {
            "OPENCODE_BATCH_MODE": "true",
            "MCP_SERVER_URL": "bos-mcp-server",
            "OPENCODE_WORKSPACE": "{{BOS_WORKSPACE}}",
        },
        "capabilities": {
            "coding": {
                "implementation": 75,
                "documentation": 85,
                "formatting": 90,
                "quick_fix": 88,
            },
            "system": {"shell": 70, "fs": 75},
        },
        "runtime_config": {
            "max_concurrency": 5,
            "timeout_seconds": 300,
            "retry_attempts": 2,
            "resource_limits": {"memory_mb": 1024, "cpu_percent": 30},
            "priority_affinity": [4, 3, 2],
            "heartbeat_interval": 10.0,
            "poll_interval": 2.0,
        },
        "mcp_config": {
            "enabled": True,
            "endpoint": "opencode-cli",
            "supported_actions": ["execute_task", "format_code", "document_code", "quick_fix"],
        },
        "tool_specific": {
            "supported_languages": ["all"],  # 表示支持所有语言
            "file_extensions": [".txt", ".md", ".json", ".yml", ".yaml", ".xml"],
            "initialization_commands": ["opencode init --batch"],
            "health_check": {"path": "--version", "interval": 120, "timeout": 15},
        },
        "handler": {"type": "mcp_bridge", "endpoint": "opencode-cli"},
        "metadata": {
            "role": "Phase 4: Polishing",
            "trust_circle": "Circle 4",
            "symphony_phase": 4,
            "enhanced_features": ["formatting", "documentation", "quick_fixes"],
        },
        "discovery_config": {
            "auto_discovery": True,
            "discovery_tags": ["ai_coding", "opencode", "lightweight"],
        },
    }

    # 保存AI编码工具配置
    ai_configs = [claude_config, opencode_config]
    output_file = Path("configs/unified/ai_coding_tools.yaml")

    with open(output_file, "w", encoding="utf-8") as f:
        for i, config in enumerate(ai_configs):
            if i > 0:
                f.write("\n---\n")
            yaml.dump(config, f, default_flow_style=False, allow_unicode=True)

    print(f"Created {len(ai_configs)} AI coding tool configs in {output_file}")


def main():
    """主函数"""
    print("Starting configuration conversion process...")

    # 创建输出目录
    output_dir = Path("configs/unified")
    output_dir.mkdir(parents=True, exist_ok=True)

    # 转换现有配置
    convert_workers_to_unified()
    convert_synapses_to_unified()

    # 创建AI编码工具示例配置
    create_example_ai_configs()

    print("Configuration conversion completed!")
    print("Generated files:")
    print("- configs/unified/converted_workers.yaml")
    print("- configs/unified/converted_synapses.yaml")
    print("- configs/unified/ai_coding_tools.yaml")


if __name__ == "__main__":
    main()
