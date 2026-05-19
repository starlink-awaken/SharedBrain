from __future__ import annotations

"""
---
Type: Module
Status: ACTIVE
Version: 1.0.0
Authority: nucleus/Z-Core/L0-Genome/R0-ACT-SYS-AX01-05_microkernel_fractal_axiom.md
Layer: L3
---
"""
# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Interfaces ≡ Module
# 内涵 ≝ {Interfaces}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Interfaces)}
# 功能 ⊢ {Init_Interfaces, Execute_Interfaces, Validate_Interfaces}
# =============================================================================

"""
Storage Provider Interfaces for B-OS Distributed Core.

This module provides abstract interfaces for storage abstraction,
enabling transparent switching between different storage backends.

---
Type: Module
Status: ACTIVE
Layer: L1
Authority: conductor/tracks/next_phase_technical_plan_20260317/TECHNICAL_PLAN.md
---
"""


import logging
from abc import ABC, abstractmethod
from collections.abc import Iterator
from pathlib import Path
from typing import Any

_log = logging.getLogger(__name__)


class IStorageProvider(ABC):
    """Base interface for all storage providers.

    Provides a simple key-value interface that all storage backends
    must implement. This enables uniform access regardless of the
    underlying storage technology.

    Example:
        provider = SQLiteRelationalProvider(Path("data.db"))
        provider.write("user:1", {"name": "Alice"})
        user = provider.read("user:1")
    """

    @abstractmethod
    def read(self, key: str) -> Any | None:
        """Read value by key.

        Args:
            key: Unique identifier for the value

        Returns:
            The stored value, or None if not found
        """
        pass

    @abstractmethod
    def write(self, key: str, value: Any) -> bool:
        """Write value by key.

        Args:
            key: Unique identifier for the value
            value: The value to store (must be JSON-serializable for most backends)

        Returns:
            True if write succeeded, False otherwise
        """
        pass

    @abstractmethod
    def delete(self, key: str) -> bool:
        """Delete value by key.

        Args:
            key: Unique identifier for the value

        Returns:
            True if deletion succeeded (even if key didn't exist), False on error
        """
        pass

    @abstractmethod
    def scan(self, prefix: str) -> Iterator[tuple[str, Any]]:
        """Scan keys with prefix.

        Args:
            prefix: Key prefix to filter by

        Yields:
            Tuples of (key, value) for matching entries
        """
        pass

    @abstractmethod
    def exists(self, key: str) -> bool:
        """Check if key exists.

        Args:
            key: Unique identifier to check

        Returns:
            True if key exists, False otherwise
        """
        pass

    @abstractmethod
    def close(self) -> None:
        """Close the storage provider and release resources."""
        pass


class IRelationalProvider(IStorageProvider):
    """Relational storage (SQL) provider interface.

    Extends the base storage interface with SQL query capabilities.
    Implementations should support parameterized queries for security.

    Example:
        provider = SQLiteRelationalProvider(Path("app.db"))
        results = provider.query("SELECT * FROM users WHERE age > ?", (18,))
        provider.execute("UPDATE users SET active = ?", (True,))
    """

    @abstractmethod
    def query(self, sql: str, params: tuple = ()) -> list[dict]:
        """Execute SQL query and return results.

        Args:
            sql: SQL query string with ? placeholders
            params: Tuple of parameters to substitute

        Returns:
            List of dictionaries, each representing a row
        """
        pass

    @abstractmethod
    def execute(self, sql: str, params: tuple = ()) -> int:
        """Execute SQL statement (INSERT, UPDATE, DELETE).

        Args:
            sql: SQL statement with ? placeholders
            params: Tuple of parameters to substitute

        Returns:
            Number of affected rows
        """
        pass

    @abstractmethod
    def execute_script(self, script: str) -> bool:
        """Execute multiple SQL statements.

        Args:
            script: SQL script with multiple statements

        Returns:
            True if all statements executed successfully
        """
        pass

    @abstractmethod
    def begin_transaction(self) -> None:
        """Begin a database transaction."""
        pass

    @abstractmethod
    def commit(self) -> None:
        """Commit the current transaction."""
        pass

    @abstractmethod
    def rollback(self) -> None:
        """Rollback the current transaction."""
        pass


class IBlobProvider(IStorageProvider):
    """Blob storage provider interface.

    Provides methods for storing and retrieving binary large objects.
    Suitable for files, images, and other binary data.

    Example:
        provider = FileBlobProvider(Path("/data/blobs"))
        blob_id = provider.upload(Path("document.pdf"), document_data)
        retrieved = provider.download(blob_id)
    """

    @abstractmethod
    def upload(self, path: Path, data: bytes) -> str:
        """Upload blob data.

        Args:
            path: Logical path/identifier for the blob
            data: Binary data to store

        Returns:
            Unique identifier for the uploaded blob
        """
        pass

    @abstractmethod
    def download(self, identifier: str) -> bytes:
        """Download blob by identifier.

        Args:
            identifier: Unique identifier returned by upload()

        Returns:
            Binary data

        Raises:
            KeyError: If blob not found
        """
        pass

    @abstractmethod
    def get_metadata(self, identifier: str) -> dict:
        """Get blob metadata without downloading content.

        Args:
            identifier: Unique identifier for the blob

        Returns:
            Dictionary with metadata (size, content_type, created_at, etc.)
        """
        pass

    @abstractmethod
    def list_blobs(self, prefix: str = "") -> Iterator[str]:
        """List blob identifiers with optional prefix filter.

        Args:
            prefix: Optional prefix to filter blobs

        Yields:
            Blob identifiers
        """
        pass
