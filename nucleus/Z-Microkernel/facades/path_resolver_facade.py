"""
---
Type: Infrastructure
Layer: L1
Domain: Z-Microkernel
Status: ACTIVE
Version: 1.0.0
Summary: PathResolver facade for L2 organs
---

Provides a clean interface for Organs to resolve paths without
directly importing from nucleus.Z_Core.
"""

from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, ClassVar

logger = logging.getLogger(__name__)


class PathResolverFacade:
    """Facade for path resolution services.

    This facade provides path resolution for Organs (L2) without
    requiring direct imports from nucleus.Z_Core.
    """

    _instance: ClassVar[PathResolverFacade | None] = None

    def __new__(cls) -> PathResolverFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        # Use object.__setattr__ to avoid mypy issues with instance variables
        initialized: bool = getattr(self, '_initialized', False)
        if initialized:
            return

        self._resolver: Any | None = None
        self._project_root: Path | None = None
        self._initialized: bool = True

    def _get_resolver(self) -> Any:
        """Lazy load the actual PathResolver from Z_Core."""
        if self._resolver is None:
            try:
                # Import only when needed - keeps L1 clean
                from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
                self._resolver = PathResolver()
            except (ImportError, AttributeError, RuntimeError, OSError, TypeError, ValueError) as exc:
                logger.warning("PathResolver unavailable: %s", exc)
                self._resolver = None
        return self._resolver

    def _require_canonical_resolver(self, operation: str) -> Any:
        """Return the canonical resolver or fail fast when it is unavailable."""
        resolver = self._get_resolver()
        if resolver is None:
            raise RuntimeError(f"Canonical PathResolver unavailable; cannot {operation}")
        return resolver

    def resolve(self, path: str | Path, base: str | Path | None = None) -> Path:
        """Resolve a path relative to project root or base."""
        resolver = self._get_resolver()

        if resolver is not None:
            try:
                result: Path = resolver.resolve(path, base)
                return result
            except (AttributeError, RuntimeError, OSError) as e:
                logger.debug("PathResolver failed, using fallback: %s", str(e))

        # Fallback implementation
        path_obj = Path(path)
        if path_obj.is_absolute():
            return path_obj

        if base:
            base_path = Path(base)
            return (base_path / path_obj).resolve()

        if self._project_root is None:
            self._project_root = Path(__file__).parent.parent.parent.parent

        return (self._project_root / path_obj).resolve()

    def get_project_root(self) -> Path:
        """Get the project root directory."""
        if self._project_root is None:
            self._project_root = Path(__file__).parent.parent.parent.parent
        return self._project_root

    def get_root(self) -> str:
        """Return the project root string, delegating to the canonical resolver when available."""
        resolver = self._get_resolver()

        if resolver is not None:
            try:
                if hasattr(resolver, 'get_root'):
                    result: str = resolver.get_root()
                    return result
            except (AttributeError, RuntimeError, OSError) as e:
                logger.debug("get_root failed, using fallback: %s", str(e))

        return str(self.get_project_root())

    def resolve_db(self, domain: str, db_name: str) -> str:
        """Resolve database path for a domain.

        Args:
            domain: Domain/organ name (e.g., 'genesis', 'memory')
            db_name: Database filename

        Returns:
            Absolute path to database file
        """
        resolver = self._require_canonical_resolver("resolve DB path")

        if not hasattr(resolver, 'resolve_db'):
            raise RuntimeError("Canonical PathResolver unavailable; cannot resolve DB path")

        try:
            result: str = resolver.resolve_db(domain, db_name)
            return result
        except (AttributeError, RuntimeError, OSError, TypeError, ValueError) as exc:
            raise RuntimeError("Canonical PathResolver failed to resolve DB path") from exc


def get_path_resolver() -> PathResolverFacade:
    """Get the PathResolverFacade singleton instance."""
    return PathResolverFacade()
