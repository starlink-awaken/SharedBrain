#!/usr/bin/env python3
"""
Unified Configuration Management System for SharedBrain Scripts

This module provides centralized configuration loading and access
for all SharedBrain Python scripts.

Authority: 04-governance/02-standards/coding-standard.md
Version: 1.0.0
"""

import yaml
import logging
from pathlib import Path
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Compute paths relative to this module
SCRIPTS_DIR = Path(__file__).parent
CONFIG_FILE = SCRIPTS_DIR / "config.yaml"
ROOT_DIR = SCRIPTS_DIR.parent.parent  # SharedBrain/


class ConfigManager:
    """Centralized configuration manager."""
    
    def __init__(self, config_path: Optional[Path] = None):
        """Initialize configuration manager.
        
        Args:
            config_path: Path to config file (default: config.yaml in scripts dir)
        """
        self.config_path = config_path or CONFIG_FILE
        self._config: Dict[str, Any] = {}
        self._load_config()
    
    def _load_config(self) -> None:
        """Load configuration from YAML file."""
        if not self.config_path.exists():
            logger.warning(f"Config file not found: {self.config_path}. Using defaults.")
            self._config = self._get_defaults()
            return
        
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                loaded = yaml.safe_load(f)
                self._config = loaded if loaded else {}
                logger.info(f"Configuration loaded from {self.config_path}")
        except yaml.YAMLError as e:
            logger.error(f"Error parsing config file: {e}. Using defaults.")
            self._config = self._get_defaults()
        except Exception as e:
            logger.error(f"Unexpected error loading config: {e}. Using defaults.")
            self._config = self._get_defaults()
    
    def _get_defaults(self) -> Dict[str, Any]:
        """Get default configuration values."""
        return {
            'governance': {
                'meta_mechanism_enforcement_date': '2026-02-16',
                'required_metadata_keys': ['Status', 'Version', 'Owner', 'Authority']
            },
            'search': {
                'hybrid_ratio': {
                    'vector': 0.7,
                    'bm25': 0.3
                },
                'rerank': True,
                'top_k': 10
            },
            'memory': {
                'compression_threshold': 1000,
                'archiving_policy': 'LRU'
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'governance.enforcement_date')
            default: Default value if key not found
            
        Returns:
            Configuration value or default
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_section(self, section: str) -> Dict[str, Any]:
        """Get entire configuration section.
        
        Args:
            section: Section name (e.g., 'governance', 'search')
            
        Returns:
            Section dictionary or empty dict if not found
        """
        return self._config.get(section, {})
    
    @property
    def all(self) -> Dict[str, Any]:
        """Get all configuration as dictionary."""
        return self._config.copy()


# Global configuration instance
_config_instance: Optional[ConfigManager] = None


def get_config(reload: bool = False) -> ConfigManager:
    """Get global configuration instance.
    
    Args:
        reload: Force reload configuration from file
        
    Returns:
        ConfigManager instance
    """
    global _config_instance
    
    if _config_instance is None or reload:
        _config_instance = ConfigManager()
    
    return _config_instance


# Convenience functions for quick access
def get_governance_config() -> Dict[str, Any]:
    """Get governance configuration section."""
    return get_config().get_section('governance')


def get_search_config() -> Dict[str, Any]:
    """Get search configuration section."""
    return get_config().get_section('search')


def get_memory_config() -> Dict[str, Any]:
    """Get memory configuration section."""
    return get_config().get_section('memory')


# Export commonly used paths
PATHS = {
    'root': ROOT_DIR,
    'scripts': SCRIPTS_DIR,
    'config': CONFIG_FILE,
}


if __name__ == '__main__':
    # Test configuration loading
    config = get_config()
    print("Configuration loaded successfully!")
    print(f"\nGovernance config: {get_governance_config()}")
    print(f"\nSearch config: {get_search_config()}")
    print(f"\nMemory config: {get_memory_config()}")
