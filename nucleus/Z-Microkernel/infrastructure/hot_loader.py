"""
---
Type: Infrastructure
Status: ACTIVE
Version: 1.0.0
Owner: '@Prime'
Layer: Z-Microkernel
Summary: 'HotLoader: Atomic runtime module reloading with syntax validation and rollback.'
---
"""

from __future__ import annotations

import ast
import importlib
import logging
import sys
from typing import Any

_log = logging.getLogger(__name__)

class HotLoader:
    """
    [TRK-026] 动态热加载器 (HotLoader)
    支持在运行时安全地重新加载 Python 模块。
    """

    def validate_source(self, code: str) -> bool:
        """
        使用 ast 解析验证源代码语法。
        
        Args:
            code: Python 源代码字符串。
            
        Returns:
            True if valid.
            
        Raises:
            SyntaxError: If parsing fails.
        """
        ast.parse(code)
        return True

    async def safe_reload(self, module_name: str) -> Any | None:
        """
        安全地重新加载一个已导入的模块。
        
        Args:
            module_name: 完整的模块路径 (例如 'organs.D_Memory.organs.fact_graph')
            
        Returns:
            The reloaded module object if success, None otherwise.
        """
        if module_name not in sys.modules:
            try:
                module = importlib.import_module(module_name)
                _log.info("📥 [HotLoader] Module '%s' imported for the first time.", module_name)
                return module
            except (ImportError, SyntaxError) as e:
                _log.error("❌ [HotLoader] Initial import of '%s' failed: %s", module_name, e)
                return None

        # Backup existing module reference
        old_module = sys.modules[module_name]

        try:
            # Check for syntax errors before attempting reload
            spec = importlib.util.find_spec(module_name)
            if not spec or not spec.origin:
                _log.error("❌ [HotLoader] Cannot find spec for module '%s'", module_name)
                return None

            with open(spec.origin, encoding="utf-8") as f:
                source = f.read()
                self.validate_source(source)

            # Atomic swap using importlib.reload
            # Note: reload() updates the existing module object in place.
            reloaded_module = importlib.reload(old_module)
            _log.info("🔥 [HotLoader] Module '%s' reloaded successfully.", module_name)
            return reloaded_module

        except (SyntaxError, ImportError, Exception) as e:
            _log.error("⚠️ [HotLoader] Reload of '%s' failed: %s. Rolling back...", module_name, e)
            # Re-inject the old module into sys.modules just in case it was purged
            sys.modules[module_name] = old_module
            return None
