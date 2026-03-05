# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Microkernel_Component ≡ Configuration_Management
# 内涵 ≝ {12-Factor_Config, Hierarchical_Override, Env_Variables}
# 外延 ≝ {c | c ∈ Z-Microkernel ∧ manages(c, HarnessConfig)}
# 功能 ⊢ {LoadYAML, EnvOverride, NestedAccess, ConfigValidation}
# =============================================================================

"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Builder'
Authority: nucleus/Z-Core/L2-Law/rules/R0-ACT-SYS-ST01-04_configuration_management.md
Layer: L2
Constraint: "[!!] 12-FACTOR_CONFIG: Environment variables override file config"
Summary: "Harness configuration manager with 12-Factor app compliance"
Tags:
- config
- 12-factor
- harness
- environment
---
"""
# ⚙️ Harness Configuration Manager
# Purpose: Manage harness system configuration with hierarchical override:
#          Code Defaults < YAML Config File < Environment Variables

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional, Union


@dataclass
class OutputReshaperConfig:
    """Output reshaper configuration"""
    token_threshold: int = 2000
    llm_provider: str = "ollama"
    max_retries: int = 3
    timeout_seconds: int = 30


@dataclass
class StorageConfig:
    """Storage backend configuration"""
    preferred_backend: str = "auto"
    local_path: str = "/tmp/harness/snapshots"
    s3_bucket: Optional[str] = None
    s3_region: Optional[str] = None


@dataclass
class RetentionConfig:
    """Snapshot retention policy"""
    max_recent: int = 5
    max_daily: int = 7
    max_weekly: int = 4
    max_monthly: int = 12


@dataclass
class SnapshotManagerConfig:
    """Snapshot manager configuration"""
    storage: StorageConfig = field(default_factory=StorageConfig)
    retention: RetentionConfig = field(default_factory=RetentionConfig)
    auto_snapshot: bool = True
    compression_enabled: bool = True


@dataclass
class ArenaConfig:
    """Arena execution configuration"""
    parallelism: int = 4
    sandbox_type: str = "docker"
    timeout_seconds: int = 300
    memory_limit_mb: int = 512
    cpu_limit: float = 1.0
    network_isolated: bool = True


@dataclass
class ObservabilityConfig:
    """Observability and monitoring configuration"""
    metrics_port: int = 9090
    log_level: str = "INFO"
    tracing_enabled: bool = True
    prometheus_enabled: bool = True
    jaeger_endpoint: Optional[str] = None


@dataclass
class HarnessVersionConfig:
    """Harness version information"""
    version: str = "1.0.0"
    build_hash: str = "unknown"
    build_date: str = "unknown"


@dataclass
class HarnessConfig:
    """
    Harness system configuration with 12-Factor compliance.
    
    Configuration hierarchy (lower overrides higher):
    1. Code defaults (dataclass defaults)
    2. YAML config file (configs/harness/default.yaml)
    3. Environment variables (highest priority)
    """
    
    version: HarnessVersionConfig = field(default_factory=HarnessVersionConfig)
    output_reshaper: OutputReshaperConfig = field(default_factory=OutputReshaperConfig)
    snapshot_manager: SnapshotManagerConfig = field(default_factory=SnapshotManagerConfig)
    arena: ArenaConfig = field(default_factory=ArenaConfig)
    observability: ObservabilityConfig = field(default_factory=ObservabilityConfig)
    
    # Environment variable mappings for override
    ENV_MAPPINGS: dict[str, tuple[str, ...]] = field(default_factory=lambda: {
        # Output reshaper
        "OLLAMA_BASE_URL": ("output_reshaper", "ollama_base_url"),
        "OPENAI_API_KEY": ("output_reshaper", "openai_api_key"),
        "LLM_PROVIDER": ("output_reshaper", "llm_provider"),
        "TOKEN_THRESHOLD": ("output_reshaper", "token_threshold"),
        
        # Arena
        "ARENA_PARALLELISM": ("arena", "parallelism"),
        "ARENA_SANDBOX_TYPE": ("arena", "sandbox_type"),
        "ARENA_TIMEOUT": ("arena", "timeout_seconds"),
        "ARENA_MEMORY_LIMIT": ("arena", "memory_limit_mb"),
        
        # Observability
        "METRICS_PORT": ("observability", "metrics_port"),
        "LOG_LEVEL": ("observability", "log_level"),
        "TRACING_ENABLED": ("observability", "tracing_enabled"),
        
        # Snapshot manager
        "SNAPSHOT_BACKEND": ("snapshot_manager", "storage", "preferred_backend"),
        "SNAPSHOT_MAX_RECENT": ("snapshot_manager", "retention", "max_recent"),
    })
    
    _config_path: Optional[Path] = field(default=None, repr=False)
    _raw_config: dict[str, Any] = field(default_factory=dict, repr=False)
    
    @classmethod
    def load(
        cls,
        config_path: Optional[Union[str, Path]] = None,
        env_prefix: str = "HARNESS_"
    ) -> "HarnessConfig":
        """
        Load configuration from YAML file with environment variable override.
        
        Args:
            config_path: Path to YAML config file. Defaults to configs/harness/default.yaml
            env_prefix: Prefix for environment variable filtering
            
        Returns:
            Loaded HarnessConfig instance
            
        Raises:
            FileNotFoundError: If config file doesn't exist and BOS_STRICT_CONFIG is set
            yaml.YAMLError: If YAML parsing fails
        """
        instance = cls()
        
        # Determine config path
        if config_path is None:
            bos_root = os.environ.get("BOS_ROOT", ".")
            config_path = Path(bos_root) / "configs" / "harness" / "default.yaml"
        else:
            config_path = Path(config_path)
        
        instance._config_path = config_path
        
        # Load from YAML if exists
        if config_path.exists():
            instance._load_yaml(config_path)
        elif os.environ.get("BOS_STRICT_CONFIG", "false").lower() == "true":
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        
        # Apply environment variable overrides
        instance._apply_env_overrides()
        
        return instance
    
    def _load_yaml(self, config_path: Path) -> None:
        """Load configuration from YAML file"""
        try:
            import yaml
        except ImportError:
            raise ImportError(
                "PyYAML is required for configuration loading. "
                "Install with: pip install pyyaml"
            )
        
        with open(config_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Expand environment variables in YAML content
        content = self._expand_env_vars(content)
        
        self._raw_config = yaml.safe_load(content) or {}
        
        # Apply YAML values to dataclass fields
        harness_config = self._raw_config.get("harness", {})
        self._apply_yaml_values(harness_config)
    
    def _expand_env_vars(self, content: str) -> str:
        """
        Expand environment variable placeholders in format ${VAR:-default}
        
        Supports:
        - ${VAR} - Required variable, raises if not set
        - ${VAR:-default} - Default value if not set
        - ${VAR:=default} - Set and use default if not set
        """
        pattern = r'\$\{([^}]+)\}'
        
        def expand_match(match: re.Match) -> str:
            var_expr = match.group(1)
            
            if ":=" in var_expr:
                var_name, default = var_expr.split("=", 1)
                var_name = var_name.rstrip(":")
                value = os.environ.get(var_name)
                if value is None:
                    os.environ[var_name] = default
                    value = default
                return value
            elif ":-" in var_expr:
                var_name, default = var_expr.split(":-", 1)
                return os.environ.get(var_name, default)
            else:
                var_name = var_expr
                value = os.environ.get(var_name)
                if value is None:
                    raise ValueError(f"Required environment variable not set: {var_name}")
                return value
        
        return re.sub(pattern, expand_match, content)
    
    def _apply_yaml_values(self, config: dict[str, Any]) -> None:
        """Apply YAML configuration values to dataclass fields"""
        for section_name, section_config in config.items():
            if not hasattr(self, section_name):
                continue
            
            section_obj = getattr(self, section_name)
            if not isinstance(section_config, dict):
                continue
            
            self._recursive_set(section_obj, section_config)
    
    def _recursive_set(self, obj: Any, config: dict[str, Any]) -> None:
        """Recursively set configuration values on object"""
        for key, value in config.items():
            if not hasattr(obj, key):
                continue
            
            current_val = getattr(obj, key)
            
            # Recurse into nested dataclasses
            if isinstance(current_val, (OutputReshaperConfig, StorageConfig, 
                                       RetentionConfig, SnapshotManagerConfig,
                                       ArenaConfig, ObservabilityConfig, 
                                       HarnessVersionConfig)):
                if isinstance(value, dict):
                    self._recursive_set(current_val, value)
            else:
                # Type conversion for primitive types
                if isinstance(current_val, bool) and isinstance(value, str):
                    value = value.lower() in ("true", "1", "yes", "on")
                elif isinstance(current_val, int) and isinstance(value, str):
                    try:
                        value = int(value)
                    except ValueError:
                        continue
                elif isinstance(current_val, float) and isinstance(value, str):
                    try:
                        value = float(value)
                    except ValueError:
                        continue
                
                setattr(obj, key, value)
    
    def _apply_env_overrides(self) -> None:
        """Apply environment variable overrides"""
        for env_var, path in self.ENV_MAPPINGS.items():
            value = os.environ.get(env_var)
            if value is None:
                continue
            
            # Navigate to target object
            obj = self
            for attr in path[:-1]:
                obj = getattr(obj, attr)
            
            # Get target attribute name
            target_attr = path[-1]
            if not hasattr(obj, target_attr):
                continue
            
            # Type conversion
            current_val = getattr(obj, target_attr)
            if isinstance(current_val, bool):
                value = value.lower() in ("true", "1", "yes", "on")
            elif isinstance(current_val, int):
                try:
                    value = int(value)
                except ValueError:
                    continue
            elif isinstance(current_val, float):
                try:
                    value = float(value)
                except ValueError:
                    continue
            
            setattr(obj, target_attr, value)
        
        # Also check for generic HARNESS_* environment variables
        self._apply_generic_env_overrides()
    
    def _apply_generic_env_overrides(self) -> None:
        """Apply generic HARNESS_* environment variable overrides"""
        for key, value in os.environ.items():
            if not key.startswith("HARNESS_"):
                continue
            
            # Parse HARNESS_SECTION_SUBSECTION_KEY format
            parts = key[len("HARNESS_"):].lower().split("_")
            if len(parts) < 2:
                continue
            
            # Try to find matching attribute path
            obj = self
            for i, part in enumerate(parts[:-1]):
                if hasattr(obj, part):
                    obj = getattr(obj, part)
                else:
                    # Try to match partial path
                    remaining = "_".join(parts[i:])
                    if hasattr(obj, remaining):
                        setattr(obj, remaining, value)
                    break
            else:
                # All parts matched as nested attributes
                target_attr = parts[-1]
                if hasattr(obj, target_attr):
                    current_val = getattr(obj, target_attr)
                    # Type conversion
                    if isinstance(current_val, bool):
                        value = value.lower() in ("true", "1", "yes", "on")
                    elif isinstance(current_val, int):
                        try:
                            value = int(value)
                        except ValueError:
                            pass
                    elif isinstance(current_val, float):
                        try:
                            value = float(value)
                        except ValueError:
                            pass
                    setattr(obj, target_attr, value)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation key.
        
        Args:
            key: Dot-notation key (e.g., "output_reshaper.token_threshold")
            default: Default value if key not found
            
        Returns:
            Configuration value or default
            
        Examples:
            >>> config.get("output_reshaper.token_threshold")
            2000
            >>> config.get("arena.sandbox_type")
            "docker"
            >>> config.get("nonexistent.key", "default")
            "default"
        """
        parts = key.split(".")
        obj = self
        
        try:
            for part in parts:
                if isinstance(obj, dict):
                    obj = obj[part]
                else:
                    obj = getattr(obj, part)
            return obj
        except (AttributeError, KeyError, IndexError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value by dot-notation key.
        
        Args:
            key: Dot-notation key
            value: Value to set
        """
        parts = key.split(".")
        obj = self
        
        for part in parts[:-1]:
            obj = getattr(obj, part)
        
        setattr(obj, parts[-1], value)
    
    def to_dict(self) -> dict[str, Any]:
        """Convert configuration to dictionary"""
        from dataclasses import asdict
        return asdict(self)
    
    def validate(self) -> tuple[bool, list[str]]:
        """
        Validate configuration values.
        
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Validate output reshaper
        if self.output_reshaper.token_threshold < 100:
            errors.append("output_reshaper.token_threshold must be >= 100")
        if self.output_reshaper.llm_provider not in ("ollama", "openai", "anthropic", "local"):
            errors.append("output_reshaper.llm_provider must be one of: ollama, openai, anthropic, local")
        
        # Validate arena
        if self.arena.parallelism < 1:
            errors.append("arena.parallelism must be >= 1")
        if self.arena.timeout_seconds < 10:
            errors.append("arena.timeout_seconds must be >= 10")
        if self.arena.memory_limit_mb < 64:
            errors.append("arena.memory_limit_mb must be >= 64")
        
        # Validate observability
        valid_log_levels = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
        if self.observability.log_level not in valid_log_levels:
            errors.append(f"observability.log_level must be one of: {valid_log_levels}")
        
        return len(errors) == 0, errors
    
    def reload(self) -> None:
        """Reload configuration from file"""
        if self._config_path and self._config_path.exists():
            self._load_yaml(self._config_path)
            self._apply_env_overrides()


# Global singleton instance
_config_instance: Optional[HarnessConfig] = None


def get_config(config_path: Optional[Union[str, Path]] = None) -> HarnessConfig:
    """
    Get global configuration instance (singleton).
    
    Args:
        config_path: Path to config file (only used on first call)
        
    Returns:
        HarnessConfig instance
    """
    global _config_instance
    if _config_instance is None:
        _config_instance = HarnessConfig.load(config_path)
    return _config_instance


def reload_config() -> HarnessConfig:
    """Reload global configuration"""
    global _config_instance
    if _config_instance is not None:
        _config_instance.reload()
        return _config_instance
    return get_config()
