"""
配置管理模块
"""
from typing import Dict, Optional, Any
import os
from pathlib import Path


class Config:
    """配置管理类"""

    # 默认配置
    DEFAULT_CONFIG = {
        "cerebras": {
            "enabled": True,
            "api_key": None,
            "base_url": "https://api.cerebras.ai/v1",
            "daily_limit": 14400,
            "timeout": 30,
        },
        "groq": {
            "enabled": True,
            "api_key": None,
            "base_url": "https://api.groq.com/openai/v1",
            "daily_limit": 14400,
            "timeout": 30,
        },
        "cloudflare": {
            "enabled": True,
            "api_key": None,
            "account_id": None,
            "daily_limit": 10000,
            "timeout": 30,
        },
        "baseten": {
            "enabled": False,
            "api_key": None,
            "base_url": "https://api.baseten.co/v1",
            "credits": 30.0,
            "timeout": 30,
        },
        "longcat": {
            "enabled": True,
            "api_key": None,
            "base_url": "https://api.longcat.chat/openai",
            "daily_limit": 10000,
            "timeout": 60,
        },
        "local": {
            "enabled": True,
            "api_key": "not-needed",
            "base_url": "http://192.168.31.128:1234/v1",
            "daily_limit": 999999,
            "timeout": 120,
        },
        "ollama": {
            "enabled": True,
            "api_key": "not-needed",
            "base_url": "http://127.0.0.1:11434/v1",
            "daily_limit": 999999,
            "timeout": 300,
        },
        "opencode": {
            "enabled": True,
            "api_key": None,
            "base_url": "https://opencode.ai/zen/v1",
            "daily_limit": 10000,
            "timeout": 60,
        },
        "nvidia": {
            "enabled": True,
            "api_key": None,
            "base_url": "https://integrate.api.nvidia.com/v1",
            "daily_limit": 1000,
            "timeout": 60,
        },
        "siliconflow": {
            "enabled": True,
            "api_key": None,
            "base_url": "https://api.siliconflow.cn/v1",
            "daily_limit": 10000,
            "timeout": 60,
        },
    }

    # 路由策略配置
    ROUTER_CONFIG = {
        "strategy": "cost",  # cost | performance | availability
        "max_retries": 3,
        "retry_delay": 1.0,
        "fallback_enabled": True,
        "log_level": "INFO",
    }

    def __init__(self, config_path: Optional[str] = None):
        """
        初始化配置

        Args:
            config_path: 配置文件路径（JSON 或 YAML）
        """
        self.config = self.DEFAULT_CONFIG.copy()
        self.router_config = self.ROUTER_CONFIG.copy()

        # 从环境变量加载 API keys
        self._load_from_env()

        # 从配置文件加载
        if config_path:
            self._load_from_file(config_path)

    def _load_from_env(self):
        """从环境变量加载 API keys"""
        env_mapping = {
            "CEREBRAS_API_KEY": ("cerebras", "api_key"),
            "GROQ_API_KEY": ("groq", "api_key"),
            "CLOUDFLARE_API_KEY": ("cloudflare", "api_key"),
            "CLOUDFLARE_ACCOUNT_ID": ("cloudflare", "account_id"),
            "BASETEN_API_KEY": ("baseten", "api_key"),
            "LONGCAT_API_KEY": ("longcat", "api_key"),
            "OPENCODE_API_KEY": ("opencode", "api_key"),
            "NVIDIA_API_KEY": ("nvidia", "api_key"),
            "SILICONFLOW_API_KEY": ("siliconflow", "api_key"),
        }

        for env_key, (provider, config_key) in env_mapping.items():
            value = os.getenv(env_key)
            if value:
                self.config[provider][config_key] = value

    def _load_from_file(self, config_path: str):
        """从配置文件加载"""
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")

        # 支持多种格式
        if path.suffix == ".json":
            import json
            with open(path, "r", encoding="utf-8") as f:
                file_config = json.load(f)
        elif path.suffix in [".yaml", ".yml"]:
            try:
                import yaml
                with open(path, "r", encoding="utf-8") as f:
                    file_config = yaml.safe_load(f)
            except ImportError:
                raise ImportError("需要安装 PyYAML: pip install pyyaml")
        else:
            raise ValueError(f"不支持的配置文件格式: {path.suffix}")

        # 合并配置
        self._merge_config(file_config)

    def _merge_config(self, file_config: dict):
        """合并配置"""
        for provider, config in file_config.get("providers", {}).items():
            if provider in self.config:
                self.config[provider].update(config)

        if "router" in file_config:
            self.router_config.update(file_config["router"])

    def get_provider_config(self, provider: str) -> Dict:
        """获取提供商配置"""
        if provider not in self.config:
            raise ValueError(f"未知的提供商: {provider}")
        return self.config[provider]

    def get_router_config(self) -> Dict:
        """获取路由器配置"""
        return self.router_config

    def get(self, key: str, default: Any = None) -> Any:
        """支持类似字典的 get 访问"""
        if key == "providers":
            return self.config
        if key == "router":
            return self.router_config
        return getattr(self, key, default)

    def is_provider_enabled(self, provider: str) -> bool:
        """检查提供商是否启用"""
        return self.config.get(provider, {}).get("enabled", False)

    def get_enabled_providers(self) -> list:
        """获取所有启用的提供商"""
        return [p for p in self.config if self.is_provider_enabled(p)]

    def validate(self) -> bool:
        """验证配置有效性"""
        errors = []

        for provider in self.get_enabled_providers():
            config = self.config[provider]
            api_key = config.get("api_key")

            if not api_key:
                errors.append(f"{provider}: 缺少 API Key")

        if errors:
            raise ValueError("配置验证失败:\n" + "\n".join(f"  - {e}" for e in errors))

        return True


# 全局配置实例
_global_config = None


def get_config(config_path: Optional[str] = None) -> Config:
    """获取全局配置实例"""
    global _global_config
    if _global_config is None:
        _global_config = Config(config_path)
    return _global_config


def reset_config():
    """重置全局配置（用于测试）"""
    global _global_config
    _global_config = None
