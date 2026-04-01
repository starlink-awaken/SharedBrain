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
from typing import Any

logger = logging.getLogger(__name__)


class PathResolverFacade:
    """Facade for path resolution services.

    This facade provides path resolution for Organs (L2) without
    requiring direct imports from nucleus.Z_Core.
    """

    _instance: PathResolverFacade | None = None

    def __new__(cls) -> PathResolverFacade:
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self) -> None:
        if self._initialized:
            return

        self._resolver: Any | None = None
        self._project_root: Path | None = None
        self._initialized = True

    def _get_resolver(self) -> Any:
        """Lazy load the actual PathResolver from Z_Core."""
        if self._resolver is None:
            try:
                # Import only when needed - keeps L1 clean
                from nucleus.Z_Core.L0_Genome.path_resolver import PathResolver
                self._resolver = PathResolver()
            except ImportError:
                logger.warning("PathResolver not available, using fallback")
                self._resolver = None
        return self._resolver

    def resolve(self, path: str | Path, base: str | Path | None = None) -> Path:
        """Resolve a path relative to project root or base."""
        resolver = self._get_resolver()

        if resolver is not None:
            try:
                return resolver.resolve(path, base)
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

    def resolve_db(self, domain: str, db_name: str) -> str:
        """Resolve database path for a domain.

        Args:
            domain: Domain/organ name (e.g., 'genesis', 'memory')
            db_name: Database filename

        Returns:
            Absolute path to database file
        """
        resolver = self._get_resolver()

        if resolver is not None:
            try:
                # Try to use the original resolve_db if available
                if hasattr(resolver, 'resolve_db'):
                    return resolver.resolve_db(domain, db_name)
            except (AttributeError, RuntimeError, OSError) as e:
                logger.debug("resolve_db failed, using fallback: %s", str(e))

        # Fallback implementation
        if self._project_root is None:
            self._project_root = Path(__file__).parent.parent.parent.parent

        db_path = self._project_root / "data" / "db" / "organs" / domain / db_name
        # Ensure directory exists
        db_path.parent.mkdir(parents=True, exist_ok=True)
        return str(db_path)


def get_path_resolver() -> PathResolverFacade:
    """Get the PathResolverFacade singleton instance."""
    return PathResolverFacade()
