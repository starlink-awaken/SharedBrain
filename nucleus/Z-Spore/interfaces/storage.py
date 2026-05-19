from __future__ import annotations

"""
---
Type: interface
Status: active
Layer: nucleus/interfaces
Summary: Storage Provider Interfaces for Blob and Relational Storage
Owner: SharedBrain
Version: 1.0.0
Authority: nucleus/Z-Microkernel/AGENTS.md
---
"""


# =============================================================================
# 0. 形式化摘要 ≝
# =============================================================================
# Storage ≡ Module
# 内涵 ≝ {Storage}
# 外延 ≝ {e | e ∈ Nucleus ∧ implements(e, Storage)}
# 功能 ⊢ {Init_Storage, Execute_Storage, Validate_Storage}
# =============================================================================
from abc import ABC, abstractmethod
from typing import Any, TypeAlias

SQLParamValue: TypeAlias = str | bytes | int | float | bool | None
SQLParams: TypeAlias = tuple[SQLParamValue, ...] | dict[str, SQLParamValue]


class IBlobProvider(ABC):
    """
    Abstract interface for blob storage providers.
    Implementations can use local filesystem, S3, Azure Blob, etc.
    """

    @abstractmethod
    def connect(self) -> None:
        """Establish connection to the storage backend.

        Raises:
            ConnectionError: If the backend is unreachable or misconfigured.
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Close connection to the storage backend.

        Should be idempotent — safe to call even when already disconnected.
        """
        pass

    @abstractmethod
    def is_healthy(self) -> bool:
        """Check if the storage backend is healthy and accessible.

        Returns:
            True if the backend is reachable and ready, False otherwise.
        """
        pass

    @abstractmethod
    def write_blob(self, path: str, data: bytes) -> str:
        """
        Write blob data to storage.

        Args:
            path: Storage path/key for the blob
            data: Binary data to store

        Returns:
            URI or identifier for the stored blob
        """
        pass

    @abstractmethod
    def read_blob(self, path: str) -> bytes | None:
        """
        Read blob data from storage.

        Args:
            path: Storage path/key for the blob

        Returns:
            Binary data or None if not found

        Raises:
            EntityNotFoundError: If blob doesn't exist
        """
        pass

    @abstractmethod
    def delete_blob(self, path: str) -> bool:
        """
        Delete blob from storage.

        Args:
            path: Storage path/key for the blob

        Returns:
            True if deleted, False if not found
        """
        pass


class IRelationalProvider(ABC):
    """
    Abstract interface for relational database providers.
    Implementations can use SQLite, PostgreSQL, MySQL, etc.
    """

    @abstractmethod
    def connect(self) -> None:
        """Establish connection to the database.

        Raises:
            ConnectionError: If the database is unreachable or credentials are invalid.
        """
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Close connection to the database.

        Should be idempotent — safe to call even when already disconnected.
        """
        pass

    @abstractmethod
    def is_healthy(self) -> bool:
        """Check if the database is healthy and accessible.

        Returns:
            True if the database is reachable and ready, False otherwise.
        """
        pass

    @abstractmethod
    def execute(self, sql: str, params: SQLParams = ()) -> None:
        """
        Execute a SQL statement (INSERT, UPDATE, DELETE, DDL).

        Args:
            sql: SQL statement to execute
            params: Parameters for the SQL statement

        Raises:
            TransactionFailedError: If execution fails
        """
        pass

    @abstractmethod
    def execute_many(self, sql: str, params_list: list[SQLParams]) -> None:
        """
        Execute a SQL statement multiple times with different parameters.

        Args:
            sql: SQL statement to execute
            params_list: List of parameter sets

        Raises:
            TransactionFailedError: If execution fails
        """
        pass

    @abstractmethod
    def query(self, sql: str, params: SQLParams = ()) -> list[dict[str, Any]]:
        """
        Execute a SELECT query and return all results.

        Args:
            sql: SELECT query to execute
            params: Parameters for the query

        Returns:
            List of result rows as dictionaries

        Raises:
            TransactionFailedError: If query fails
        """
        pass

    @abstractmethod
    def query_one(self, sql: str, params: SQLParams = ()) -> dict[str, Any] | None:
        """
        Execute a SELECT query and return the first result.

        Args:
            sql: SELECT query to execute
            params: Parameters for the query

        Returns:
            First result row as dictionary, or None if no results

        Raises:
            TransactionFailedError: If query fails
        """
        pass

    @abstractmethod
    def begin_transaction(self) -> Any:
        """
        Begin a database transaction.

        Returns:
            Transaction context or connection object
        """
        pass
