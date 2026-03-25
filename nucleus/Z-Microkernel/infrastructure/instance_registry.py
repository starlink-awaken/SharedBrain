"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Microkernel
Summary: 'InstanceRegistry: Weak-reference based tracking of active class instances.'
---
"""

from __future__ import annotations

import logging
import weakref
from collections import defaultdict
from typing import Any, Dict, List, Optional, Set

_log = logging.getLogger(__name__)

class InstanceRegistry:
    """
    [TRK-027] 实例注册表 (InstanceRegistry)
    使用弱引用追踪系统中活跃的类实例，支持动态热修补。
    """

    _instance: Optional["InstanceRegistry"] = None

    def __new__(cls) -> "InstanceRegistry":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            # Map: class_name -> WeakSet of instances
            cls._instance._registry: Dict[str, weakref.WeakSet[Any]] = defaultdict(weakref.WeakSet)
        return cls._instance

    def register(self, instance: Any) -> None:
        """
        注册一个实例到追踪列表。
        
        Args:
            instance: 要追踪的对象实例。
        """
        class_name = instance.__class__.__name__
        self._registry[class_name].add(instance)
        _log.debug("📝 [InstanceRegistry] Registered instance of '%s'", class_name)

    def get_instances_by_class(self, class_name: str) -> List[Any]:
        """
        获取指定类名的所有活跃实例。
        
        Args:
            class_name: 类名。
            
        Returns:
            活跃实例列表。
        """
        if class_name not in self._registry:
            return []
        return list(self._registry[class_name])

    def get_all_classes(self) -> Set[str]:
        """获取当前追踪的所有类名。"""
        return set(self._registry.keys())

def get_instance_registry() -> InstanceRegistry:
    """获取 InstanceRegistry 全局单例。"""
    return InstanceRegistry()
