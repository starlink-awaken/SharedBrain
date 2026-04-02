"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: Spore gateway for L2 organs
---

Provides a clean interface for Organs to access Z_Spore components
without direct imports that violate layer boundaries.
"""

from __future__ import annotations

import logging
from typing import Any, Type, Dict, List, Optional, Union

logger = logging.getLogger(__name__)


class SporeGateway:
    """Gateway for Z_Spore component access.

    This gateway provides access to Z_Spore components for Organs (L2)
    without requiring direct imports from nucleus.Z_Spore.

    Uses lazy loading and caching for efficiency.
    """

    _instance: Optional[SporeGateway] = None
    _initialized: bool = False
    _cache: Dict[str, Any] = {}
    _adapters: Dict[str, Type[Any]] = {}

    def __new__(cls: Type[SporeGateway]) -> SporeGateway:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return

        self._cache: Dict[str, Any] = {}
        self._adapters: Dict[str, Type[Any]] = {}
        self._initialized = True

    def _load_adapters(self) -> None:
        """Lazy load Z_Spore adapters."""
        if self._adapters:
            return

        try:
            from nucleus.Z_Spore.engine.mutation_validator import MutationValidator
            self._adapters["mutation_validator"] = MutationValidator
        except ImportError:
            logger.debug("MutationValidator not available")

        try:
            from nucleus.Z_Spore.engine.env_resolver import Config
            self._adapters["config"] = Config
        except ImportError:
            logger.debug("Config not available")

        try:
            from nucleus.Z_Spore.archetypes.organs._shield_mixin import ShieldMixin
            self._adapters["shield_mixin"] = ShieldMixin
        except ImportError:
            logger.debug("ShieldMixin not available")

        try:
            from nucleus.Z_Spore.archetypes.organs._witness_mixin import WitnessMixin
            self._adapters["witness_mixin"] = WitnessMixin
        except ImportError:
            logger.debug("WitnessMixin not available")

        try:
            from nucleus.Z_Spore.archetypes.intent_classifier_llm import IntentClassification
            self._adapters["intent_classifier"] = IntentClassification
        except ImportError:
            logger.debug("IntentClassification not available")

    def get_component(
        self,
        name: str,
        version: Optional[str] = None
    ) -> Type[Any]:
        """Get a Z_Spore component by name.

        Args:
            name: Component name (e.g., 'mutation_validator', 'shield_mixin')
            version: Optional version requirement

        Returns:
            Component class or instance

        Raises:
            ValueError: If component not found
        """
        self._load_adapters()

        cache_key = f"{name}:{version or 'default'}"

        if cache_key not in self._cache:
            if name not in self._adapters:
                raise ValueError(f"Unknown Spore component: {name}")

            component_class = self._adapters[name]
            self._cache[cache_key] = component_class

        component: Type[Any] = self._cache[cache_key]
        return component

    def mutation_validator(self) -> Optional[Type[Any]]:
        """Get MutationValidator class.

        Returns:
            MutationValidator class or None
        """
        try:
            result: Type[Any] = self.get_component("mutation_validator")
            return result
        except ValueError:
            return None

    def config(self) -> Optional[Type[Any]]:
        """Get Config class.

        Returns:
            Config class or None
        """
        try:
            result: Type[Any] = self.get_component("config")
            return result
        except ValueError:
            return None

    def shield_mixin(self) -> Optional[Type[Any]]:
        """Get ShieldMixin class.

        Returns:
            ShieldMixin class or None
        """
        try:
            result: Type[Any] = self.get_component("shield_mixin")
            return result
        except ValueError:
            return None

    def witness_mixin(self) -> Optional[Type[Any]]:
        """Get WitnessMixin class.

        Returns:
            WitnessMixin class or None
        """
        try:
            result: Type[Any] = self.get_component("witness_mixin")
            return result
        except ValueError:
            return None

    def intent_classifier(self) -> Optional[Type[Any]]:
        """Get IntentClassification class.

        Returns:
            IntentClassification class or None
        """
        try:
            result: Type[Any] = self.get_component("intent_classifier")
            return result
        except ValueError:
            return None

    def list_available(self) -> List[str]:
        """List available component names.

        Returns:
            List of component names
        """
        self._load_adapters()
        return list(self._adapters.keys())


def get_spore_gateway() -> SporeGateway:
    """Get the SporeGateway singleton instance."""
    return SporeGateway()
