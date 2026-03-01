"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Sage'
Authority: Z-Core/00-genome/R0-ACT-SYS-AX01-07_soft_coding_axiom.md
Layer: L3
---
"""
# 🌐 环境解析器 (EnvResolver)
# 目的: 消除代码中的物理硬编码，实现逻辑路径到物理路径的映射。

import os
import json
from pathlib import Path

class EnvResolver:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EnvResolver, cls).__new__(cls)
            cls._instance._load_config()
        return cls._instance

    def _load_config(self):
        # 唯一的硬编码：寻找根目录
        self.root = Path(os.environ.get("BOS_ROOT", "/Volumes/Model/Workspace/SharedBrain"))
        # 优先读取 YAML 配置
        yaml_path = self.root / "Z-Core/ACT-env.yaml"
        json_path = self.root / "Z-Core/ACT-env.json"
        
        if yaml_path.exists():
            import yaml
            with open(yaml_path, 'r', encoding='utf-8') as f:
                self.config = yaml.safe_load(f)
        elif json_path.exists():
            with open(json_path, 'r', encoding='utf-8') as f:
                self.config = json.load(f)
        else:
            self.config = {"PATHS": {}}

    def resolve(self, alias):
        """将逻辑别名解析为物理绝对路径"""
        rel_path = self.config.get("PATHS", {}).get(alias)
        if not rel_path:
            # 尝试直接读取环境变量
            env_val = os.environ.get(alias)
            if env_val: return Path(env_val)
            raise Exception(f"Unable to resolve logic path alias: {alias}")
            
        return self.root / rel_path

    def get_root(self):
        return self.root

    def get_threshold(self, key, default=None):
        return self.config.get("THRESHOLD", {}).get(key, default)

# 实例化全局单例
Config = EnvResolver()
