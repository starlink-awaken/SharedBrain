"""
---
Type: Kernel
Status: ACTIVE
Version: 1.0.0
Owner: '@Sisyphus'
Layer: L3
Constraint: '[!!] AUTO_ADDED_METADATA'
Summary: 'Auto-generated metadata for config_loader.py'
Tags:
- auto-metadata
---
"""

"""
配置加载器 v1.0.0
负责加载、验证和缓存配置
"""

import hashlib
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any

import yaml

from .schema_validator import SchemaValidator

_log = logging.getLogger(__name__)

@dataclass
class Config:
    """配置对象"""

    path: Path
    data: dict
    checksum: str
    loaded_at: datetime = field(default_factory=datetime.now)
    metadata: dict = field(default_factory=dict)

    @classmethod
    def from_file(cls, path: Path) -> "Config":
        """从文件加载配置"""
        content = path.read_text(encoding="utf-8")
        checksum = hashlib.sha256(content.encode("utf-8")).hexdigest()
        data = yaml.safe_load(content)
        return cls(path=path, data=data, checksum=checksum)

    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        return self.data.get(key, default)

    def __getitem__(self, key: str) -> Any:
        return self.data[key]


@dataclass
class ValidationResult:
    """验证结果包装器"""

    valid: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "valid": self.valid,
            "errors": self.errors,
            "warnings": self.warnings,
        }


class FileConfigLoader:
    """
    File-based configuration loader (backward compat).

    Loads, validates, and caches YAML configuration files.
    New code should use :class:`ConfigLoader` for env-var based config.
    """

    def __init__(
        self,
        root_dir: Path | None = None,
        schema_dir: Path | None = None,
    ):
        """
        初始化配置加载器

        Args:
            root_dir: 配置文件根目录
            schema_dir: Schema 定义文件目录
        """
        self.root_dir = Path(root_dir) if root_dir else Path.cwd()
        self.schema_dir = Path(schema_dir) if schema_dir else self.root_dir / "schema"

        # 缓存：path -> Config
        self._cache: dict[Path, Config] = {}

        # 验证器缓存：config_type -> SchemaValidator
        self._validators: dict[str, SchemaValidator] = {}

        # 验证结果缓存
        self._validation_cache: dict[str, ValidationResult] = {}

    def load_config(self, path: str, config_type: str, force_reload: bool = False) -> Config:
        """
        加载配置

        Args:
            path: 配置文件路径 (相对或绝对)
            config_type: 配置类型 ('worker' 或 'tool')
            force_reload: 是否强制重新加载

        Returns:
            Config: 配置对象

        Raises:
            FileNotFoundError: 文件不存在
            ValidationError: 验证失败
        """
        # 解析路径
        config_path = Path(path)
        if not config_path.is_absolute():
            config_path = self.root_dir / config_path

        # 检查缓存
        if not force_reload and config_path in self._cache:
            cached_config = self._cache[config_path]
            _log.info("[ConfigLoader] 使用缓存配置：{config_path}")
            return cached_config

        # 检查文件是否存在
        if not config_path.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        # 加载配置
        _log.info("[ConfigLoader] 加载配置：{config_path}")
        config = Config.from_file(config_path)

        # 验证配置
        validation_result = self.validate_config(config.data, config_type)
        if not validation_result.valid:
            error_msg = "; ".join(validation_result.errors)
            raise ValidationError(f"配置验证失败：{error_msg}")

        # 添加元数据
        config.metadata["config_type"] = config_type
        config.metadata["validation"] = validation_result.to_dict()

        # 更新缓存
        self._cache[config_path] = config

        _log.info("[ConfigLoader] 配置加载成功：{config_path}")
        return config

    def validate_config(self, config: dict, config_type: str) -> ValidationResult:
        """
        验证配置

        Args:
            config: 配置字典
            config_type: 配置类型

        Returns:
            ValidationResult: 验证结果
        """
        # 获取或创建验证器
        validator = self._get_validator(config_type)

        # 执行验证
        schema_result = validator.validate_config(config, config_type)

        # 包装结果
        return ValidationResult(
            valid=schema_result.valid,
            errors=[str(e) for e in schema_result.errors],
            warnings=[str(e) for e in schema_result.warnings],
        )

    def _get_validator(self, config_type: str) -> SchemaValidator:
        """获取或创建 Schema 验证器"""
        if config_type not in self._validators:
            schema_path = self.schema_dir / f"{config_type}.yaml"
            self._validators[config_type] = SchemaValidator(schema_path)
        return self._validators[config_type]

    def hot_reload(self) -> bool:
        """
        热重载配置

        检查所有已加载配置的 checksum，如有变化则重新加载

        Returns:
            bool: 是否有配置被重新加载
        """
        reloaded = False

        for path, cached_config in list(self._cache.items()):
            if not path.exists():
                _log.info("[ConfigLoader] 配置文件已删除：{path}")
                del self._cache[path]
                reloaded = True
                continue

            # 检查 checksum
            current_content = path.read_text(encoding="utf-8")
            current_checksum = hashlib.sha256(current_content.encode("utf-8")).hexdigest()

            if current_checksum != cached_config.checksum:
                _log.info("[ConfigLoader] 检测到配置变更：{path}")

                # 重新加载
                config_type = cached_config.metadata.get("config_type", "worker")
                try:
                    new_config = Config.from_file(path)
                    validation_result = self.validate_config(new_config.data, config_type)

                    if validation_result.valid:
                        new_config.metadata["config_type"] = config_type
                        new_config.metadata["validation"] = validation_result.to_dict()
                        self._cache[path] = new_config
                        _log.info("[ConfigLoader] 配置重载成功：{path}")
                        reloaded = True
                    else:
                        _log.info("[ConfigLoader] 配置重载验证失败：{path}")
                        # 保留旧配置，记录错误

                except Exception:
                    _log.info("[ConfigLoader] 配置重载失败：{path}, 错误：{e}")

        return reloaded

    def get_cached_config(self, path: str) -> Config | None:
        """获取缓存的配置"""
        config_path = Path(path)
        if not config_path.is_absolute():
            config_path = self.root_dir / config_path
        return self._cache.get(config_path)

    def clear_cache(self):
        """清空缓存"""
        self._cache.clear()
        _log.info("[ConfigLoader] 缓存已清空")

    def list_loaded_configs(self) -> list[dict]:
        """列出所有已加载的配置"""
        return [
            {
                "path": str(config.path),
                "type": config.metadata.get("config_type", "unknown"),
                "loaded_at": config.loaded_at.isoformat(),
                "checksum": config.checksum,
            }
            for config in self._cache.values()
        ]


class ValidationError(ConfigValidationError):
    """
    File-validation exception (backward compat alias for ConfigValidationError).

    Prefer using :exc:`ConfigValidationError` in new code.
    """

    def __init__(self, message: str, errors: list[str] = None):
        super().__init__(message)
        self.errors = errors or []

    def to_dict(self) -> dict:
        return {
            "message": str(self),
            "errors": self.errors,
        }
