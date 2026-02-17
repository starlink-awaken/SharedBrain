"""
🔧 Unified Module Loader with Fallback Strategy
Centralizes system module loading to prevent fragile import chains across codebase.

This replaces the three-layer try-except pattern that was repeated in multiple places.
Usage:
    BrainClass = SystemLoader.load(
        candidates=["neural_pulsar", "neural-pulsar"],
        symbol="NeuralPulsarDaemon",
        fallback=MockPulsar
    )
"""

import importlib
import logging
from pathlib import Path
from typing import Any, Optional, List

logger = logging.getLogger(__name__)


class SystemLoaderError(Exception):
    """Custom exception for loader failures."""
    pass


class _StubHealthManager:
    """Fallback implementation of health manager interface."""
    def __init__(self):
        self.db_path = None
        self.archive_dir = None
    
    def evaluate_system_health(self):
        return {"status": "ok", "load": 0.5, "fallback": True}
    
    def get_degradation_level(self, load: float):
        if load > 0.95:
            return 3
        elif load > 0.90:
            return 2
        elif load > 0.75:
            return 1
        return 0
    
    def handle_emergency(self):
        logger.warning("[HealthManager Stub] Emergency handling (stub)")


class _StubInterruptManager:
    """Fallback implementation of interrupt manager interface."""
    def __init__(self, queue_path=None):
        self.queue_path = queue_path
    
    def check_for_preemption(self, level: int):
        return None


class SystemLoader:
    """
    Central loader for system modules with automatic fallback handling.
    Caches loaded modules to avoid redundant imports.
    """
    
    _cache = {}  # Module cache
    
    @classmethod
    def load(
        cls,
        candidates: List[str],
        symbol: str,
        fallback: Optional[Any] = None,
        required: bool = False
    ) -> Any:
        """
        Load a symbol from one of the candidate modules.
        
        Args:
            candidates: List of module names to try (in order)
            symbol: Name of the class/function to load
            fallback: Fallback object if module not found
            required: If True, raise Exception when not found
            
        Returns:
            The loaded symbol or fallback object
            
        Raises:
            SystemLoaderError if required=True and symbol not found
        """
        cache_key = f"{candidates[0]}:{symbol}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]
        
        last_error = None
        
        for module_name in candidates:
            try:
                # Try underscore version first
                actual_module_name = module_name.replace("-", "_")
                module = importlib.import_module(actual_module_name)
                
                if hasattr(module, symbol):
                    result = getattr(module, symbol)
                    cls._cache[cache_key] = result
                    logger.debug(f"✓ Loaded {symbol} from {actual_module_name}")
                    return result
            except ImportError as e:
                last_error = e
                logger.debug(f"✗ Failed to load {module_name}: {e}")
                continue
            except Exception as e:
                logger.debug(f"✗ Unexpected error loading {module_name}: {e}")
                last_error = e
                continue
        
        # All candidates failed
        if required:
            raise SystemLoaderError(
                f"Cannot load required symbol '{symbol}' from {candidates}. "
                f"Last error: {last_error}"
            )
        
        if fallback is not None:
            logger.info(f"Using fallback for {symbol}")
            cls._cache[cache_key] = fallback
            return fallback
        
        logger.warning(f"⚠️ Symbol {symbol} not found and no fallback provided")
        return None


# Pre-defined loaders for common SharedBrain modules
class ModuleLoaders:
    """Convenience loaders for standard SharedBrain modules."""
    
    @classmethod
    def load_neural_pulsar(cls):
        """Load NeuralPulsarDaemon with noop fallback."""
        class _NoopPulsar:
            def __init__(self, *args, **kwargs):
                pass
            def start(self):
                logger.warning("NeuralPulsarDaemon not available, using noop")
            def stop(self):
                pass
        
        return SystemLoader.load(
            candidates=["neural_pulsar_daemon", "neural_pulsar", "neural-pulsar-daemon"],
            symbol="NeuralPulsarDaemon",
            fallback=_NoopPulsar,
            required=False
        )
    
    @classmethod
    def load_governor(cls):
        """Load InSituGovernor - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["in_situ_governor", "in_situ_governor", "in-situ-governor"],
            symbol="InSituGovernor",
            fallback=None,
            required=True
        )
    
    @classmethod
    def load_event_log(cls):
        """Load EventLogManager - CRITICAL, no fallback."""
        return SystemLoader.load(
            candidates=["event_log", "event_log", "event-log"],
            symbol="EventLogManager",
            fallback=None,
            required=True
        )
    
    @classmethod
    def load_interrupt_manager(cls):
        """Load InterruptManager with fallback."""
        return SystemLoader.load(
            candidates=["interrupt_manager", "interrupt_manager", "interrupt-manager"],
            symbol="InterruptManager",
            fallback=_StubInterruptManager,
            required=False
        )
    
    @classmethod
    def load_health_manager(cls):
        """Load SystemHealthManager with fallback."""
        return SystemLoader.load(
            candidates=["health_manager", "health_manager", "health-manager"],
            symbol="SystemHealthManager",
            fallback=_StubHealthManager,
            required=False
        )


if __name__ == "__main__":
    # Simple test
    logging.basicConfig(level=logging.DEBUG)
    print("✓ SystemLoader module loaded successfully")
