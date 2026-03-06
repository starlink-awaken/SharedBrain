"""
---
Type: Interface
Status: ACTIVE
Version: 1.0.0
Owner: '@Architect'
Layer: Z-Microkernel
Summary: "Storage Provider Interfaces for Blob and Relational Storage"
---
"""
from abc import ABC, abstractmethod
from typing import Any


class IBlobProvider(ABC):
    """
    Abstract interface for blob storage providers.
    Implementations can use local filesystem, S3, Azure Blob, etc.
    """

    @abstractmethod
    def connect(self) -> None:
        """Establish connection to the storage backend"""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Close connection to the storage backend"""
        pass

    @abstractmethod
    def is_healthy(self) -> bool:
        """Check if the storage backend is healthy and accessible"""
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
        """Establish connection to the database"""
        pass

    @abstractmethod
    def disconnect(self) -> None:
        """Close connection to the database"""
        pass

    @abstractmethod
    def is_healthy(self) -> bool:
        """Check if the database is healthy and accessible"""
        pass

    @abstractmethod
    def execute(self, sql: str, params: tuple | dict = ()) -> None:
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
    def execute_many(self, sql: str, params_list: list[tuple | dict]) -> None:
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
    def query(self, sql: str, params: tuple | dict = ()) -> list[dict[str, Any]]:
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
    def query_one(self, sql: str, params: tuple | dict = ()) -> dict[str, Any] | None:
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
