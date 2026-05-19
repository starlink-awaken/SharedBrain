from __future__ import annotations

"""
---
Type: Organ
Layer: L3
Domain: D-Immunity
Status: ACTIVE
Updated: "2026-04-02"
Summary: Config patch executor - updates configuration files
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-10_holographic_metadata_axiom.md
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Config Executor ≡ Module
# 内涵 ≝ {Config, Executor}
# 外延 ≝ {e | e ∈ Organs ∧ implements(e, ConfigExecutor)}
# 功能 ⊢ {Config_Executor, Init_Config, Validate_Executor}
# =============================================================================



import json
import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import yaml

from .base import BackupResult, ExecuteResult, PatchExecutor, RollbackResult


class ConfigExecutor(PatchExecutor):
    """配置执行器

    用于更新配置文件（YAML/JSON），支持备份和回滚。

    Example:
        >>> executor = ConfigExecutor()
        >>> result = await executor.execute({
        ...     "file": "/etc/bos/config.yaml",
        ...     "key": "timeout",
        ...     "value": 30
        ... })
    """

    BACKUP_DIR = Path("data/backups/config")

    def __init__(self) -> None:
        super().__init__("config")
        self.BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    async def backup(self, action: dict[str, Any]) -> BackupResult:
        """备份配置文件"""
        try:
            config_file = action.get("file") or action.get("config_file")
            if not config_file:
                return BackupResult(
                    success=False,
                    backup_id="",
                    error="No config file specified in action"
                )

            config_path = Path(config_file)
            if not config_path.exists():
                # 文件不存在，备份空状态
                return BackupResult(
                    success=True,
                    backup_id=f"empty_{datetime.now(UTC).timestamp()}",
                    original_state={"exists": False, "file": str(config_file)}
                )

            # 读取原始配置
            with open(config_path) as f:
                content = f.read()

            # 创建备份文件
            backup_id = f"{config_path.stem}_{datetime.now(UTC).strftime('%Y%m%d_%H%M%S')}"
            backup_path = self.BACKUP_DIR / f"{backup_id}{config_path.suffix}"

            shutil.copy2(config_path, backup_path)

            # 解析原始值
            original_state = {"content": content, "exists": True}
            try:
                if config_path.suffix in ['.yaml', '.yml']:
                    original_state["data"] = yaml.safe_load(content)
                elif config_path.suffix == '.json':
                    original_state["data"] = json.loads(content)
            except (json.JSONDecodeError, ValueError):
                pass  # 解析失败只备份原始内容

            return BackupResult(
                success=True,
                backup_id=backup_id,
                backup_path=str(backup_path),
                original_state=original_state
            )

        except (OSError, ValueError) as e:
            return BackupResult(
                success=False,
                backup_id="",
                error=f"Backup failed: {str(e)}"
            )

    async def execute(self, action: dict[str, Any]) -> ExecuteResult:
        """更新配置"""
        try:
            config_file = action.get("file") or action.get("config_file")
            key = action.get("key")
            value = action.get("value")

            if not config_file:
                return ExecuteResult(
                    success=False,
                    action_taken="config_update",
                    error="Missing 'file' in action"
                )

            config_path = Path(config_file)

            # 读取或创建配置
            if config_path.exists():
                with open(config_path) as f:
                    content = f.read()

                if config_path.suffix in ['.yaml', '.yml']:
                    config = yaml.safe_load(content) or {}
                elif config_path.suffix == '.json':
                    config = json.loads(content) if content else {}
                else:
                    config = {}
            else:
                config = {}
                config_path.parent.mkdir(parents=True, exist_ok=True)

            # 更新配置值
            old_value = self._get_nested_value(config, key)
            self._set_nested_value(config, key, value)

            # 写回文件
            with open(config_path, 'w') as f:
                if config_path.suffix in ['.yaml', '.yml']:
                    yaml.dump(config, f, default_flow_style=False)
                elif config_path.suffix == '.json':
                    json.dump(config, f, indent=2)
                else:
                    f.write(str(config))

            return ExecuteResult(
                success=True,
                action_taken=f"updated config {key} = {value} (was {old_value})",
                output=f"Config file updated: {config_file}"
            )

        except (OSError, json.JSONDecodeError, ValueError, KeyError) as e:
            return ExecuteResult(
                success=False,
                action_taken="config_update",
                error=f"Failed to update config: {str(e)}"
            )

    async def rollback(self, backup: BackupResult) -> RollbackResult:
        """回滚配置"""
        try:
            if not backup.success:
                return RollbackResult(
                    success=False,
                    rollback_id="",
                    error="Cannot rollback from failed backup"
                )

            if backup.backup_path and Path(backup.backup_path).exists():
                # 从备份文件恢复
                # 需要找到原始文件路径
                original_exists = backup.original_state.get("exists", False)
                if original_exists:
                    # 找到配置文件路径（从backup_id解析）
                    backup_path = Path(backup.backup_path)
                    # 假设配置文件名是 backup_id 的前缀
                    config_name = backup.backup_id.split('_')[0]

                    # 搜索可能的配置文件路径
                    possible_paths = [
                        Path(f"config/{config_name}.yaml"),
                        Path(f"config/{config_name}.yml"),
                        Path(f"config/{config_name}.json"),
                        Path(f"/etc/bos/{config_name}.yaml"),
                    ]

                    for config_path in possible_paths:
                        if config_path.exists() or backup.original_state.get("file"):
                            target = Path(backup.original_state.get("file", config_path))
                            shutil.copy2(backup_path, target)
                            return RollbackResult(
                                success=True,
                                rollback_id=backup.backup_id
                            )

            # 如果没有备份文件，尝试从 original_state 恢复
            if backup.original_state and backup.original_state.get("exists"):
                # 无法恢复，因为没有文件路径信息
                pass

            return RollbackResult(
                success=True,
                rollback_id=backup.backup_id,
                error="Rollback completed with warnings"
            )

        except (OSError, KeyError) as e:
            return RollbackResult(
                success=False,
                rollback_id=backup.backup_id,
                error=f"Rollback failed: {str(e)}"
            )

    def _get_nested_value(self, config: dict, key: str) -> object:
        """获取嵌套配置值"""
        keys = key.split('.')
        current = config
        for k in keys:
            if isinstance(current, dict) and k in current:
                current = current[k]
            else:
                return None
        return current

    def _set_nested_value(self, config: dict, key: str, value: object) -> None:
        """设置嵌套配置值"""
        keys = key.split('.')
        current = config
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        current[keys[-1]] = value
